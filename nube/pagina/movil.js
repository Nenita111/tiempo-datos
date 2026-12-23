/* 4.19 (lo pidió Isa el 4 nov 2026): la página de la tele en un móvil de casa. La sirve la app de la tele (Movil.kt) en
   http://<tele>:8090/<clave>/ y este fichero va delante de index.html (solo ahí: en la tele no se carga).
   - Lo que en la tele hace la app (window.Android) aquí lo da el servidor de la tele: los datos (cada 20 s; si no han cambiado, nada),
     el mapa y las pantallas que salen y su orden (las de la tele).
   - «Añádele botones para avanzar a derecha o izquierda»: ◀ ▶ (y deslizar o las flechas del teclado); la rotación se para 1 minuto,
     como con el mando.
   - «Haz que pueda ampliar algunos apartados usando dos dedos»: se amplía con dos dedos; mientras está ampliada no cambia sola y
     deslizar mueve lo ampliado (no cambia de pantalla).
   - 4.21 («quiero que sea una dirección html que se pueda ver desde cualquier dispositivo»): lo mismo en internet
     (https://nenita111.github.io/tiempo-datos/, window.NUBE): los datos, de datos.json, que GitHub pone al día cada media hora con la
     misma parte de la app que baja los datos (NubeTest); se mira cada 5 minutos.
   - 4.22 (lo pidió Isa el 4 nov 2026: «elimina el selector de localidad»): sin el desplegable de municipios de 4.19 ni la lista al
     tocar el nombre de 4.21: la página es la del sitio de la tele (en internet, Adra). */
(function () {
  "use strict";
  window.MOVIL = true;
  const NUBE = !!window.NUBE;
  // 4.26 (lo pidió Isa el 5 nov 2026: «haz una versión para salvapantallas en Windows»): con «?salvapantallas», sin botones ni puntero
  // (la abre a pantalla completa el salvapantallas de Windows, pc/salvapantallas, y se cierra al mover el ratón o tocar una tecla)
  const SALVA = /(?:^|[?&#])salvapantallas\b/.test(location.search.slice(1) + "&" + location.hash.slice(1));
  const sync = u => { try { const x = new XMLHttpRequest(); x.open("GET", u, false); x.send(); return x.status === 200 ? x.responseText : ""; } catch (e) { return ""; } };
  const zoom = () => (window.visualViewport ? visualViewport.scale : 1);
  let etag = null, espera = null, mv = null, ultimo = "";
  const PROPIOS = "tiempo.movil.ajustes";
  const propios = () => { try { return JSON.parse(localStorage.getItem(PROPIOS) || "null"); } catch (e) { return null; } };
  try { localStorage.removeItem("tiempo.municipio"); } catch (e) {}   // lo que se eligió con el selector de 4.21

  /* ---------- los datos, del servidor de la tele ---------- */
  function pedirDatos(ms) { clearTimeout(espera); espera = setTimeout(traer, ms || 0); }
  async function traer() {
    if (NUBE) return traerNube();
    let luego = document.hidden ? 60000 : 20000;
    try {
      const r = await fetch("estado.json", {cache: "no-store", headers: etag ? {"If-None-Match": etag} : {}});
      if (r.status === 200) {
        const j = await r.json();
        etag = r.headers.get("ETag");
        aviso(null);
        if (window.app) { app.actualizar(j); irEnlace(); }
      } else if (r.status === 304) aviso(null);
      else if (r.status === 503) { aviso("La tele está preparando los datos…"); luego = 2000; }
      else { aviso("La tele no da la página: vuelve a abrir el enlace del menú ≡ de la tele"); luego = 30000; }
    } catch (e) { aviso("Sin conexión con la tele: tiene que estar encendida y el móvil, en la misma wifi"); luego = 5000; }
    pedirDatos(luego);
  }
  // en internet: datos.json (GitHub Pages lo sirve con su ETag: si no ha cambiado, el navegador no lo vuelve a bajar)
  async function traerNube() {
    let luego = 5 * 60000;
    try {
      const r = await fetch("datos.json", {cache: "no-cache"});
      if (!r.ok) throw new Error(r.status);
      const t = await r.text();
      aviso(null);
      if (t !== ultimo) { ultimo = t; if (window.app) { app.actualizar(JSON.parse(t)); irEnlace(); } }
    } catch (e) { aviso(ultimo ? null : "No se han podido cargar los datos: se vuelve a probar en un momento"); luego = 30000; }
    pedirDatos(luego);
  }
  // 15 dic 2026: un enlace a una pantalla (…/tiempo-datos/#inundaciones, …/tiempo/#cielo) se abre en ella, la primera vez que llegan los datos
  let enlaceHecho = false;
  function irEnlace(otra) {
    if (enlaceHecho && !otra) return;
    enlaceHecho = true;
    const p = decodeURIComponent(location.hash.slice(1)).trim();
    try { if (p && window.app && paginas().includes(p)) { app.tecla(); app.ir(p); } } catch (e) {}
  }
  addEventListener("hashchange", () => irEnlace(true));
  window.Android = {
    mapa: () => sync("mapa.txt"),
    // las de la tele (en internet, las de siempre) y, encima, lo que se elija en este dispositivo con ⚙ (4.51: tema y pestañas)
    ajustes: () => { const base = (NUBE ? "" : sync("ajustes.json")) || "{}", p = propios(); if (!p) return base;
      try { return JSON.stringify(Object.assign(JSON.parse(base), p)); } catch (e) { return base; } },
    guardarAjustes() {}, menu() {}, pantalla() {}, cambiarSitio() {},
    githubEstado: () => NUBE ? "" : (sync("github.txt") || ""),   // 4.54: cómo está el código de GitHub en la tele (nunca el código)
    listo() { pedirDatos(0); },
  };
  document.addEventListener("visibilitychange", () => { if (!document.hidden) pedirDatos(0); });

  /* ---------- cambiar de pantalla ---------- */
  function mover(d) { if (!window.app) return; app.tecla(); app.pagina(d); }
  addEventListener("keydown", e => { if (e.key === "ArrowRight") mover(1); else if (e.key === "ArrowLeft") mover(-1); });
  let t0 = null, dedos = 0;
  addEventListener("touchstart", e => {
    dedos = Math.max(dedos, e.touches.length);
    if (e.touches.length === 1) { dedos = 1; const t = e.touches[0]; t0 = {x: t.clientX, y: t.clientY, t: Date.now(), el: e.target}; }
  }, {passive: true});
  // 4.50: lo que se desplaza a los lados con el dedo (las pestañas, una tarjeta más ancha que el móvil) no cambia de pantalla
  const aLosLados = el => { for (; el && el.nodeType === 1 && el !== document.body; el = el.parentElement)
    if (el.scrollWidth > el.clientWidth + 2 && /auto|scroll/.test(getComputedStyle(el).overflowX)) return true; return false; };
  addEventListener("touchend", e => {
    if (e.touches.length) return;
    const a = t0; t0 = null;
    if (!a || dedos > 1 || zoom() > 1.05 || (e.target.closest && e.target.closest("#mv")) || aLosLados(a.el) || (a.el && a.el.closest && a.el.closest("input"))) return;   // 4.56: ni al mover un deslizador (la hora del mapa del cielo)   // ampliada: deslizar la mueve
    const t = e.changedTouches[0], dx = t.clientX - a.x, dy = t.clientY - a.y;
    if (Math.abs(dx) > 50 && Math.abs(dx) > 1.5 * Math.abs(dy) && Date.now() - a.t < 900) mover(dx < 0 ? 1 : -1);
  }, {passive: true});
  // ampliada con dos dedos: quieta (como si se usara el mando) y sin los botones encima
  // los bordes, del color de fondo de la página (claro u oscuro según el sol)
  function tema() { try { const c = getComputedStyle(document.body).getPropertyValue("--bg").trim(); if (c) document.documentElement.style.background = c; } catch (e) {} }
  function ampliada() {
    tema();
    const z = zoom() > 1.05;
    if (mv) mv.classList.toggle("zoom", z);
    if (z && window.app) app.tecla();
  }
  if (window.visualViewport) { visualViewport.addEventListener("resize", ampliada); visualViewport.addEventListener("scroll", ampliada); }
  setInterval(ampliada, 5000);


  /* ---------- los controles (fuera de la página escalada) ---------- */
  function aviso(t) {
    if (!mv) return;
    const a = mv.querySelector(".mv-aviso");
    a.textContent = t || ""; a.hidden = !t;
  }
  function crear() {
    const st = document.createElement("style");
    st.textContent = `
html{touch-action:pan-x pan-y pinch-zoom}footer .pista{display:none}
#mv{position:fixed;inset:0;pointer-events:none;z-index:100;font:600 16px/1.2 Atkinson,system-ui,sans-serif;color:#e8eef7;-webkit-tap-highlight-color:transparent}
#mv.zoom .mv-b,#mv.zoom .mv-c{opacity:0;pointer-events:none}
#mv button{pointer-events:auto;position:absolute;border:0;color:inherit;font:inherit;background:rgba(20,30,44,.72);
  box-shadow:inset 0 0 0 1px rgba(255,255,255,.14),0 6px 18px -8px rgba(0,0,0,.8);border-radius:16px;touch-action:manipulation;cursor:pointer;
  display:flex;align-items:center;justify-content:center;gap:6px;transition:opacity .2s;-webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px)}
#mv .mv-b{font-size:26px}#mv button:active{background:rgba(60,90,130,.85)}
#mv .mv-aviso{position:absolute;left:50%;top:10px;transform:translateX(-50%);max-width:calc(100% - 24px);background:rgba(20,30,44,.9);
  border-radius:12px;padding:8px 14px;font-size:14px;text-align:center;box-shadow:0 6px 18px -8px rgba(0,0,0,.8)}
#mv .mv-gira{position:absolute;left:0;right:0;text-align:center;font-size:14px;color:#9fb0c4}
#mv .mv-gira[hidden],#mv .mv-aviso[hidden]{display:none}
#mv.salva .mv-b,#mv.salva .mv-c,#mv.salva .mv-gira{display:none!important}#mv.vertical .mv-b{display:none}
@media (hover:hover) and (pointer:fine){#mv.encima .mv-b{opacity:.18}#mv.encima .mv-b:hover,#mv.encima .mv-b:focus-visible{opacity:1}}#mv.vertical .mv-c{font-size:18px;border-radius:12px;opacity:.8}#mv.vertical.bajada .mv-c,#mv.vertical.bajada .mv-a{opacity:0;pointer-events:none}html.salva,html.salva *{cursor:none!important}
#mv.salva .mv-a{display:none!important}#mv.zoom .mv-a{opacity:0;pointer-events:none}#mv .mv-a{font-size:20px}#mv.vertical .mv-a{border-radius:12px;opacity:.8}
#mv .mv-aj{position:fixed;inset:0;background:rgba(5,9,16,.6);display:flex;align-items:center;justify-content:center;padding:16px;pointer-events:auto}
#mv .mv-aj[hidden]{display:none}#mv .mv-aj-c{width:min(460px,100%);max-height:calc(100% - 16px);overflow:auto;background:#141e2c;border-radius:18px;padding:18px 18px 14px;
  box-shadow:0 20px 50px -20px #000,inset 0 0 0 1px rgba(255,255,255,.1)}
#mv .mv-aj h2{font-size:19px;margin:0 0 2px}#mv .mv-aj h3{font-size:15px;margin:16px 0 8px;color:#9fb0c4;text-transform:uppercase;letter-spacing:.08em}
#mv .mv-aj p{margin:0;color:#9fb0c4;font-size:14px;font-weight:500}#mv .mv-aj button{position:static;pointer-events:auto}
#mv .mv-aj-t{display:flex;gap:8px}#mv .mv-aj-t button{flex:1;height:42px;border-radius:12px}#mv .mv-aj-t button[aria-pressed="true"]{background:#e8a33d;color:#141e2c}
#mv .mv-aj-l{list-style:none;margin:0;padding:0;display:grid;gap:6px}#mv .mv-aj-l li{display:flex;align-items:center;gap:10px;padding:6px 8px;border-radius:12px;background:rgba(255,255,255,.05)}
#mv .mv-aj-l li.no{opacity:.55}#mv .mv-aj-l label{flex:1;display:flex;align-items:center;gap:10px;font-size:16px;min-height:34px}#mv .mv-aj-l input{width:22px;height:22px;accent-color:#e8a33d}
#mv .mv-aj-l small{color:#9fb0c4;font-weight:500}#mv .mv-aj-l li button{width:38px;height:34px;border-radius:10px;font-size:15px}
#mv .mv-aj-b{display:flex;gap:10px;margin-top:16px}#mv .mv-aj-b button{flex:1;height:44px;border-radius:12px}#mv .mv-aj-b .si{background:#e8a33d;color:#141e2c}
#mv :is(.mv-aj-g,.mv-aj-nf,.mv-aj-of){display:flex;gap:8px;margin-top:8px}#mv :is(.mv-aj-g,.mv-aj-nf,.mv-aj-of) input{flex:1;min-width:0;height:42px;border-radius:12px;border:1px solid #33465e;background:#0f1a2a;color:#eef3f8;padding:0 10px;font:inherit;font-size:15px}
#mv :is(.mv-aj-g,.mv-aj-nf,.mv-aj-of) button{height:42px;border-radius:12px;padding:0 14px;background:#e8a33d;color:#141e2c}#mv :is(.mv-aj-gm,.mv-aj-nm,.mv-aj-em,.mv-aj-om){margin-top:6px !important;min-height:18px}
#mv .mv-aj-e input[type=time]{width:auto;height:36px;border-radius:10px;border:1px solid #33465e;background:#0f1a2a;color:#eef3f8;padding:0 8px;font:inherit;font-size:15px;color-scheme:dark}
#mv .mv-aj-of input{color-scheme:dark}#mv .mv-aj-b .mv-aj-eg{background:#e8a33d;color:#141e2c}#mv .mv-aj-ob{display:inline-flex;align-items:center;justify-content:center;height:42px;border-radius:12px;padding:0 14px;background:#e8a33d;color:#141e2c;font-weight:700;font-size:15px;cursor:pointer}`;
    document.head.appendChild(st);
    mv = document.createElement("div"); mv.id = "mv";
    mv.innerHTML = `<button class="mv-b mv-izq" type="button" aria-label="Pantalla anterior">◀</button>
      <button class="mv-b mv-der" type="button" aria-label="Pantalla siguiente">▶</button>
      <button class="mv-c" type="button" aria-label="Pantalla completa">⛶</button>
      <button class="mv-a" type="button" aria-label="Ajustes de este dispositivo: tema y pestañas">⚙</button>
      <div class="mv-aj" hidden role="dialog" aria-modal="true" aria-label="Ajustes de este dispositivo"><div class="mv-aj-c"></div></div>
      <div class="mv-gira" hidden>Gira el móvil para verla más grande · con dos dedos se amplía</div>
      <div class="mv-aviso">${NUBE ? "Cargando…" : "Conectando con la tele…"}</div>`;
    document.documentElement.appendChild(mv);   // fuera del body (que va escalado): los botones, a su tamaño
    if (SALVA) { mv.classList.add("salva"); document.documentElement.classList.add("salva"); }
    mv.querySelector(".mv-izq").addEventListener("click", () => mover(-1));
    mv.querySelector(".mv-der").addEventListener("click", () => mover(1));
    const fs = mv.querySelector(".mv-c"), de = document.documentElement;
    if (!(de.requestFullscreen || de.webkitRequestFullscreen)) fs.remove();
    else fs.addEventListener("click", () => {
      try { if (document.fullscreenElement || document.webkitFullscreenElement) (document.exitFullscreen || document.webkitExitFullscreen).call(document);
            else (de.requestFullscreen || de.webkitRequestFullscreen).call(de); } catch (e) {}
    });
    mv.querySelector(".mv-a").addEventListener("click", () => ajustes(true));
    mv.querySelector(".mv-aj").addEventListener("click", e => { if (e.target.classList.contains("mv-aj")) ajustes(false); });
    if (NUBE && !SALVA) instalable();
    // 4.50: en vertical, ⛶ solo arriba del todo (al bajar taparía lo de la esquina)
    addEventListener("scroll", () => mv.classList.toggle("bajada", scrollY > 40), {passive: true});
    if (window.escalar) escalar();
  }
  /* dónde va cada cosa: con hueco a los lados (móvil en horizontal), a los lados; en vertical, debajo de la página; si no, encima */
  window.colocarMovil = function (w, h, s, W, H, vertical) {
    if (!mv) return;
    tema();
    const pw = (W || 1920) * s, ph = (H || 1080) * s, x = (w - pw) / 2, y = (h - ph) / 2;
    const pon = (sel, l, t, an, al) => { const e = mv.querySelector(sel); if (e) Object.assign(e.style, {left: l + "px", top: t + "px", width: an + "px", height: al + "px"}); };
    const gira = mv.querySelector(".mv-gira");
    mv.classList.remove("lado", "abajo", "encima", "vertical");
    if (vertical) {   // 4.50: la página, una tarjeta debajo de otra: se cambia con las pestañas de abajo o deslizando; ⛶ arriba a la derecha
      mv.classList.add("vertical"); gira.hidden = true;
      pon(".mv-c", w - 52, 10, 42, 38); pon(".mv-a", w - (mv.querySelector(".mv-c") ? 100 : 52), 10, 42, 38);
    } else if (h - ph >= 150) {   // en vertical: debajo
      mv.classList.add("abajo");
      const t = y + ph + 14, al = 56, g = 10, b = (w - 24 - g) / 2;
      pon(".mv-izq", 12, t, b, al); pon(".mv-der", w - 12 - b, t, b, al);
      pon(".mv-c", w / 2 - 28, t + al + 12, 56, 44); pon(".mv-a", w / 2 + 36, t + al + 12, 56, 44);
      gira.hidden = false; gira.style.top = (t + al + (mv.querySelector(".mv-c") ? 68 : 14)) + "px";
    } else if (x >= 52) {   // en horizontal, con hueco a los lados
      mv.classList.add("lado");
      const an = Math.min(x - 10, 84);
      pon(".mv-izq", (x - an) / 2, h / 2 - 60, an, 120); pon(".mv-der", w - x + (x - an) / 2, h / 2 - 60, an, 120);
      pon(".mv-c", w - x + (x - an) / 2, 12, an, 52); pon(".mv-a", w - x + (x - an) / 2, 72, an, 52);
      gira.hidden = true;
    } else {   // sin hueco: encima, en los bordes
      mv.classList.add("encima");
      pon(".mv-izq", 6, h / 2 - 50, 48, 100); pon(".mv-der", w - 54, h / 2 - 50, 48, 100);
      pon(".mv-c", w - 54, h - 52, 48, 44); pon(".mv-a", w - 54, h - 104, 48, 44);
      gira.hidden = true;
    }
  };

  /* ---------- 4.51 (15 dic 2026, lo pidió Isa: «tema claro u oscuro a mano y elegir qué pestañas salen y en qué orden; cada móvil lo
     recuerda»): ⚙ abre los ajustes de este dispositivo; se guardan en su navegador (PROPIOS), encima de los de la tele, y no la cambian ---------- */
  function guardarPropios() {
    try { localStorage.setItem(PROPIOS, JSON.stringify({orden: AJ.orden, ocultas: AJ.ocultas, ordenV: AJ.ordenV, tema: AJ.tema, entrenos: AJ.entrenos || ""})); } catch (e) {}
    if (window.pintar && typeof E !== "undefined" && E) pintar();
  }
  function ajustes(abrir) {
    const caja = mv.querySelector(".mv-aj");
    if (!abrir) { caja.hidden = true; return; }
    if (!window.app || typeof AJ === "undefined") return;
    app.tecla();
    const hay = (() => { try { return paginasHay(); } catch (e) { return []; } })(), orden = ordenPantallas();
    const tema = [[null, "Automático"], ["claro", "Claro"], ["oscuro", "Oscuro"]].map(([v, n]) => `<button type="button" data-tema="${v || ""}" aria-pressed="${AJ.tema === v}">${n}</button>`).join("");
    const filas = orden.filter(p => TITULOS[p]).map((p, i) => `<li class="${hay.includes(p) ? "" : "no"}"><label><input type="checkbox" data-p="${p}"${AJ.ocultas.includes(p) ? "" : " checked"}>
      <span>${TITULOS[p]}${hay.includes(p) ? "" : " <small>(ahora sin datos)</small>"}</span></label>
      <button type="button" data-sube="${i}" aria-label="Subir ${TITULOS[p]}"${i ? "" : " disabled"}>▲</button><button type="button" data-baja="${i}" aria-label="Bajar ${TITULOS[p]}">▼</button></li>`).join("");
    caja.firstElementChild.innerHTML = `<h2>Ajustes de este dispositivo</h2><p>Se guardan solo aquí: la tele no cambia.</p>
      <h3>Tema</h3><div class="mv-aj-t">${tema}</div><h3>Pestañas y su orden</h3><ul class="mv-aj-l">${filas}</ul>${seccionEntrenos()}${NUBE ? "" : seccionOposicion() + seccionNotas() + seccionGithub()}
      <div class="mv-aj-b"><button type="button" class="vuelve">Como la tele</button><button type="button" class="si">Listo</button></div>`;
    caja.hidden = false;
    const c = caja.firstElementChild;
    c.querySelectorAll("[data-tema]").forEach(b => b.onclick = () => { AJ.tema = b.dataset.tema || null; guardarPropios(); ajustes(true); });
    c.querySelectorAll("input[data-p]").forEach(x => x.onchange = () => {
      AJ.ocultas = x.checked ? AJ.ocultas.filter(p => p !== x.dataset.p) : AJ.ocultas.concat(x.dataset.p); guardarPropios(); });
    const mueve = (i, d) => { const o = ordenPantallas().filter(p => TITULOS[p]), j = i + d; if (j < 0 || j >= o.length) return;
      [o[i], o[j]] = [o[j], o[i]]; AJ.orden = o; AJ.ordenV = ORDEN_V; guardarPropios(); ajustes(true); };
    c.querySelectorAll("[data-sube]").forEach(b => b.onclick = () => mueve(+b.dataset.sube, -1));
    c.querySelectorAll("[data-baja]").forEach(b => b.onclick = () => mueve(+b.dataset.baja, 1));
    c.querySelector(".vuelve").onclick = () => { try { localStorage.removeItem(PROPIOS); } catch (e) {} AJ = leerAjustes(); if (window.pintar) pintar(); ajustes(true); };
    c.querySelector(".si").onclick = () => ajustes(false);
    // 4.56: las notas para la tele (POST «nota» y «nota-fuera»: contesta con las que quedan)
    const notas = async (ruta, cuerpo) => {
      const m = c.querySelector(".mv-aj-nm");
      try {
        const r = await fetch(ruta, {method: "POST", headers: {"Content-Type": "text/plain;charset=utf-8"}, body: cuerpo, cache: "no-store"});
        if (!r.ok) { m.textContent = await r.text(); return; }
        const l = await r.json();
        for (const o of [typeof EB !== "undefined" ? EB : null, typeof E !== "undefined" ? E : null]) if (o) { if (l.length) o.notas = l; else delete o.notas; }
        if (window.pintar) pintar();
        ajustes(true);
      } catch (e) { m.textContent = "No se ha podido hablar con la tele (¿en la wifi de casa?)"; }
    };
    const nf = c.querySelector(".mv-aj-nf");
    if (nf) nf.onsubmit = ev => { ev.preventDefault(); const v = nf.querySelector("input").value.trim(); if (v) notas("nota", v); };
    c.querySelectorAll("[data-nota]").forEach(b => b.onclick = () => notas("nota-fuera", b.dataset.nota));
    // 4.59: los días de entreno (en casa van a la tele, POST «remo»; en internet se quedan en este navegador)
    const eg = c.querySelector(".mv-aj-eg");
    if (eg) eg.onclick = async () => {
      const m = c.querySelector(".mv-aj-em"), v = [...c.querySelectorAll("input[data-ed]")].filter(x => x.checked).map(x => `${x.dataset.ed}@${c.querySelector(`input[data-eh="${x.dataset.ed}"]`).value || "19:00"}`).join(",");
      if (NUBE) { AJ.entrenos = v; guardarPropios(); m.textContent = v ? "Guardados en este navegador" : "Quitados"; return; }
      try {
        const r = await fetch("remo", {method: "POST", headers: {"Content-Type": "text/plain;charset=utf-8"}, body: v, cache: "no-store"});
        if (!r.ok) { m.textContent = await r.text(); return; }
        const j = await r.json();
        for (const o of [typeof EB !== "undefined" ? EB : null, typeof E !== "undefined" ? E : null]) if (o) { if ((j.entrenos || []).length) o.remo = j; else delete o.remo; }
        if (window.pintar) pintar();
        m.textContent = v ? "Guardados en la tele" : "Quitados de la tele";
      } catch (e) { m.textContent = "No se ha podido hablar con la tele (¿en la wifi de casa?)"; }
    };
    // 4.59: la oposición (POST «oposicion-fecha», «oposicion» con el fichero del banco y «oposicion-fuera»): todo se queda en la tele
    const om = c.querySelector(".mv-aj-om");
    const opo = async (ruta, cuerpo) => {
      om.textContent = "Mandando a la tele…";
      try {
        const r = await fetch(ruta, {method: "POST", headers: {"Content-Type": "text/plain;charset=utf-8"}, body: cuerpo, cache: "no-store"});
        om.textContent = r.status === 413 ? "El fichero es demasiado grande (3 MB como mucho)" : await r.text();
        if (r.ok) pedirDatos(1200);
      } catch (e) { om.textContent = "No se ha podido hablar con la tele (¿en la wifi de casa?)"; }
    };
    const of = c.querySelector(".mv-aj-of");
    if (of) of.onsubmit = ev => { ev.preventDefault(); opo("oposicion-fecha", of.querySelector("input").value); };
    const ob = c.querySelector(".mv-aj-ob input");
    if (ob) ob.onchange = async () => {
      const f = ob.files && ob.files[0];
      if (!f) return;
      if (f.size > 3e6) { om.textContent = "El fichero es demasiado grande (3 MB como mucho)"; return; }
      const b = await f.arrayBuffer();
      let t; try { t = new TextDecoder("utf-8", {fatal: true}).decode(b); } catch (e) { t = new TextDecoder("windows-1252").decode(b); }   // los ficheros de Windows sin UTF-8
      ob.value = "";
      opo("oposicion", t);
    };
    const oq = c.querySelector(".mv-aj-oq");
    if (oq) oq.onclick = () => { if (oq.dataset.seguro) opo("oposicion-fuera", ""); else { oq.dataset.seguro = "1"; oq.textContent = "¿Seguro? Pulsa otra vez"; } };
    const g = c.querySelector(".mv-aj-g");
    if (g) g.onsubmit = async ev => {
      ev.preventDefault();
      const x = g.querySelector("input"), m = c.querySelector(".mv-aj-gm"), v = x.value.replace(/\s+/g, "");
      if (!v) return;
      m.textContent = "Guardando en la tele…";
      try {
        const r = await fetch("github", {method: "POST", headers: {"Content-Type": "text/plain;charset=utf-8"}, body: v, cache: "no-store"});
        m.textContent = await r.text();
        if (r.ok) x.value = "";
      } catch (e) { m.textContent = "No se ha podido hablar con la tele (¿en la wifi de casa?)"; }
    };
  }
  /* 4.54: solo en la página de la tele (la wifi de casa, nunca en internet): pegar el código de GitHub para que la tele tenga al día la
     página de internet (Despertar.kt). Va a la tele (POST «github», cifrado allí) y nunca se guarda en el móvil ni vuelve a salir */
  /* 4.56 (lo pidió Isa el 22 dic 2026: «notas en la tele desde el móvil»): solo en la página de la tele (la wifi de casa). Las notas se
     guardan en la tele (Notas.kt: cinco como mucho, 7 días) y salen en «Tu día» y en «Buenos días»; nunca van a internet */
  function seccionNotas() {
    const N = (typeof E !== "undefined" && E && E.notas) || [];
    return `<h3>Notas para la tele</h3><p>Salen en «Tu día» y en «Buenos días» durante 7 días. Se quedan en la tele.</p>
      ${N.length ? `<ul class="mv-aj-l mv-aj-n">${N.map(n => `<li><label><span>${esc(n.texto)}</span></label><button type="button" data-nota="${esc(n.id)}" aria-label="Quitar la nota">✕</button></li>`).join("")}</ul>` : ""}
      <form class="mv-aj-nf" autocomplete="off"><input type="text" maxlength="140" placeholder="Escribe una nota…" aria-label="Nota nueva"><button type="submit">Poner</button></form>
      <p class="mv-aj-nm" aria-live="polite"></p>`;
  }
  /* 4.59 (lo pidió Isa el 23 dic 2026: «semáforo para tus días de entreno, que eliges en ⚙»): los días y la hora del entreno de remo */
  function seccionEntrenos() {
    if (typeof entrenos === "undefined") return "";
    const L = entrenos(), de = d => (L.find(e => e.d === d) || {}).h || "";
    return `<h3>Días de entreno (remo)</h3><p>Marca tus días y la hora: «Tu día» y «Buenos días» dicen cómo vienen el viento, la lluvia y el mar.
      ${NUBE ? "Se guardan solo en este navegador." : "Se guardan en la tele; nunca van a internet."}</p>
      <ul class="mv-aj-l mv-aj-e">${DIAS_ENTRENO.map((n, k) => `<li><label><input type="checkbox" data-ed="${k + 1}"${de(k + 1) ? " checked" : ""}><span>${n[0].toUpperCase() + n.slice(1)}</span></label>
        <input type="time" data-eh="${k + 1}" value="${de(k + 1) || "19:00"}" aria-label="Hora del ${n}"></li>`).join("")}</ul>
      <div class="mv-aj-b"><button type="button" class="mv-aj-eg">Guardar los entrenos</button></div><p class="mv-aj-em" aria-live="polite"></p>`;
  }
  /* 4.59 (lo pidió Isa: «cuenta atrás y pregunta del día de tu banco»): solo en la página de la tele (la wifi de casa). La fecha del examen
     y el banco de preguntas van a la tele (Oposicion.kt) y se quedan en ella; nunca van a internet ni se guardan en el móvil */
  function seccionOposicion() {
    const O = (typeof E !== "undefined" && E && E.oposicion) || {};
    return `<h3>Tu oposición</h3><p>La fecha del examen y tu banco de preguntas (un fichero Aiken o JSON): la tele enseña la cuenta atrás y una pregunta cada día.
      Se quedan en la tele; nunca van a internet.${O.total ? ` Ahora hay ${O.total} preguntas.` : ""}</p>
      <form class="mv-aj-of" autocomplete="off"><input type="date" value="${O.fecha || ""}" aria-label="Fecha del examen"><button type="submit">Guardar la fecha</button></form>
      <div class="mv-aj-b"><label class="mv-aj-ob">Subir el banco<input type="file" accept=".txt,.aiken,.json,text/plain,application/json" hidden></label><button type="button" class="mv-aj-oq">Quitar todo</button></div>
      <p class="mv-aj-om" aria-live="polite"></p>`;
  }
  function seccionGithub() {
    let est = ""; try { est = Android.githubEstado ? Android.githubEstado() : ""; } catch (e) {}
    return `<h3>Página de internet al día</h3><p>Pega tu código de GitHub (github_pat_…, solo tiempo-datos y el permiso «Actions»): la tele pedirá a
      GitHub que la ponga al día cada media hora mientras esté encendida.${est ? ` Ahora: ${est}.` : ""}</p>
      <form class="mv-aj-g" autocomplete="off"><input type="password" inputmode="text" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="github_pat_…" aria-label="Código de GitHub"><button type="submit">Guardar</button></form>
      <p class="mv-aj-gm" aria-live="polite"></p>`;
  }

  /* ---------- 4.51 (lo pidió Isa: «instalarla como una app: con su icono, a pantalla completa y con los últimos datos aunque no haya
     conexión»): en internet (https), el manifiesto, el icono y el service worker (sw.js: la página y el último datos.json, sin conexión).
     La de la tele (http en casa) no puede: los navegadores solo lo dejan con https ---------- */
  function instalable() {
    const pon = (tag, at) => { const e = document.createElement(tag); Object.entries(at).forEach(([k, v]) => e.setAttribute(k, v)); document.head.appendChild(e); };
    pon("link", {rel: "manifest", href: "manifest.webmanifest"});
    pon("link", {rel: "apple-touch-icon", href: "icono-192.png"});
    pon("meta", {name: "theme-color", content: "#0f1a2a"});
    pon("meta", {name: "apple-mobile-web-app-capable", content: "yes"});
    if ("serviceWorker" in navigator && window.isSecureContext) navigator.serviceWorker.register("sw.js").catch(() => {});
  }

  /* ---------- 4.51 (lo pidió Isa: «botón de compartir en cada tarjeta: la manda como imagen por WhatsApp o por correo»): la tarjeta, como
     imagen (html-to-image, de cdnjs: lo dibuja el propio navegador, solo al usarlo); se comparte con lo que tenga el móvil o, si no se puede, se descarga ---------- */
  let h2i = null;
  const cargarH2i = () => h2i || (h2i = new Promise((ok, mal) => {
    const sc = document.createElement("script");
    sc.src = "https://cdnjs.cloudflare.com/ajax/libs/html-to-image/1.11.11/html-to-image.min.js";
    sc.onload = () => ok(window.htmlToImage); sc.onerror = () => { h2i = null; mal(new Error("sin conexión")); };
    document.head.appendChild(sc);
  }));
  const tituloDe = t => { const k = t.querySelector(".k"); return (k ? [...k.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join(" ") : "").replace(/\s+/g, " ").trim() || "Tiempo y Radar"; };
  window.compartirTarjeta = async function (t) {
    if (!t) return;
    if (window.app) app.tecla();
    const titulo = tituloDe(t), lugar = (typeof E !== "undefined" && E && E.lugar && E.lugar.nombre) || "";
    try {
      aviso("Preparando la imagen…");
      const h = await cargarH2i();
      const fondo = getComputedStyle(document.body).getPropertyValue("--bg").trim() || "#0f1a2a";
      // la tarjeta entera (también lo que se desplaza a lo ancho), sin el botón ni el sitio de debajo, y sin animaciones
      const an = Math.max(t.scrollWidth, t.clientWidth), al = t.scrollHeight - 48;
      // una foto que no se puede copiar (de otro sitio, o que no está), en blanco: no impide la imagen de lo demás
      const lienzo = await h.toCanvas(t, {backgroundColor: fondo, pixelRatio: Math.min(2, 1600 / an), width: an, height: al, cacheBust: false,
        imagePlaceholder: "data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7",
        filter: e => !(e.classList && e.classList.contains("compartir")),
        style: {overflow: "visible", width: an + "px", height: al + "px", paddingBottom: "40px", margin: "0", animation: "none", transition: "none", zoom: "1"}});
      const blob = await new Promise(ok => lienzo.toBlob(ok, "image/png"));
      const nombre = `${lugar} ${titulo}`.trim().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^\w]+/g, "-").replace(/^-|-$/g, "").toLowerCase().slice(0, 60) + ".png";
      const f = new File([blob], nombre, {type: "image/png"});
      aviso(null);
      if (navigator.canShare && navigator.canShare({files: [f]})) await navigator.share({files: [f], title: titulo, text: `${titulo}${lugar ? " · " + lugar : ""}${NUBE ? " · " + location.href.split(/[?#]/)[0] : ""}`});
      else { const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = nombre; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 10000); }
      window.ultimaCompartida = {nombre, ancho: lienzo.width, alto: lienzo.height};   // para las pruebas
    } catch (e) {
      if (e && e.name === "AbortError") { aviso(null); return; }
      aviso("No se ha podido preparar la imagen" + (e && e.message === "sin conexión" ? " (sin conexión)" : "")); setTimeout(() => aviso(null), 3000);
    }
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", crear); else crear();
})();
