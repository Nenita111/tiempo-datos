/* 4.51 (15 dic 2026, lo pidió Isa: «instalarla como una app… con los últimos datos aunque no haya conexión»): el service worker de la
   página de internet (lo registra movil.js; solo con https). La página y sus ficheros: de la red y, si no hay, de lo guardado (y se guarda
   lo nuevo); datos.json: siempre de la red y, sin conexión, el último que llegó. Lo demás (fotos, mapas de otros sitios), como siempre. */
const CAJA = "tiempo-451";
const PAGINA = ["./", "index.html", "movil.js", "qrcode.js", "satellite.min.js", "mundo.js", "mapa.txt", "manifest.webmanifest", "icono-192.png", "icono-512.png"];

self.addEventListener("install", e => {
  e.waitUntil(caches.open(CAJA).then(c => c.addAll(PAGINA)).then(() => self.skipWaiting()));
});
self.addEventListener("activate", e => {
  e.waitUntil(caches.keys().then(L => Promise.all(L.filter(k => k !== CAJA).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener("fetch", e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin) return;
  const base = new URL("./", self.registration.scope).pathname, nombre = u.pathname.startsWith(base) ? u.pathname.slice(base.length) : null;
  const esPagina = r.mode === "navigate" || PAGINA.includes(nombre) || (nombre || "").startsWith("fuentes/");
  if (nombre !== "datos.json" && !esPagina) return;
  const clave = nombre === "datos.json" ? "datos.json" : r.mode === "navigate" ? "./" : r;
  e.respondWith(fetch(r).then(resp => {
    if (resp.ok) { const copia = resp.clone(); caches.open(CAJA).then(c => c.put(clave, copia)); }
    return resp;
  }).catch(() => caches.match(clave).then(g => g || Response.error())));
});
