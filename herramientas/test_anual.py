"""anual.py: la revisión de diciembre (4.56). El calendario de 2026 de la Junta (muestras/calendario_adra_2026.json) es el de verdad;
PRUEBA: la red, el día de hoy, las páginas de la NASA (solo el trozo que se mira) y las tablas de la página (solo su forma)."""
import datetime as dt, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anual, sas

M = os.path.join(os.path.dirname(os.path.abspath(__file__)), "muestras")
CAL = open(os.path.join(M, "calendario_adra_2026.json"), encoding="utf-8").read()
D = dt.date
NASA_OK = b'<a href="https://svs.gsfc.nasa.gov/vis/a000000/x">x</a> <video src="https://assets.science.nasa.gov/content/dam/science/psd/svs/a000000/a005600/a005691/phases_2027_fancy_1080p30.mp4">'   # PRUEBA
PAGINA = '''const SVS_LUNA = {2026: "a005500/a005587", 2027: "a005600/a005691"};
const ECLIPSES = [
  {fecha: "2027-08-02", tipo: "total"},
  {fecha: "2028-01-26", tipo: "anular"}];'''   # PRUEBA: como en index.html
FEST = sas.festivos([2026], lambda u: CAL)


def nasa(a_ok):
    def pedir(url):
        if f"-{a_ok}/" in url: return NASA_OK
        raise OSError("HTTP 404 (PRUEBA)")
    return pedir


class Anual(unittest.TestCase):
    def test_fechas(self):
        self.assertIsNone(anual.anio_que_entra(D(2026, 11, 30))); self.assertEqual(anual.anio_que_entra(D(2026, 12, 1)), 2027)
        self.assertEqual(anual.anio_que_entra(D(2027, 1, 10)), 2027); self.assertIsNone(anual.anio_que_entra(D(2027, 1, 11)))

    def test_lo_que_lee(self):
        self.assertEqual(anual.luna_nasa(2027, nasa(2027)), "a005600/a005691")
        self.assertIsNone(anual.luna_nasa(2028, lambda u: NASA_OK))                       # la página de otro año no vale
        self.assertTrue(anual.luna_pagina(2027, PAGINA)); self.assertFalse(anual.luna_pagina(2028, PAGINA))
        self.assertEqual(anual.eclipses_pagina(PAGINA, D(2026, 12, 22)), ["2027-08-02", "2028-01-26"])
        self.assertEqual(anual.eclipses_pagina(PAGINA, D(2028, 2, 1)), [])
        self.assertEqual(len(FEST), 14)                                                   # el calendario de 2026 de verdad: 12 y los 2 locales

    def test_todo_listo_una_vez(self):
        # PRUEBA: el calendario de 2026 hace de «el del año que entra»
        r = anual.revisar(2026, D(2025, 12, 5), nasa(2026), PAGINA.replace("2027: ", "2026: ").replace("2026: \"a005500", "2025: \"a005500"), FEST)
        self.assertEqual({k: v["ok"] for k, v in r.items()}, {"luna": True, "festivos": True, "eclipses": True})
        t, mem = anual.avisos(2026, D(2025, 12, 5), r, None)
        self.assertEqual(len(t), 1); self.assertTrue(t[0].startswith("✅ Revisión de fin de año: la tele ya tiene lo de 2026."))
        self.assertIn("la Junta ya ha publicado su calendario laboral (14 festivos)", t[0]); self.assertIn("el 2 de agosto de 2027", t[0])
        self.assertEqual(mem, {"anio": 2026, "listo": True})
        self.assertEqual(anual.avisos(2026, D(2025, 12, 6), r, mem), ([], mem))           # al día siguiente, nada

    def test_lo_que_falta(self):
        # sin calendario del año que entra y sin página de la NASA, pero con la foto de reserva en la app
        r = anual.revisar(2027, D(2026, 12, 10), nasa(0), PAGINA, FEST)
        self.assertEqual({k: v["ok"] for k, v in r.items()}, {"luna": True, "festivos": False, "eclipses": True})
        self.assertIn("la NASA aún no tiene su página (HTTP 404 (PRUEBA)); la app lleva la de reserva", r["luna"]["texto"])
        t, mem = anual.avisos(2027, D(2026, 12, 10), r, None)
        self.assertEqual((t, mem), ([], {"anio": 2027, "listo": False}))                   # antes del 15, aún no se avisa
        t, mem = anual.avisos(2027, D(2026, 12, 15), r, mem)
        self.assertEqual(t, ["⏳ Revisión de fin de año, pendiente: los festivos de 2027: la Junta aún no ha publicado su calendario laboral."])
        self.assertEqual(anual.avisos(2027, D(2026, 12, 20), r, mem)[0], [])               # una vez
        t, mem = anual.avisos(2027, D(2026, 12, 28), r, mem); self.assertEqual(len(t), 1)  # y otra el 28
        self.assertEqual(anual.avisos(2027, D(2026, 12, 30), r, mem)[0], [])
        t, mem = anual.avisos(2027, D(2027, 1, 2), r, mem); self.assertEqual(len(t), 1)    # y ya en enero, si sigue
        # cuando por fin está, «todo listo»
        listo = dict(r, festivos={"ok": True, "texto": "los festivos de 2027: la Junta ya ha publicado su calendario laboral (14 festivos)"})
        t, mem = anual.avisos(2027, D(2027, 1, 3), listo, mem)
        self.assertEqual(len(t), 1); self.assertTrue(t[0].startswith("✅")); self.assertEqual(mem, {"anio": 2027, "listo": True})

    def test_sin_pagina_ni_red(self):
        r = anual.revisar(2027, D(2026, 12, 20), nasa(0), "", {})
        self.assertEqual({k: v["ok"] for k, v in r.items()}, {"luna": None, "festivos": False, "eclipses": None})
        t, mem = anual.avisos(2027, D(2026, 12, 20), r, None)
        self.assertEqual(len(t), 1); self.assertIn("los festivos de 2027", t[0])           # lo que no se ha podido mirar no se da por faltante
        sin_luna = anual.revisar(2027, D(2026, 12, 20), nasa(0), PAGINA.replace('2027: "a005600/a005691"', ""), FEST)
        self.assertIs(sin_luna["luna"]["ok"], False)                                       # ni NASA ni reserva: eso sí falta


if __name__ == "__main__":
    unittest.main()
