# S&P 500 stock screener

A Streamlit + Plotly screener for the whole S&P 500 — built for a
value-tilted investor: find steadier businesses with strong cash flows
at sensible prices, instead of chasing momentum.

Sibling of the [bond screener](https://sp-bond-screener.streamlit.app/)
(same stack, same style). It is **not** part of the old sp-finance app.

Five tabs: **Screener**, **Fallen angels**, **Event opportunities**,
**AI Value Flow** and **Index rebalancing**. Event opportunities is a
daily agent-run watchlist of innovation-recognition ideas — see
"Event opportunities" below. AI Value Flow is a dated, sourced map
of who pays whom across the AI compute stack — see "AI Value Flow"
below.

## What it does

- **One Yahoo scan, whole index.** Universe (503 tickers) and GICS
  sectors from Wikipedia; prices and valuation from Yahoo Finance in
  a single batched quote call — forward P/E, trailing P/E,
  price/book, dividend yield, 52-week high/low/change and 50/200-day
  trends, in about 1 second. No logins, no API keys, no per-ticker
  `.info` loops.
- **Presets.** One click sets the filters:
  - **Value + cash flow** — forward P/E ≤ 18, price/book ≤ 3,
    price/FCF ≤ 18, ROE ≥ 12%
  - **Value by degree** — degree score ≥ 60 (see below): the same
    lens scored by distance from the gates instead of pass/fail, so
    near-misses rank instead of tying at 1 of 4
  - **Quality** — ROE ≥ 20%, operating margin ≥ 20%, debt/equity ≤ 1
  - **Dividends** — dividend yield ≥ 2%, debt/equity ≤ 1.5
  - **Momentum** — 6-month return ≥ 10%, within 5% of the 52-week high
  - **All stocks** — clears everything back to the full index
- **Degree score.** Every stock with earnings and cash-flow data
  carries a 0–100 score measuring *distance* from the value+cash-flow
  gates on a log scale (at a gate = 60, half the gate multiple = 90,
  double = 30), across six weighted components: Earn (forward P/E vs
  18x, 25), Cash (price/FCF vs 18x, 25; non-positive FCF scores 0),
  Backing (forward earnings yield minus FCF yield, 15 — near zero
  means earnings are cash, a 5pp gap scores 0), Quality (ROIC, else
  ROE, above 12%, 15), Growth (PEG from forward vs trailing EPS, 10;
  shrinking forward EPS scores 0) and Book (P/B vs 3x, 10 — dropped,
  not zeroed, when buybacks or negative equity make P/B meaningless).
  The composite renormalises over the components present. The old
  binary count survives as the Gates column ("n/4"), and Degree notes
  flag the traps: buyback-distorted P/B, FCF in a capex trough,
  forward EPS below trailing (one-off gains rolling off). Caveats:
  FCF is trailing twelve months, so a capex trough depresses Cash and
  Backing together; forward EPS is a single consensus figure, so
  Growth inherits its one-offs. A ranking aid, not a valuation.
  Worked example (11 Dec 2026 close): Apple and Microsoft both pass
  1 of 4 gates, but degree separates them — Apple 56 (Backing 93,
  Earn 35), Microsoft 46 (Earn 60, Growth 100, Backing 27),
  Alphabet 33 (Earn 61, Cash 0, Growth 0).
- **Filters.** Every filter lives in the main area, in the
  collapsible "Filters" panel in the Screener tab — a sector
  multi-select with **All sectors** first and selected by default,
  plus sliders for forward P/E, price/book, price/FCF, ROE,
  debt/equity, dividend yield, operating margin, market cap, 6-month
  return and distance from the 52-week high. Nothing hides in the
  sidebar, so the screen works the same on an iPad as on a desktop.
  Tap "Filters" shut for the full table.
- **Screener.** Presets at the top, then the filters, then a strip
  showing how many stocks pass and the medians of the passing set
  (forward P/E, price/FCF, ROE), then the sortable table and a CSV
  download. The forward P/E vs ROE scatter (sized by market cap,
  coloured by sector) and the sector medians (full index, before
  filters) live in expanders below the table, so they don't push it
  down. The table has a per-column heatmap (green = attractive on a
  value screen: cheap valuation, strong profitability, deeper fall from
  the 52-week high); only Ticker, Company, Sector, Price and market cap
  stay plain, and the sector summary's median columns are heatmapped
  the same way. The Ticker and Company columns stay pinned on the left
  when you scroll right.
- **Fallen angels.** A separate tab for former darlings: big
  (market cap ≥ $10bn), still-profitable (ROE ≥ 12%, operating margin
  ≥ 10%) companies down ≥ 25% from their 52-week high, with a negative
  6-month return, now trading below the index median forward P/E. The
  fall and ROE cut-offs are adjustable in the tab. A watchlist, not a
  buy list — check *why* it fell before anything else.
- **Index rebalancing.** The last tab, for S&P 500 membership changes,
  built from the published S&P Dow Jones Indices methodology (U.S.
  Indices Methodology, July 2026). It shows the next quarterly
  share/float update date (third Friday of March/June/September/
  December, effective the following Monday), a **removal watchlist**
  of the 15 members most likely to be displaced (score 0–100: 60 pts
  small size, 25 pts negative trailing earnings, 15 pts falling
  6-month return), and an **addition watchlist** of non-members
  passing six numeric gates — market cap ≥ $22.7bn, float-adjusted
  market cap ≥ $11.35bn, free float (IWF) ≥ 0.10, float-adjusted
  liquidity ratio ≥ 0.75, trailing diluted EPS > 0, ≥ 250,000 shares
  traded a month — scored 0–100 on size, earnings yield and liquidity
  headroom, plus a near-miss list of names failing exactly one gate.
  Candidates come from one TradingView scan of the whole US market
  (market cap ≥ $15bn, NYSE/NASDAQ/AMEX, common stock, primary
  listing only), cached 1 day. The tab states the key nuance plainly:
  the S&P 500 has **no scheduled reconstitution** — the committee
  changes members as needed, usually on mergers — the tests apply to
  additions only, and scores are model estimates, not S&P's view.
  Domicile (US incorporation) and the 12-month IPO seasoning are
  **not screened**, so a pass means "passes the numeric tests", not
  "eligible".
- **Event opportunities.** The third tab, for innovation-recognition
  ideas (the Bloom Energy / Cerebras pattern). Every morning a
  scheduled run scans an extended US universe — S&P 500 + MidCap 400
  + SmallCap 600 + every US name over $15bn — for tripwires (+10% in
  a day, volume ≥ 2.5x its 10-day average, new 52-week highs on
  volume), then scores candidates 0–10 on five factors (substance,
  validation, market structure, takeover plausibility,
  growth-adjusted valuation) and writes a dated report to
  `reports/YYYY/` with a rolling watchlist in
  `reports/events-state.json`. The tab shows the watchlist with live
  prices, the latest report, and the framework. An evening tripwire
  check (21:30 GMT) catches anything that moved during the US day.
  Backtest: `reports/2026/events-backtest-2026-12-02.md`.
- **AI Value Flow.** The fourth tab: how value flows across the
  layers — users/products → labs/models → landlords/data centres →
  chip design → foundry/packaging/HBM → power/land. Money flows
  down, compute flows up. It shows the whole stack in one
  multi-layer Sankey (platform → hyperscaler/landlord → chip + HBM
  providers → foundry/fab, GW peak-planned, modelled allocation of
  Epoch totals), the layer map (who collects rent where),
  who builds/rents for whom, AI IT power by
  owner (Epoch AI estimates), chip-design / foundry / HBM shares,
  bottlenecks (power, TSMC CoWoS, HBM), and not-yet-commenced
  leases from the latest filings. It is a **dated snapshot**
  (15 Dec 2026, in `ai_value_flow.py`), not a live feed: every
  figure carries source, date and confidence, press-reported
  figures are labelled and never summed into filed aggregates, and
  analyst estimates carry their method. Source chat and
  claim-by-claim verification:
  `reports/2026/ai-value-flow-source-chat-2026-12-15.md` and
  `reports/2026/ai-value-flow-verification-2026-12-15.md`. A map
  for understanding the web, not a buy list.

## Data source — and its honest limits

- **Primary: Yahoo Finance.** Universe and GICS sectors from
  Wikipedia; prices and valuation from Yahoo's v7 quote endpoint in
  **one batched call for the whole index**, made through yfinance's
  own session (raw requests to Yahoo return 401), via a
  browser-impersonating `curl_cffi` session, with retries. No
  per-ticker `.info` loops — that is exactly what made the old app
  hang on Yahoo rate limits. Yahoo gives real forward P/E (0%
  missing), trailing P/E, price/book, dividend yield, 52-week
  high/low/change and 50/200-day trends in ~1 second.
- **Yahoo 401s from some shared cloud IPs.** On 2026-11-30 the app
  deployed fine but Yahoo returned HTTP 401 from Streamlit Cloud
  while working from a home IP — same Yahoo hostility that bit the
  old app, in a new form. Two defences: the quote call now uses a
  `curl_cffi` Chrome-impersonating session with 3 attempts, and if
  Yahoo still fails, the app falls back to a wider TradingView scan
  for the whole table (forward P/E = price ÷ next-fiscal-year
  forecast EPS; only the 52-week change column is lost) instead of
  showing an error. It only errors if both sources fail.
- **Secondary enrichment: TradingView.** Yahoo's quote object does not
  carry ROE, debt/equity, price/free-cash-flow, margins or 6-month
  return, so one TradingView stock scan (a direct call to the scanner,
  unauthenticated, S&P 500 index, ~500 rows in ~1s) adds those.
  If that scan fails, the app keeps working on Yahoo data alone and
  hides the enrichment-only filters.
- **No revenue-growth filter.** Year-on-year growth fields come back
  blank from both Yahoo and TradingView without a login, so growth is
  judged via margins, ROE and momentum instead.
- **yfinance's own `Screener` is not used** — the class does not exist
  in yfinance 1.8.0 (its screener lives in `yfinance.screener.screen`,
  whose quote objects lack sector/ROE/debt/FCF anyway), and
  `yf.download` for prices took 25s for 30 tickers with several 10s
  timeouts from this machine — too slow and flaky to be the momentum
  source.
- **Nasdaq's api.nasdaq.com screener was tested** (works with browser
  headers) but only returns symbol/name/price/market cap — no
  fundamentals — so it is not used. SEC EDGAR companyfacts (free, no
  key) is raw XBRL with no prices; noted as a possible later
  enrichment, not built on now.
- **Persisted daily snapshot.** Streamlit Cloud containers are
  ephemeral and Yahoo rate-limits their shared IPs, so a cold fetch
  on every redeploy/restart kept failing (401/429) and dropping the
  app to the TradingView fallback. Now a GitHub Action
  (`.github/workflows/refresh-snapshot.yml`, weekdays 21:30 UTC
  after the US close) fetches once and force-pushes
  `snapshot.csv` + `snapshot_meta.json` to the orphan
  `data-snapshot` branch; the app serves that by default (seed copy
  bundled in `data/`), so merges and restarts never touch Yahoo.
  **Refresh data** in the UI still forces a live fetch. No external
  database — 503 rows once a day is a file, not a service. The
  "Data as of" line shows the snapshot time, its age in hours, row
  count, source and origin (daily snapshot / bundled seed snapshot /
  live fetch), and warns when the data is more than one trading
  day old (weekday count; market holidays not modelled).

## Files

- `app.py` — the Streamlit app (UI, presets, filters, charts, tabs)
- `data.py` — the data fetching (Wikipedia, Yahoo, TradingView)
  and the persisted snapshot (`load_snapshot` / `save_snapshot`)
- `scripts/refresh_snapshot.py` + `.github/workflows/` — the daily
  snapshot refresh that publishes to the `data-snapshot` branch
- `events.py` — the event-opportunities scanner: extended universe,
  tripwires, five-factor scoring, price-health rules, state file
- `ai_value_flow.py` — AI Value Flow tab data: layers, disclosed
  rent flows, relationships, capacity, chip/foundry/HBM shares,
  leases; dated and sourced, with validation
- `reports/` — daily event reports, sharded by year
  (`reports/2026/events-2026-12-03.md`), the rolling watchlist
  (`reports/events-state.json`), and the backtest
  (`reports/2026/events-backtest-2026-12-02.md`)
- `test_fetch.py` — run once to verify all three sources
  (`python test_fetch.py`)
- `test_events.py` — tests for the scoring, price-health, tripwire
  and state logic (`python test_events.py`, no network needed)
- `test_ai_value_flow.py` — tests for the AI Value Flow data and
  Sankey (`python test_ai_value_flow.py`, no network needed)
- `requirements.txt`, `README.md`, `.gitignore`
- `Dockerfile`, `.dockerignore`, `DEPLOY.md` — Google Cloud Run
  deployment (see below)

## Event opportunities — the daily run

Two scheduled runs (Europe/London time), set up in Muse:

- **Morning, ~07:00 GMT (full run).** Read
  `reports/events-state.json` and the last 7 daily reports, run the
  tripwire scan (`python -c "from events import scan_tripwires; ..."`),
  review the news and filings behind the top tripwires (by day move,
  then volume), check the IPO/private watch, score new candidates on
  the five factors, update watched names (stage, score, price-health),
  write `reports/YYYY/events-YYYY-MM-DD.md`, update the state file,
  push the changed files to `main` one at a time, and send a short
  chat briefing (top 3 names at most; one line if nothing changed).
- **Evening, ~21:30 GMT (tripwire check).** Re-run the scan after the
  US close; if a big new tripwire fired, do a quick review, update
  the state and today's report, and push. Brief the chat only if
  something material moved — otherwise stay quiet.

The framework (five factors, tiers, price-health and IPO rules) is
documented in `events.py` and in the app's Event opportunities tab.
It was backtested on Bloom Energy and Cerebras
(`reports/2026/events-backtest-2026-12-02.md`): it flags both names
at the right moments and catches the Cerebras fade via the
price-health rule — but the threshold and growth adjustment are
fitted on two examples, so run it against more historical cases
(including a fizzle) before trusting the scores outright.

## Deploy on Streamlit Community Cloud

1. Create a repo (e.g. `stock-screener`), push `app.py`, `data.py`,
   `requirements.txt` and `README.md` to `main`.
2. At [share.streamlit.io](https://share.streamlit.io) → New app →
   repository = your repo, branch = `main`, main file path = `app.py`.
3. Deploy. No secrets needed. It redeploys automatically on every
   push to `main`.

## Deploy on Google Cloud Run (Docker)

See [DEPLOY.md](DEPLOY.md) — build with Cloud Build, deploy with
`gcloud run deploy` in `europe-west2`, no secrets needed. Cloud Run's
free tier (2M requests/month) should cover personal use.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Test the data source

```bash
python test_fetch.py
```

*Not investment advice.*
