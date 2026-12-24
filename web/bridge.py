"""Client-side Python entry point. Invoked with JSON data in the browser sandbox."""

import json
from importlib import import_module

from pitch import deck


def calculate(payload):
    key, kwargs = json.loads(payload)
    with open("routes.json") as f:
        module, function = json.load(f)[key]
    try:
        out = getattr(import_module(module), function)(**kwargs)
        if key == "thesis":
            out["deck"] = deck(dict(out, inputs=kwargs))
        return json.dumps(out, allow_nan=False)
    except ValueError as exc:
        return json.dumps({"error": str(exc)})
