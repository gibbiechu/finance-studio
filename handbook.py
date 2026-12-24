"""Render the ten locally authored guides in the app and as one portable reference."""

from html import escape
from pathlib import Path

from markdown import markdown

from catalog import specs

ROOT = Path(__file__).parent


def render(keys, inline=False):
    nav = "".join(f'<a href="#{k}">{escape(specs[k][0])}</a> ' for k in keys)
    body = "".join(
        f'<article id="{k}">'
        + markdown((ROOT / "guides" / f"{k}.md").read_text())
        + "</article>"
        for k in keys
    )
    style = (
        ("<style>" + (ROOT / "static/read.css").read_text() + "</style>")
        if inline
        else '<link rel="stylesheet" href="/static/read.css">'
    )
    return (
        '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        "<title>Finance Studio | Model walkthroughs</title>"
        + style
        + "<main><header>CHU GIN NIE &nbsp; / &nbsp; FINANCE STUDIO</header>"
        + (
            "<h1>Ten models, explained</h1><p>Each chapter includes an interview opening, the assumptions, a live experiment and the hardest question to defend. All amounts are in US dollars. These are AI-assisted educational case studies.</p><nav>"
            + nav
            + "</nav>"
            if len(keys) > 1
            else ""
        )
        + body
        + "</main></html>"
    )


if __name__ == "__main__":
    (ROOT / "Walkthroughs.html").write_text(render(list(specs), True))
