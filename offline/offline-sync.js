/*
 * Offline tananyag – letöltés és frissítés.
 *
 * Downloads the files listed in offline-manifest.json into the device's
 * storage (Cache API) and keeps them up to date: only new or changed files
 * are downloaded. sw.js then serves them without internet.
 *
 * Once offline mode is switched on (offline.html), the material is checked for
 * updates automatically whenever the app is opened with internet and the last
 * check is older than AUTO_SYNC_HOURS.
 */
(function () {
  "use strict";

  const META_CACHE = "tananyag-meta-v1";
  const BLOB_CACHE = "tananyag-blobs-v1";
  const EXT_CACHE = "tananyag-external-v1";
  const AUTO_SYNC_HOURS = 6;
  const PARALLEL = 4;
  const RETRIES = 4; // attempts per file, for flaky school wifi / VPN relays
  const FILE_TIMEOUT_MS = 60000;
  const STALE_WAIT_MS = 35000; // the server re-checks its files every 30 s (docker-compose.yml)
  const LS_ENABLED = "tananyag-offline-enabled";
  const LS_STATE = "tananyag-offline-state";

  const BASE = new URL("../", document.currentScript.src); // site root
  const MANIFEST_KEY = new URL("__offline/manifest", BASE).href;
  const supported = "serviceWorker" in navigator && "caches" in window;

  const listeners = new Set();
  let running = null;
  let progress = null; // {done, total, doneBytes, totalBytes, phase}

  const blobKey = (sha) => new URL("__offline/blob/" + sha, BASE).href;
  const encodePath = (p) => p.split("/").map(encodeURIComponent).join("/");

  function readState() {
    try {
      return JSON.parse(localStorage.getItem(LS_STATE)) || {};
    } catch (e) {
      return {};
    }
  }
  function writeState(state) {
    localStorage.setItem(LS_STATE, JSON.stringify(state));
  }
  function emit() {
    listeners.forEach((fn) => {
      try {
        fn(api.snapshot());
      } catch (e) {
        console.error(e);
      }
    });
  }

  async function gitBlobSha(buf) {
    const header = new TextEncoder().encode("blob " + buf.byteLength + "\0");
    const all = new Uint8Array(header.length + buf.byteLength);
    all.set(header);
    all.set(new Uint8Array(buf), header.length);
    const digest = await crypto.subtle.digest("SHA-1", all);
    return Array.from(new Uint8Array(digest), (b) => b.toString(16).padStart(2, "0")).join("");
  }

  async function fetchWithTimeout(url, ms) {
    const ctrl = new AbortController();
    const timer = setTimeout(() => ctrl.abort(), ms);
    try {
      const res = await fetch(url, { cache: "no-store", signal: ctrl.signal });
      const buf = await res.arrayBuffer(); // the body must arrive within the time limit too
      return new Response(buf, { status: res.status, headers: res.headers });
    } finally {
      clearTimeout(timer);
    }
  }

  async function registerWorker() {
    if (!supported) return null;
    try {
      return await navigator.serviceWorker.register(new URL("sw.js", BASE).href, { scope: BASE.pathname });
    } catch (e) {
      console.warn("Service worker nem regisztrálható:", e);
      return null;
    }
  }

  async function tellWorker() {
    const reg = await navigator.serviceWorker.getRegistration(BASE.pathname);
    [reg && reg.active, navigator.serviceWorker.controller].forEach((w) => {
      if (w) w.postMessage({ type: "manifest-updated" });
    });
  }

  async function storedManifest() {
    const res = await (await caches.open(META_CACHE)).match(MANIFEST_KEY);
    return res ? res.json() : null;
  }

  async function downloadExternal(urls) {
    const cache = await caches.open(EXT_CACHE);
    const fonts = [];
    for (const url of urls) {
      try {
        const res = await fetch(url, { mode: "cors", cache: "no-cache" });
        if (!res.ok) continue;
        const text = await res.clone().text();
        await cache.put(url, res);
        // Font files referenced by a stylesheet (e.g. Google Fonts).
        for (const m of text.matchAll(/url\((['"]?)(https:\/\/fonts\.gstatic\.com\/[^'")]+)\1\)/g)) fonts.push(m[2]);
      } catch (e) {
        console.warn("Külső fájl nem tölthető le:", url, e);
      }
    }
    for (const url of fonts) {
      try {
        if (await cache.match(url)) continue;
        const res = await fetch(url, { mode: "cors" });
        if (res.ok) await cache.put(url, res);
      } catch (e) {
        /* the page still works with a fallback font */
      }
    }
  }

  // round 2 runs when files on the server were newer than its file list (it was being updated).
  async function runSync(round = 1, downloadedBefore = 0) {
    progress = { phase: "Fájllista lekérése…", done: 0, total: 0, doneBytes: 0, totalBytes: 0 };
    emit();
    await registerWorker();

    const res = await fetch(new URL("offline-manifest.json?__sync=" + Date.now(), BASE), { cache: "no-store" });
    if (!res.ok) throw new Error("A fájllista nem érhető el (" + res.status + ").");
    const manifest = await res.json();
    const old = await storedManifest();
    const oldShaByPath = new Map(old ? old.files.map(([p, s]) => [p, s]) : []);

    const blobs = await caches.open(BLOB_CACHE);
    const have = new Set((await blobs.keys()).map((r) => r.url));
    const needed = new Map(); // sha -> [path, size]
    for (const [path, sha, size] of manifest.files) {
      if (!have.has(blobKey(sha)) && !needed.has(sha)) needed.set(sha, [path, size]);
    }

    const queue = Array.from(needed.entries());
    progress = {
      phase: queue.length ? "Letöltés…" : "Minden fájl naprakész.",
      done: 0,
      total: queue.length,
      doneBytes: 0,
      totalBytes: queue.reduce((s, [, [, size]]) => s + size, 0),
    };
    emit();

    const failed = new Set(); // sha
    const stale = new Set(); // sha: the file on the server is already newer than the file list
    class StaleError extends Error {}
    async function worker() {
      while (queue.length) {
        const [sha, [path, size]] = queue.shift();
        for (let attempt = 1; ; attempt++) {
          try {
            const r = await fetchWithTimeout(new URL(encodePath(path) + "?__sync=" + sha, BASE), FILE_TIMEOUT_MS);
            if (!r.ok) throw new Error("HTTP " + r.status);
            const buf = await r.arrayBuffer();
            if ((await gitBlobSha(buf)) !== sha) throw new StaleError("a szerveren épp frissül");
            const type = r.headers.get("Content-Type") || "application/octet-stream";
            await blobs.put(blobKey(sha), new Response(buf, { headers: { "Content-Type": type } }));
            break;
          } catch (e) {
            if (e instanceof StaleError) {
              stale.add(sha);
              failed.add(sha);
              break;
            }
            if (attempt < RETRIES && navigator.onLine) {
              await new Promise((res) => setTimeout(res, 1000 * attempt * attempt));
              continue;
            }
            console.warn("Nem sikerült letölteni:", path, e);
            failed.add(sha);
            break;
          }
        }
        progress.done += 1;
        progress.doneBytes += size;
        emit();
      }
    }
    await Promise.all(Array.from({ length: PARALLEL }, worker));

    progress.phase = "Külső stílusok…";
    emit();
    await downloadExternal(manifest.external || []);

    // Keep the previous version of a file whose new version could not be downloaded.
    const failedPaths = [];
    manifest.files = manifest.files.map(([path, sha, size]) => {
      if (!failed.has(sha)) return [path, sha, size];
      failedPaths.push(path);
      const prev = oldShaByPath.get(path);
      return prev && have.has(blobKey(prev)) ? [path, prev, size] : [path, sha, size];
    });

    const meta = await caches.open(META_CACHE);
    await meta.put(MANIFEST_KEY, new Response(JSON.stringify(manifest), { headers: { "Content-Type": "application/json" } }));
    await tellWorker();

    // Remove files no longer used by any page.
    const keep = new Set(manifest.files.map(([, sha]) => blobKey(sha)));
    for (const req of await blobs.keys()) if (!keep.has(req.url)) await blobs.delete(req);

    const downloaded = downloadedBefore + progress.total - failed.size;
    if (stale.size && round === 1) {
      // The server regenerates its file list within half a minute of a change: wait, then fetch the new list.
      progress = { phase: "A szerveren épp frissül a tananyag, újrapróbálás fél perc múlva…", done: 0, total: 0, doneBytes: 0, totalBytes: 0 };
      emit();
      await new Promise((res) => setTimeout(res, STALE_WAIT_MS));
      return runSync(2, downloaded);
    }

    const state = {
      lastSync: Date.now(),
      generated: manifest.generated,
      commit: manifest.commit,
      files: manifest.files.length,
      downloaded,
      failed: failedPaths,
      serverUpdating: stale.size > 0,
    };
    writeState(state);
    return state;
  }

  const api = {
    supported,

    isEnabled() {
      return localStorage.getItem(LS_ENABLED) === "1";
    },

    isRunning() {
      return !!running;
    },

    isStandalone() {
      return navigator.standalone === true || matchMedia("(display-mode: standalone)").matches;
    },

    isIOS() {
      return /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
    },

    snapshot() {
      return { enabled: api.isEnabled(), running: !!running, progress, state: readState(), online: navigator.onLine };
    },

    subscribe(fn) {
      listeners.add(fn);
      fn(api.snapshot());
      return () => listeners.delete(fn);
    },

    async enable() {
      localStorage.setItem(LS_ENABLED, "1");
      if (navigator.storage && navigator.storage.persist) {
        try {
          await navigator.storage.persist();
        } catch (e) {
          /* not supported */
        }
      }
      return api.sync();
    },

    async disable() {
      localStorage.removeItem(LS_ENABLED);
      localStorage.removeItem(LS_STATE);
      await Promise.all([META_CACHE, BLOB_CACHE, EXT_CACHE].map((c) => caches.delete(c)));
      await tellWorker();
      emit();
    },

    sync() {
      if (!supported) return Promise.reject(new Error("Ez a böngésző nem támogatja az offline módot."));
      if (running) return running;
      running = runSync()
        .then((state) => {
          progress = null;
          return state;
        })
        .catch((err) => {
          progress = { phase: "Hiba: " + err.message, error: true, done: 0, total: 0, doneBytes: 0, totalBytes: 0 };
          throw err;
        })
        .finally(() => {
          running = null;
          emit();
        });
      emit();
      return running;
    },

    async storageUsage() {
      if (!navigator.storage || !navigator.storage.estimate) return null;
      return navigator.storage.estimate();
    },

    formatBytes(n) {
      if (n == null) return "–";
      if (n < 1024 * 1024) return Math.max(1, Math.round(n / 1024)) + " KB";
      return (n / 1048576).toFixed(1).replace(".", ",") + " MB";
    },

    formatTime(ms) {
      if (!ms) return "még soha";
      const d = new Date(ms);
      const today = new Date();
      const time = d.toLocaleTimeString("hu-HU", { hour: "2-digit", minute: "2-digit" });
      if (d.toDateString() === today.toDateString()) return "ma " + time;
      return d.toLocaleDateString("hu-HU", { month: "long", day: "numeric" }) + " " + time;
    },
  };

  function autoSync() {
    if (!supported || !api.isEnabled() || running || !navigator.onLine) return;
    const last = readState().lastSync || 0;
    if (Date.now() - last < AUTO_SYNC_HOURS * 3600 * 1000) return;
    api.sync().catch((e) => console.warn("Automatikus frissítés sikertelen:", e));
  }

  // Small status line in any element marked with data-offline-status.
  function renderBadges() {
    const els = document.querySelectorAll("[data-offline-status]");
    if (!els.length) return;
    const link = new URL("offline.html", BASE).href;
    api.subscribe((s) => {
      let text;
      if (!supported) text = "Offline mód ebben a böngészőben nem érhető el.";
      else if (s.running && s.progress) {
        const p = s.progress;
        text = p.total ? `Frissítés: ${p.done}/${p.total} fájl…` : p.phase;
      } else if (s.progress && s.progress.error) text = "Offline frissítés sikertelen – a korábbi változat elérhető.";
      else if (!s.enabled) text = "Offline használat beállítása (iPhone, iPad)";
      else text = "Offline tananyag frissítve: " + api.formatTime(s.state.lastSync) + (s.online ? "" : " · nincs internet");
      els.forEach((el) => {
        // A button-like link keeps its title and shows the status in its second line.
        const statusLine = el.querySelector(".offline-button-status");
        if (statusLine) {
          statusLine.textContent = text.replace(/^Offline tananyag frissítve: /, "Frissítve: ");
          return;
        }
        el.innerHTML = "";
        const a = document.createElement("a");
        a.href = link;
        a.textContent = text;
        el.appendChild(a);
      });
    });
  }

  window.TananyagOffline = api;

  if (supported) {
    registerWorker();
    window.addEventListener("online", () => {
      emit();
      autoSync();
    });
    window.addEventListener("offline", emit);
    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "visible") autoSync();
    });
    autoSync();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", renderBadges);
  else renderBadges();
})();
