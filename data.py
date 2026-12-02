"""Data fetching for the stock screener — no Streamlit UI code here,
so test_fetch.py can import it directly.

Sources:
- Universe + GICS sectors: Wikipedia S&P 500 list (cached 1 day).
- Prices/valuation/dividends/momentum: Yahoo Finance v7 quote, ONE
  batched call for the whole index via yfinance's own session (raw
  requests to Yahoo return 401). No per-ticker .info loops.
  Yahoo is flaky from shared cloud IPs — it returned HTTP 401 from
  Streamlit Cloud on 2026-11-30 while working fine from a home IP —
  so the quote call runs through a curl_cffi session impersonating
  Chrome, with retries.
- Enrichment: one TradingView stock scan for the fields Yahoo's quote
  object does not carry (ROE, debt/equity, price/FCF, margins, 6m return).
- Fallback: if Yahoo fails outright, one wider TradingView scan
  supplies the whole table itself (price, market cap, trailing P/E,
  forward P/E computed from next-fiscal-year forecast EPS, P/B,
  dividend yield, ROE, debt, P/FCF, margins, 6m return, 52w high/low,
  beta). The only casualty is the 52-week change column.
"""

import io
import math
import time

import pandas as pd
import requests
import streamlit as st
from tradingview_screener import Column, Query
from yfinance.data import YfData

WIKI_URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/91.0.4472.124 Safari/537.36"}

YAHOO_FIELDS = [
    "symbol", "shortName", "regularMarketPrice", "marketCap",
    "regularMarketPreviousClose", "regularMarketVolume",
    "averageDailyVolume10Day",
    "trailingPE", "forwardPE", "priceToBook", "dividendYield",
    "trailingAnnualDividendYield", "epsForward", "epsTrailingTwelveMonths",
    "bookValue", "fiftyTwoWeekHigh", "fiftyTwoWeekLow",
    "fiftyTwoWeekChangePercent", "fiftyDayAverageChangePercent",
    "twoHundredDayAverageChangePercent", "beta", "sharesOutstanding",
]

TV_FIELDS = ["name", "return_on_equity", "debt_to_equity",
             "price_free_cash_flow_ttm", "operating_margin_ttm",
             "gross_margin_ttm", "free_cash_flow_ttm",
             "Perf.6M", "Perf.3M"]

# NOTE 2026-12-01: Streamlit Cloud served a stale data.py after the
# rebalancing push (live app.py imported names the deployed data.py did
# not have, though main was correct). This comment forces a clean
# redeploy from current main.
# --- S&P 500 index-rebalancing constants --------------------------------
# From the S&P Dow Jones Indices U.S. Indices Methodology (July 2026).
# These are the ADDITION thresholds; a member that later falls below
# them is NOT automatically removed (see the tab's methodology note).
SP500_ADD_MCAP_MIN = 22.7e9        # total company market cap, USD
SP500_ADD_FLOAT_MCAP_MIN = 11.35e9  # float-adjusted market cap (>= 50%)
SP500_ADD_IWF_MIN = 0.10            # investable weight factor (free float)
SP500_ADD_LIQUIDITY_MIN = 0.75      # annual dollar value traded /
                                    # float-adjusted market cap
SP500_ADD_MIN_MONTHLY_SHARES = 250_000  # shares traded, each of last 6 months
# Server-side floor for the candidate scan: below the threshold, to
# catch near-threshold names for the near-miss list.
CANDIDATE_MCAP_FLOOR = 15e9

# TradingView symbols that are not listed US equities at all. TradingView
# carries a private-share tracker for SpaceX under SPCX; it is not a
# listed company and can never be S&P-eligible, so it is excluded.
KNOWN_NON_LISTED = {"SPCX"}

TV_CANDIDATE_FIELDS = [
    "name", "description", "sector", "exchange", "close",
    "market_cap_basic", "price_earnings_ttm",
    "earnings_per_share_diluted_ttm", "float_shares_outstanding",
    "average_volume_30d_calc", "average_volume_10d_calc", "volume",
    "type", "typespecs", "is_primary",
]


@st.cache_data(ttl=86400, show_spinner=False)
def fetch_tv_candidates():
    """One TradingView scan of the whole US market for S&P 500 candidates.

    Server-side filter: market cap >= $15bn on NYSE/NASDAQ/AMEX (below
    the $22.7bn addition threshold, so near-threshold names are caught).
    Then, client-side: common stock only (drops preferred depositary
    shares, units and funds), primary listing only (drops secondary
    share classes), type "stock" only (drops ADRs/depositary receipts
    and funds), and the known non-listed tracker SPCX. S&P 500 members
    are NOT excluded here — the caller does that against its universe.

    Field coverage measured 2026-12-01 (871 rows): market cap, close,
    sector, exchange, volume 100%; diluted EPS TTM 99.2%; trailing P/E
    93.3%; float shares 97.6%; 30d average volume 99.7%.
    "shares_outstanding" is 0% unauthenticated, so the IWF proxy is
    float market cap / total market cap instead.
    """
    _, df = (
        Query()
        .set_markets("america")
        .where(Column("market_cap_basic") >= CANDIDATE_MCAP_FLOOR,
               Column("exchange").isin(["NYSE", "NASDAQ", "AMEX"]))
        .select(*TV_CANDIDATE_FIELDS)
        .order_by("market_cap_basic", ascending=False)
        .limit(1000)
        .get_scanner_data()
    )
    if len(df) == 0:
        raise RuntimeError("TradingView returned 0 rows")
    df = df.drop(columns=["ticker"]).rename(columns={
        "name": "ticker", "description": "company", "close": "price",
        "market_cap_basic": "market_cap",
        "price_earnings_ttm": "pe_ttm",
        "earnings_per_share_diluted_ttm": "eps_ttm",
    })
    df = df[
        (df["type"] == "stock")
        & (df["is_primary"] == True)  # noqa: E712 — TV returns booleans
        & (df["typespecs"].apply(
            lambda v: isinstance(v, list) and v == ["common"]))
        & (~df["ticker"].isin(KNOWN_NON_LISTED))
    ]
    return df[["ticker", "company", "sector", "exchange", "price",
               "market_cap", "pe_ttm", "eps_ttm",
               "float_shares_outstanding",
               "average_volume_30d_calc", "average_volume_10d_calc",
               "volume"]]


def next_sp500_share_update(today=None):
    """Next quarterly S&P 500 share/float update.

    Share and IWF updates take effect after the close on the third
    Friday of March, June, September and December; the new shares are
    effective from the following Monday. Returns
    (third_friday, effective_monday) as datetime.date objects.
    """
    import calendar
    import datetime

    today = today or datetime.date.today()
    for year in (today.year, today.year + 1):
        for month in (3, 6, 9, 12):
            # Third Friday = first Friday of the month + 14 days.
            first = datetime.date(year, month, 1)
            first_friday = first + datetime.timedelta(
                days=(calendar.FRIDAY - first.weekday()) % 7)
            third_friday = first_friday + datetime.timedelta(days=14)
            if third_friday >= today:
                return third_friday, third_friday + datetime.timedelta(days=3)
    raise RuntimeError("no quarterly share-update date found")


def removal_scores(members):
    """Removal-risk score (0-100) for current S&P 500 members.

    The index has no scheduled reconstitution and no automatic removal,
    so this is a displacement model, not a prediction: when a larger
    eligible company needs a seat, the committee swaps out a small
    member — usually a small, loss-making, falling one. Formula:
      size       60 pts: 60 * (1 - market-cap percentile in the index)
                        smallest member ~60, largest ~0
      earnings   25 pts: trailing P/E < 0 (negative trailing earnings)
      momentum   15 pts: 15 * clip(-6m return / 50%, 0, 1)
    Returns the frame with "vs_threshold" (market cap / $22.7bn) and
    "removal_score" added.
    """
    out = members.copy()
    out["vs_threshold"] = out["market_cap"] / SP500_ADD_MCAP_MIN
    mcap_pct = out["market_cap"].rank(pct=True)
    size_pts = 60 * (1 - mcap_pct)
    earnings_pts = (out["pe_ttm"] < 0).fillna(False).astype(float) * 25
    momentum_pts = 15 * (-out["ret_6m"] / 50).clip(0, 1)
    out["removal_score"] = (size_pts + earnings_pts + momentum_pts).round()
    return out


def addition_watchlist(candidates):
    """Gate and score non-member candidates for S&P 500 addition.

    Gates (all must pass; a candidate failing one is a near miss):
      size      total market cap >= $22.7bn
      float     float-adjusted market cap >= $11.35bn
                (float shares x price; float shares 97.6% covered)
      iwf       float market cap / total market cap >= 0.10
                (proxy — "shares_outstanding" is blank unauthenticated)
      eps       trailing diluted EPS > 0 (proxy for the GAAP net-income
                test, which needs the last quarter AND the last four
                quarters positive — not available in this data)
      liquidity annual dollar value traded / float-adjusted market cap
                >= 0.75, with annual dollar value traded approximated
                as 30-day average daily volume x price x 252
      volume    >= 250,000 shares traded a month, approximated as
                30-day average daily volume x 21 trading days
    Addition score (0-100, passers only):
      size       40 pts: log10(market cap / $22.7bn), capped at 1
                        ($22.7bn -> 0, $227bn -> 40)
      earnings   30 pts: earnings yield (1 / trailing P/E) / 8%, capped
      liquidity  30 pts: (liquidity ratio - 0.75) / 2.25, capped
                        (0.75 -> 0, 3.0 or more -> 30)
    Returns (passers, near_misses): passers carry "addition_score"
    and "gates" ("6/6"); near misses (exactly one gate failed) carry
    "failed_gate". Domicile (US incorporation) and IPO seasoning
    (>= 12 months) are NOT screened — no free unauthenticated field
    carries them — so a pass here means "passes the numeric tests",
    not "eligible".
    """
    out = candidates.copy()
    out["float_mcap"] = out["float_shares_outstanding"] * out["price"]
    out["iwf_proxy"] = out["float_mcap"] / out["market_cap"]
    avg_vol = out["average_volume_30d_calc"].fillna(
        out["average_volume_10d_calc"])
    out["avg_vol"] = avg_vol
    out["liq_ratio"] = avg_vol * out["price"] * 252 / out["float_mcap"]
    gates = pd.DataFrame({
        "size": out["market_cap"] >= SP500_ADD_MCAP_MIN,
        "float": out["float_mcap"] >= SP500_ADD_FLOAT_MCAP_MIN,
        "iwf": out["iwf_proxy"] >= SP500_ADD_IWF_MIN,
        "eps": out["eps_ttm"] > 0,
        "liquidity": out["liq_ratio"] >= SP500_ADD_LIQUIDITY_MIN,
        "volume": avg_vol * 21 >= SP500_ADD_MIN_MONTHLY_SHARES,
    })
    out["gates_passed"] = gates.sum(axis=1)
    gate_labels = {
        "size": "Market cap < $22.7bn",
        "float": "Float market cap < $11.35bn",
        "iwf": "Free float (IWF) < 10%",
        "eps": "Trailing EPS ≤ 0 (loss-making)",
        "liquidity": "Liquidity ratio < 0.75",
        "volume": "Volume < 250k shares/month",
    }
    failed = gates.apply(
        lambda row: [gate_labels[g] for g in gates.columns if not row[g]],
        axis=1)
    out["failed_gate"] = failed.apply(
        lambda v: "; ".join(v) if v else "")

    passing = out[out["gates_passed"] == 6].copy()
    size_pts = (out["market_cap"] / SP500_ADD_MCAP_MIN).apply(
        lambda r: math.log10(r) if r > 0 else 0).clip(0, 1)
    earn_yield = (1 / out["pe_ttm"]).where(out["pe_ttm"] > 0, 0)
    earn_pts = (earn_yield / 0.08).clip(0, 1)
    liq_pts = ((out["liq_ratio"] - SP500_ADD_LIQUIDITY_MIN) / 2.25).clip(0, 1)
    passing["addition_score"] = (
        40 * size_pts + 30 * earn_pts + 30 * liq_pts).round()
    passing["gates"] = "6/6"

    near = out[out["gates_passed"] == 5].copy()
    return passing, near


# Everything the table needs, for the TradingView fallback path.
TV_FULL_FIELDS = [
    "name", "close", "market_cap_basic", "price_earnings_ttm",
    "price_book_ratio", "dividends_yield_current",
    "earnings_per_share_forecast_next_fy", "return_on_equity",
    "debt_to_equity", "price_free_cash_flow_ttm",
    "operating_margin_ttm", "gross_margin_ttm", "free_cash_flow_ttm",
    "Perf.6M", "Perf.3M", "price_52_week_high", "price_52_week_low",
    "beta_1_year",
]


def _yahoo_session():
    """A browser-impersonating session for Yahoo, or None to use default."""
    try:
        from curl_cffi import requests as _crequests
        return _crequests.Session(impersonate="chrome")
    except Exception:  # noqa: BLE001 — curl_cffi missing: plain session
        return None


@st.cache_data(ttl=86400, show_spinner=False)
def fetch_universe():
    """S&P 500 list from Wikipedia: ticker, company, GICS sector."""
    html = requests.get(WIKI_URL, headers=UA, timeout=30).text
    tables = pd.read_html(io.StringIO(html), header=0)
    sp = [t for t in tables
          if "Symbol" in t.columns and "GICS Sector" in t.columns][0]
    out = sp[["Symbol", "Security", "GICS Sector", "GICS Sub-Industry"]].copy()
    out.columns = ["ticker", "company", "sector", "industry"]
    out["ticker"] = out["ticker"].str.replace(".", "-", regex=False)
    return out


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_yahoo(tickers):
    """One batched Yahoo quote call for the whole index, with retries."""
    last_exc = None
    for attempt in range(3):
        try:
            session = _yahoo_session()
            client = YfData(session=session) if session is not None else YfData()
            res = client.get_raw_json(
                "https://query1.finance.yahoo.com/v7/finance/quote",
                params={"symbols": ",".join(tickers),
                        "fields": ",".join(YAHOO_FIELDS)},
            )
            rows = res.get("quoteResponse", {}).get("result", [])
            if not rows:
                raise RuntimeError("Yahoo quote endpoint returned no rows")
            df = pd.DataFrame(rows).rename(columns={
                "symbol": "ticker", "regularMarketPrice": "price",
                "marketCap": "market_cap", "trailingPE": "pe_ttm",
                "forwardPE": "fwd_pe", "priceToBook": "p_book",
                "dividendYield": "div_yield",
                "fiftyTwoWeekHigh": "high_52w", "fiftyTwoWeekLow": "low_52w",
                "fiftyTwoWeekChangePercent": "ret_52w",
                "fiftyDayAverageChangePercent": "vs_50d",
                "twoHundredDayAverageChangePercent": "vs_200d",
            })
            return df
        except Exception as exc:  # noqa: BLE001 — retry, then raise
            last_exc = exc
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Yahoo quote endpoint failed after 3 attempts ({last_exc})")


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_tv_enrichment():
    """One TradingView scan for the fields Yahoo's quote lacks."""
    _, df = (
        Query()
        .set_index("SYML:SP;SPX")
        .select(*TV_FIELDS)
        .order_by("market_cap_basic", ascending=False)
        .limit(510)
        .get_scanner_data()
    )
    if len(df) == 0:
        raise RuntimeError("TradingView returned 0 rows")
    # The scan returns BOTH an exchange-prefixed 'ticker' column and a
    # 'name' column — drop the former before renaming 'name' to 'ticker',
    # or the frame ends up with two 'ticker' columns and merges fail.
    df = df.drop(columns=["ticker"]).rename(columns={
        "name": "ticker", "return_on_equity": "roe",
        "debt_to_equity": "debt_equity", "price_free_cash_flow_ttm": "p_fcf",
        "operating_margin_ttm": "op_margin", "gross_margin_ttm": "gross_margin",
        "free_cash_flow_ttm": "fcf", "Perf.6M": "ret_6m", "Perf.3M": "ret_3m",
    })
    return df[["ticker", "roe", "debt_equity", "p_fcf", "op_margin",
               "gross_margin", "fcf", "ret_6m", "ret_3m"]]


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_tv_full():
    """Whole-table fallback from one TradingView scan (when Yahoo fails).

    Forward P/E is price / next-fiscal-year forecast EPS, computed here
    (TradingView's own price_earnings_forward is blank unauthenticated).
    Dividend yield and P/E come back in the same units as Yahoo's quote
    (percent for yield, ratio for P/E). No 52-week change column: the
    scan's 1-year performance field is blank unauthenticated.
    """
    _, df = (
        Query()
        .set_index("SYML:SP;SPX")
        .select(*TV_FULL_FIELDS)
        .order_by("market_cap_basic", ascending=False)
        .limit(510)
        .get_scanner_data()
    )
    if len(df) == 0:
        raise RuntimeError("TradingView returned 0 rows")
    df = df.drop(columns=["ticker"]).rename(columns={
        "name": "ticker", "close": "price", "market_cap_basic": "market_cap",
        "price_earnings_ttm": "pe_ttm", "price_book_ratio": "p_book",
        "dividends_yield_current": "div_yield",
        "earnings_per_share_forecast_next_fy": "eps_next_fy",
        "return_on_equity": "roe", "debt_to_equity": "debt_equity",
        "price_free_cash_flow_ttm": "p_fcf",
        "operating_margin_ttm": "op_margin",
        "gross_margin_ttm": "gross_margin", "free_cash_flow_ttm": "fcf",
        "Perf.6M": "ret_6m", "Perf.3M": "ret_3m",
        "price_52_week_high": "high_52w", "price_52_week_low": "low_52w",
        "beta_1_year": "beta",
    })
    df["fwd_pe"] = (df["price"] / df["eps_next_fy"]).where(df["eps_next_fy"] > 0)
    return df[["ticker", "price", "market_cap", "pe_ttm", "fwd_pe", "p_book",
               "div_yield", "roe", "debt_equity", "p_fcf", "op_margin",
               "gross_margin", "fcf", "ret_6m", "ret_3m",
               "high_52w", "low_52w", "beta"]]
