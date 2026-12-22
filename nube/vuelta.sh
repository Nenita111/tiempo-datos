#!/usr/bin/env bash
# 4.21 (lo pidió Isa el 4 nov 2026: «quiero que sea una dirección html que se pueda ver desde cualquier dispositivo»): una vuelta de la
# página en internet (https://nenita111.github.io/tiempo-datos/). La ejecuta .github/workflows/nube.yml cada media hora; a mano:
#   bash nube/vuelta.sh
# - dependencias.txt: Robolectric y lo suyo (Maven Central y Google), comprobado con su SHA-256; se guardan en la caché de GitHub.
# - tiempo-nube.jar: la parte de la app que baja los datos (la misma que en la tele) y NubeTest (lo pone tiempo-app/herramientas/publicar_nube.py).
# - estado/: lo de la vuelta anterior (caché de GitHub); web/: la página que se publica (pagina/ con datos.json y sus fotos).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p deps android estado
grep -v '^#' dependencias.txt | while read -r url sha destino tipo; do
  [ -n "$url" ] || continue
  [ -f "$destino" ] && continue
  [ -n "${MAVEN_ESPEJO:-}" ] && url="${url/https:\/\/repo1.maven.org\/maven2\//$MAVEN_ESPEJO}"
  tmp="$destino.descarga"
  curl -fsSL --retry 3 "$url" -o "$tmp"
  echo "$sha  $tmp" | sha256sum -c --quiet -
  if [ "${tipo:-}" = aar ]; then unzip -p "$tmp" classes.jar > "$destino"; rm -f "$tmp"; else mv "$tmp" "$destino"; fi
done
# 4.56 (22 dic 2026): lo de periodo largo (un mes: lo normal de la RIA, las islas de calor…) que fallaba no se volvía a pedir hasta pasar su
# periodo entero. Ahora, al día siguiente (sin insistir: una vez al día). «Falló» = su último intento es posterior a su última vez buena
python3 - <<'PY'
import json, os, time
f = "estado/nube.json"
if os.path.exists(f):
    try:
        j = json.load(open(f)); t, b, ahora, otra = j.get("tiempos") or {}, j.get("buenas") or {}, time.time() * 1000, []
        for k, u in list(t.items()):
            if u > 0 and u - b.get(k, 0) > 3600e3 and ahora - u >= 24 * 3600e3: t[k] = 0; otra.append(k)
        if otra: json.dump(j, open(f, "w")); print("Falló hace un día o más y se vuelve a pedir:", ", ".join(otra))
    except Exception as e: print("estado/nube.json:", e)
PY
rm -rf web && mkdir -p web
export TZ=Europe/Madrid
java -Xmx2g -Duser.timezone=Europe/Madrid -Duser.language=es -Duser.country=ES \
  -cp "tiempo-nube.jar:deps/*:android/android-all-instrumented-14-robolectric-10818077-i7.jar" \
  -Drobolectric.offline=true -Drobolectric.dependency.dir="$PWD/android" \
  -Dnube.dir="$PWD/estado" -Dnube.salida="$PWD/web" -Dnube.limite="${NUBE_LIMITE:-600}" \
  org.junit.runner.JUnitCore com.isa.tiempo.NubeTest > vuelta.log 2>&1 || true
grep -E "^\.?NUBE|^OK|^Tests run|^[0-9]+\) |Exception" vuelta.log | grep -v "^Picked up" | head -40 || true
grep -q "^OK (1 test)" vuelta.log && [ -s web/datos.json ] || { echo "La vuelta no ha salido bien: no se publica (queda la página anterior)"; exit 1; }
# la página: la de la tele con movil.js delante, en modo internet (NUBE), que se pueda ampliar y que no salga en los buscadores
python3 - <<'PY'
import os, shutil
for raiz, _, ficheros in os.walk("pagina"):
    for f in ficheros:
        o = os.path.join(raiz, f); d = os.path.join("web", os.path.relpath(o, "pagina"))
        os.makedirs(os.path.dirname(d), exist_ok=True)
        if f != "index.html": shutil.copyfile(o, d)
h = open("pagina/index.html", encoding="utf-8").read()
a, b = '<meta charset="utf-8">', "initial-scale=1, maximum-scale=1, user-scalable=no"
assert h.count(a) == 1 and h.count(b) == 1, "index.html ha cambiado: revisar vuelta.sh"
h = h.replace(a, a + '\n<meta name="robots" content="noindex, nofollow">\n<script>window.NUBE = 1</script>\n<script src="movil.js"></script>', 1)
h = h.replace(b, "initial-scale=1, maximum-scale=8, user-scalable=yes", 1)
open("web/index.html", "w", encoding="utf-8").write(h)
open("web/.nojekyll", "w").close()
PY
# 4.56: lo que la tele lleva un día sin conseguir (lo manda ella al pedir la vuelta: «v1;aviones=1797900000», fuente = segundos de la
# última vez buena) va a tele.json, para que la tarea de los avisos lo lleve al móvil. Solo esa forma (letras, cifras, «;» y «=»); sin
# entrada (el cron, un push), queda lo de la vuelta anterior, con su hora
if [[ "${TELE:-}" =~ ^v1(\;[A-Za-z0-9]{1,20}=[0-9]{1,12}){0,12}$ ]]; then
  mkdir -p estado
  python3 - "$TELE" <<'PY'
import json, sys, time
json.dump({"t": int(time.time()), "fallos": {k: int(v) for k, v in (p.split("=") for p in sys.argv[1].split(";")[1:])}}, open("estado/tele.json", "w"))
PY
fi
if [ -s estado/tele.json ]; then cp estado/tele.json web/tele.json; fi
echo "Página lista: $(du -sh web | cut -f1)"
