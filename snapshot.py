"""Optional network refresh. Writes new snapshots into a separate directory for review."""

import json
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import xlrd

ROOT = Path(__file__).resolve().parent
URLS = {
    "wti.xls": "https://www.eia.gov/dnav/pet/hist_xls/RWTCd.xls",
    "brent.xls": "https://www.eia.gov/dnav/pet/hist_xls/RBRTEd.xls",
    "chain.json": "https://www.deribit.com/api/v2/public/get_book_summary_by_currency?currency=BTC&kind=option",
}


def convert(src, out):
    def series(name):
        book = xlrd.open_workbook(str(src / name))
        sh = book.sheet_by_index(1)
        return {
            xlrd.xldate_as_datetime(sh.cell_value(i, 0), book.datemode)
            .date()
            .isoformat(): sh.cell_value(i, 1)
            for i in range(3, sh.nrows)
            if sh.cell_type(i, 1) == xlrd.XL_CELL_NUMBER
        }

    a, b = series("brent.xls"), series("wti.xls")
    oil = [[d, a[d], b[d]] for d in sorted(a.keys() & b.keys()) if "2010" <= d < "2026"]
    options = []
    for o in json.loads((src / "chain.json").read_text())["result"]:
        name = o["instrument_name"]
        _, expiry, k, side = name.split("-")
        ts = datetime.fromtimestamp(o["creation_timestamp"] / 1000, timezone.utc)
        exp = datetime.strptime(expiry, "%d%b%y").replace(hour=8, tzinfo=timezone.utc)
        days = (exp - ts).total_seconds() / 86400
        bid, ask, F = o["bid_price"], o["ask_price"], o["underlying_price"]
        if not (
            bid
            and ask
            and F
            and ask >= bid > 0
            and 10 <= days <= 300
            and 0.72 <= float(k) / F <= 1.28
        ):
            continue
        if (float(k) >= F) != (side == "C"):
            continue
        options.append(
            dict(
                name=name,
                date=ts.isoformat(),
                expiry=exp.date().isoformat(),
                days=days,
                k=float(k),
                side=side,
                F=F,
                bid=bid,
                ask=ask,
            )
        )
    if len(oil) < 3500 or len(options) < 20:
        raise ValueError("Incomplete input")
    for path, data in [
        ("oil", oil),
        ("chain", sorted(options, key=lambda r: (r["expiry"], r["k"]))),
    ]:
        (out / (path + ".json")).write_text(json.dumps(data, allow_nan=False))
        print(path, len(data), data[0], data[-1])


if __name__ == "__main__":
    dest = ROOT / "candidate"
    dest.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for name, url in URLS.items():
            subprocess.run(
                ["curl", "-fsSL", "--max-time", "45", url, "-o", str(Path(tmp) / name)],
                check=True,
            )
        convert(Path(tmp), dest)
