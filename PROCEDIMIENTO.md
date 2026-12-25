# Tarea diaria: poner al día extras.json y revisar las fuentes

Datos siempre reales: nada inventado ni estimado. Si algo no se puede comprobar, no se apunta.

Para gastar pocos tokens, la tarea diaria hace de una vez todo lo que no hay que buscar con
`python3 -I herramientas/diario.py extras.json` (puntos 2b, 2c y 2h sin argumentos, 2d, 2e, 2f, 2g y 3; quita también los sorteos
acabados): imprime una sola línea JSON con lo que ha ido mal (solo eso: «bien» dice cuántos pasos fueron bien), las fuentes ROTAS y
cuántas actividades, colectas, sorteos y cortes hay. Los scripts guardan extras.json de golpe (`comun.publicar`): un paso que se corta a
medias deja el de antes entero. Lo único que hace a mano es buscar (vuelos, sorteos, agenda y colectas de sangre) y apuntar lo que encuentre.
Con Jev (sección 7) también deja en extras.json los cortes de los titulares, la receta del día y las etiquetas del SAS, y trae en
«sortea2» los sorteos de la zona de sortea2.com ya filtrados: son los primeros que se miran para el punto 2.

**Menos tokens y menos GitHub (4.10, lo pidió Isa el 31 oct 2026: «minimiza el uso de tokens y de GitHub»).**
- Las tareas clonan sin el APK ni las muestras de las pruebas (unos 2,7 MB menos cada vez):
  `git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/Nenita111/tiempo-datos.git && cd tiempo-datos &&
  git sparse-checkout set --no-cone '/*' '!/app/' '!/herramientas/muestras/' && git checkout -q main`.
- `diario.py` dice en «toca» qué buscar hoy: los vuelos (4 búsquedas de Kiwi), una vez al día (4.13, lo pidió Isa); las búsquedas web
  de sorteos, agenda y colectas, los lunes y los jueves (los candidatos de sortea2 y de los titulares, todos los días).
- El buzón va dentro de la tarea de avisos (cada 3 horas): si no hay capturas no cuesta nada más; si las hay, lee
  `herramientas/BUZON.md`. Antes eran dos tareas (avisos cada 2 horas y buzón 3 veces al día): de 13 sesiones al día a 7.
- Cada commit solo si algo ha cambiado. Versiones de la app: juntar los cambios (cada APK publicado suma 1,2 MB a la historia del
  repositorio).

## 1. Vuelos baratos (Kiwi.com)

Desde el 15 dic 2026 las hace `diario.py` (`vuelos.py --kiwi` y, una vez a la semana, `puente.py --kiwi`) por el servidor MCP público de
Kiwi.com (https://mcp.kiwi.com/, el mismo del conector; una petición por búsqueda, sin insistir): la tarea solo las hace con el conector
si «toca».vuelos sigue en true después de diario.py (si falló). Con el conector, una búsqueda por aeropuerto, todas el mismo día:

- Aeropuertos: Almería (LEI), Granada (GRX), Málaga (AGP) y Murcia (RMU).
- `flyTo: "Europe"`, `one_for_city: true`, `max_sector_stopovers: 0` (solo directos),
  `nights_in_dst_from: 2`, `nights_in_dst_to: 5`, `sort: "price"`, `locale: "es"`.
- **Salida con al menos 3 días de antelación**: `departureDate` = día de la búsqueda + 3 días como mínimo
  y `departureDateTo` unas 4–5 semanas después. Nunca vuelos que salgan antes.
- `python3 -I herramientas/vuelos.py extras.json --sesion --busqueda "…"` toma las respuestas de Kiwi del registro de la sesión
  (la última de cada aeropuerto) y guarda hasta 6 por aeropuerto con su enlace (la tele dibuja el QR del más barato): no hace falta
  copiar nada. Si no las encuentra, cada resultado se apunta en un fichero por aeropuerto, una línea por vuelo
  (`precio|bookingUrl|destino IATA|ciudad destino|ida AAAA-MM-DD|origen vuelta IATA|vuelta AAAA-MM-DD|compañía ida|compañía vuelta`)
  y `python3 herramientas/vuelos.py extras.json LEI=lei.txt GRX=grx.txt AGP=agp.txt RMU=rmu.txt --buscado AAAA-MM-DD --busqueda "…"`.

## 1a. Vuelos del próximo puente (15 nov 2026)
- `herramientas/puente.py` (paso diario): el próximo puente con el calendario laboral de la Junta para el pueblo (`sas.festivos`): tres días
  libres seguidos o más, o dos ratos libres más cortos con un solo laborable en medio que sumen cuatro; siempre con algún festivo. Se toma el
  primero que empieza dentro de 4 días o más (y de 120 como mucho) y se apunta en `extras.puente` (`desde`, `hasta`, `festivos`, `laborables`).
- Sus vuelos se buscan una vez a la semana: `diario.py` lo dice en «toca».puente con las fechas ya escritas para Kiwi. Cuatro búsquedas
  (LEI, GRX, AGP y RMU) como las del punto 1, pero sin noches y con `departureDate` = ida[0], `departureDateTo` = ida[1], `returnDate` =
  vuelta[0] y `returnDateTo` = vuelta[1] (ida la víspera o el primer día; vuelta, el último día o el de antes). Luego
  `python3 -I herramientas/puente.py extras.json --sesion`: se queda con los directos que caen en esos días, con 2 noches al menos, los 6
  más baratos de cada aeropuerto (`puente.aeropuertos`, `puente.buscado`). Al cambiar de puente, los vuelos del anterior se van.
- `vuelos.py --sesion` no cuenta las búsquedas del puente (las reconoce por la vuelta en días fijos: «returning» en su «query»).

## 2. Sorteos de Instagram (de Motril a Almería capital)

Zona: Motril, Torrenueva, Calahonda, Castell de Ferro, La Mamola, Albuñol, La Rábita, Adra, Berja, Dalías,
El Ejido, Almerimar, Balanegra, Vícar, La Mojonera, Roquetas, Aguadulce, Almería. Fuera: los de toda España.

- **Nunca** entrar en Instagram con ninguna cuenta, ni leerlo con un navegador automatizado, ni saltarse
  robots.txt o comprobaciones anti-bots.
- Dónde buscar: primero los candidatos de sortea2.com que trae `diario.py` («sortea2»: su RSS, ya filtrado por pueblos y, con Jev, por
  sorteo de un comercio de la zona que dice cuándo acaba; no hace falta leer sortea2.com entero) y después la búsqueda web pública
  (comercios, centros comerciales, ayuntamientos, medios locales, con sus bases).
- Solo se apunta si se ha visto en la publicación o en sus bases: cuenta, premio, pueblo, fecha y hora de fin y enlace.
- `python3 herramientas/sorteos.py extras.json --anadir --cuenta … --premio … --lugar … --hasta AAAA-MM-DDTHH:MM --enlace … [--como …] [--fuente …]`;
  si no hay ninguno, `--buscado`. Quita los que ya han acabado.

## 2a. Buzón de capturas (sorteos y cortes que llegan a mano)

Las capturas de pantalla de publicaciones se dejan en una carpeta privada de Google Drive. La tarea de avisos (cada 3 horas, desde
4.10) mira si hay alguna y, si la hay, sigue `herramientas/BUZON.md`; Instagram no se abre en ningún momento.

- `download_file_content` de cada captura y luego `python3 -I herramientas/captura.py FILEID /tmp/buzon`: busca la
  descarga donde la haya dejado Claude Code (registro de la sesión o fichero aparte si es grande), la guarda como
  imagen y, si es alta, la parte en trozos que se leen bien. Se miran con Read.
- Sorteo: mismas reglas que el punto 2. La cuenta es la que publica; el enlace, el de la publicación si se ve en la
  captura o en el nombre o la descripción del fichero, y si no el del perfil (`https://www.instagram.com/<cuenta>/`,
  sin abrirlo). Si dice el día de fin sin hora, hasta las 23:59 de ese día; si no dice el año, el próximo.
  `--fuente captura`.
- Corte anunciado (agua, luz, tráfico) en Adra: con `cortes.py` (punto 2b).
- Si falta algún dato obligatorio, no se apunta y la captura se marca para revisar. Las que ya han acabado, las de
  fuera de la zona y las que no son sorteos ni cortes se archivan sin apuntar.
- Opcional, API oficial de Instagram: `python3 herramientas/instagram_oficial.py @cuenta1 @cuenta2 …` lee con
  Business Discovery las publicaciones recientes de cuentas profesionales de la zona y propone las que hablan de
  sorteos (mismas reglas para apuntarlas, con su enlace). Necesita el token de la página en la variable `IG_TOKEN`
  de las «Variables de entorno» del entorno en la nube; el id de la cuenta se averigua solo. Sin el token sale con código 3 y
  no hace nada. `--probar` comprueba si deja leer cuentas
  ajenas. El token no se escribe nunca en el repositorio ni en la salida.

## 2b. Cortes anunciados en redes del Ayuntamiento

Los avisos de cortes que el Ayuntamiento publica en sus redes no se leen automáticamente (Instagram no se lee).
Cuando llegue uno (enlace o captura), se apunta con
`python3 herramientas/cortes.py extras.json --tipo luz|agua|trafico --titulo … --hasta AAAA-MM-DD --enlace …`.
La tarea diaria solo ejecuta `python3 herramientas/cortes.py extras.json` para quitar los que ya pasaron.

## 2c. Agenda del pueblo (pantalla Hoy)

La agenda de la web del Ayuntamiento no se mantiene, así que las actividades de los próximos 8 días se apuntan una a una
cuando se ven en una fuente oficial: la web del Ayuntamiento, sus notas de prensa, sus redes (solo por captura en el
buzón, nunca entrando en ellas) o un medio local que lo cuente citándolo. Búsqueda web pública (sin entrar en redes
sociales ni saltarse robots.txt): el nombre del pueblo con «programa», «actividades», «concierto», «exposición»,
«fin de semana», «feria», «jornadas»… Solo se apunta lo que se ha leído: qué, el día y dónde (la hora si la dice), con el
enlace a la fuente. Sin día, no se apunta; nada deducido.
`python3 herramientas/agenda.py extras.json --titulo … --fecha AAAA-MM-DD [--hora HH:MM] [--hasta AAAA-MM-DD] [--lugar …] --enlace … --fuente …`.
Sin argumentos, solo quita lo que ya pasó (lo hace la tarea diaria).

## 2d. Calendario del cielo (pantalla Espacio)

`python3 herramientas/cielo.py extras.json`: inicio de las estaciones, eclipses visibles en España y cambio de hora de la
Agenda astronómica oficial del IGN (este año y el siguiente, en cuanto la publica) y los máximos de las principales lluvias
de meteoros de la tabla del Observatorio Astronómico Nacional (fecha aproximada). Si el PDF del IGN no se puede bajar, usa la
copia oficial de `herramientas/muestras/`. Lo ejecuta la tarea diaria.

## 2e. Plagas en los invernaderos (pantalla Precios)

`python3 -I herramientas/raif.py extras.json`: de los boletines semanales oficiales de la Red de Alerta e Información
Fitosanitaria de Andalucía (RAIF, Junta de Andalucía) de la provincia de Almería, para tomate, pimiento, pepino, calabacín,
berenjena y sandía, las fechas del boletín y sus «Agentes más destacados», tal cual. La tele solo enseña los cultivos con
boletín de las dos últimas semanas (fuera de temporada, la RAIF deja el último). Si un cultivo no se puede leer, se queda el
que había. Lo ejecuta la tarea diaria.

## 2f. Virus respiratorios (pantalla Planeta)

`python3 -I herramientas/respiratorias.py extras.json`: del «Resumen» del último informe semanal de vigilancia de la infección
respiratoria aguda en Andalucía (red centinela de la Junta; página de la temporada, de la semana 40 a la 39 del año
siguiente), la tasa de infección respiratoria en atención primaria, la de los hospitales y el porcentaje de muestras positivas
de gripe, COVID-19 y VRS, con los de la semana anterior. Solo copia cifras del informe, no calcula nada. Si no hay informe
nuevo no toca nada; si falla, sale con código 2 y deja el que había. Lo ejecuta la tarea diaria.

`python3 -I herramientas/cruceros.py extras.json` (4.16; va dentro de diario.py): los cruceros previstos en el puerto de Almería, de la
relación oficial de la Autoridad Portuaria (el PDF «Cruceros AAAA» de apalmeria.com/pasajeros/cruceros/); los de hoy en adelante, en
«cruceros». Los ferris no (su pantalla de llegadas y salidas no se puede leer desde la nube).

`python3 -I herramientas/dragon.py extras.json [--siempre]` (4.41; va dentro de diario.py): los campeonatos internacionales de barco dragón
que vienen, en «dragon»: los mundiales de la Federación Internacional de Barco Dragón (dragonboat.sport, «Upcoming Championships») y lo de
barco dragón del calendario de Paddle Europe (paddle-europe.eu/calendar, categoría 6). Solo mira lunes y jueves (los demás días quita lo
pasado); si nada cambia no toca el fichero. No se usa paddleworldwide.com (su robots.txt cierra el paso a Claude).

## 2g. Sequía y escasez de agua (pantalla Semana)

`python3 -I herramientas/sequia.py extras.json`: del «Informe de escasez y sequía» mensual de la Junta (SAIH Hidrosur) para
la demarcación de las Cuencas Mediterráneas Andaluzas, el agua embalsada de la demarcación (este mes y el anterior) y el
índice y el escenario o estado de todas las unidades; la tele enseña las de Adra (UTS 12, UTE 14 y UTE 15, cambiables con
`--unidades`). Solo copia lo que dice el informe. El PDF pesa unos 14 MB y solo se baja si ha cambiado su fecha de
modificación. Si falla, sale con código 2 y deja lo que había. Lo ejecuta la tarea diaria. Necesita `pdftotext`.

## 2h. Colectas de sangre en el pueblo (pantalla Hoy)

La tele lee sola la tabla oficial de colectas del centro de transfusión de la provincia en la web del SAS, pero solo trae los
próximos días (unos tres). Para saberlo antes, búsqueda web pública de colectas de sangre en Adra anunciadas por el Centro de
Transfusión, Tejidos y Células de Almería, la Junta, el Ayuntamiento o un medio que lo cite (Teleprensa, Noticias de Almería, Adra
Digital; La Voz de Almería, Diario de Almería y Google Noticias prohíben en su robots.txt a los agentes como Claude: no se usan),
y los carteles del buzón de capturas. Nunca redes sociales ni saltarse robots.txt. Solo se apunta si se ha leído el día y el lugar
(y el horario si lo dice), con el enlace a la fuente:
`python3 herramientas/sangre.py extras.json --fecha AAAA-MM-DD --horario HH:MM-HH:MM [--horario …] --lugar … --enlace … --fuente …`.
Sin argumentos, solo quita las que ya pasaron (lo hace la tarea diaria).

## 2i. Conciertos y espectáculos (pantalla «Conciertos y espectáculos», 22 nov 2026)

Lo hace solo la tarea diaria (`espectaculos.py`, sin búsquedas web ni Jev): conciertos, flamenco, teatro, danza, musicales, humor y
magia de los próximos 60 días de Turismo de Almería, el Faro Cultural de Roquetas, Cultura de El Ejido y Motril Turismo (10 s entre
sus páginas). Lo de una fuente que falla se deja como estaba. Lo de Adra sale de la agenda del pueblo (2c).

## 3. Revisión de las fuentes de la app

`python3 herramientas/revisar_fuentes.py --json revision.json`: pide cada fuente como la app y comprueba la marca
de la que depende. Si alguna sale **ROTA**, avisar con el nombre de la fuente y el fallo. «NO COMPROBABLE»
(Red Eléctrica bloquea servidores en la nube) no es un fallo.

## 4. Guardar

Comprobar que `extras.json` es JSON válido y que conserva `embalses`, `butano` y los demás campos; hacer commit
(«Datos del AAAA-MM-DD») y push a `main` de lo que haya cambiado de `extras.json` y de `estado_diario.json` (`git add extras.json
estado_diario.json`; `diario.py` lo recuerda en «subir»).

`estado_diario.json` (15 nov 2026) es lo que los scripts recuerdan de un día para otro y la tele no lee: las ayudas ya cerradas
(`ayudasCerradas`), el programa leído de «Adra en la Senda» (`sendaAdra`) y desde cuándo la página entiende un extras.json más corto
(`extrasV`). Antes iba dentro de extras.json (un 13 % de lo que baja la tele). Si no se sube no se rompe nada, pero al día siguiente
`ayudas.py` vuelve a pedir una a una las convocatorias cerradas y `actividades.py` vuelve a bajar el programa.

## 5. Precio de la luz de mañana en el móvil (tarea aparte, cada tarde)

`python3 -I herramientas/luz_movil.py salida.png --esperar 50 --apk app/Tiempo.apk`: lee el PVPC de mañana de Red Eléctrica
(ESIOS, indicador 1001, península; si no, REData una sola vez) y hace una imagen de 1080×2400 con una fila por hora,
su barra y su precio, la hora más barata, la más cara, la media (comparada con hoy) y las 3 horas seguidas más baratas.
Si ESIOS responde pero aún no ha publicado, mira cada 4 minutos hasta `--esperar` minutos. Sin precios no dibuja nada
y sale con código 4. La clave de ESIOS va en la variable `ESIOS_API_KEY` de las «Variables de entorno» del entorno en la nube de la
tarea (los entornos no tienen almacén de secretos; el script la pasa a curl por la entrada): no va en el repositorio. Desde servidores en la nube Red Eléctrica suele rechazar REData.

## 6. Avisos urgentes al móvil (tarea aparte, cada 3 horas de 8 a 23, con el buzón)

`python3 -I herramientas/avisos_movil.py --estado avisos_enviados.json --extras extras.json`: avisos naranja o rojo de AEMET
en la zona del pueblo o su costa; terremotos del IGN que se pueden notar (magnitud 3 a menos de 50 km, 3,5 a menos de 100 km,
4 a menos de 200 km); cortes de agua o luz apuntados en extras.json o en los titulares de Noticias de Almería (Google Noticias
y Diario de Almería prohíben en robots.txt a los agentes como este: no se usan); cortes de agua de Hidralia de su mapa de obras y
afectaciones (la capa pública de cierres de Agbar en ArcGIS, la misma que lee la app: planificados o en curso que empiezan en menos
de 36 horas o ya han empezado y no han pasado su previsión de restablecimiento); y (3.7) las ofertas de empleo nuevas de la zona
(`zona.py`: provincia de Almería sin el Levante ni lo que está a 10 km de Serón, Tíjola u Olula del Río —4.2—, la costa de Granada hasta Motril): las de empleo público del SAE (su lista, cada vez), las de
los entes de la Junta de la zona (4.1: también las que no dicen provincia y las de toda Andalucía) y las convocatorias del SAS de la zona (de extras.json «etiquetas.ofertas» y «sas.avisar», que pone la tarea
diaria con Jev); la primera vez que llega cada lista, solo se apuntan. (3.8) Además: las noticias urgentes del pueblo (los mismos titulares de
Noticias de Almería de las últimas 12 horas que Jev da por urgentes —un incendio, una inundación, una carretera cortada, un desalojo, una alerta
sanitaria— y no son un corte; solo con Jev), las novedades de barco dragón de la Federación Andaluza de Piragüismo (extras.json «fap», de
fap.py; la primera vez solo se apuntan), en las convocatorias del SAS el último día del plazo de solicitudes y en las ofertas a quién van
dirigidas («solo Garantía Juvenil», «solo mayores de 45»…). Imprime una línea JSON con los nuevos y «guardar» (si el fichero ha
cambiado, también sin nada nuevo: hay que subirlo) y apunta en `avisos_enviados.json` lo enviado (30 días; lo que sigue en su lista no se
olvida, para no repetirlo), para no repetir. Ese fichero solo lleva códigos de avisos y de ofertas públicos.

(4.56, 22 dic 2026, lo pidió Isa: «fallos de la tele al móvil») También avisa de lo que solo ve la tele y lleva un día sin llegar (los
aviones, los trenes, sus cuentas…): la tele lo dice al pedir una vuelta de la página de internet (`Despertar.kt`, entrada «tele» del flujo
`nube.yml`: «v1;aviones=1797900000», la fuente y los segundos de su última vez buena), `nube/vuelta.sh` lo deja en `tele.json` junto a la
página y `fallos_tele` lo lee de ahí; una vez por fuente y por vez, y solo si la tele lo ha dicho en las últimas 6 horas (apagada, nada).
Hace falta el código de GitHub puesto en la tele (⚙ del móvil de casa). El repositorio es público: solo van nombres de fuentes, y las que
llevan una cuenta de casa van como «cuenta», sin decir cuál.

4.59 (23 dic 2026, lo pidió Isa): **la víspera de un entreno de remo**, en la pasada de las 20:07, un aviso de cómo viene (`entreno_manana`:
viento y lluvia de AEMET a esa hora y la siguiente, oleaje y avisos, de los datos de la página; mismos umbrales que su semáforo). Los días
y las horas van solo en la variable `REMO_ENTRENOS` de las «Variables de entorno» del entorno en la nube (día de la semana, 1 = lunes, y
hora, separados por comas: `3@19:00,6@10:00`); nunca en este repositorio. El aviso va marcado «privado»: se manda al móvil como los demás
pero no se apunta en `avisos_enviados.json` (por eso solo sale en esa pasada). Sin la variable, no hay aviso.

(3.9) Antes, `python3 -I herramientas/avisos_movil.py --estado avisos_enviados.json --hace-falta-jev` dice cuántos titulares de ahora no
tienen aún respuesta de Jev («faltan»): con 0, la tarea no pasa por el sandbox de Composio (las respuestas están en `jev_titulares.json`,
que guarda el propio script con las de los titulares de ahora y se sube con `avisos_enviados.json`; son de titulares públicos). Con 1 o más,
el sandbox (`jev_correr("avisos", SHA)`, sección 7) y el script con `JEV_CACHE=/tmp/jev/cache.json`. Las preguntas a Jev de cada titular son
las mismas que las de titulares.py en la tarea diaria: lo que ya preguntó una, la otra lo encuentra en la caché del sandbox.

## 7. Jev (TypeSafe System One): decisiones cerradas en las tareas de la nube

`herramientas/jev.py`: el cliente (sin dependencias) y todas las preguntas y umbrales, en un solo sitio. Jev no escribe: contesta sí/no
con probabilidad o elige una opción de una lista; las fechas, las cuentas y lo exacto se hacen en el código. Nunca va en la app de la tele.

**Por el conector JEV de Composio** (desde el 29 oct 2026, lo pidió Isa: «usa ese conector de ahora en adelante»; la cuenta de Jev es la
suya, conectada en Composio). Las tareas llevan el conector JEV. Los scripts no pueden llamar a un conector, así que va en dos tiempos
(`herramientas/composio_jev.py`):
1. En el sandbox de Composio (herramienta COMPOSIO_REMOTE_WORKBENCH), una celda baja la misma versión del repositorio (el SHA del clon de
   la tarea), repite los pasos que preguntan a Jev con `run_composio_tool("JEV_EVALUATE_STATE", …)` y sube las respuestas: da una «url».
   `jev_correr("diario", SHA)` (los de diario.py que quitan lo pasado y los que preguntan a Jev, y sortea2) o `jev_correr("avisos", SHA)`
   (los titulares de avisos_movil.py); si contesta «"listo": false», `jev_esperar()` en otra celda. (3.9) El sandbox deja de preguntar a
   los 8 minutos (lo que quede va sin Jev; «caido» dice por qué) y `jev_captura`/`jev_revision` contestan «ocupado» si otra tarea tiene
   algo en marcha: repetir la llamada en otra celda.
2. En la tarea: `mkdir -p /tmp/jev && curl -sSL "<url>" -o /tmp/jev/cache.json` y el script con `JEV_CACHE=/tmp/jev/cache.json` delante.
   Cada pregunta igual encuentra su respuesta (la clave es el hash de la petición entera); si una no está (la fuente cambió entre una vez y
   otra), ese elemento se queda sin Jev y el resto sigue. diario.py lo dice en «jev» («N respuestas por Composio, M sin respuesta»).
En el buzón, la comprobación de cada captura va directa: `jev_captura(SHA, texto, datos, tipo)` (lo mismo que comprobar_captura.py; con
tipo —sorteo, corte, actividad o colecta— Jev dice además qué anuncia la captura y, si ve otra cosa con seguridad, no cuadra «tipo»).
Fuentes rotas de la revisión (3.7): `jev_revision(SHA, [fuentes])` las vuelve a pedir desde el sandbox y Jev dice si el dato parece seguir en la
página. Las respuestas de Jev se guardan en el sandbox (`/mnt/files/tiempo/jev_cache.json`) 14 días desde la última vez que se usaron: lo ya
preguntado no se vuelve a preguntar (los mismos titulares cada 2 horas, las mismas ofertas cada día).
Sin la caché, con la variable `TYPESAFE_API_KEY` en el entorno, directo a la API (como antes); sin nada, cada script sigue como antes de Jev.
Nunca se imprime ni se escribe ninguna clave.

- Avisos al móvil (`avisos_movil.py`): Jev dice si cada titular de Noticias de Almería que nombra el pueblo anuncia un corte de agua o de
  luz en él (y si ya está restablecido); si duda, la regla de texto de antes. La línea JSON dice «titulares»: Jev o reglas.
- `titulares.py` (diario): lo mismo para la tele: los cortes que da Jev van a extras.json «cortes» (con «jev»: true; hasta el día que dice
  el titular o el siguiente a la noticia) y los que la regla de la tele daría por corte y no lo son, a «noEsCorte».
- `receta.py` (diario): del tiempo de hoy de AEMET (en palabras: frío/templado/calor, lluvia, viento), la receta del mes que mejor pega,
  sin repetir las de los últimos 7 días ni la de ayer. extras.json «receta». La lista es `recetas.json`, copia de la de la página
  (`herramientas/exportar_recetas.py` del proyecto de la app).
- `sas.py` (diario): el BOJA (sección 2.2) y el BOE de 7 días, como la tele; Jev etiqueta cada disposición del SAS (convocatoria, lista
  provisional o definitiva, nombramiento, cese, bolsa, traslado u otra; Almería, toda Andalucía, otra o no consta) y (3.7) su zona (Almería sin
  lo que es solo del Levante, solo el Levante, la costa de Granada hasta Motril, toda Andalucía, otra o no consta: la tele la usa para enseñar
  solo lo de la zona). extras.json «sas», con «avisar»: las convocatorias de la zona, para los avisos al móvil. (3.8) El plazo de solicitudes de
  cada convocatoria de la zona («plazo»: {n, unidad, hasta}): el código saca del texto de la disposición (su página del BOJA o del BOE) las
  frases con un plazo, Jev dice cuál es el de presentar solicitudes y el código calcula el último día (Ley 39/2015, art. 30: días hábiles salvo
  que digan naturales, sin sábados, domingos ni los festivos del calendario oficial de días inhábiles de la Junta para el pueblo —Andalucía y
  los locales—; meses de fecha a fecha; si acaba en inhábil, el siguiente hábil). Si se cuenta desde otra cosa (la publicación en el BOE de una
  convocatoria del BOJA, una notificación), sin fecha: solo «10 días hábiles».
- `sortea2.py` (diario): el RSS de sortea2.com (30 últimas promociones de todos los países), los que nombran la zona y, con Jev, los que
  son sorteos de un comercio de la zona, no para toda España, y dicen cuándo acaban. Imprime candidatos; no apunta nada.
- `titulares.py`, en la misma pregunta: si el titular anuncia una actividad o una colecta en el pueblo → candidatos para la agenda y las
  colectas (`diario.py` → «agenda_titulares», «sangre_titulares»; la tarea diaria los lee y apunta solo lo que ve).
- `etiquetas.py` (diario): extras.json «etiquetas»: el alérgeno de cada alerta de la AESAN, si el medicamento retirado se vende sin receta
  (base oficial CIMA, por su número de registro) y si hay que devolver los de casa, si el producto de Safety Gate es para niños (juguetes y
  puericultura por su categoría) y la titulación mínima y si la experiencia es requisito en cada oferta de la Junta; además, la agenda sin la
  misma actividad dos veces y en cada sorteo cómo se participa («participa»); (3.7) en cada oferta de empleo público del SAE de la zona, quién contrata, la titulación mínima
  y si pide experiencia («sae»), y en las de la Junta, si son de la zona («zona», por sus lugares de trabajo). (3.8) Además: el tipo de
  alimento de cada alerta de la AESAN («producto», la tele le pone su icono), a quién va dirigida cada oferta de la Junta y del SAE
  («colectivo»: Garantía Juvenil, mayores de 45, parados de larga duración, discapacidad, programa de empleo y formación o general), si cada
  actividad de la agenda es gratis, para niños y familias o con inscripción («agenda», por fecha|título) y los requisitos de cada sorteo
  («requisitos»: mayor de edad, vivir en un sitio). A lo etiquetado antes solo se le pregunta lo que le falta.
- `fap.py` (diario, 3.8): las circulares y noticias de los últimos 60 días de la Federación Andaluza de Piragüismo (fapira.com; su robots.txt
  solo cierra las carpetas de Joomla). Las circulares que dicen «dragón» anuncian una competición; para lo demás, Jev dice si anuncia una
  competición de barco dragón que aún no se ha celebrado, si es un cambio de fecha o de sede, un aplazamiento o una suspensión, y si el título
  nombra a alguien (esas no se guardan). De las circulares, el PDF (pdftotext): día, lugar y último día de inscripción. extras.json «fap»
  {novedades, juzgados (por un resumen del enlace)}. La tele enseña en la tarjeta del barco dragón lo que no está en el calendario o cambia, y
  el último día de inscripción de la regata que viene.
- `comprobar_captura.py` (buzón): antes de apuntar una captura, Jev mira dato por dato si el texto transcrito dice lo que se va a apuntar; si
  no cuadra, «REVISAR (no cuadra …)».
- `revisar_fuentes.py` revisa también Jev (`jev_`) y ESIOS (`esios`): Jev por Composio, cuántas respuestas trajo el sandbox (vacía o sin
  nada, «NO COMPROBABLE»); con clave que no vale, ROTA. La segunda mirada (abajo) solo con la clave: el sandbox no repite la revisión. Si una fuente
  sale ROTA porque falta su marca, Jev mira lo último que bajó y dice si el dato parece seguir en la página (¿cambio de formato?).
Pruebas: `herramientas/test_jev.py` (respuestas de mentira con la forma de la API y de Composio; los RSS, el XML de AEMET y los boletines,
reales), con la ida y vuelta sandbox → caché → tarea.

**Lo común y las pruebas (15 nov 2026, lo pidió Isa: «optimiza y factoriza, evita datos duplicados»).** Lo que comparten los scripts está
una sola vez en `herramientas/comun.py`: el día y la hora de España (`hoy`, `ahora`), el pueblo (`LUGAR`, `INE`, `ADRA`: su centro), los
municipios de la provincia (`municipios`, `coordenadas`: de `municipios_almeria.json`, también para los nombres de `zona.py`), la distancia
(`km`), las peticiones con reintentos (`pedir`, y `cabeceras` para saber si un fichero grande ha cambiado), el texto de una página o de un PDF
(`limpio`, `texto_pdf`), y leer y guardar extras.json (`leer`, `publicar`: con su hora; `poner`: solo si cambia; `decir`: el resumen de una
línea). Un script nuevo usa eso en vez de repetirlo. Todas las pruebas, sin salir a internet y en menos de un segundo:
`python3 -I -m unittest discover -s herramientas -p 'test_*.py'` (con el clon completo: necesitan `herramientas/muestras/`). GitHub las
pasa solo (`.github/workflows/pruebas.yml`) cada vez que cambia algo de `herramientas/`; con los datos de cada día, no.

**Avisos al móvil de la tarea diaria (15 nov 2026, lo pidió Isa: los vuelos estuvieron cinco días sin actualizarse y solo lo decía el
informe).** `diario.py` trae «avisar» cuando algo lleva 2 días o más fallando (un paso, una fuente rota de la revisión, Jev, o los vuelos
sin buscar): una línea por cosa, el día que los cumple y luego cada 7 mientras siga; desde cuándo falla cada cosa lo recuerda en
`estado_diario.json` («fallos»). Y `vuelos.py` imprime «Aviso: ✈️ Vuelo barato desde …» cuando el más barato desde un aeropuerto cuesta
al menos un 10 % menos que lo más barato de los 14 días anteriores (hasta tener 7 días apuntados, en «vuelosMin», no avisa). La tarea
manda todas esas líneas a Isa en un único mensaje (SendUserMessage); sin ninguna, no manda nada. Un script puede dejar además su propio
aviso (`comun.apuntar_aviso`): `diario.py` lo recoge y sale en el mismo «avisar».

**Estafas en circulación (15 nov 2026, lo pidió Isa).** `incibe.py` (paso «estafas» de `diario.py`): los avisos de seguridad para la
ciudadanía del INCIBE, de su RSS oficial (www.incibe.es/ciudadania/avisos/feed; su robots.txt no lo cierra; uno o dos al mes). Guarda en
extras.json («estafas») los de los últimos 60 días (título, día, a quién afecta, de qué va y enlace); la tele los enseña en «Alertas y
productos». Uno recién publicado va además al móvil, una vez. 22 dic 2026 (4.54): su cortafuegos corta a la nube casi cada mañana; la
tele baja el RSS ella misma (Estafas.kt) y la página junta los dos. Cuando el cortafuegos corta, `incibe.py` sale con el código 3
(`comun.BLOQUEADO`: lo que la web no deja leer desde la nube) y `diario.py` no lo cuenta como fallo ni avisa al móvil.

**Gasolina (22 dic 2026, 4.54).** El servicio REST del Ministerio (sedeaplicaciones.minetur.gob.es y energia.serviciosmin.gob.es) da 503
desde el 2 dic; la app usa entonces el geoportal oficial del Ministerio (geoportalgasolineras.es, robots.txt 404: lo mismo que pide su
página, un producto cada vez) y guarda los precios de cada día 9 días para comparar con los de hace una semana. `revisar_fuentes.py`
mira los dos. La Federación Española de Piragüismo (rfep.es) y CelesTrak cortan la conexión a la nube: «NO COMPROBABLE» (la tele, sí).

**Sanidad ambiental (25 dic 2026, lo pidió Isa).** `sanidad_ambiental.py` (paso «sanidadAmbiental» de `diario.py`): de MoMo (ISCIII), las muertes de
la provincia y las que atribuye al calor y al frío (un fichero de 730 MB que se lee sin guardarlo, una vez a la semana, unos 45 s); y del informe
mensual de calidad del aire de la Junta, lo del año en El Ejido y Motril (solo el informe que aún no esté). Guarda en extras.json («sanidadAmbiental»).

**Virus del Nilo occidental (15 dic 2026, lo pidió Isa).** `vectores.py` (paso «vectores» de `diario.py`): del programa de vigilancia y
control de vectores de la Junta (página virus-nilo-occidental.html de la Consejería; robots.txt no la cierra), el nivel de riesgo de la
comarca (tabla anual «NR AAAA», PDF), el último comunicado (áreas en alerta, casos humanos) y el último informe semanal de mosquitos (lo que
dice de la provincia o la comarca, tal cual). Guarda en extras.json («vectores»); la tele lo enseña en temporada (junio a octubre) o si hay
algo en la provincia.

**Resumen del domingo (15 dic 2026, lo pidió Isa).** `avisos_movil.py`, el domingo desde las 17 h y una vez: la semana que viene en pocas
líneas (`resumen_semana`: la previsión de AEMET de cada día y si se puede remar, festivos, puente y ofertas del SAS de su categoría), de los
datos de la página de internet (datos.json). Va al móvil con los demás avisos.

**extras.json más corto (15 nov 2026).** Lo que la tele no lee ya no va en él: el estado de los scripts (arriba, `estado_diario.json`) y
los campos antiguos de vuelos (`vuelos`, `vuelosOrigen`, `vuelosFecha`: `vuelos.py` los quita en su siguiente pasada). Y el enlace de cada
curso y de cada ayuda (son el de su lista más su número) deja de guardarse cuando la página publicada dice que sabe deducirlo
(`const EXTRAS_V = 2` en `nube/pagina/index.html`, que es la página de la tele) y ha pasado una semana desde que se vio por primera vez
(`comun.extras_v`): la tele instala la versión nueva cuando Isa la acepta con el mando, y hasta entonces sigue con la de antes.

**Revisión de diciembre (4.56, 22 dic 2026, lo pidió Isa).** `anual.py` (paso «anual» de `diario.py`), del 1 de diciembre al 10 de enero:
mira lo que la tele necesita del año que entra —la foto de la Luna (la página de ese año de la NASA, science.nasa.gov/svs, y la de reserva
de la página publicada, `SVS_LUNA`), los festivos (el calendario laboral de la Junta, `sas.festivos`) y los eclipses (que la tabla
`ECLIPSES` de la página tenga alguno por venir)— y lo dice al móvil con los avisos de la tarea diaria: «todo listo» una vez, cuando están
los tres; lo que falta, desde el 15 de diciembre (y otra vez el 28 y en enero si sigue faltando). Lo recuerda `estado_diario.json`
(«anual»); no toca extras.json. Fuera de esas fechas no pide nada.

## Botes de lotería que compensan (25 dic 2026; chip y voz en la tele desde la 4.61)

Solo los juegos de «toca».botes (`gordo`, `primitiva`, `bonoloto`). Por cada uno, una búsqueda con WebSearch limitada a loteriasyapuestas.es
y selae.es: «nota de prensa <juego> <día y fecha de su último sorteo> bote próximo sorteo único acertante». La web de Loterías no se abre
nunca (ni WebFetch, ni curl, ni navegador: su robots.txt lo cierra) y no se usan webs que copian sus datos. Se apunta la nota más reciente:
- `python3 -I herramientas/botes.py extras.json --juego gordo --nota AAAA-MM-DD --bote 26700000 --enlace "<URL del PDF, tal cual>"`: --nota es el
  día de la nota y --bote, lo que «podría ganar un único acertante» en el sorteo siguiente, en euros y sin puntos.
- Si no sale ninguna nota de ese juego: `--juego gordo --buscado`. Una nota vieja no hace daño: el script no la enseña si ese sorteo ya pasó.
`--umbrales` dice desde qué bote compensa cada juego. Nada se estima: sin la nota del último sorteo, no hay aviso.
