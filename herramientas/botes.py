"""Botes de lotería que compensan (25 dic 2026, lo pidió Isa: «añade alerta a TV para cuando se cumplan las condiciones»): extras.json → «botes».

  python3 -I herramientas/botes.py extras.json --juego gordo --nota AAAA-MM-DD --bote 26700000 --enlace https://…NOTA_DE_PRENSA_….pdf
  python3 -I herramientas/botes.py extras.json --juego gordo --buscado      # se ha buscado y no hay nota nueva
  python3 -I herramientas/botes.py --umbrales                               # los umbrales y de dónde salen

El bote sale solo de la nota de prensa oficial de SELAE de cada sorteo («un único acertante podría ganar…»: el bote del SIGUIENTE), tal
como la da el buscador web. La web de Loterías no se abre nunca (su robots.txt cierra los botes) ni se usan webs que copian sus datos.

Compensa = la media de lo que se cobra (ya con el 20 % de Hacienda sobre lo que pase de 40.000 €) iguala el precio de la apuesta, con un
solo acertante. Reparto y premios fijos, de las normas de SELAE: La Primitiva (junio de 2022), BonoLoto (marzo de 2015) y El Gordo (enero
de 2024). Euromillones no se busca: aun contando El Millón (1.000.000 € que se sortea en España en cada sorteo, lo recordó Isa), haría falta
más que su tope (250 M€): umbral_euromillones(). Excepción sin calcular: el quinto sorteo con el bote en el tope, que se reparte sí o sí.
«botes»: {juego: {bote, umbral, compensa, nota (día de la nota), sorteo (el día en que se juega), enlace}}; se quita al pasar el sorteo.
"""
import argparse, datetime as dt, json, os, re, sys
from math import comb
from urllib.parse import unquote, urlsplit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # comun.py, al lado (con -I no se mira la carpeta del script)
import comun

EXENTO, TIPO = 40_000, 0.20
NOMBRE = {"primitiva": "La Primitiva", "bonoloto": "BonoLoto", "gordo": "El Gordo de la Primitiva"}
DIAS = {"primitiva": (0, 3, 5), "bonoloto": tuple(range(7)), "gordo": (6,)}      # lunes = 0
CARPETA = {"primitiva": "NOTA_DE_PRENSA_LA_PRIMITIVA", "bonoloto": "NOTA_DE_PRENSA_BONOLOTO", "gordo": "NOTA_DE_PRENSA_EL_GORDO"}
CERCA, CADA = 0.6, 3        # por debajo del 60 % del umbral basta con mirarlo cada 3 días; desde ahí, a diario
C649 = comb(49, 6)


def neto(parte, prob):
    """Lo que vale de media, ya con impuestos, una categoría que se lleva «parte» euros de cada apuesta y se acierta con «prob»."""
    premio = parte / prob
    return prob * (premio - TIPO * max(0, premio - EXENTO))


def umbral(juego):
    if juego == "gordo":            # 1,50 €; 22 % a la 1.ª, 23 % de la 2.ª a la 8.ª (la 8.ª, 3 € fijos) y 10 % de reintegro
        precio, comb_bote = 1.5, comb(54, 5) * 10
        p = lambda k: comb(5, k) * comb(49, 5 - k) / comb(54, 5)
        fija = 3 * p(2) * 0.9
        resto = 0.23 * precio - fija
        otros = 0.10 * precio + fija + neto(0.33 * resto, p(5) * 0.9) + 0.67 * resto
    else:
        precio, fijo, bote, segundas = {"primitiva": (1.0, 8, 0.30, (0.37, 0.0)), "bonoloto": (0.5, 4, 0.45, (0.0, 0.24))}[juego]
        comb_bote = C649 * (10 if juego == "primitiva" else 1)
        fija = fijo * comb(6, 3) * comb(43, 3) / C649
        resto = 0.45 * precio - fija
        primera, segunda = segundas
        otros = 0.10 * precio + fija + (1 - bote - primera - segunda) * resto
        if primera: otros += neto(primera * resto, 9 / 10 / C649)
        if segunda: otros += neto(segunda * resto, 6 / C649)
    falta = (precio - otros) * comb_bote                    # lo que tiene que quedar limpio del bote
    return (falta - TIPO * EXENTO) / (1 - TIPO)


def umbral_euromillones(apuestas_es=3_675_466):
    """2,50 € = 2,20 € de Euromillones (la mitad a premios: 50 % al bote, 41,4 % a las demás categorías y 8,6 % a la reserva) + 0,30 € de El
    Millón: un premio de 1.000.000 € entre las apuestas de España (3.675.466 en el sorteo que daba loteriasyapuestas.es/es/resultados el
    22-25 dic 2026; con botes grandes hay más apuestas y vale menos). La 2.ª categoría va sin descontar impuestos: el umbral real es algo mayor."""
    otros = 0.414 * 1.10 + (1_000_000 - TIPO * (1_000_000 - EXENTO)) / apuestas_es
    return ((2.5 - otros) * comb(50, 5) * comb(12, 2) - TIPO * EXENTO) / (1 - TIPO)


def siguiente(juego, nota):
    d = nota + dt.timedelta(days=1)
    while d.weekday() not in DIAS[juego]: d += dt.timedelta(days=1)
    return d


def podar(x, hoy):
    x["botes"] = {j: b for j, b in (x.get("botes") or {}).items() if b["sorteo"] >= hoy.isoformat()}
    return x


def anadir(x, juego, nota, bote, enlace, hoy):
    u = urlsplit(enlace)
    ruta = unquote(u.path).upper()
    if u.scheme != "https" or not re.fullmatch(r"(www\.)?(loteriasyapuestas|selae)\.es", u.netloc): raise ValueError("el enlace no es de SELAE")
    if CARPETA[juego] not in ruta: raise ValueError("el enlace no es la nota de prensa de ese juego")
    m = re.search(r"_(\d{1,2})_(\d{1,2})_(\d{2})\.PDF$", ruta)
    if not m or dt.date(2000 + int(m[3]), int(m[2]), int(m[1])) != nota: raise ValueError("la fecha de la nota no es la del enlace")
    if nota > hoy or nota.weekday() not in DIAS[juego]: raise ValueError("ese día no hubo sorteo de ese juego")
    if not 100_000 <= bote <= 250_000_000: raise ValueError("bote fuera de lo posible: en euros, sin puntos")
    podar(x, hoy)
    s = siguiente(juego, nota)
    if s < hoy: return x                                    # nota vieja: ese bote ya se jugó
    if (x["botes"].get(juego) or {}).get("nota", "") > nota.isoformat(): return x
    um = umbral(juego)
    x["botes"][juego] = {"bote": bote, "umbral": round(um), "compensa": bote >= um, "nota": nota.isoformat(), "sorteo": s.isoformat(), "enlace": enlace}
    return x


def toca(memoria, hoy):
    """Los juegos que hay que buscar hoy. memoria: {juego: {buscado, bote}} (estado_diario.json)."""
    out = []
    for j in NOMBRE:
        m = (memoria or {}).get(j) or {}
        dias = (hoy - dt.date.fromisoformat(m["buscado"])).days if m.get("buscado") else 99
        if dias >= (1 if m.get("bote", 0) >= CERCA * umbral(j) else CADA): out.append(j)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("extras", nargs="?"); p.add_argument("--juego", choices=list(NOMBRE)); p.add_argument("--nota"); p.add_argument("--bote", type=int)
    p.add_argument("--enlace"); p.add_argument("--buscado", action="store_true"); p.add_argument("--umbrales", action="store_true")
    o = p.parse_args()
    if o.umbrales: return print(json.dumps({j: round(umbral(j)) for j in NOMBRE} | {"euromillones": round(umbral_euromillones())}))
    if not o.extras: sys.exit(__doc__)
    hoy = comun.hoy(); x = podar(comun.leer(o.extras), hoy)
    if o.juego:
        mem = comun.recuerdo(o.extras, {}, "botes") or {}
        m = dict(mem.get(o.juego) or {}, buscado=hoy.isoformat())
        if not o.buscado:
            if not (o.nota and o.bote and o.enlace): sys.exit("Faltan --nota, --bote o --enlace")
            try: anadir(x, o.juego, dt.date.fromisoformat(o.nota), o.bote, o.enlace, hoy)
            except ValueError as e: sys.exit(f"No se apunta: {e}")
            m["bote"] = o.bote
        comun.recordar(o.extras, {}, "botes", dict(mem, **{o.juego: m}))
    comun.publicar(o.extras, x)
    print(json.dumps({j: [b["bote"], b["umbral"], b["compensa"]] for j, b in x["botes"].items()}))


if __name__ == "__main__":
    main()
