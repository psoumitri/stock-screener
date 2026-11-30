"""Fetch test for the stock screener — run once, print real numbers.

Usage: python test_fetch.py
"""

import time

from data import fetch_tv_enrichment, fetch_universe, fetch_yahoo

t0 = time.time()
universe = fetch_universe()
print(f"Wikipedia universe: {len(universe)} tickers, "
      f"{universe['sector'].nunique()} GICS sectors, "
      f"elapsed={round(time.time() - t0, 1)}s")

t0 = time.time()
yahoo = fetch_yahoo(universe["ticker"].tolist())
print(f"Yahoo quote: rows={len(yahoo)} elapsed={round(time.time() - t0, 1)}s")
print("Yahoo null % (key fields):")
print((yahoo[["price", "market_cap", "pe_ttm", "fwd_pe", "p_book",
              "div_yield", "ret_52w", "beta"]].isna().mean() * 100)
      .round(1).to_string())

t0 = time.time()
try:
    tv = fetch_tv_enrichment()
    print(f"TradingView enrichment: rows={len(tv)} "
          f"elapsed={round(time.time() - t0, 1)}s")
    print("TV null %:")
    print((tv[["roe", "debt_equity", "p_fcf", "op_margin", "ret_6m"]]
           .isna().mean() * 100).round(1).to_string())
    merged = universe.merge(yahoo, on="ticker", how="left").merge(
        tv, on="ticker", how="left")
except Exception as exc:  # noqa: BLE001
    print(f"TradingView enrichment FAILED: {exc}")
    merged = universe.merge(yahoo, on="ticker", how="left")
print(f"merged rows={len(merged)}; "
      f"forward P/E median={merged['fwd_pe'].median():.1f}")
print(merged[["ticker", "fwd_pe", "pe_ttm", "div_yield"]].head(5).to_string())
