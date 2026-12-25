"""botes.py: los botes que compensan (25 dic 2026). Las notas de La Primitiva y BonoLoto son las de verdad; los botes que compensan, PRUEBA."""
import datetime as dt, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import botes, diario

D = dt.date
B = "https://www.loteriasyapuestas.es/f/loterias/documentos/"
PRIM = B + "La%20Primitiva/Notas%20de%20prensa/NOTA_DE_PRENSA_LA_PRIMITIVA_JUEVES_24_12_26.pdf"
GORDO = B + "El%20Gordo/Notas%20de%20prensa/NOTA_DE_PRENSA_EL_GORDO_DE_LA_PRIMITIVA_06_12_26.pdf"


class Botes(unittest.TestCase):
    def test_umbrales(self):
        self.assertEqual({j: round(botes.umbral(j) / 1e6, 1) for j in botes.NOMBRE}, {"primitiva": 98.7, "bonoloto": 5.2, "gordo": 40.1})

    def test_euromillones_con_el_millon(self):
        self.assertEqual(round(botes.umbral_euromillones() / 1e6), 319)
        self.assertGreater(botes.umbral_euromillones(2_700_000), 250e6)      # ni con menos apuestas, cuando El Millón vale más de 0,29 €

    def test_no_compensa_y_dia_del_sorteo(self):
        x = botes.anadir({}, "primitiva", D(2026, 12, 24), 24_000_000, PRIM, D(2026, 12, 25))["botes"]["primitiva"]
        self.assertEqual((x["compensa"], x["sorteo"]), (False, "2026-12-26"))

    def test_compensa_y_se_quita(self):
        x = botes.anadir({}, "gordo", D(2026, 12, 6), 41_000_000, GORDO, D(2026, 12, 7))      # PRUEBA: la nota de verdad dice 25 millones
        self.assertEqual((x["botes"]["gordo"]["compensa"], x["botes"]["gordo"]["sorteo"]), (True, "2026-12-13"))
        self.assertIn("gordo", botes.podar(x, D(2026, 12, 13))["botes"])
        self.assertEqual(botes.podar(x, D(2026, 12, 14))["botes"], {})
        self.assertEqual(botes.anadir({}, "gordo", D(2026, 12, 6), 41_000_000, GORDO, D(2026, 12, 20))["botes"], {})

    def test_solo_notas_oficiales(self):
        for enlace, nota in ((PRIM.replace("loteriasyapuestas.es", "loterias.example"), D(2026, 12, 24)), (GORDO, D(2026, 12, 24)), (PRIM, D(2026, 12, 21))):
            with self.assertRaises(ValueError): botes.anadir({}, "primitiva", nota, 24_000_000, enlace, D(2026, 12, 25))
        with self.assertRaises(ValueError): botes.anadir({}, "primitiva", D(2026, 12, 24), 24, PRIM, D(2026, 12, 25))

    def test_toca(self):
        h = D(2026, 12, 28)
        self.assertEqual(botes.toca({}, h), ["primitiva", "bonoloto", "gordo"])
        m = {"primitiva": {"buscado": "2026-12-27", "bote": 24_000_000}, "bonoloto": {"buscado": "2026-12-25", "bote": 2_000_000}, "gordo": {"buscado": "2026-12-27", "bote": 26_000_000}}
        self.assertEqual(botes.toca(m, h), ["bonoloto", "gordo"])
        self.assertEqual(diario.toca({}, h, m)["botes"], ["bonoloto", "gordo"])


if __name__ == "__main__":
    unittest.main()
