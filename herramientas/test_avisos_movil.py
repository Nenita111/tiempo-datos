import datetime as dt, os, sys, unittest
sys.path.insert(0, os.path.dirname(__file__))
import avisos_movil as A

TZ = A.TZ
AHORA = dt.datetime(2026, 10, 27, 21, 0, tzinfo=TZ)
CUADRO = {"type": "Polygon", "coordinates": [[[-3.2, 36.6], [-2.8, 36.6], [-2.8, 36.9], [-3.2, 36.9], [-3.2, 36.6]]]}
LEJOS = {"type": "Polygon", "coordinates": [[[-5, 40], [-4, 40], [-4, 41], [-5, 41], [-5, 40]]]}


def aviso(color, code, desde="2026-10-28T12:00:00+01:00", hasta="2026-10-28T18:59:59+01:00", par="P1", fen="PR"):
    return {"severity": color, "code": code, "onset_local": desde, "expires_local": hasta, "parametro": par, "fenomeno": fen,
            "descripcion": "Precipitación acumulada en una hora: 30 mm."}


class Avisos(unittest.TestCase):
    def test_aemet_naranja_y_rojo_de_la_zona(self):
        f = [{"geometry": CUADRO, "properties": {"Nombre_zona": "Poniente y Almería capital", "Avis_PRP1": [aviso("Naranja", "a1"), aviso("Amarillo", "a2"),
                                                                                                         aviso("Naranja", "a3", hasta="2026-10-27T10:00:00+01:00")]}},
             {"geometry": LEJOS, "properties": {"Nombre_zona": "Poniente y Almería capital - costa", "Avis_COP1": [aviso("Rojo", "c1", par="", fen="CO")]}},
             {"geometry": LEJOS, "properties": {"Nombre_zona": "Sierra de Madrid", "Avis_PRP1": [aviso("Rojo", "m1")]}}]
        r = A.avisos_aemet(f, -3.0206, 36.7489, AHORA)
        self.assertEqual(sorted(a["codigo"] for a in r), ["a1", "c1"])   # sin el amarillo, el pasado ni el de otra zona; con su costa
        n = A.nuevos({}, r, [], [], AHORA)
        self.assertIn("Aviso naranja de AEMET por lluvias en Poniente y Almería capital, mañana a las 12:00 hasta mañana a las 18:59", n[0]["texto"])
        self.assertEqual(A.nuevos({"aemet:a1": "x", "aemet:c1": "x"}, r, [], [], AHORA), [])   # una sola vez

    def test_terremotos_que_se_notan(self):
        self.assertTrue(A.se_nota(3.0, 45)); self.assertFalse(A.se_nota(3.0, 60)); self.assertTrue(A.se_nota(3.6, 95)); self.assertTrue(A.se_nota(4.1, 190))
        self.assertFalse(A.se_nota(2.9, 10))
        with open(os.path.join(os.path.dirname(__file__), "muestras", "ign_10dias_20261027.html"), encoding="utf-8") as f: html = f.read()
        self.assertEqual(A.terremotos(html, 36.7489, -3.0206), [])   # esos 10 días, ninguno se notó en Adra
        fila = ('<td>es2026prueba</td> <td>27/10/2026</td> <td>19:10:00</td> <td>20:10:00</td> <td class="tar">36.70</td> <td class="tar">-2.90</td>'
                ' <td class="tar">10.0 </td> <td class="tar">3.4 </td> <td class="tac">mbLg </td> <td class="tac">III </td> <td class="tal">SE ADRA.AL</td>')
        s = A.terremotos(fila, 36.7489, -3.0206)
        self.assertEqual(len(s), 1); self.assertEqual(s[0]["hora"].strftime("%d/%m %H:%M"), "27/10 20:10")
        n = A.nuevos({}, [], s, [], AHORA)
        self.assertEqual(n[0]["texto"], "Terremoto de magnitud 3,4 a 12 km, Adra (AL), hoy a las 20:10 (IGN).")
        self.assertTrue(n[0]["enlace"].endswith("evid=es2026prueba"))

    def test_cortes(self):
        self.assertEqual(A.tipo_corte("Corte de agua el jueves en varias calles de Adra"), "agua")
        self.assertEqual(A.tipo_corte("Se restablece el suministro de agua en Adra"), None)
        self.assertEqual(A.tipo_corte("Apagón en el centro de Adra"), "luz")
        rss = ('<rss><channel><item><title>Corte de agua el jueves en el barrio de San Sebastián de Adra</title><link>https://www.noticiasdealmeria.com/x1</link>'
               '<pubDate>Tue, 27 Oct 2026 10:00:00 +0100</pubDate></item><item><title>Corte de agua en Berja</title><link>https://www.noticiasdealmeria.com/x2</link>'
               '<pubDate>Tue, 27 Oct 2026 10:00:00 +0100</pubDate></item></channel></rss>')
        c = A.cortes_rss(rss, "Adra", AHORA - dt.timedelta(days=2))
        self.assertEqual([x["enlace"] for x in c], ["https://www.noticiasdealmeria.com/x1"])
        n = A.nuevos({}, [], [], c, AHORA)
        self.assertTrue(n[0]["texto"].startswith("Corte de agua anunciado: Corte de agua el jueves"))
        self.assertEqual(A.nuevos({n[0]["clave"]: "x"}, [], [], c, AHORA), [])

    def test_cortes_de_hidralia(self):
        # respuestas reales del 28 oct 2026 a las 22:29 (la consulta de la tabla del visor de Agbar)
        def muestra(n):
            with open(os.path.join(os.path.dirname(__file__), "muestras", n), encoding="utf-8") as f: return f.read()
        ahora = dt.datetime(2026, 10, 28, 22, 29, tzinfo=TZ)
        self.assertEqual(A.cortes_hidralia(muestra("hidralia_04003_20261028.json"), "04003", ahora), [])   # «en curso» desde el 20 oct: ya pasó
        c = A.cortes_hidralia(muestra("hidralia_30030_20261028.json"), "30030", ahora)
        self.assertEqual(len(c), 7)
        self.assertEqual(c[0]["texto"], "Corte de agua (Hidralia) mañana de 8:30 a 9:30 en Carril Torre Salinas 130-158: avería.")
        self.assertEqual(c[0]["enlace"], "https://gisaguapublic.agbar.net/?municipio_id=30030&cierre_id=224690")
        self.assertTrue(any(x["titulo"] == "Calle Pío Baroja 4-10 (Javalí Viejo)" for x in c))
        # ya empezado: «ahora, hasta…»; y una sola vez
        c2 = A.cortes_hidralia(muestra("hidralia_30030_20261028.json"), "30030", dt.datetime(2026, 10, 29, 9, 0, tzinfo=TZ), horas=0)
        self.assertEqual(c2[0]["texto"], "Corte de agua (Hidralia) ahora, hasta hoy a las 9:30 (previsión) en Carril Torre Salinas 130-158: avería.")
        n = A.nuevos({}, [], [], c2, ahora)
        self.assertEqual(n[0]["clave"], "hidralia:224690")
        self.assertEqual(A.nuevos({"hidralia:224690": "x"}, [], [], c2[:1], ahora), [])
        self.assertEqual(A.otras_calles("Colindantes"), " y calles colindantes"); self.assertEqual(A.otras_calles("null"), "")
        self.assertIn("url_cierres", dir(A)); self.assertIn("COD_MUNI%3D%2704003%27", A.url_cierres("04003"))


    def test_revision_39(self):
        # un aviso sin «hasta» (o sin «desde») no para nada
        n = A.nuevos({}, [{"codigo": "s1", "color": "naranja", "fenomeno": "viento", "descripcion": "Rachas de 80 km/h.", "zona": "Poniente",
                           "desde": "2026-10-28T12:00:00+01:00", "hasta": None}], [], [], AHORA)
        self.assertEqual(n[0]["texto"], "⚠ Aviso naranja de AEMET por viento en Poniente, mañana a las 12:00: Rachas de 80 km/h.")
        # el mismo corte de dos sitios (extras.json y el titular), una vez; y en «vivas» aunque ya se hubiera avisado
        c = [{"tipo": "agua", "titulo": "PRUEBA", "enlace": "https://x/a", "fuente": "Ayuntamiento"},
             {"tipo": "agua", "titulo": "PRUEBA", "enlace": "https://x/a", "fuente": "Noticias de Almería"},
             {"tipo": "luz", "titulo": "PRUEBA 2", "enlace": "https://x/b", "fuente": "Ayuntamiento"}]
        vivas = set()
        n = A.nuevos({"corte:https://x/b": "2026-09-01T10:00"}, [], [], c, AHORA, vivas)
        self.assertEqual([x["clave"] for x in n], ["corte:https://x/a"])
        self.assertEqual(vivas, {"corte:https://x/a", "corte:https://x/b"})
        # las marcas de cada lista se renuevan cada MARCA_DIAS días, no cada día
        estado = {"empleo:sae:": "2026-10-20", "empleo:sae:1": "2026-10-20T10:00"}
        sae = [{"id": "1", "url": "https://x/1", "puesto": "PRUEBA", "sitios": ["Adra"], "hasta": "2026-11-30"}]
        v = set(); self.assertEqual(A.ofertas(estado, sae, {}, AHORA, v), [])
        self.assertEqual(estado["empleo:sae:"], "2026-10-20"); self.assertIn("empleo:sae:1", v)
        estado["empleo:sae:"] = "2026-09-01"; A.ofertas(estado, sae, {}, AHORA)
        self.assertEqual(estado["empleo:sae:"], "2026-10-27")
        self.assertEqual(A.cuando(None, AHORA), "")


class FallosTele(unittest.TestCase):
    """4.56: lo que la tele lleva un día sin conseguir (tele.json, de nube/vuelta.sh). PRUEBA: las horas y las fuentes."""
    AHORA = dt.datetime(2026, 12, 23, 11, 7, tzinfo=A.comun.TZ)
    T = {"t": int(dt.datetime(2026, 12, 23, 10, 40, tzinfo=A.comun.TZ).timestamp()),
         "fallos": {"aviones": int(dt.datetime(2026, 12, 21, 19, 5, tzinfo=A.comun.TZ).timestamp()), "cuenta": int(dt.datetime(2026, 12, 22, 6, 0, tzinfo=A.comun.TZ).timestamp()), "otra": 5, "iss": "x"}}

    def test_una_vez_por_fuente(self):
        vivas = set(); n = A.fallos_tele(self.T, {}, self.AHORA, vivas)
        self.assertEqual([a["clave"] for a in n], [f"tele:aviones:{self.T['fallos']['aviones']}", f"tele:cuenta:{self.T['fallos']['cuenta']}"])     # las que no conoce, fuera
        self.assertEqual(n[0]["texto"], "📺 La tele no consigue los aviones que pasan desde el lunes 21 dic a las 19:05. El motivo lo dice ella: menú ≡ → «Letra, voz y fuentes».")
        self.assertIn("los datos de una de las cuentas puestas en ella desde el martes 22 dic a las 6:00", n[1]["texto"])      # sin decir cuál
        self.assertEqual(vivas, {a["clave"] for a in n})
        self.assertEqual(A.fallos_tele(self.T, {n[0]["clave"]: "x", n[1]["clave"]: "x"}, self.AHORA), [])                     # ya avisadas
        otra_vez = dict(self.T, fallos={"aviones": self.T["fallos"]["aviones"] + 86400})
        self.assertEqual(len(A.fallos_tele(otra_vez, {n[0]["clave"]: "x"}, self.AHORA)), 1)                                   # volvió y ha vuelto a fallar

    def test_tele_apagada_o_sin_fallos(self):
        self.assertEqual(A.fallos_tele(dict(self.T, t=self.T["t"] - 7 * 3600), {}, self.AHORA), [])      # lleva 7 horas sin decir nada
        self.assertEqual(A.fallos_tele({"t": self.T["t"], "fallos": {}}, {}, self.AHORA), [])
        for mal in (None, [], {"fallos": {"aviones": 1}}, {"t": "ayer", "fallos": {"aviones": 1}}): self.assertEqual(A.fallos_tele(mal, {}, self.AHORA), [])


class EntrenoDeManana(unittest.TestCase):
    """4.59: la víspera de un entreno (horas de AEMET y oleaje de la página de internet del 23 dic 2026, reales; los días de entreno, de PRUEBA)."""
    E = {"horas": [{"t": "2026-12-24T18:00", "prob": 0, "viento": 9, "racha": 17}, {"t": "2026-12-24T19:00", "prob": 0, "viento": 8, "racha": 15},
                   {"t": "2026-12-24T20:00", "prob": 5, "viento": 11, "racha": 19}, {"t": "2026-12-24T21:00", "prob": 0, "viento": 30, "racha": 50}],
         "oleaje": [{"fecha": "2026-12-23", "hs": 1.4}, {"fecha": "2026-12-24", "hs": 0.6}], "avisos": []}
    TARDE = dt.datetime(2026, 12, 23, 20, 7, tzinfo=A.comun.TZ)   # miércoles; mañana, jueves (4)

    def test_leer_los_dias(self):
        self.assertEqual(A.leer_entrenos("6@10:00, 4@19:00,4@19:00"), [(4, "19:00"), (6, "10:00")])
        self.assertEqual(A.leer_entrenos("martes a las 7, 8@10:00, 4@25:00"), [])
        self.assertEqual(A.leer_entrenos(None), [])

    def test_la_vispera_por_la_tarde(self):
        r = A.entreno_manana(self.E, [(4, "19:00"), (6, "10:00")], self.TARDE)
        self.assertEqual(len(r), 1)
        self.assertEqual(r[0]["texto"], "🛶 Entreno de mañana, jueves 24, a las 19:00: 🟢 sí · viento 11 km/h (rachas de 19) · lluvia 5 % · olas de 0,6 m (AEMET y Puertos del Estado).")
        self.assertTrue(r[0]["privado"])                                  # no se apunta en --estado, que es público
        self.assertNotIn("19:00", r[0]["clave"]); self.assertNotIn("2026", r[0]["clave"])

    def test_ambar_y_rojo(self):
        self.assertIn("🔴 mejor no", A.entreno_manana(self.E, [(4, "20:00")], self.TARDE)[0]["texto"])                       # a las 21 h, 30 km/h
        E = dict(self.E, oleaje=[{"fecha": "2026-12-24", "hs": 1.2}])
        self.assertIn("🟡 regular", A.entreno_manana(E, [(4, "19:00")], self.TARDE)[0]["texto"])                              # olas de 1,2 m
        E = dict(self.E, avisos=[{"desde": "2026-12-24T00:00", "hasta": "2026-12-24T23:59", "nivel": 2, "fenomeno": "Fenómenos costeros"}])
        t = A.entreno_manana(E, [(4, "19:00")], self.TARDE)[0]["texto"]
        self.assertIn("🔴 mejor no", t); self.assertIn("aviso naranja", t)

    def test_cuando_no(self):
        self.assertEqual(A.entreno_manana(self.E, [(4, "19:00")], self.TARDE.replace(hour=17)), [])    # otra pasada
        self.assertEqual(A.entreno_manana(self.E, [(4, "19:00")], self.TARDE.replace(hour=23)), [])
        self.assertEqual(A.entreno_manana(self.E, [(5, "19:00")], self.TARDE), [])                     # mañana no hay entreno
        self.assertEqual(A.entreno_manana(self.E, [(4, "08:00")], self.TARDE), [])                     # AEMET no da esas horas
        self.assertEqual(A.entreno_manana({}, [(4, "19:00")], self.TARDE), [])


class ResumenDomingo(unittest.TestCase):
    """15 dic 2026: el domingo por la tarde, la semana que viene (datos de la página de internet del 15 dic, reales)."""
    E = {"lugar": {"nombre": "Adra"}, "dias": [
        {"fecha": "2026-12-20", "max": 18, "min": 11, "desc": "Despejado", "viento": 10, "prob": 0},
        {"fecha": "2026-12-21", "max": 17, "min": 9, "desc": "Intervalos nubosos", "viento": 10, "prob": 10},
        {"fecha": "2026-12-22", "max": 19, "min": 12, "desc": "Nuboso con lluvia escasa", "viento": 30, "prob": 95}],
        "festivos": {"festivos": [{"fecha": "2026-12-25", "nombre": "Natividad del Señor"}, {"fecha": "2027-01-01", "nombre": "Año Nuevo"}]}}
    X = {"puente": {"desde": "2026-12-25", "hasta": "2026-12-27"}, "sasOfertas": {"lista": [
        {"titulo": "Provisión temporal de un puesto de Técnico/a de Salud de Sanidad Ambiental", "puesto": "Técnico/a de Salud (Sanidad Ambiental)",
         "centro": "Distrito Poniente", "plazo": {"hasta": "2026-12-23"}},
        {"titulo": "Técnico de Función Administrativa", "puesto": "Técnico de Función Administrativa", "centro": "Distrito Almería", "plazo": {"hasta": "2026-12-18"}}]}}

    def test_domingo_tarde(self):
        r = A.resumen_semana(self.E, self.X, dt.datetime(2026, 12, 20, 17, 7, tzinfo=A.comun.TZ))
        self.assertEqual(r["clave"], "resumen:2026-12-21")
        L = r["texto"].split("\n")
        self.assertEqual(L[0], "🗓️ La semana del lunes 21 dic al domingo 27 dic en Adra (AEMET):")
        self.assertEqual(L[1], "• lun 21: 17°/9° · intervalos nubosos · 10 % de lluvia · viento 10 km/h · 🛶 para remar")
        self.assertNotIn("remar", L[2])                                   # 30 km/h y 95 %: no
        self.assertNotIn("dom 20", r["texto"])                            # el domingo de hoy no es de la semana que viene
        self.assertIn("• Festivo: viernes 25 dic (Natividad del Señor)", L)
        self.assertIn("• Puente: del viernes 25 dic al domingo 27 dic", L)
        self.assertEqual(L[-1], "• SAS, técnico/a de salud: Técnico/a de Salud (Sanidad Ambiental) (Distrito Poniente · hasta el 23 dic)")

    def test_otro_dia_u_hora(self):
        self.assertIsNone(A.resumen_semana(self.E, self.X, dt.datetime(2026, 12, 20, 14, 7, tzinfo=A.comun.TZ)))   # antes de las 17
        self.assertIsNone(A.resumen_semana(self.E, self.X, dt.datetime(2026, 12, 19, 20, 7, tzinfo=A.comun.TZ)))   # sábado
        self.assertIsNone(A.resumen_semana({"dias": []}, self.X, dt.datetime(2026, 12, 20, 20, 7, tzinfo=A.comun.TZ)))   # sin previsión


if __name__ == "__main__":
    unittest.main()
