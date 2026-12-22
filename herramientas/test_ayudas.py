"""Pruebas de ayudas.py con respuestas reales de la API de la BDNS del 7 nov 2026 (prueba_bdns_20261107.json, recortadas)."""
import contextlib, datetime as dt, io, json, os, shutil, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ayudas, comun

FIJO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "prueba_bdns_20261107.json"), encoding="utf-8"))
HOY = dt.date(2026, 11, 7)
DET = {str(d["codigoBDNS"]): d for d in FIJO["detalles"]}


class Ayudas(unittest.TestCase):
    def f(self, num, hoy=HOY):
        return ayudas.ficha(DET[num], "Junta de Andalucía", hoy)

    def test_organos(self):
        o = ayudas.organos(FIJO["local"], FIJO["autonomica"])
        self.assertEqual(o["Adra"], [5656]); self.assertEqual(sorted(o["Diputación de Almería"]), [15, 2606, 2607, 2608])
        # la Junta, sin las delegaciones del Gobierno en otras provincias (la de Almería, sí)
        self.assertIn(3747, o["Junta de Andalucía"]); self.assertNotIn(3748, o["Junta de Andalucía"]); self.assertGreater(len(o["Junta de Andalucía"]), 150); self.assertIn(5907, o["Junta de Andalucía"])

    def test_con_fechas(self):
        a = self.f("938972")   # Prácticas profesionales no laborales: del 6 al 19 nov
        self.assertEqual((a["estado"], a["desde"], a["hasta"], a["titulo"]), ("abierta", "2026-11-06", "2026-11-19", "Prácticas profesionales no laborales"))
        self.assertEqual(a["enlace"], "https://www.infosubvenciones.es/bdnstrans/GE/es/convocatorias/938972"); self.assertEqual(a["importe"], 500000)
        self.assertEqual(self.f("938972", dt.date(2026, 11, 20))["estado"], "cerrada")
        p = self.f("929244")   # la parada del arrastre del Mediterráneo: del 11 al 25 ene 2027
        self.assertEqual((p["estado"], p["desde"]), ("proxima", "2027-01-11"))
        self.assertEqual(p["titulo"], "Ayudas por la Parada Temporal de la flota de Arrastre de fondo que faena en el Mediterráneo")

    def test_plazo_en_texto(self):
        # «15 días naturales» desde el 22 jul: cerró el 5 ago aunque la BDNS diga «abierto»
        self.assertEqual(ayudas.plazo(DET["919648"], HOY)[0], "cerrada")
        self.assertEqual(ayudas.plazo(DET["919648"], dt.date(2026, 8, 5))[2], dt.date(2026, 8, 5))
        # varios plazos (escuelas infantiles): el último, y el texto
        e = self.f("896099"); self.assertEqual((e["estado"], e["hasta"]), ("abierta", "2027-06-30")); self.assertIn("31 diciembre 2026", e["plazo"])
        # sin fecha: el texto del plazo
        self.assertEqual(self.f("929233")["plazo"], "Último día de la parada"); self.assertEqual(self.f("932330")["plazo"], "sin fecha de cierre")
        self.assertEqual(ayudas.fechas_en("20 de Eenero de 2027"), [dt.date(2027, 1, 20)])

    def test_fuera(self):
        for n in ("926523", "924013"):   # instrumentales y nominativas: no se piden
            self.assertEqual(self.f(n)["estado"], "cerrada")
        self.assertEqual(self.f("550671")["estado"], "cerrada")   # Adra, 2021, plazo en días sin la fecha de publicación
        x = dict(DET["938972"], descripcion="CONCESIÓN DIRECTA DE UNA SUBVENCIÓN A PRUEBA")   # PRUEBA: con nombre, no sale
        self.assertEqual(ayudas.plazo(x, HOY)[0], "cerrada")
        x = dict(DET["938972"], regiones=[{"descripcion": "ES612 - Cádiz"}])   # PRUEBA: para Cádiz, no
        self.assertEqual(ayudas.plazo(x, HOY)[0], "cerrada")

    def test_titulos_y_organos(self):
        self.assertEqual(self.f("911146")["titulo"][:46], "Ayudas a la natalidad y adopción en municipios")
        self.assertTrue(self.f("932330")["titulo"].startswith("Subvenciones para apoyo a mujeres empresarias"))
        self.assertIn("provincia de Almería", self.f("932330")["titulo"])
        self.assertEqual(self.f("935159")["titulo"], "Incentivos del plan renove vehículos Andalucía")
        self.assertEqual(self.f("938972")["organo"], "Consejería de Empleo, Empresa y Trabajo Autónomo")
        self.assertEqual(self.f("938972")["para"], ["personas", "autónomos y pymes", "entidades", "empresas"])

    def test_orden(self):
        L = sorted((a for a in (self.f(n) for n in DET) if a["estado"] in ("abierta", "proxima")), key=ayudas.orden)
        self.assertEqual(L[0]["num"], "938972"); self.assertEqual(L[-1]["num"], "929244")


class Paso(unittest.TestCase):
    """El paso entero con la BDNS de mentira (las respuestas reales del 7 nov 2026): las cerradas, a estado_diario.json."""
    def setUp(self):
        self.d = tempfile.mkdtemp(); self.addCleanup(shutil.rmtree, self.d)
        self.ruta, self.estado = os.path.join(self.d, "extras.json"), os.path.join(self.d, comun.ESTADO)

    def pasada(self):
        """Una pasada de ayudas.py: (extras.json, el resumen que imprime, las convocatorias cuya ficha ha pedido)."""
        pedidas, buscada = [], []

        def pedir(r, **q):
            if r == "/organos": return FIJO["local"] if q["idAdmon"] == "L" else FIJO["autonomica"]
            if r == "/convocatorias":
                pedidas.append(q["numConv"]); return DET[q["numConv"]]
            todas = "tiposBeneficiario" in q and not buscada          # todas, en la primera búsqueda que no es la de Adra
            if todas: buscada.append(1)
            return {"content": [{"numeroConvocatoria": n, "fechaRecepcion": "2026-11-01"} for n in DET] if todas else [], "last": True}
        orig = (ayudas.pedir, comun.hoy, sys.argv)
        ayudas.pedir, comun.hoy, sys.argv = pedir, lambda: HOY, ["ayudas.py", self.ruta]
        s = io.StringIO()
        try:
            with contextlib.redirect_stdout(s): ayudas.main()
        finally: ayudas.pedir, comun.hoy, sys.argv = orig
        return comun.leer(self.ruta), json.loads(s.getvalue()), pedidas

    def test_las_cerradas_fuera_de_extras(self):
        comun.guardar(self.ruta, {"embalses": [], "actualizado": "antes"})
        x, r, pedidas = self.pasada()
        self.assertEqual(sorted(pedidas), sorted(DET)); self.assertEqual(r["pedidas"], len(DET))
        self.assertNotIn("ayudasCerradas", x)                                           # la tele no las lee: no van en extras.json
        cerradas = comun.leer(self.estado)["ayudasCerradas"]
        self.assertIn("926523", cerradas); self.assertEqual(r["cerradas"], len(cerradas))
        self.assertIn("938972", [a["num"] for a in x["ayudas"]["lista"]]); self.assertEqual(x["ayudas"]["dia"], "2026-11-07")
        self.assertEqual(x["embalses"], []); self.assertNotEqual(x["actualizado"], "antes")

    def test_lo_que_iba_en_extras_se_muda(self):
        """Hasta el 15 nov 2026 iban en extras.json: la primera vez valen esas, pasan al estado y salen de extras.json."""
        comun.guardar(self.ruta, {"ayudasCerradas": ["926523", "924013"]})
        x, _, pedidas = self.pasada()
        self.assertTrue(pedidas); self.assertFalse({"926523", "924013"} & set(pedidas))    # las ya cerradas no se vuelven a pedir
        cerradas = set(comun.leer(self.estado)["ayudasCerradas"])
        self.assertNotIn("ayudasCerradas", x); self.assertLessEqual({"926523", "924013"}, cerradas)
        # otra pasada igual: solo se piden las abiertas y extras.json ni se toca (la tele no lo vuelve a bajar)
        x2, _, pedidas2 = self.pasada()
        self.assertTrue(pedidas2); self.assertFalse(set(pedidas2) & cerradas)
        self.assertEqual(x2, x)
        self.assertEqual(sorted(os.listdir(self.d)), [comun.ESTADO, "extras.json"])
        self.assertTrue(all(a["enlace"] == ayudas.FICHA + a["num"] for a in x["ayudas"]["lista"]))   # con la página de ahora, cada una con su enlace

    def test_busqueda_por_trozos(self):
        """22 dic 2026: el cortafuegos de la IGAE rechaza la búsqueda con todos los órganos de la Junta; van de TROZO en TROZO, cada
        convocatoria una vez aunque salga en dos trozos, y con sus páginas."""
        pedidos = []

        def pedir(r, **q):
            o = q["organos"].split(","); pedidos.append((len(o), q["page"]))
            self.assertLessEqual(len(o), ayudas.TROZO)
            return {"content": [{"numeroConvocatoria": 1}, {"numeroConvocatoria": int(o[0]) * 10 + q["page"]}], "last": q["page"] == 1}
        orig = ayudas.pedir; ayudas.pedir = pedir; self.addCleanup(setattr, ayudas, "pedir", orig)
        L = ayudas.buscar({"vpd": "GE"}, list(range(1, 190)))
        self.assertEqual(pedidos, [(80, 0), (80, 1), (80, 0), (80, 1), (29, 0), (29, 1)])
        self.assertEqual(sorted(c["numeroConvocatoria"] for c in L), [1, 10, 11, 810, 811, 1610, 1611])

    def test_pagina_rechazada(self):
        """La página «Acceso denegado» del cortafuegos (HTML en ISO-8859-1) da un error que se entiende, no uno de UTF-8."""
        orig = comun.pedir; self.addCleanup(setattr, comun, "pedir", orig)
        comun.pedir = lambda *a, **k: "<html><head><title>P&aacute;gina Rechazada</title></head><body>petici\xf3n</body></html>".encode("latin-1")
        orig2 = ayudas.PAUSA; ayudas.PAUSA = 0; self.addCleanup(setattr, ayudas, "PAUSA", orig2)
        with self.assertRaisesRegex(ValueError, "cortafuegos"): ayudas.pedir("/convocatorias/busqueda", page=0)

    def test_sin_enlaces_cuando_la_pagina_los_deduce(self):
        """Con una página publicada que dice EXTRAS_V = 2 (y pasada la semana de espera), el enlace de cada ayuda no se guarda: lo deduce."""
        pag = os.path.join(self.d, "pagina.html")
        with open(pag, "w", encoding="utf-8") as f: f.write("const EXTRAS_V = 2;")
        orig = comun.PAGINA; comun.PAGINA = pag; self.addCleanup(setattr, comun, "PAGINA", orig)
        comun.guardar(self.ruta, {})
        x, _, _ = self.pasada()
        self.assertTrue(x["ayudas"]["lista"] and all("enlace" in a for a in x["ayudas"]["lista"]))        # recién publicada: todavía con enlace
        e = comun.leer(self.estado); e["extrasV"]["vale"] = "2026-11-07"; comun.guardar(self.estado, e)      # PRUEBA: como si ya hubiera pasado la semana
        x, _, _ = self.pasada()
        self.assertTrue(x["ayudas"]["lista"] and not any("enlace" in a for a in x["ayudas"]["lista"]))
        self.assertEqual(x["ayudas"]["enlace"], "https://www.infosubvenciones.es/bdnstrans/GE/es/convocatorias")   # el de la lista, del que se deduce


if __name__ == "__main__":
    unittest.main()
