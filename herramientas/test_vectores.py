"""vectores.py sin red: con trozos reales de las páginas y PDF de la Junta (comunicado del 29 sep 2026, tabla NR 2026, página del programa)."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vectores as v

COMUNICADO = """Comunicado diario                                 Consejería de Presidencia, Sanidad y Emergencias
                                                                                 Junta de Andalucía
Información actualizada a fecha 29/09/2026 a las 09:30 horas
En el año 2026 hasta este momento (2026-09-29 09:30:00) se han declarado en Andalucía
69 casos de Fiebre del Nilo Occidental. El detalle por tipo de diagnóstico es el siguiente:
INFORMACIÓN DE ÁREAS EN ALERTA
Municipios en situación de Área en Alerta. (municipio/fecha fin del periodo alerta)
Actualmente, son cinco los municipios andaluces declarados como área en alerta:
Mojácar (Almería): Las Cuartillas (hasta 23-10); Barbate (Cádiz): Manzanete (hasta 19-10);
Benalup-Casas Viejas (Cádiz, hasta 16-10); El Puerto de Santa María (Cádiz): Campiña-
Serrano (hasta 16-10); La Rambla (Córdoba, hasta 15-
10) y Villamanrique de la Condesa (Sevilla, hasta 09-10).
Municipios con riesgo Alto por provincias:
"""
NR = """               NR Bajo
               Adra                                                         Almería                                      Bajo
               Albuñol                                                      Granada                                        Bajo
               Roquetas de Mar                                               Almería                                   Medio
               Almería                                                       Almería                                      Alto
"""
PROGRAMA = ('<a href="/sites/default/files/inline-files/2026/02/NR%202026_final_publicacion%28F%29.pdf">NR</a>'
            '<a href="/sites/default/files/inline-files/2026/11/Informe%20semanal%20de%2024_11_26.pdf">i</a>'
            '<a href="/sites/default/files/inline-files/%5Bdate%3Acustom%3AY%5D/%5Bdate%3Acustom%3Am%5D/Informe%20semanal%20de%2001_12_26_0.pdf">i</a>')
PAGINA = ('<a href="/organismos/x/paginas/programa-vigilanciavno-2026.html">p</a><a href="/organismos/x/paginas/programa-vigilancia-2025.html">p</a>'
          '<a href="/sites/default/files/inline-files/2026/09/comunicado%20VIRUS%20DEL%20NILO_20260929.pdf">c</a>'
          '<a href="/sites/default/files/inline-files/2026/11/comunicado%20VIRUS%20DEL%20NILO_20261103_diario_final_2.pdf">c</a>')


class Vectores(unittest.TestCase):
    def test_alertas(self):
        A = v.alertas(v.plano(COMUNICADO))
        self.assertEqual([a["municipio"] for a in A], ["Mojácar", "Barbate", "Benalup-Casas Viejas", "El Puerto de Santa María", "La Rambla",
                                                       "Villamanrique de la Condesa"])
        self.assertEqual(A[0], {"municipio": "Mojácar", "provincia": "Almería", "zona": "Las Cuartillas", "hasta": "10-23"})
        self.assertEqual(A[3]["zona"], "Campiña-Serrano")       # el guion de un nombre partido se queda
        self.assertEqual(A[4]["hasta"], "10-15")                # y el de una fecha partida también
        self.assertEqual(v.hasta_iso("10-23", "2026-09-29"), "2026-10-23")

    def test_casos(self):
        self.assertEqual(v.casos(v.plano(COMUNICADO)), {"andalucia": 69, "almeria": 0})
        self.assertEqual(v.casos("Se han declarado en Andalucía 79 casos de Fiebre. Almería (2): Mojácar (2)"), {"andalucia": 79, "almeria": 2})

    def test_niveles(self):
        self.assertEqual(v.niveles(NR, ["Adra", "Albuñol", "Roquetas de Mar", "Berja"]), {"Adra": "Bajo", "Albuñol": "Bajo", "Roquetas de Mar": "Medio"})

    def test_enlaces(self):
        self.assertTrue(v.programa(PAGINA).endswith("programa-vigilanciavno-2026.html"))
        f, u = v.comunicado(PAGINA)
        self.assertEqual(f, "2026-11-03"); self.assertIn("20261103", u)
        self.assertIn("NR%202026", v.tabla_nr(PROGRAMA, v.JUNTA + "/x/"))
        self.assertEqual(v.informe(PROGRAMA, v.JUNTA + "/x/")[0], "2026-12-01")

    def test_frases(self):
        t = ("Se han notificado dos casos en aves en Montoro (Córdoba). Capturas moderadas en Roquetas de Mar y en Vera (Almería). "
             "Sin positivos en el resto. En Adraque no hay nada.")
        self.assertEqual(v.frases(t, ["Adra", "Roquetas de Mar"]), ["Capturas moderadas en Roquetas de Mar y en Vera (Almería)."])
        self.assertEqual(v.frases(v.plano(COMUNICADO), ["Adra"]), [])   # la lista de alertas (una frase larguísima) va aparte


if __name__ == "__main__":
    unittest.main()
