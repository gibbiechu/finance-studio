"""Assemble one portable HTML app using the same numerical functions as FastAPI."""

import base64
import gzip
import hashlib
import json
from pathlib import Path

from app import catalog, version
from catalog import inputs, specs
from handbook import render
from pitch import deck

ROOT = Path(__file__).resolve().parent


def compile_demo():
    files = {
        str(path.relative_to(ROOT)): path.read_text()
        for path in [
            *sorted(ROOT.glob("models/*.py")),
            *sorted(ROOT.glob("data/*.json")),
            ROOT / "pitch.py",
            ROOT / "deck.template",
        ]
    }
    baseline, routes = {}, {}
    for key, spec in specs.items():
        fn = spec[3]
        params = inputs[key]().model_dump()
        routes[key] = [fn.__module__, fn.__name__]
        out = fn(**params)
        uid = hashlib.sha256(
            json.dumps([version, key, params], sort_keys=True).encode()
        ).hexdigest()[:24]
        baseline[key] = dict(out, inputs=params, model=key, id=uid, version=version)
    baseline["thesis"]["deck"] = deck(baseline["thesis"])
    files["routes.json"] = json.dumps(routes)
    raw = json.dumps(
        dict(
            catalog=catalog(),
            baseline=baseline,
            files=files,
            guides={k: render([k], True) for k in specs},
            bridge=(ROOT / "web/bridge.py").read_text(),
        ),
        allow_nan=False,
        separators=(",", ":"),
    )
    payload = base64.b64encode(gzip.compress(raw.encode(), mtime=0)).decode()
    static = ROOT / "static"
    html = (static / "index.html").read_text()
    css = (static / "style.css").read_text()
    js = (ROOT / "web/browser.js").read_text()
    main = (static / "main.js").read_text()
    return (
        html.replace(
            '<link rel="stylesheet" href="/static/style.css" />',
            f"<style>{css}\nheader a{{color:#9ae1d8}} @media(max-width:535px){{header a{{font-size:11px}}header strong{{font-size:17px}}}}</style>",
        )
        .replace('<script src="/static/main.js" defer></script>', "")
        .replace(
            '<select id="history"',
            '<a href="https://github.com/gibbiechu/finance-studio" target="_blank" rel="noopener">GitHub ↗</a><select id="history"',
        )
        .replace(
            "Results stay on this computer.",
            "Runs stay in this tab. Editing a case loads Python from jsDelivr. Use fictional orders only.",
        )
        .replace(
            "</body>",
            f'<script id="bundle" type="application/octet-stream">{payload}</script><script>{js}\n{main}</script></body>',
        )
    )


if __name__ == "__main__":
    html = compile_demo()
    if len(html.encode()) > 990000:
        raise ValueError("Demo exceeds hosting budget")
    (ROOT / "Finance-Studio.html").write_text(html)
    print("Built Finance-Studio.html", len(html.encode()), "bytes")
