"""4.56 (22 dic 2026, lo pidió Isa: «comprobar cada año, antes del 1 de enero, lo que cambia con el año»): la revisión de diciembre.
Del 1 de diciembre al 10 de enero mira, una vez al día (diario.py, paso «anual»), lo que la tele necesita del año que entra:
  - la foto de la Luna: la página de la NASA de ese año (science.nasa.gov/svs/moon-phase-and-libration-AAAA; la app la busca sola desde
    octubre, Cielo.lunaSvs) y, por si falla, la carpeta de ese año que lleva la página publicada (SVS_LUNA);
  - los festivos: el calendario laboral de la Junta de ese año (el puente, los festivos de Economía y el chip del festivo);
  - los eclipses: que la tabla de la página (ECLIPSES, con los datos del IGN) tenga alguno por venir.
Al móvil de Isa (comun.apuntar_aviso): «todo listo» una vez, cuando están los tres; lo que falta, desde el 15 de diciembre, una vez cada
cosa (y otra el 28 si sigue faltando). Lo recuerda estado_diario.json («anual»). No toca extras.json.

    python3 herramientas/anual.py extras.json"""
import argparse, datetime as dt, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comun, sas

AVISAR, REPETIR, HASTA_ENERO = 15, 28, 10      # lo que falta se avisa desde el 15 dic y otra vez el 28; se mira hasta el 10 de enero
NASA = "https://science.nasa.gov/svs/moon-phase-and-libration-{a}/"
FESTIVOS_MIN = 8                               # con menos, el calendario de ese año aún no está entero
NOMBRE = {"luna": "la foto de la Luna", "festivos": "los festivos", "eclipses": "los eclipses"}


def anio_que_entra(hoy):
    """El año que se revisa: en diciembre, el siguiente; hasta el 10 de enero, el que acaba de empezar. Fuera de esas fechas, None."""
    if hoy.month == 12: return hoy.year + 1
    if hoy.month == 1 and hoy.day <= HASTA_ENERO: return hoy.year
    return None


def luna_nasa(a, pedir):
    """La carpeta de los vídeos de la Luna de ese año en la página de la NASA (como Cielo.carpetaLuna), o None si aún no está."""
    m = re.search(rf"/svs/a000000/(a\d{{6}}/a\d{{6}})/[^\"'\s<>]*_{a}_", pedir(NASA.format(a=a)).decode("utf-8", "replace"))
    return m.group(1) if m else None


def luna_pagina(a, html):
    m = re.search(r"const SVS_LUNA = \{([^}]*)\}", html)
    return bool(m and re.search(rf'\b{a}: "a\d{{6}}/a\d{{6}}"', m.group(1)))


def eclipses_pagina(html, hoy):
    """Las fechas de la tabla ECLIPSES de la página que aún no han pasado."""
    m = re.search(r"const ECLIPSES = \[(.*?)\];", html, re.S)
    return sorted(f for f in re.findall(r'fecha: "(\d{4}-\d\d-\d\d)"', m.group(1) if m else "") if f >= hoy.isoformat())


def fecha(iso):
    d = dt.date.fromisoformat(iso)
    return f"{d.day} de {comun.MESES[d.month - 1]} de {d.year}"


def revisar(a, hoy, pedir, html, festivos):
    """{luna, festivos, eclipses}: cada uno {ok, texto}; ok None = no se ha podido mirar (sin la página publicada a mano)."""
    r = {}
    try: nasa, err = luna_nasa(a, pedir), ""
    except Exception as e: nasa, err = None, f" ({str(e)[:70]})"
    reserva = luna_pagina(a, html) if html else None
    r["luna"] = {"ok": True if nasa or reserva else None if reserva is None and err else False,
                 "texto": f"la foto de la Luna de {a}: " + ("la NASA ya tiene su página" if nasa else f"la NASA aún no tiene su página{err}")
                 + ("" if reserva is None else "; la app lleva la de reserva" if reserva else "; la app no lleva la de reserva")}
    n = sum(1 for d in festivos if d.year == a)
    r["festivos"] = {"ok": n >= FESTIVOS_MIN, "texto": f"los festivos de {a}: " + (f"la Junta ya ha publicado su calendario laboral ({n} festivos)" if n >= FESTIVOS_MIN
                                                                              else "la Junta aún no ha publicado su calendario laboral" + (f" (solo {n})" if n else ""))}
    if html:
        ec = eclipses_pagina(html, hoy)
        r["eclipses"] = {"ok": bool(ec), "texto": "los eclipses: " + (f"el próximo de la tabla de la app, el {fecha(ec[0])}" if ec
                                                                     else "la tabla de la app se ha quedado sin eclipses por venir (hay que añadir los del IGN)")}
    else:
        r["eclipses"] = {"ok": None, "texto": "los eclipses: sin la página publicada a mano, no se han podido mirar"}
    return r


def avisos(a, hoy, r, mem):
    """Los textos para el móvil y lo que se recuerda: {anio, listo, faltan: {cosa: día del último aviso}}."""
    mem = dict(mem) if isinstance(mem, dict) and mem.get("anio") == a else {"anio": a}
    faltan, textos = dict(mem.get("faltan") or {}), []
    if all(v["ok"] for v in r.values()):
        if not mem.get("listo"):
            textos.append(f"✅ Revisión de fin de año: la tele ya tiene lo de {a}. " + " ".join(v["texto"][0].upper() + v["texto"][1:] + "." for v in r.values()))
        return textos, {"anio": a, "listo": True}
    tarde = hoy.month == 1 or hoy.day >= AVISAR
    for k, v in r.items():
        if v["ok"] is not False or not tarde: continue
        ultimo = faltan.get(k)
        if ultimo is None or (hoy.month == 12 and hoy.day >= REPETIR and ultimo < hoy.replace(day=REPETIR).isoformat()) or (hoy.month == 1 and ultimo[:4] != str(hoy.year)):
            textos.append(f"⏳ Revisión de fin de año, pendiente: {v['texto']}.")
            faltan[k] = hoy.isoformat()
    for k in [k for k in faltan if r.get(k, {}).get("ok")]: faltan.pop(k)      # lo que ya está deja de faltar
    mem = {"anio": a, "listo": False}
    if faltan: mem["faltan"] = faltan
    return textos, mem


def main():
    a = argparse.ArgumentParser(); a.add_argument("extras"); o = a.parse_args()
    hoy = comun.hoy(); anio = anio_que_entra(hoy)
    if anio is None: return comun.decir({"anual": None})
    x = comun.leer(o.extras)
    try: html = open(comun.PAGINA, encoding="utf-8").read()
    except OSError: html = ""
    r = revisar(anio, hoy, comun.pedir, html, sas.festivos([anio], sas.pedir))
    textos, mem = avisos(anio, hoy, r, comun.recuerdo(o.extras, x, "anual"))
    for t in textos: comun.apuntar_aviso(o.extras, t)
    if comun.recordar(o.extras, x, "anual", mem): comun.publicar(o.extras, x)
    comun.decir({"anual": anio, **{k: v["ok"] for k, v in r.items()}, "avisos": len(textos)})


if __name__ == "__main__":
    main()
