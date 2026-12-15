"""Virus del Nilo occidental y mosquitos (15 dic 2026, lo pidió Isa: «el nivel de riesgo de Adra y la comarca del programa de vigilancia de
vectores de la Junta, en temporada»). Del Programa de Vigilancia y Control Integral de Vectores de la Fiebre del Nilo Occidental de la Junta de
Andalucía (Consejería de Presidencia, Sanidad y Emergencias, Servicio de Salud Ambiental; su página, PAGINA; el robots.txt de la Junta no la
cierra):

- el nivel de riesgo (NR bajo, medio o alto) de los municipios de la comarca (COMARCA: el Poniente, Berja y Dalías, y Albuñol, en Granada),
  de la tabla anual «Niveles de riesgo de transmisión de VNO en Andalucía» (el PDF «NR AAAA…» de la página del programa del año);
- del último comunicado (diario en la temporada de más actividad del vector, de junio a octubre; el último del año lo dice): su fecha, las
  áreas en alerta vigentes (municipio, zona y hasta cuándo) y los casos humanos del año en Andalucía y en la provincia de Almería;
- del último informe semanal de la vigilancia de mosquitos: su fecha, su enlace y lo que dice de la provincia o de la comarca (las frases,
  tal cual).

Se guarda en extras.json («vectores»); la página lo enseña en temporada o si hay algo en la provincia. Sin datos nuevos, nada cambia.

  python3 -I herramientas/vectores.py extras.json

Imprime una línea JSON: {"nr": {"Adra": "Bajo", …}, "comunicado": "AAAA-MM-DD", "informe": "AAAA-MM-DD", "alertas": N} o {"error": …}
(sale con 1; deja lo que había).
"""
import datetime as dt, os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comun

JUNTA = "https://www.juntadeandalucia.es"
PAGINA = JUNTA + "/organismos/presidenciasanidadyemergencias/areas/sanidad/entornos-saludables/salud-ambiental/paginas/virus-nilo-occidental.html"
PUEBLO = "Adra"
COMARCA = ["Adra", "Berja", "Dalías", "El Ejido", "Balanegra", "La Mojonera", "Vícar", "Roquetas de Mar", "Albuñol"]
NIVELES = ("Bajo", "Medio", "Alto")


def enlaces(html, base):
    return [urllib.parse.urljoin(base, h.strip()) for h in re.findall(r'href="([^"]+)"', html)]


def programa(html):
    """El enlace a la página del programa del año más nuevo (programa-vigilanciavno-AAAA.html)."""
    L = [(int(m.group(1)), u) for u in enlaces(html, PAGINA) if (m := re.search(r"programa-vigilancia(?:vno)?-(\d{4})\.html", u))]
    return max(L)[1] if L else None


def comunicado(html):
    """El último comunicado (comunicado VIRUS DEL NILO_AAAAMMDD….pdf): (fecha, enlace); de los de un mismo día, el último de la página."""
    L = [(m.group(1), i, u) for i, u in enumerate(enlaces(html, PAGINA))
         if (m := re.search(r"comunicado(?:%20|[ _])VIRUS(?:%20|[ _])DEL(?:%20|[ _])NILO_(\d{8})[^/]*\.pdf$", u, re.I))]
    if not L: return None
    f, _, u = max(L)
    return f"{f[:4]}-{f[4:6]}-{f[6:]}", u


def tabla_nr(html, base):
    """El PDF de los niveles de riesgo del año (su nombre empieza por «NR»)."""
    return next((u for u in enlaces(html, base) if re.search(r"/NR(?:%20|[ _])\d{4}[^/]*\.pdf$", u, re.I)), None)


def informe(html, base):
    """El último informe semanal (Informe semanal de DD_MM_AA….pdf): (fecha, enlace)."""
    L = [(f"20{m.group(3)}-{m.group(2)}-{m.group(1)}", u) for u in enlaces(html, base)
         if (m := re.search(r"Informe(?:%20|[ _])semanal(?:%20|[ _])de(?:%20|[ _])(\d\d)_(\d\d)_(\d\d)[^/]*\.pdf$", u, re.I))]
    return max(L) if L else None


def niveles(texto, nombres):
    """{municipio: nivel} de la tabla de niveles de riesgo (cada fila: «Municipio   Provincia   Nivel»)."""
    quiero = {comun.sin_tildes(n): n for n in nombres}
    res = {}
    for linea in texto.splitlines():
        m = re.match(r"\s*(\S.*?)\s{2,}(Almería|Granada)\s{2,}(Bajo|Medio|Alto)\s*$", linea)
        if m and comun.sin_tildes(m.group(1)) in quiero: res[quiero[comun.sin_tildes(m.group(1))]] = m.group(3)
    return res


def plano(texto):
    """El texto del PDF en una sola línea, sin los pies de página de la Junta."""
    t = re.sub(r"Saludandalucia\s+saludand\s+Saludand\s+ConsejeriadeSaludyConsumo", " ", texto)
    t = re.sub(r"Comunicado diario\s+Consejería de Presidencia, Sanidad y Emergencias\s+Junta de Andalucía", " ", t)
    t = re.sub(r"Servicio de Salud Ambiental\s+Secretaría General de Salud Pública y Promoción de la Salud\s+Consejería de Presidencia, Sanidad y Emergencias", " ", t)
    # el guion de final de línea: de una palabra partida (minúscula detrás), fuera; de un nombre o una fecha («Campiña-Serrano», «15-10»), se queda
    t = re.sub(r"-\n\s*(?=[a-záéíóúñ])", "", t)
    t = re.sub(r"-\n\s*", "-", t)
    return re.sub(r"\s+", " ", t).strip()


def alertas(t):
    """Las áreas en alerta vigentes del comunicado («Municipio (Provincia): Zona (hasta DD-MM)» o «Municipio (Provincia, hasta DD-MM)»)."""
    m = re.search(r"Municipios en situación de Área en Alerta.*?declarados como área en alerta:(.*?)(?:Municipios con riesgo|Esta situación de área)", t, re.S)
    if not m: return []
    res = []
    for g in re.finditer(r"([A-ZÁÉÍÓÚÑ][^;()]*?) \(([A-ZÁÉÍÓÚ][a-záéíóúñ]+)(?:\)\s*:\s*([^;(]*?))?,?\s*\(?hasta (\d\d)-(\d\d)\)", m.group(1)):
        mun, prov, zona = g.group(1).strip(" .y"), g.group(2), (g.group(3) or "").strip()
        res.append({"municipio": re.sub(r"^y ", "", mun), "provincia": prov, **({"zona": zona} if zona and zona != mun else {}), "hasta": f"{g.group(5)}-{g.group(4)}"})
    return res


def casos(t):
    """Los casos humanos del año: {"andalucia": N, "almeria": N} (lo que diga el comunicado; la provincia, 0 si no sale)."""
    res = {}
    if (m := re.search(r"[Ss]e han declarado en Andalucía (\d+) casos", t)): res["andalucia"] = int(m.group(1))
    if "andalucia" in res:
        m = re.search(r"Almería \((\d+)\):", t)
        res["almeria"] = int(m.group(1)) if m else 0
    return res


def frases(t, nombres, maximo=3):
    """Las frases que hablan de la provincia o de la comarca, tal cual (las de los nombres de la comarca y las de «(Almería)»)."""
    quiero = [comun.sin_tildes(n) for n in nombres] + ["(almeria"]
    res = []
    for f in re.split(r"(?<=[.])\s+(?=[A-ZÁÉÍÓÚ])", t):
        s = comun.sin_tildes(f)
        if any(re.search(rf"(?<![a-z]){re.escape(q)}(?![a-z])", s) for q in quiero) and 20 < len(f) < 500 and f not in res: res.append(f.strip())
    return res[:maximo]


def hasta_iso(hasta, fecha):
    """«MM-DD» del año del comunicado (o del siguiente, si ya pasó)."""
    a = int(fecha[:4]); d = f"{a}-{hasta}"
    return d if d >= fecha[:4] + "-01-01" and d >= (dt.date.fromisoformat(fecha) - dt.timedelta(days=60)).isoformat() else f"{a + 1}-{hasta}"


def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    ruta = sys.argv[1]
    x = comun.leer(ruta)
    pdf = lambda u: comun.texto_pdf(comun.pedir(u, ua=comun.UA_CORTO), "-layout")
    try:
        html = comun.pedir(PAGINA).decode("utf-8", "replace")
        prog = programa(html)
        if not prog: raise ValueError("la página del virus del Nilo no enlaza la del programa del año")
        hp = comun.pedir(prog).decode("utf-8", "replace")
        nombres = COMARCA
        unr = tabla_nr(hp, prog)
        nr = niveles(pdf(unr), nombres) if unr else {}
        if PUEBLO not in nr: raise ValueError(f"la tabla de niveles de riesgo ({unr}) no trae {PUEBLO}")
    except Exception as e:
        comun.fallar(e)
    nuevo = {"nr": {n: nr[n] for n in nombres if n in nr}, "nrUrl": unr, "nrAnio": int(re.search(r"(\d{4})\.html", prog).group(1)),
             "url": PAGINA, "fuente": "Junta de Andalucía · Programa de vigilancia y control de vectores del virus del Nilo occidental"}
    fallos = []
    try:
        c = comunicado(html)
        if c:
            t = plano(pdf(c[1]))
            A = alertas(t)
            for a in A: a["hasta"] = hasta_iso(a["hasta"], c[0])
            nuevo["comunicado"] = {"fecha": c[0], "url": c[1], "alertas": A, "casos": casos(t), "ultimo": "último comunicado diario" in t,
                                   "frases": frases(t, nombres)}
    except Exception as e: fallos.append(f"comunicado: {e}")
    try:
        i = informe(hp, prog)
        if i: nuevo["informe"] = {"fecha": i[0], "url": i[1], "frases": frases(plano(pdf(i[1])), nombres)}
    except Exception as e: fallos.append(f"informe: {e}")
    # lo que no se ha podido leer esta vez, como estaba (si era de este mismo año)
    viejo = x.get("vectores") or {}
    for k in ("comunicado", "informe"):
        if k not in nuevo and (viejo.get(k) or {}).get("fecha", "")[:4] == str(comun.hoy().year): nuevo[k] = viejo[k]
    comun.poner(ruta, x, "vectores", nuevo)
    comun.decir({"nr": nuevo["nr"], "comunicado": (nuevo.get("comunicado") or {}).get("fecha"), "informe": (nuevo.get("informe") or {}).get("fecha"),
                 "alertas": len((nuevo.get("comunicado") or {}).get("alertas", [])), **({"fallos": fallos} if fallos else {})})


if __name__ == "__main__":
    main()
