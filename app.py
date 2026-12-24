"""Local-only analytics service. Each unique result has a portable JSON receipt."""

import csv
import hashlib
import io
import json
import os
import tempfile
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError
from starlette.middleware.trustedhost import TrustedHostMiddleware

from catalog import inputs, specs
from handbook import render
from models.common import ROOT

app = FastAPI(title="Finance Studio", docs_url=None, redoc_url=None)
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"]
)
runs = Path(os.getenv("STUDIO_RUNS", Path.home() / ".finance-studio" / "runs"))
gate = threading.BoundedSemaphore(2)
files = [
    *ROOT.glob("*.py"),
    *ROOT.glob("models/*.py"),
    *ROOT.glob("data/*.json"),
    ROOT / "requirements.txt",
]
version = hashlib.sha256(b"".join(f.read_bytes() for f in sorted(files))).hexdigest()[
    :16
]
app.mount("/static", StaticFiles(directory=ROOT / "static"), name="static")


@app.middleware("http")
async def local_only(request: Request, call_next):
    if request.method == "POST":
        if request.headers.get("origin") not in [
            None,
            "http://" + request.headers.get("host", ""),
        ]:
            return Response(status_code=403)
        size = request.headers.get("content-length", "")
        if not size.isdigit() or int(size) > 100000:
            return Response(status_code=413)
        if request.headers.get("content-type", "").split(";")[0] != "application/json":
            return Response(status_code=415)
    res = await call_next(request)
    res.headers["Content-Security-Policy"] = (
        "default-src 'self'; frame-ancestors 'none'; object-src 'none'"
    )
    res.headers["X-Content-Type-Options"] = "nosniff"
    res.headers["Cache-Control"] = "no-store"
    return res


@app.get("/")
def home():
    return FileResponse(ROOT / "static/index.html")


@app.get("/api/models")
def catalog():
    return {
        k: dict(
            name=v[0],
            question=v[1],
            source=v[2],
            fields=inputs[k].model_json_schema()["properties"],
        )
        for k, v in specs.items()
    }


@app.get("/guides/{key}")
def guide(key: str):
    if key not in specs:
        raise HTTPException(404)
    return HTMLResponse(render([key]))


def load(uid):
    if len(uid) != 24 or not all(c in "0123456789abcdef" for c in uid):
        raise HTTPException(404)
    path = runs / f"{uid}.json"
    if not path.exists():
        raise HTTPException(404)
    return json.loads(path.read_text())


@app.post("/api/run/{key}")
def run(key: str, body: dict):
    if key not in specs:
        raise HTTPException(404)
    try:
        params = inputs[key].model_validate(body).model_dump()
    except ValidationError as e:
        err = e.errors()[0]
        raise HTTPException(422, str(err["loc"][0]) + " · " + err["msg"]) from e
    uid = hashlib.sha256(
        json.dumps([version, key, params], sort_keys=True).encode()
    ).hexdigest()[:24]
    dest = runs / f"{uid}.json"
    if dest.exists():
        return load(uid)
    if not gate.acquire(False):
        raise HTTPException(429, "Two models are running. Retry shortly.")
    try:
        start = time.monotonic()
        result = specs[key][3](**params)
        receipt = dict(
            id=uid,
            model=key,
            version=version,
            inputs=params,
            created=datetime.now(timezone.utc).isoformat(),
            elapsed_ms=round(1000 * (time.monotonic() - start)),
            **result,
        )
        raw = json.dumps(receipt, allow_nan=False)
        runs.mkdir(exist_ok=True, parents=True, mode=0o700)
        with tempfile.NamedTemporaryFile("w", dir=runs, delete=False) as f:
            f.write(raw)
        os.replace(f.name, dest)
        return Response(raw, media_type="application/json")
    except ValueError as e:
        raise HTTPException(422, str(e)) from e
    finally:
        gate.release()


@app.get("/api/history")
def history():
    items = []
    for f in sorted(runs.glob("*.json"), key=lambda f: f.stat().st_mtime, reverse=True)[
        :30
    ]:
        r = load(f.stem)
        items.append({k: r[k] for k in ("id", "created", "model", "metrics")})
    return items


@app.get("/api/results/{uid}")
def export(uid: str, fmt: str = "json"):
    r = load(uid)
    if fmt == "json":
        return r
    if fmt != "csv":
        raise HTTPException(400, "Use json or csv.")
    buf = io.StringIO()
    cols = list(dict.fromkeys(k for row in r["rows"] for k in row))
    writer = csv.DictWriter(buf, cols)
    writer.writeheader()
    for row in r["rows"]:
        writer.writerow(
            {
                k: (
                    "'" + v
                    if isinstance(v, str) and v.startswith(("=", "+", "-", "@"))
                    else v
                )
                for k, v in row.items()
            }
        )
    return Response(
        buf.getvalue(),
        media_type="text/csv",
        headers={
            "Content-Disposition": f'attachment; filename="{r["model"]}-{uid}.csv"'
        },
    )


@app.get("/api/pitch/{uid}")
def download_pitch(uid: str):
    from pitch import deck

    r = load(uid)
    if r["model"] != "thesis":
        raise HTTPException(404)
    return Response(
        deck(r),
        media_type="text/html",
        headers={"Content-Disposition": 'attachment; filename="Apple-Pitch.html"'},
    )
