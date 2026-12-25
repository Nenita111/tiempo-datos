"""sanidad_ambiental.py sin red: filas reales de MoMo y del informe del aire de octubre de 2026 (IMA2610.pdf)."""
import datetime as dt, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sanidad_ambiental as s

CAB = b'"ambito","cod_ambito","cod_ine_ambito","nombre_ambito","cod_sexo","nombre_sexo","cod_gedad","nombre_gedad","fecha_defuncion","defunciones_observadas","defunciones_estimadas_base","defunciones_estimadas_base_q01","defunciones_estimadas_base_q99","defunciones_atrib_exc_temp","defunciones_atrib_def_temp"\n'
AIRE = """Período: 01/01/2026 – 31/10/2026
6.2. Informe de legislación O3
Sensor: O3 Ozono                Unidad: µg/mU
EJIDO (EL)                EL EJIDO          95,78   144      0       0     94,41   130      5       No
6.3. Informe de legislación PM10
Sensor: PM10 Part. en Suspensión (<10µ)          Unidad: µg/mU
EJIDO (EL)                        EL EJIDO                100    97       12        23           0           No
MOTRIL                        MOTRIL             85,2   64         4        20           0           No
6.4. Informe de legislación PM2,5
Sensor: PM2,5 Part. en Suspensión (<2,5µ)        Unidad: µg/mU
EJIDO (EL)                      EL EJIDO             49,34              31            9,7           No
6.6. Informe de legislación NO2
Sensor: NO2 Dióxido de Nitrógeno                       Unidad: µg/mU
EJIDO (EL)                 EL EJIDO            98,23     77        0           0      11        0          No
"""


class Sanidad(unittest.TestCase):
    def test_filas_momo(self):
        L = [CAB, b'"provincia","AL",4,"Almer\xc3\xada","all","todos","all","todos","2026-12-24",13.1,17.15,8,27,0,0\n',
             b'"provincia","AL",4,"Almer\xc3\xada","all","todos","+65","edad >= 65","2026-12-24",9,9,8,27,0,0\n',
             b'"ccaa","AN",1,"Andaluc\xc3\xada","all","todos","all","todos","2026-12-24",168.13,234.06,199,270,0,0.95\n']
        self.assertEqual(s.filas_momo(L), [("2026-12-24", 13.1, 17.15, 0.0, 0.0)])

    def test_resumen_momo(self):
        F = [((dt.date(2025, 1, 1) + dt.timedelta(days=k)).isoformat(), 10.0, 9.0, 1.0 if k == 0 or k == 365 + 180 else 0.0, 0.5 if k == 365 else 0.0) for k in range(365 + 200)]
        r = s.resumen_momo(F)
        self.assertEqual((r["observadas"], r["esperadas"], r["calor"], r["frio"], r["antes"]["calor"]), (300, 270, 1.0, 0.5, 1.0))
        self.assertEqual(r["meses"][0], ["2026-01", 0.0, 0.5]); self.assertEqual(len(r["meses"]), 7)
        self.assertRaises(ValueError, s.resumen_momo, F[:50])

    def test_aire(self):
        a = s.aire(AIRE); e = a["estaciones"][0]
        self.assertEqual(a["hasta"], "2026-10-31")
        self.assertEqual((e["pm10"]["media"], e["pm10"]["dias"], e["pm25"]["media"], e["no2"]["media"], e["o3"]["dias"]), (23, 12, 9.7, 11, 5))
        self.assertEqual(a["estaciones"][1], {"n": "Motril", "pm10": {"media": 20, "dias": 4, "validos": 85.2}})

    def test_aire_nuevo(self):
        pedidas = []
        def pedir(u):
            pedidas.append(u[-11:])
            if u.endswith("IMA2610.pdf"): return AIRE
            raise OSError("404")
        a = s.aire_nuevo(None, dt.date(2026, 12, 25), pedir)
        self.assertEqual((a["hasta"], pedidas), ("2026-10-31", ["IMA2611.pdf", "IMA2610.pdf"]))
        self.assertIs(s.aire_nuevo(a, dt.date(2026, 11, 20), lambda u: self.fail("no hacía falta")), a)


if __name__ == "__main__": unittest.main()
