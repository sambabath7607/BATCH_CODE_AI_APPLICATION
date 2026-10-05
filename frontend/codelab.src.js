// Éditeur de code de Batch Code IA : CodeMirror 6 + exécution dans le navigateur.
//
// Sécurité : le code de l'étudiant ne part jamais vers le serveur. Il tourne dans un
// <iframe sandbox="allow-scripts"> (origine opaque : pas de cookies, pas d'accès au site)
// qui lance lui-même un Web Worker. « Arrêter » détruit l'iframe, donc une boucle infinie
// ne peut pas figer la page.
import { basicSetup, EditorView } from "codemirror";
import { Compartment, EditorState } from "@codemirror/state";
import { keymap } from "@codemirror/view";
import { indentWithTab } from "@codemirror/commands";
import { python } from "@codemirror/lang-python";
import { javascript } from "@codemirror/lang-javascript";
import { html } from "@codemirror/lang-html";
import { css } from "@codemirror/lang-css";
import { sql } from "@codemirror/lang-sql";
import { oneDark } from "@codemirror/theme-one-dark";

const MAX_OUTPUT = 20000;
const RUN_TIMEOUT_MS = 10000;

/* ---------- code exécuté DANS le worker (sérialisé avec toString, donc autonome) ---------- */

function pythonWorker() {
  var pyodide = null;
  var boot = null;
  function cleanTraceback(message) {
    var i = message.indexOf('File "<exec>"');
    if (i === -1) return message;
    return "Traceback (most recent call last):\n  " + message.slice(i).replace(/^\s+/, "");
  }
  self.onmessage = async function (e) {
    var code = e.data.code;
    try {
      if (!pyodide) {
        self.postMessage({ t: "status", k: "loading_python" });
        if (!boot) {
          importScripts(e.data.base + "pyodide.js");
          boot = self.loadPyodide({ indexURL: e.data.base });
        }
        pyodide = await boot;
        await pyodide.runPythonAsync(
          "import builtins\n" +
            "def _input_indisponible(prompt=''):\n" +
            "    raise RuntimeError(\"input() n'est pas disponible ici : mettez la valeur directement dans le code.\")\n" +
            "builtins.input = _input_indisponible\n"
        );
      }
      pyodide.setStdout({ batched: function (s) { self.postMessage({ t: "out", v: s + "\n" }); } });
      pyodide.setStderr({ batched: function (s) { self.postMessage({ t: "err", v: s + "\n" }); } });
      self.postMessage({ t: "running" });
      var scope = pyodide.globals.get("dict")();
      await pyodide.runPythonAsync(code, { globals: scope });
      self.postMessage({ t: "done" });
    } catch (err) {
      self.postMessage({ t: "err", v: cleanTraceback(String((err && err.message) || err)) + "\n" });
      self.postMessage({ t: "done", error: true });
    }
  };
}

function javascriptWorker() {
  // pas de réseau depuis l'exercice
  self.fetch = undefined;
  self.XMLHttpRequest = undefined;
  self.WebSocket = undefined;
  self.importScripts = undefined;
  function fmt(v) {
    if (typeof v === "string") return v;
    try {
      return typeof v === "object" && v !== null ? JSON.stringify(v) : String(v);
    } catch (_) {
      return String(v);
    }
  }
  self.onmessage = async function (e) {
    var send = function (t) {
      return function () {
        self.postMessage({ t: t, v: Array.prototype.map.call(arguments, fmt).join(" ") + "\n" });
      };
    };
    var fakeConsole = { log: send("out"), info: send("out"), debug: send("out"), warn: send("err"), error: send("err") };
    try {
      self.postMessage({ t: "running" });
      var AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
      await new AsyncFunction("console", e.data.code)(fakeConsole);
      self.postMessage({ t: "done" });
    } catch (err) {
      self.postMessage({ t: "err", v: (err && err.name ? err.name + ": " : "") + ((err && err.message) || err) + "\n" });
      self.postMessage({ t: "done", error: true });
    }
  };
}

function sqlWorker() {
  var SQL = null;
  function table(result) {
    var lines = [result.columns.join(" | ")];
    result.values.forEach(function (row) {
      lines.push(row.map(function (v) { return v === null ? "NULL" : String(v); }).join(" | "));
    });
    return lines.join("\n");
  }
  self.onmessage = async function (e) {
    try {
      if (!SQL) {
        self.postMessage({ t: "status", k: "loading_sqlite" });
        importScripts(URL.createObjectURL(new Blob([e.data.sqlJs], { type: "text/javascript" })));
        SQL = await self.initSqlJs({ wasmBinary: e.data.wasm });
      }
      self.postMessage({ t: "running" });
      var db = new SQL.Database();
      try {
        if (e.data.context) db.exec(e.data.context);
        var results = db.exec(e.data.code);
        if (!results.length) self.postMessage({ t: "out", k: "query_ok" });
        else self.postMessage({ t: "out", v: results.map(table).join("\n\n") + "\n" });
      } finally {
        db.close();
      }
      self.postMessage({ t: "done" });
    } catch (err) {
      self.postMessage({ t: "err", v: "Erreur SQL : " + ((err && err.message) || err) + "\n" });
      self.postMessage({ t: "done", error: true });
    }
  };
}

/* ---------- code exécuté dans l'iframe sandbox : crée le worker et relaie les messages ---------- */

function frameMain() {
  var worker = null;
  window.addEventListener("message", function (e) {
    if (e.source !== parent) return;
    var d = e.data;
    if (!worker) {
      var blob = new Blob(["(" + d.workerSource + ")()"], { type: "text/javascript" });
      worker = new Worker(URL.createObjectURL(blob));
      worker.onmessage = function (m) { parent.postMessage(m.data, "*"); };
      worker.onerror = function (er) { parent.postMessage({ t: "err", v: (er.message || "Erreur") + "\n" }, "*"); parent.postMessage({ t: "done", error: true }, "*"); };
    }
    worker.postMessage(d);
  });
  parent.postMessage({ t: "ready" }, "*");
}

const FRAME_HTML = "<!doctype html><meta charset=utf-8><script>(" + frameMain.toString() + ")()<\/script>";

/* ---------------------------------------------------------------------- widget */

const LABELS = { python: "Python", javascript: "JavaScript", html: "HTML", css: "CSS", sql: "SQL (SQLite)" };
const WORKERS = { python: pythonWorker, javascript: javascriptWorker, sql: sqlWorker };
// Textes de l'interface : français par défaut ; le serveur fournit la traduction dans data-i18n.
const MSG = {
  editor_label: "Éditeur de code", truncated: "… (affichage tronqué)", error_stop: "Le programme s'est arrêté sur une erreur.",
  expected_ok: "Résultat attendu obtenu. Bravo !", expected_no: "Le résultat ne correspond pas encore à celui demandé.",
  done: "Terminé.", running: "Exécution…",
  timeout_out: "Le programme a été arrêté : plus de 10 secondes d'exécution. Boucle infinie ?",
  timeout_status: "Arrêté : l'exécution était trop longue.", preview_updated: "Aperçu mis à jour.",
  frame_title: "Exécution du code", preparing: "Préparation…",
  sqlite_fail: "Impossible de charger SQLite. Vérifiez votre connexion et réessayez.",
  stopped_out: "Exécution arrêtée.", stopped: "Exécution arrêtée.", refresh_preview: "Actualiser l'aperçu", run: "Exécuter",
  reset_done: "Code de départ rétabli.", ctx_css: "Page HTML à mettre en forme",
  ctx_sql: "Base de données de l'exercice (instructions de création)",
  loading_python: "Chargement de Python (première exécution, quelques secondes)…", loading_sqlite: "Chargement de SQLite…",
  query_ok: "Requête exécutée (rien à afficher).",
};
let I18N = {};
const M = (k) => I18N[k] || MSG[k] || k;
const CONTEXT_LABELS = { css: "ctx_css", sql: "ctx_sql" };
const CSP = "<meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; img-src data: https:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; font-src data:\">";

function isPreview(language) { return language === "html" || language === "css"; }

function previewDocument(language, code, context) {
  if (language === "css") return "<!doctype html>" + CSP + "<meta charset=\"utf-8\"><style>" + code.replace(/<\/style/gi, "<\\/style") + "</style>" + context;
  return "<!doctype html>" + CSP + code;
}

function langExtension(language) {
  switch (language) {
    case "javascript": return javascript();
    case "html": return html();
    case "css": return css();
    case "sql": return sql();
    default: return python();
  }
}

var sqlAssets = null;
function loadSqlAssets(base) {
  if (!sqlAssets) {
    sqlAssets = Promise.all([
      fetch(base + "sql-wasm.js").then(function (r) { if (!r.ok) throw new Error("sql-wasm.js"); return r.text(); }),
      fetch(base + "sql-wasm.wasm").then(function (r) { if (!r.ok) throw new Error("sql-wasm.wasm"); return r.arrayBuffer(); }),
    ]).catch(function (e) { sqlAssets = null; throw e; });
  }
  return sqlAssets;
}

function normalise(text) {
  return String(text || "")
    .replace(/\r\n/g, "\n")
    .split("\n")
    .map(function (l) { return l.replace(/\s+$/, ""); })
    .join("\n")
    .replace(/\n+$/, "");
}

function safeStorage() {
  try { return window.localStorage; } catch (_) { return null; }
}

function setup(root) {
  const q = (s) => root.querySelector(s);
  const host = q("[data-editor]");
  const out = q("[data-out]");
  const preview = q("[data-preview]");
  const status = q("[data-status]");
  const runBtn = q('[data-act="run"]');
  const stopBtn = q('[data-act="stop"]');
  const resetBtn = q('[data-act="reset"]');
  const select = q("[data-lang-select]");
  const starterEl = q("[data-starter]");
  const contextEl = q("[data-context]");
  const contextBox = q("[data-context-box]");
  try { I18N = JSON.parse(root.dataset.i18n || "{}"); } catch (e) { I18N = {}; }
  const pyodideBase = root.dataset.pyodide;
  const sqlBase = root.dataset.sqljs;
  const expected = root.dataset.expected || "";
  const storage = safeStorage();
  const samples = JSON.parse(root.dataset.samples || "{}");
  const contexts = JSON.parse(root.dataset.contexts || "{}");

  let language = (select ? select.value : root.dataset.language) || "python";
  let starter = starterEl ? starterEl.value : "";
  let context = contextEl ? contextEl.value : "";
  const langBox = new Compartment();
  const storeKey = () => (root.dataset.key ? "codelab:" + root.dataset.key + ":" + language : null);

  let saved = null;
  if (storage && storeKey()) { try { saved = storage.getItem(storeKey()); } catch (_) {} }

  let previewTimer = null;
  const view = new EditorView({
    parent: host,
    state: EditorState.create({
      doc: saved !== null ? saved : starter,
      extensions: [
        basicSetup,
        keymap.of([{ key: "Mod-Enter", run: () => { run(); return true; } }, indentWithTab]),
        langBox.of(langExtension(language)),
        oneDark,
        EditorView.contentAttributes.of({ "aria-label": M("editor_label") }),
        EditorView.updateListener.of((u) => {
          if (!u.docChanged) return;
          if (storage && storeKey()) { try { storage.setItem(storeKey(), u.state.doc.toString()); } catch (_) {} }
          if (isPreview(language)) { clearTimeout(previewTimer); previewTimer = setTimeout(renderPreview, 450); }
        }),
      ],
    }),
  });
  root.__codelabView = view;

  let frame = null;
  let ready = false;
  let pending = null;
  let timer = null;
  let buffer = "";
  let running = false;

  function setStatus(text, kind) {
    status.textContent = text || "";
    status.dataset.kind = kind || "";
  }

  function append(text, isErr) {
    buffer += text;
    if (buffer.length > MAX_OUTPUT) buffer = buffer.slice(0, MAX_OUTPUT) + "\n" + M("truncated");
    out.textContent = buffer;
    out.classList.toggle("has-error", out.classList.contains("has-error") || !!isErr);
    out.scrollTop = out.scrollHeight;
  }

  function killFrame() {
    if (frame) { frame.remove(); frame = null; }
    ready = false;
    clearTimeout(timer);
  }

  function finish(error) {
    running = false;
    clearTimeout(timer);
    runBtn.disabled = false;
    stopBtn.hidden = true;
    if (error) { setStatus(M("error_stop"), "error"); return; }
    if (expected) {
      if (normalise(buffer) === normalise(expected)) setStatus(M("expected_ok"), "ok");
      else setStatus(M("expected_no"), "warn");
    } else {
      setStatus(M("done"), "");
    }
  }

  function onMessage(e) {
    if (!frame || e.source !== frame.contentWindow) return;
    const d = e.data || {};
    if (d.t === "ready") {
      ready = true;
      if (pending) { frame.contentWindow.postMessage(pending, "*"); pending = null; }
    } else if (d.t === "status") setStatus(d.k ? M(d.k) : d.v, "");
    else if (d.t === "running") {
      setStatus(M("running"), "");
      clearTimeout(timer);
      timer = setTimeout(() => {
        killFrame();
        append("\n" + M("timeout_out") + "\n", true);
        finish(true);
        setStatus(M("timeout_status"), "error");
      }, RUN_TIMEOUT_MS);
    } else if (d.t === "out") append(d.k ? M(d.k) + "\n" : d.v, false);
    else if (d.t === "err") append(d.v, true);
    else if (d.t === "done") finish(!!d.error);
  }
  window.addEventListener("message", onMessage);

  function renderPreview() {
    preview.srcdoc = previewDocument(language, view.state.doc.toString(), context);
    setStatus(M("preview_updated"), "");
  }

  function send(message) {
    if (!frame || frame.dataset.lang !== language) {
      killFrame();
      frame = document.createElement("iframe");
      frame.setAttribute("sandbox", "allow-scripts");
      frame.setAttribute("title", M("frame_title"));
      frame.hidden = true;
      frame.dataset.lang = language;
      frame.srcdoc = FRAME_HTML;
      document.body.appendChild(frame);
      pending = message;
    } else if (ready) {
      frame.contentWindow.postMessage(message, "*");
    } else {
      pending = message;
    }
  }

  function run() {
    if (isPreview(language)) { renderPreview(); return; }
    if (running) return;
    running = true;
    buffer = "";
    out.textContent = "";
    out.classList.remove("has-error");
    runBtn.disabled = true;
    stopBtn.hidden = false;
    setStatus(M("preparing"), "");
    const message = { code: view.state.doc.toString(), base: pyodideBase, context: context, workerSource: WORKERS[language].toString() };
    if (language === "sql") {
      setStatus("Chargement de SQLite…", "");
      loadSqlAssets(sqlBase).then(
        (assets) => { if (!running) return; message.sqlJs = assets[0]; message.wasm = assets[1]; send(message); },
        () => { append(M("sqlite_fail") + "\n", true); finish(true); }
      );
    } else {
      send(message);
    }
  }

  function stop() {
    if (!running) return;
    killFrame();
    append("\n" + M("stopped_out") + "\n", true);
    finish(true);
    setStatus(M("stopped"), "warn");
  }

  function applyMode() {
    root.dataset.mode = isPreview(language) ? "preview" : "run";
    runBtn.textContent = isPreview(language) ? M("refresh_preview") : M("run");
    if (contextBox) {
      contextBox.hidden = !context.trim() || !CONTEXT_LABELS[language];
      const label = contextBox.querySelector("summary");
      const text = contextBox.querySelector("pre");
      if (label) label.textContent = CONTEXT_LABELS[language] ? M(CONTEXT_LABELS[language]) : "";
      if (text) text.textContent = context;
    }
    if (isPreview(language)) renderPreview();
    else { preview.removeAttribute("srcdoc"); }
  }

  runBtn.addEventListener("click", run);
  stopBtn.addEventListener("click", stop);
  resetBtn.addEventListener("click", () => {
    view.dispatch({ changes: { from: 0, to: view.state.doc.length, insert: starter } });
    out.textContent = "";
    buffer = "";
    setStatus(M("reset_done"), "");
  });

  if (select) {
    select.addEventListener("change", () => {
      language = select.value;
      killFrame();
      running = false;
      runBtn.disabled = false;
      stopBtn.hidden = true;
      starter = samples[language] || "";
      context = contexts[language] || "";
      let stored = null;
      if (storage && storeKey()) { try { stored = storage.getItem(storeKey()); } catch (_) {} }
      view.dispatch({ effects: langBox.reconfigure(langExtension(language)) });
      view.dispatch({ changes: { from: 0, to: view.state.doc.length, insert: stored !== null ? stored : starter } });
      const label = q("[data-lang-label]");
      if (label) label.textContent = LABELS[language];
      out.textContent = "";
      buffer = "";
      setStatus("", "");
      applyMode();
    });
  }
  applyMode();
  if (isPreview(language)) setStatus("", "");
  window.__codelab = { getCode: () => view.state.doc.toString(), language: () => language };
}

document.querySelectorAll(".codelab").forEach(setup);
