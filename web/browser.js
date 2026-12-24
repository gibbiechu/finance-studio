// Only the edited scenario runs in Pyodide. The ten initial cases come from the
// exact same functions on CPython, so the first view needs no CDN or account.
window.studio = (() => {
  const el = (id) => document.getElementById(id);
  const bundle = (async function () {
    const bytes = Uint8Array.from(atob(el("bundle").textContent.trim()), (c) =>
      c.charCodeAt(0),
    );
    const stream = new Blob([bytes])
      .stream()
      .pipeThrough(new DecompressionStream("gzip"));
    return new Response(stream).json();
  })();
  let runtime, source;
  const runs = new Map(),
    guides = new Map(),
    downloads = [];
  const cdn = "https://cdn.jsdelivr.net/pyodide/v0.29.3/full/";
  async function boot() {
    if (!window.loadPyodide)
      await new Promise((resolve, reject) => {
        const script = document.createElement("script");
        script.src = cdn + "pyodide.js";
        script.crossOrigin = "anonymous";
        script.integrity =
          "sha384-Hcsv6LxK5rH9vVB+a/+cLJZR3kIIM2Y851r6waxy+9JInvSROiD1bTMk748pYdat";
        script.onload = resolve;
        script.onerror = reject;
        document.head.append(script);
      });
    const py = await window.loadPyodide({ indexURL: cdn });
    for (const dir of ["models", "data"]) py.FS.mkdir(dir);
    for (const [name, content] of Object.entries(source.files))
      py.FS.writeFile(name, content);
    py.runPython(source.bridge);
    return py;
  }
  async function calculate(model, inputs) {
    const start = performance.now();
    const needs = {
      pairs: "statsmodels",
      rates: "numpy",
      monte: "numpy",
      options: "scipy",
    }[model];
    const ticket = token;
    const status = (text) => {
      if (ticket === token) el("status").textContent = text;
    };
    status(
      "Preparing Python in your browser. The first run may take a moment…",
    );
    let py;
    try {
      py = await (runtime ??= boot());
      if (needs) {
        status("Loading " + needs + " for the calculation…");
        await py.loadPackage(needs);
      }
    } catch (err) {
      console.error(err);
      if (!py) runtime = null;
      throw Error(
        "Could not load Python. Check your connection or use the local app on GitHub.",
      );
    }
    status("Running the model…");
    await new Promise((done) => setTimeout(done, 40));
    if (ticket !== token) throw Error("Inputs changed");
    // User-supplied order text is JSON, never interpolated into Python code.
    const calculate = py.globals.get("calculate");
    let out;
    try {
      out = JSON.parse(calculate(JSON.stringify([model, inputs])));
    } catch (err) {
      console.error(err);
      throw Error(
        "Browser computation failed. Retry or use the Python app on GitHub.",
      );
    } finally {
      calculate.destroy();
    }
    if (out.error) throw Error(out.error);
    const version = source.baseline[model].version;
    const digest = await crypto.subtle.digest(
      "SHA-256",
      new TextEncoder().encode(
        JSON.stringify([version, model, inputs, "pyodide-0.29.3"]),
      ),
    );
    const id = Array.from(new Uint8Array(digest), (b) =>
      b.toString(16).padStart(2, "0"),
    )
      .join("")
      .slice(0, 24);
    return {
      ...out,
      inputs,
      id,
      model,
      version,
      runtime: "pyodide-0.29.3",
      created: new Date().toISOString(),
      elapsed_ms: Math.round(performance.now() - start),
    };
  }
  async function api(path, params) {
    source = await bundle;
    if (path === "models") return source.catalog;
    if (path === "history") return Array.from(runs.values()).reverse();
    const [op, model] = path.split("/");
    if (op === "results") return runs.get(model);
    const base = source.baseline[model];
    const same = Object.keys(base.inputs).every(
      (k) => base.inputs[k] === params[k],
    );
    const run = same ? base : await calculate(model, params);
    runs.delete(run.id);
    runs.set(run.id, run);
    if (runs.size > 30) runs.delete(runs.keys().next().value);
    return run;
  }
  const url = (data, type) => URL.createObjectURL(new Blob([data], { type }));
  function guide(k) {
    if (!guides.has(k))
      guides.set(k, url(source.guides[k], "text/html;charset=utf-8"));
    return guides.get(k);
  }
  function exportRun(r) {
    downloads.splice(0).forEach((u) => URL.revokeObjectURL(u));
    function file(link, data, type, name) {
      link.href = url(data, type);
      downloads.push(link.href);
      link.download = name;
    }
    const cell = (v) => {
      const protect = typeof v === "string" && /^[=+@-]/.test(v) ? "'" : "";
      return '"' + protect + String(v ?? "").replaceAll('"', '""') + '"';
    };
    const fields = [...new Set(r.rows.flatMap(Object.keys))];
    const csv = [fields, ...r.rows.map((row) => fields.map((k) => row[k]))]
      .map((row) => row.map(cell).join(","))
      .join("\r\n");
    const { deck, ...receipt } = r;
    file(el("csv"), csv, "text/csv", r.model + ".csv");
    file(
      el("json"),
      JSON.stringify(receipt),
      "application/json",
      r.model + "-" + r.id.slice(0, 8) + ".json",
    );
    if (deck)
      file(
        document.querySelector("#feature a[download]"),
        deck,
        "text/html",
        "Apple-Pitch.html",
      );
    el("stamp").textContent = r.created
      ? "PYTHON · " + r.elapsed_ms + " ms"
      : "BASE CASE · PYTHON";
    el("status").textContent = r.created
      ? "Calculated in this tab"
      : "Base case loaded. Edit any input to recalculate.";
  }
  return { api, guide, exportRun };
})();
