"""Sanidad ambiental (25 dic 2026, lo pidió Isa: «añade datos de sanidad ambiental»). Lo que la tele no puede bajar por su tamaño o por ser un PDF:

- muertes y temperatura en la provincia: MoMo, del Instituto de Salud Carlos III (sin robots.txt; descarga libre): las observadas y las esperadas
  de los últimos 30 días y las que su modelo atribuye al calor y al frío, por meses. Es un solo fichero de todo el país (unos 730 MB, sin
  trozos ni compresión): se lee al vuelo, sin guardarlo, y solo una vez a la semana;
- el aire del año en las estaciones más cercanas (El Ejido y Motril): el informe mensual de calidad del aire de la Junta (IMAaamm.pdf), con lo
  acumulado del año. Solo se baja el que aún no está.

Se guarda en extras.json («sanidadAmbiental»). Lo que falle, como estaba.

  python3 -I herramientas/sanidad_ambiental.py extras.json
"""
import csv, datetime as dt, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comun

MOMO = "https://momo.isciii.es/public/momo/data"
MOMO_WEB = "https://momo.isciii.es/panel_momo/"
AIRE = "https://www.juntadeandalucia.es/medioambiente/atmosfera/informes_siva/meses{aa:02d}/IMA{aa:02d}{mm:02d}.pdf"
AIRE_WEB = "https://juntadeandalucia.es/temas/medio-ambiente/urbano/calidad-emisiones.html"
PROVINCIA, NOMBRE = "AL", "Almería"
ESTACIONES = [("EJIDO (EL)", "EL EJIDO", "El Ejido"), ("MOTRIL", "MOTRIL", "Motril")]     # municipio y estación, como en el PDF
CADA = 7            # días entre descargas de MoMo


def filas_momo(lineas, provincia=PROVINCIA):
    """[(día, observadas, esperadas, por calor, por frío)] de la provincia (todas las edades y los dos sexos), de las líneas (bytes) del fichero."""
    clave = f'"provincia","{provincia}"'.encode()
    cab, res = None, []
    for l in lineas:
        if cab is None:
            cab = next(csv.reader([l.decode("utf-8")])); continue
        if not l.startswith(clave) or b'"all","todos","all","todos"' not in l: continue
        f = dict(zip(cab, next(csv.reader([l.decode("utf-8")]))))
        res.append((f["fecha_defuncion"], *(float(f[k]) for k in ("defunciones_observadas", "defunciones_estimadas_base", "defunciones_atrib_exc_temp", "defunciones_atrib_def_temp"))))
    return sorted(res)


def resumen_momo(F):
    """Los últimos 30 días y lo atribuido a la temperatura, por meses, este año y el anterior (el anterior, entero)."""
    if len(F) < 400: raise ValueError(f"MoMo: solo {len(F)} días de la provincia")
    hasta, U = F[-1][0], F[-30:]
    anio = int(hasta[:4])
    suma = lambda L, k: round(sum(x[k] for x in L), 1)
    de = lambda p: [x for x in F if x[0].startswith(p)]
    r = {"provincia": NOMBRE, "hasta": hasta, "desde": U[0][0], "observadas": round(suma(U, 1)), "esperadas": round(suma(U, 2)),
         "anio": anio, "calor": suma(de(str(anio)), 3), "frio": suma(de(str(anio)), 4),
         "antes": {"anio": anio - 1, "calor": suma(de(str(anio - 1)), 3), "frio": suma(de(str(anio - 1)), 4)},
         "meses": [[m, suma(de(m), 3), suma(de(m), 4)] for m in (f"{anio}-{k:02d}" for k in range(1, int(hasta[5:7]) + 1))]}
    return {**r, "url": MOMO_WEB}


def momo():
    p = urllib.request.Request(MOMO, headers={"User-Agent": comun.UA_CORTO})
    with urllib.request.urlopen(p, timeout=120) as r: return resumen_momo(filas_momo(r))


def bloque(texto, titulo):
    """El trozo de un informe de legislación (desde «6.x. Informe de legislación <titulo>» hasta el siguiente)."""
    m = re.search(rf"^\s*6\.\d+\. Informe de legislación {re.escape(titulo)}\s*\n\s*Sensor:.*?(?=^\s*\d\.\d+\. Info|\Z)", texto, re.S | re.M)
    return m.group(0) if m else ""


def fila(trozo, municipio, estacion, n):
    """Los números de la fila de una estación (exactamente n); None si no está o no cuadra."""
    m = re.search(rf"^\s*{re.escape(municipio)}\s+{re.escape(estacion)}\s+([\d,.\s]+?)\s+(?:No|S[ií])\b", trozo, re.M)
    v = [float(x.replace(",", ".")) for x in m.group(1).split()] if m else []
    return v if len(v) == n else None


def aire(texto):
    """Lo del año de cada estación. En µg/m³: medias de PM10, PM2,5 y NO2 y días de más (PM10 por encima de 50 en 24 h; ozono, de 120 en
    8 horas), cada una con su % de datos válidos."""
    m = re.search(r"Período: 01/01/(\d{4}) – (\d\d)/(\d\d)/\1", texto)
    if not m: raise ValueError("el informe del aire no dice su periodo")
    T = {k: bloque(texto, k) for k in ("PM10", "PM2,5", "NO2", "O3")}
    L = []
    for mun, est, nombre in ESTACIONES:
        e = {"n": nombre}
        if (v := fila(T["PM10"], mun, est, 5)): e["pm10"] = {"media": v[3], "dias": int(v[2]), "validos": v[0]}
        if (v := fila(T["PM2,5"], mun, est, 3)): e["pm25"] = {"media": v[2], "validos": v[0]}
        if (v := fila(T["NO2"], mun, est, 6)): e["no2"] = {"media": v[4], "validos": v[0]}
        if (v := fila(T["O3"], mun, est, 7)): e["o3"] = {"dias": int(v[6]), "max": v[5], "validos": v[4]}
        if len(e) > 1: L.append(e)
    if not L: raise ValueError("el informe del aire no trae las estaciones de la zona")
    return {"hasta": f"{m.group(1)}-{m.group(3)}-{m.group(2)}", "estaciones": L}


def aire_nuevo(viejo, hoy, pedir=None):
    """El informe mensual más nuevo que haya (los 4 últimos meses); el que ya está no se baja otra vez."""
    pedir = pedir or (lambda u: comun.texto_pdf(comun.pedir(u, ua=comun.UA_CORTO, intentos=1), "-layout"))
    a, m = hoy.year, hoy.month
    for _ in range(4):
        a, m = (a, m - 1) if m > 1 else (a - 1, 12)
        if viejo and (viejo.get("hasta") or "")[:7] >= f"{a}-{m:02d}": return viejo
        u = AIRE.format(aa=a % 100, mm=m)
        try: t = pedir(u)
        except Exception: continue        # aún no publicado
        return {**aire(t), "url": u, "web": AIRE_WEB}
    if viejo: return viejo
    raise ValueError("ningún informe del aire de los 4 últimos meses")


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    x = comun.leer(sys.argv[1]); hoy = comun.hoy()
    s = dict(x.get("sanidadAmbiental") or {}); fallos = []
    visto = (s.get("momo") or {}).get("bajado") or ""
    if visto <= (hoy - dt.timedelta(days=CADA)).isoformat():
        try: s["momo"] = {**momo(), "bajado": hoy.isoformat()}
        except Exception as e: fallos.append(f"MoMo: {e}")
    try: s["aire"] = aire_nuevo(s.get("aire"), hoy)
    except Exception as e: fallos.append(f"aire: {e}")
    if not s: comun.fallar("; ".join(fallos))
    comun.poner(sys.argv[1], x, "sanidadAmbiental", s)
    comun.decir({"momo": (s.get("momo") or {}).get("hasta"), "aire": (s.get("aire") or {}).get("hasta"), **({"fallos": fallos} if fallos else {})})


if __name__ == "__main__":
    main()
