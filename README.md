# Finance Studio

[![Research checks](https://github.com/gibbiechu/finance-studio/actions/workflows/test.yml/badge.svg)](https://github.com/gibbiechu/finance-studio/actions/workflows/test.yml)

Ten working research tools share a Python calculation service, an interactive browser interface and reproducible run exports. The main case asks what Apple would have to earn to justify a $342.43 reference price on 23 December 2026.

**[Launch Finance Studio ↗](https://finance-studio-ten-hands-on-models-by-chu-gin-aq3q5qfhv6.openbot.site/)** · [Apple pitch deck](https://finance-studio-ten-hands-on-models-by-chu-gin-aq3q5qfhv6.openbot.site/Apple-Pitch.html) · [All ten guides](https://finance-studio-ten-hands-on-models-by-chu-gin-aq3q5qfhv6.openbot.site/Walkthroughs.html)

The hosted demo runs through **23 January 2027**. For a lasting copy, [download the interactive app](https://github.com/gibbiechu/finance-studio/raw/refs/heads/main/Finance-Studio.html) and open it in a modern browser. The base cases work offline. Changing assumptions loads Python and any required scientific packages from jsDelivr on demand.

[Pitch walkthrough](guides/thesis.md) · [DCF mechanics](guides/dcf.md) · [Model source](models/) · [Tests](tests/)

![Apple valuation workbench](preview.png)

## Open it

**For a presentation**, download and open Apple-Pitch.html or Walkthroughs.html in a browser. The first is a six-slide case with speaker notes. The second is the full handbook. Both open offline.

**On macOS with Python 3.11**, open Terminal in the extracted folder and run `bash "Start Studio.command"`. The launcher installs the pinned libraries in a project-local virtual environment on first use, starts a loopback-only service on a free port and opens the browser. Keep the terminal open. Ctrl+C stops the server. To start the service without opening a browser, use the following command.

```bash
bash "Start Studio.command" --no-browser
```

**Manual setup** from the extracted directory with CPython 3.11, tested on macOS. On Windows substitute .venv\Scripts\python.exe for .venv/bin/python. The automated checks also run on Ubuntu. Windows has not been verified.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest -q
.venv/bin/python launch.py
```

No sign-in, market API key or network connection is needed after installation. This is a private local service. Do not expose its port to a network. There is no authentication or exchange connectivity.

## A two-minute demonstration

1. **Apple DCF** starts at $226.27 under the chosen assumptions. Change cost of capital from 8.5 to 7. Run again. The answer moves to $311.79. Review the grid, then choose **Pitch these assumptions**. The new deck reflects your case. Use **Save slides** for an offline copy.
2. **Statistical arbitrage** shows why it is useful to challenge an attractive result. Change trading costs from $0.04 to $0.25 and rerun. The simulated net result falls from $14.03 to $0.29 per Brent barrel.
3. **Order book** accepts your own order sequence. Inspect the tape, then change priority with a replace message. Restore an earlier result under **Saved runs**.

## Choose a project

| Walkthrough | Implementation | Core question |
| --- | --- | --- |
| [Apple DCF](guides/dcf.md) | models/equity.py | Which operating assumptions can explain the market price? |
| [Investment thesis](guides/thesis.md) | models/equity.py and pitch.py | What evidence could overturn the decision? |
| [Options surface](guides/options.md) | models/options.py | What volatility do two-sided quotes imply and how do daily hedge costs matter? |
| [Monte Carlo](guides/monte.md) | models/markets.py | How do empirical and parametric portfolio tails differ? |
| [Statistical arbitrage](guides/pairs.md) | models/markets.py | What survives a lagged signal and explicit execution costs? |
| [Order book](guides/book.md) | models/book.py | Which orders match when price and time compete? |
| [Leveraged buyout](guides/lbo.md) | models/banking.py | How much can cash service and what reaches the sponsor? |
| [Merger model](guides/merger.md) | models/banking.py | Can a transaction dilute EPS before savings arrive? |
| [Rates backtest](guides/rates.md) | models/risk.py and models/markets.py | How does rounding change the breach ranking? |
| [Kellanova deal](guides/offer.md) | models/banking.py and Kellanova.xlsx | Which exit valuation supports the price? |

## How the two versions work

- **Browser demo** · `python build_demo.py` packages ten reference runs, source data, walkthroughs and the calculation modules in a portable HTML file. Edited cases use [Pyodide](https://pyodide.org/) to run those Python functions in the tab. The first run can take longer while libraries load. Runs disappear on refresh. The demo does not call a hosted API. Browser and desktop libraries differ, so floating-point results may differ slightly.
- **Local research service** · FastAPI handles validation, versioned history and exports. Use the setup above for durable receipts, tests and API access. Example request after starting the server, substituting the printed port for PORT.

```bash
curl -X POST http://127.0.0.1:PORT/api/run/dcf -H 'Content-Type: application/json' -d '{"wacc":7.0}'
```

## Backend and exports

- The interface in static/ reads the same validation rules the server uses in catalog.py. Inputs are typed and bounded. Each run generates server-side calculations, chart series, detailed rows, explanatory notes and diagnostics. Browser code handles presentation.
- GET /api/models lists model IDs, defaults and input ranges. POST /api/run/dcf with a JSON body such as `{"wacc":7.0}` runs a scenario. Replace dcf with another ID. Extra fields are rejected. GET /api/history lists the latest 30 distinct results. GET /api/results/{id} retrieves the entire run. Append ?fmt=csv for the primary table. GET /api/pitch/{id} downloads a thesis deck for thesis runs.
- Each different combination of source version, frozen data and inputs produces a content-addressed JSON file under ~/.finance-studio/runs. Identical requests return the original receipt and timestamp. Local writes use a temporary file and atomic replacement. The history limit affects the menu only. Set STUDIO_RUNS to a writable directory before launch to isolate a workspace. Order text is saved too. Use fictional instructions and no personal data.
- The server caps simultaneous uncached calculations at two. Seeded paths and paired resampling make comparisons reproducible within the pinned environment. A single local process is the intended deployment.
- CSV includes the main schedule. The JSON export also includes diagnostics, scenario inputs, order fills or pitch text. The workbook is an independent file and does not receive edits from the browser.
- To regenerate the default slides or handbook after changes run python pitch.py or python handbook.py in the project environment. Restart after editing code or data. The test suite checks the financial equations, replay rules, timing, API and browser bridge. The browser build has its own parity tests.

## Data and limitations

**Frozen public observations.** US Treasury two- and ten-year par rates 2014–25 and U.S. Energy Information Administration daily Brent and WTI benchmarks through December 2025. The options exercise uses 126 **synthetic** two-sided quotes generated by `synthetic_chain.py` to test price inversion and hedge costs. There are no exchange quotes in this release. See the guides for source links, conventions and filters. The optional snapshot.py and treasury_snapshot.py scripts write separate candidates for review. They do not update the active data. The optional Deribit feed is for separate local experiments. Check rights, expiry coverage, labels and tests before replacing any inputs.

**Company disclosures.** The Apple model uses the FY2026 10-K and a historical closing price stored with source URLs in data/apple.json. Kellanova uses the proxy and its supplement. Assumptions, scenarios and research views belong to these examples. The LBO, merger and order flow are hypothetical.

**Attribution.** Sidequest generated the first implementation, tests, documentation and research cases with AI assistance. No professional employment, third-party model validation, trading profits or live execution are claimed. The case studies were designed for learning and review. A working local service is not a production trading platform.
