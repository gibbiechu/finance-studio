"""Build a compact Treasury snapshot from annual source CSVs. Offline analysis uses the saved JSON."""

import csv
import json
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "candidate-treasury.json"
URL = (
    "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
    "daily-treasury-rates.csv/{y}/all?type=daily_treasury_yield_curve"
    "&field_tdr_date_value={y}&page&_format=csv"
)


def collect(folder, download):
    rates = {}
    for year in range(2014, 2026):
        path = folder / f"{year}.csv"
        if download:
            subprocess.run(
                ["curl", "-fsSL", "--retry", "2", URL.format(y=year), "-o", path],
                check=True,
            )
        with path.open(encoding="utf-8-sig") as stream:
            rows = list(csv.DictReader(stream))
        if not 240 <= len(rows) <= 255:
            raise ValueError(f"Unexpected row count in {year}")
        for row in rows:
            d = datetime.strptime(row["Date"], "%m/%d/%Y").date()
            if d.year != year or d in rates:
                raise ValueError(d)
            rates[d] = [round(100 * float(row[k])) for k in ("2 Yr", "10 Yr")]
    return [[day.isoformat(), *rates[day]] for day in sorted(rates)]


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        local = len(sys.argv) > 1
        result = collect(Path(sys.argv[1]) if local else Path(temp), not local)
        DATA.write_text("[\n" + ",\n".join(map(json.dumps, result)) + "\n]\n")
        print(len(result), result[0], result[-1])
