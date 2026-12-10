/*
 * Offline tananyag – service worker.
 *
 * Serves every page and file from the device's storage once it has been
 * downloaded (see offline/offline-sync.js), so lessons open without internet.
 * Files not stored yet are fetched from the network as usual.
 */
const META_CACHE = "tananyag-meta-v1";
const BLOB_CACHE = "tananyag-blobs-v1";
const EXT_CACHE = "tananyag-external-v1";
const SCOPE = new URL(self.registration.scope);
const MANIFEST_KEY = new URL("__offline/manifest", SCOPE).href;
const EXTERNAL_HOSTS = ["cdn.jsdelivr.net", "fonts.googleapis.com", "fonts.gstatic.com"];

let fileMap = null; // NFC path -> blob sha

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (event) => event.waitUntil(self.clients.claim()));

self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "manifest-updated") fileMap = null;
});

async function getFileMap() {
  if (fileMap) return fileMap;
  const res = await (await caches.open(META_CACHE)).match(MANIFEST_KEY);
  const map = new Map();
  if (res) {
    const manifest = await res.json();
    for (const [path, sha] of manifest.files) map.set(path, sha);
  }
  fileMap = map;
  return map;
}

function blobKey(sha) {
  return new URL("__offline/blob/" + sha, SCOPE).href;
}

function relativePath(url) {
  let path = url.pathname;
  // Root-relative links such as "/favicon.png" when the site lives in a sub-folder.
  path = path.startsWith(SCOPE.pathname) ? path.slice(SCOPE.pathname.length) : path.slice(1);
  try {
    path = decodeURIComponent(path);
  } catch (e) {
    /* keep as is */
  }
  return path.normalize("NFC");
}

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);

  if (url.origin === SCOPE.origin) {
    // Downloads made by the updater, the file list and the worker itself always use the network.
    if (url.searchParams.has("__sync") || url.pathname.endsWith("/sw.js")) return;
    if (url.pathname.endsWith("/offline-manifest.json")) return;
    event.respondWith(serveLocal(req, url));
  } else if (EXTERNAL_HOSTS.includes(url.hostname)) {
    event.respondWith(serveExternal(req));
  }
});

async function serveLocal(req, url) {
  const map = await getFileMap();
  let path = relativePath(url);

  if (map.size) {
    if (path === "" || path.endsWith("/")) path += "index.html";
    let sha = map.get(path);
    if (!sha && map.has(path + "/index.html") && req.mode === "navigate") {
      return Response.redirect(url.href.replace(/(\?|#|$)/, "/$1"), 302);
    }
    if (sha) {
      const hit = await (await caches.open(BLOB_CACHE)).match(blobKey(sha));
      if (hit) return hit;
    }
  }

  try {
    return await fetch(req);
  } catch (err) {
    if (req.mode === "navigate") return offlinePage(path);
    return new Response("", { status: 504, statusText: "Offline" });
  }
}

async function serveExternal(req) {
  const cache = await caches.open(EXT_CACHE);
  const hit = await cache.match(req.url);
  if (hit) return hit;
  try {
    const res = await fetch(req);
    if (res.ok || res.type === "opaque") cache.put(req.url, res.clone());
    return res;
  } catch (err) {
    return new Response("", { status: 504, statusText: "Offline" });
  }
}

function offlinePage(path) {
  const safe = String(path).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const home = SCOPE.href;
  const html = `<!doctype html><html lang="hu"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Nincs internet</title>
<style>body{font-family:-apple-system,system-ui,sans-serif;max-width:34rem;margin:3rem auto;padding:0 1.25rem;color:#1d2a2b;line-height:1.5}
a{display:inline-block;margin-top:1rem;padding:.7rem 1.2rem;border-radius:.5rem;background:#006b70;color:#fff;text-decoration:none}
code{word-break:break-all}</style></head><body>
<h1>Ez a fájl nincs letöltve</h1>
<p>Nincs internetkapcsolat, és ez a fájl nem szerepel az offline tárolt tananyagban:</p>
<p><code>${safe}</code></p>
<p>A ZIP-csomagok és a külső weboldalak csak interneten érhetők el.</p>
<a href="${home}">Vissza a kezdőlapra</a>
</body></html>`;
  return new Response(html, { status: 503, headers: { "Content-Type": "text/html; charset=utf-8" } });
}
