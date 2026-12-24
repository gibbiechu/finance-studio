const $ = (id) => document.getElementById(id);
const esc = (x) =>
  String(x)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
const fmt = (x) =>
  x == null
    ? "—"
    : typeof x === "number"
      ? x.toLocaleString("en-US", { maximumFractionDigits: 3 })
      : String(x);
const units = {
  dcf: "USD millions except ratios",
  thesis: "USD per share and scenario assumptions",
  options: "BTC quotes and decimal implied volatility",
  monte: "USD P&L",
  pairs: "USD per barrel",
  book: "Ticks and lots",
  lbo: "USD millions and ratios",
  merger: "USD millions except EPS and ratios",
  rates: "USD",
  offer: "USD millions",
};
const colors = ["#007b69", "#bb562a", "#3e62a7"];
let catalog,
  key,
  current,
  token = 0;
const inputs = () =>
  Object.fromEntries(
    [...new FormData($("controls"))].map(([k, v]) => [
      k,
      catalog[key].fields[k].type === "string" ? v : Number(v),
    ]),
  );
async function api(url, p) {
  if (window.studio) return window.studio.api(url, p);
  const r = await fetch(
    "/api/" + url,
    p
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(p),
        }
      : {},
  );
  if (!r.ok) throw Error((await r.json()).detail || "Server request failed");
  return r.json();
}
function table(rows) {
  if (!rows.length) return "<p>No rows.</p>";
  const cols = [...new Set(rows.flatMap(Object.keys))];
  return (
    "<table><thead><tr>" +
    cols.map((c) => "<th>" + esc(c.replaceAll("_", " ")) + "</th>").join("") +
    "</tr></thead><tbody>" +
    rows
      .map(
        (row) =>
          "<tr>" +
          cols
            .map(
              (c) =>
                "<td>" +
                esc(
                  c === "year"
                    ? row[c]
                    : [
                          "upside",
                          "margin",
                          "accretion",
                          "service_share",
                        ].includes(c)
                      ? (100 * row[c]).toFixed(2) + "%"
                      : fmt(row[c]),
                ) +
                "</td>",
            )
            .join("") +
          "</tr>",
      )
      .join("") +
    "</tbody></table>"
  );
}
function graph({ title, labels, series }) {
  const el = $("plot"),
    w = el.clientWidth,
    h = window.innerWidth <= 820 ? 220 : 255;
  if (!w) return;
  $("chartTitle").textContent = title;
  const values = Object.values(series)
    .flat()
    .filter((x) => x != null);
  const min = Math.min(...values, values.length ? Infinity : 0),
    max = Math.max(...values, values.length ? -Infinity : 1);
  const pad = (max - min) * 0.08 || 1,
    lo = min - pad,
    hi = max + pad;
  const X = (i) => 55 + (i / Math.max(1, labels.length - 1)) * (w - 81),
    Y = (x) => 15 + ((hi - x) / (hi - lo)) * (h - 50);
  let svg = "";
  const label = (x, y, t, a = "end") =>
    '<text x="' +
    x +
    '" y="' +
    y +
    '" text-anchor="' +
    a +
    '" fill="#53707d" font-size="11">' +
    esc(t) +
    "</text>";
  for (let j = 0; j < 5; j++) {
    let v = lo + ((hi - lo) * j) / 4;
    svg +=
      '<path stroke="#e0e7e8" d="M55 ' +
      Y(v) +
      "H" +
      (w - 15) +
      '"/>' +
      label(
        49,
        Y(v) + 4,
        Intl.NumberFormat("en", {
          notation: "compact",
          maximumFractionDigits: 1,
        }).format(v),
      );
  }
  const n = Math.min(labels.length, w < 430 ? 3 : 6);
  for (let j = 0; j < n; j++) {
    let i = Math.round((j * (labels.length - 1)) / Math.max(1, n - 1));
    svg += label(
      X(i),
      h - 9,
      String(labels[i]).length === 10
        ? String(labels[i]).slice(0, 7)
        : labels[i],
      "middle",
    );
  }
  let legend = "";
  Object.entries(series).forEach(([k, v], j) => {
    const color = colors[j];
    let pen = "M",
      path = "";
    v.forEach((y, i) => {
      if (y == null) {
        pen = "M";
        return;
      }
      path += pen + X(i).toFixed(1) + " " + Y(y).toFixed(2);
      if (labels.length < 25)
        svg +=
          '<circle fill="' +
          color +
          '" cx="' +
          X(i) +
          '" cy="' +
          Y(y) +
          '" r="3.5"/>';
      pen = "L";
    });
    svg +=
      '<path d="' +
      path +
      '" fill="none" stroke="' +
      color +
      '" stroke-width="' +
      (v.length > 500 ? 1.45 : 2.4) +
      '" stroke-linejoin="round"/>';
    legend +=
      '<span><svg width="13" height="9"><rect y="3" width="12" height="3" fill="' +
      color +
      '"/></svg> ' +
      esc(k) +
      "</span>";
  });
  $("legend").innerHTML = legend;
  el.innerHTML =
    '<svg role="img" aria-label="' +
    esc(title) +
    '" viewBox="0 0 ' +
    w +
    " " +
    h +
    '">' +
    svg +
    '<path id="mark" stroke="#718d96" stroke-dasharray="3 3"/></svg>';
  const show = (i) => {
    $("pointer").textContent =
      labels[i] +
      "   /   " +
      Object.entries(series)
        .map(([k, v]) => k + " " + fmt(v[i]))
        .join("   ·   ");
    $("mark").setAttribute("d", "M" + X(i) + " 8V" + (h - 28));
  };
  show(labels.length - 1);
  el.onpointermove = (e) =>
    show(
      Math.max(
        0,
        Math.min(
          labels.length - 1,
          Math.round(
            ((e.clientX - el.getBoundingClientRect().left - 55) / (w - 81)) *
              (labels.length - 1),
          ),
        ),
      ),
    );
}
function special(r) {
  const target = $("feature"),
    d = r.details;
  target.replaceChildren();
  $("link").hidden = !["dcf", "thesis"].includes(key);
  $("link").textContent =
    key === "dcf" ? "Pitch these assumptions →" : "Open matching DCF →";
  if (r.pitch) {
    target.innerHTML =
      '<div class="row"><button id="back">Previous</button><b id="slideNumber"></b><button id="next">Next</button><a download href="/api/pitch/' +
      r.id +
      '">Save slides</a></div>' +
      r.pitch
        .map(
          ([t, h, p]) =>
            "<section><small>" +
            esc(t) +
            "</small><h3>" +
            esc(h) +
            "</h3><p>" +
            esc(p) +
            "</p></section>",
        )
        .join("") +
      '<a href="https://www.sec.gov/Archives/edgar/data/320193/000032019326000026/aapl-20260926.htm">Apple 10-K</a> · <a href="https://investor.apple.com/stock-price/default.aspx">Stock history</a>';
    let slide = 0;
    const set = (n) => {
      slide = n;
      $("back").disabled = !n;
      $("next").disabled = n === r.pitch.length - 1;
      $("slideNumber").textContent = n + 1 + " / " + r.pitch.length;
      target
        .querySelectorAll("section")
        .forEach((el, i) => (el.hidden = i !== n));
    };
    $("back").onclick = () => set(slide - 1);
    $("next").onclick = () => set(slide + 1);
    set(0);
  } else if (key === "dcf" || key === "offer") {
    const grid = d.sensitivity || r.rows,
      dcf = key === "dcf";
    let html =
      "<h2>" +
      (dcf
        ? "Value per share · WACC vs terminal growth"
        : "Value in $M · WACC vs exit multiple") +
      '</h2><div class="scroll"><table><tr><th>WACC</th>';
    for (let x of grid.slice(0, 5))
      html +=
        "<th>" + fmt(x.perpetuity ?? x.multiple) + (dcf ? "%" : "×") + "</th>";
    grid.forEach((x, i) => {
      if (i % 5 === 0)
        html += "</tr><tr><th>" + fmt(x.wacc ?? x.rate) + "%</th>";
      const v = x.price ?? x.value;
      html +=
        '<td class="' +
        (v >= (dcf ? r.inputs.quote : 35900) ? "pos" : "neg") +
        (i === 12 ? " center" : "") +
        '">' +
        v.toFixed(2) +
        "</td>";
    });
    target.innerHTML =
      html +
      '</tr></table></div><p class="mini">Green meets the reference. The outlined cell uses your assumptions.</p>' +
      (dcf
        ? '<h2>Underwriting scenarios</h2><div class="scroll">' +
          table(d.cases) +
          "</div>"
        : "");
  } else if (key === "book")
    target.innerHTML =
      '<h2>Trade tape</h2><div class="scroll">' + table(d.trades) + "</div>";
  else if (key === "options") {
    const groups = [...new Set(r.rows.map((x) => x.expiry))];
    target.innerHTML =
      '<h2>Implied volatility by strike and expiry</h2><div class="scroll">' +
      table(
        groups.map((expiry) => {
          const group = r.rows.filter((x) => x.expiry === expiry);
          const row = { expiry };
          for (const p of [85, 90, 95, 100, 105, 110, 115]) {
            const x = group.reduce((a, b) =>
              Math.abs((b.k / b.F) * 100 - p) < Math.abs((a.k / a.F) * 100 - p)
                ? b
                : a,
            );
            row[p + "%"] =
              Math.abs((x.k / x.F) * 100 - p) < 3
                ? (100 * x.mid_iv).toFixed(1) + "%"
                : null;
          }
          return row;
        }),
      ) +
      '</div><p class="mini">Nearest quoted strike within 3 percentage points of each forward ratio, before the volatility shift.</p>';
  }
}
function render(r) {
  current = r;
  $("results").classList.remove("old");
  $("results").hidden = false;
  $("metrics").innerHTML = Object.entries(r.metrics)
    .map(
      ([k, v]) => "<div><span>" + esc(k) + "</span><b>" + esc(v) + "</b></div>",
    )
    .join("");
  graph(r.chart);
  special(r);
  $("note").textContent = r.note;
  $("rowsTitle").textContent =
    "Calculation table · " + units[key] + " · " + r.rows.length + " rows";
  $("rows").innerHTML = table(r.rows);
  const entries = Object.entries(r.details);
  const scalar = entries.filter(
    ([, value]) => value === null || typeof value !== "object",
  );
  const groups = entries.filter(
    ([, value]) => value !== null && typeof value === "object",
  );
  const fields = (items) =>
    table(
      items.map(([field, value]) => ({
        measure: field.replaceAll("_", " "),
        value: Array.isArray(value) ? value.join(" / ") : value,
      })),
    );
  $("details").innerHTML =
    fields(scalar) +
    groups
      .map(
        ([name, value]) =>
          "<h2>" +
          esc(name.replaceAll("_", " ")) +
          "</h2>" +
          (Array.isArray(value) ? table(value) : fields(Object.entries(value))),
      )
      .join("");
  $("stamp").textContent =
    "RUN " + r.id.slice(0, 8) + " · " + r.elapsed_ms + " ms";
  $("csv").href = "/api/results/" + r.id + "?fmt=csv";
  $("json").href = "/api/results/" + r.id;
  $("json").download = key + "-" + r.id.slice(0, 8) + ".json";
  $("status").textContent =
    "Saved locally · " + new Date(r.created).toLocaleString();
  $("status").className = "";
  if (window.studio) window.studio.exportRun(r);
}
async function perform(saved) {
  const id = ++token;
  $("run").disabled = true;
  $("results").classList.add("old");
  $("status").textContent = "Calculating…";
  try {
    const p = inputs(),
      r = saved || (await api("run/" + key, p));
    if (id !== token) return;
    render(r);
    const log = await api("history");
    if (id === token)
      $("history").innerHTML =
        '<option value="">Saved runs (' +
        log.length +
        ")</option>" +
        log
          .map(
            (o) =>
              '<option value="' +
              o.id +
              '">' +
              esc(catalog[o.model].name) +
              " · " +
              o.id.slice(0, 7) +
              "</option>",
          )
          .join("");
  } catch (e) {
    if (id === token) {
      $("status").textContent = e.message;
      $("status").className = "error";
    }
  } finally {
    if (id === token) $("run").disabled = false;
  }
}
function openModel(k, values = {}, saved = null) {
  key = k;
  $("results").hidden = true;
  const spec = catalog[k];
  $("title").textContent = spec.question;
  $("source").textContent = spec.source;
  $("guide").href = window.studio ? window.studio.guide(k) : "/guides/" + k;
  document
    .querySelectorAll("nav button")
    .forEach((b) => b.setAttribute("aria-current", b.dataset.key === key));
  $("inputs").innerHTML = Object.entries(spec.fields)
    .map(([name, f]) => {
      const value = values[name] ?? f.default;
      const control = f.enum
        ? '<select name="' +
          name +
          '">' +
          f.enum
            .map(
              (x) =>
                "<option " +
                (value === x ? "selected" : "") +
                ">" +
                x +
                "</option>",
            )
            .join("") +
          "</select>"
        : f.type === "string"
          ? '<textarea aria-label="Order instructions" name="' +
            name +
            '" required>' +
            esc(value) +
            "</textarea>"
          : '<input required type="number" name="' +
            name +
            '" min="' +
            f.minimum +
            '" max="' +
            f.maximum +
            '" step="' +
            f.step +
            '" value="' +
            value +
            '">';
      return f.type === "string"
        ? "<p>" + f.title + "</p>" + control
        : "<label>" + f.title + control + "</label>";
    })
    .join("");
  document.querySelectorAll("details").forEach((d) => (d.open = false));
  perform(saved);
}
$("controls").onsubmit = (e) => {
  e.preventDefault();
  perform(null).then(() => {
    if (innerWidth <= 820 && !$("status").classList.contains("error"))
      $("title").scrollIntoView();
  });
};
$("controls").oninput = () => {
  token++;
  $("run").disabled = false;
  $("status").textContent = "Changed inputs. Run to recalculate.";
  $("results").classList.add("old");
};
$("reset").onclick = () => openModel(key);
$("history").onchange = async (e) => {
  if (e.target.value) {
    const r = await api("results/" + e.target.value);
    openModel(r.model, r.inputs, r);
  }
};
$("link").onclick = () =>
  openModel(key === "dcf" ? "thesis" : "dcf", current.inputs);
window.addEventListener("resize", () => {
  if (current && !$("results").hidden) graph(current.chart);
});
async function init() {
  catalog = await api("models");
  let i = 0;
  for (const [k, v] of Object.entries(catalog)) {
    if ([0, 2, 6, 8].includes(i))
      $("models").insertAdjacentHTML(
        "beforeend",
        "<b>" +
          {
            0: "EQUITY RESEARCH",
            2: "QUANT LAB",
            6: "BANKING",
            8: "CASE STUDIES",
          }[i] +
          "</b>",
      );
    let b = document.createElement("button");
    b.dataset.key = k;
    b.innerHTML =
      "<span>" + String(++i).padStart(2, "0") + "</span>" + esc(v.name);
    b.onclick = () => openModel(k);
    $("models").append(b);
  }
  const first = location.hash.slice(1);
  openModel(Object.hasOwn(catalog, first) ? first : "dcf");
}
init().catch(() => {
  $("title").textContent = window.studio
    ? "Use a current browser or download the Python app on GitHub."
    : "Start the local server and reload this page.";
});
