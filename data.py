"""Data fetching for the stock screener — no Streamlit UI code here,
so test_fetch.py can import it directly.

Sources:
- Universe + GICS sectors: Wikipedia S&P 500 list (cached 1 day).
- Prices/valuation/dividends/momentum: Yahoo Finance v7 quote, ONE
  batched call for the whole index via yfinance's own authenticated
  session (raw requests to Yahoo return 401). No per-ticker .info loops.
- Enrichment: one TradingView stock scan for the fields Yahoo's quote
  object does not carry (ROE, debt/equity, price/FCF, margins, 6m return).
"""

import io

import pandas as pd
import requests
import streamlit as st
from tradingview_screener import Query
from yfinance.data import YfData

WIKI_URL = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/91.0.4472.124 Safari/537.36"}

YAHOO_FIELDS = [
    "symbol", "shortName", "regularMarketPrice", "marketCap",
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
    """One batched Yahoo quote call for the whole index."""
    res = YfData().get_raw_json(
        "https://query1.finance.yahoo.com/v7/finance/quote",
        params={"symbols": ",".join(tickers), "fields": ",".join(YAHOO_FIELDS)},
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
