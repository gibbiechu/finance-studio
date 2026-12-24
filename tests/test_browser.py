"""Verify what ships in the self-contained demo, including browser-to-Python calls."""

import base64
import gzip
import json
import re
from pathlib import Path

import pytest

from build_demo import compile_demo
from catalog import specs
from web.bridge import calculate


@pytest.fixture(scope="module")
def bundle(tmp_path_factory):
    html = compile_demo()
    assert len(html.encode()) < 990000
    encoded = re.search(r'id="bundle"[^>]*>([^<]+)</script>', html)[1]
    data = json.loads(gzip.decompress(base64.b64decode(encoded)))
    assert set(data["catalog"]) == set(data["guides"]) == set(specs)
    assert all(
        path.startswith(("models/", "data/"))
        or path in ("pitch.py", "deck.template", "routes.json")
        for path in data["files"]
    )
    root = tmp_path_factory.mktemp("demo")
    (root / "routes.json").write_text(data["files"]["routes.json"])
    return root, data


@pytest.mark.parametrize("key", list(specs))
def test_browser_matches_reference(bundle, key, monkeypatch):
    root, data = bundle
    monkeypatch.chdir(root)
    case = data["baseline"][key]
    fresh = json.loads(calculate(json.dumps([key, case["inputs"]])))
    assert fresh["metrics"] == case["metrics"]
    assert fresh["rows"] == case["rows"]
    if key == "thesis":
        assert fresh["deck"] == case["deck"]


def test_browser_orders_are_data(bundle, monkeypatch):
    root, _ = bundle
    monkeypatch.chdir(root)
    error = json.loads(calculate(json.dumps(["book", {"events": "CANCEL UNKNOWN"}])))
    assert "error" in error
    assert not Path("UNKNOWN").exists()
