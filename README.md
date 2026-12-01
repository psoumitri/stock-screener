# S&P 500 stock screener

A Streamlit + Plotly screener for the whole S&P 500 — built for a
value-tilted investor: find steadier businesses with strong cash flows
at sensible prices, instead of chasing momentum.

Sibling of the [bond screener](https://sp-bond-screener.streamlit.app/)
(same stack, same style). It is **not** part of the old sp-finance app.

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
  - **Quality** — ROE ≥ 20%, operating margin ≥ 20%, debt/equity ≤ 1
  - **Dividends** — dividend yield ≥ 2%, debt/equity ≤ 1.5
  - **Momentum** — 6-month return ≥ 10%, within 5% of the 52-week high
  - **All stocks** — clears everything back to the full index
- **Filters.** Sidebar sliders for forward P/E, price/book,
  price/FCF, ROE, debt/equity, dividend yield, operating margin,
  market cap, 6-month return and distance from the 52-week high —
  plus a sector multi-select with **All sectors** first and selected
  by default. The sector picker lives in a collapsible "Filters"
  section above the tables, so it can be hidden for more table space
  on small screens.
- **Results.** Sortable table, a forward P/E vs ROE scatter (sized by
  market cap, coloured by sector), a sector summary tab (median
  valuation, profitability, yield and momentum per sector), and a CSV
  download. The table has a per-column heatmap (green = attractive on a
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
- **Index rebalancing.** A fourth tab for S&P 500 membership changes,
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
  return, so one TradingView stock scan (`tradingview-screener`
  3.2.2, unauthenticated, S&P 500 index, ~500 rows in ~1s) adds those.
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
- Data is cached for 1 hour (universe 1 day); use **Refresh data** to
  re-scan.

## Files

- `app.py` — the Streamlit app (UI, presets, filters, charts)
- `data.py` — the data fetching (Wikipedia, Yahoo, TradingView)
- `test_fetch.py` — run once to verify all three sources
  (`python test_fetch.py`)
- `requirements.txt`, `README.md`
- `Dockerfile`, `.dockerignore`, `DEPLOY.md` — Google Cloud Run
  deployment (see below)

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
