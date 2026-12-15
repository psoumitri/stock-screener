"""Tests for the persisted data snapshot in data.py.

Run: python test_snapshot.py (no network: fetchers are stubbed).
"""

import datetime
import tempfile

import pandas as pd

import data


def _result(source="yahoo"):
    return {
        "df": pd.DataFrame({"ticker": ["AAA", "BBB"],
                            "price": [10.0, 20.0],
                            "market_cap": [1e9, 2e9]}),
        "source": source, "enriched": True,
        "fetched_at": datetime.datetime(
            2026, 12, 15, 21, 30, tzinfo=datetime.timezone.utc),
        "yahoo_error": None, "enrich_error": None,
    }


def test_snapshot_roundtrip():
    with tempfile.TemporaryDirectory() as tmp:
        meta = data.save_snapshot(_result(), directory=tmp)
        assert meta["rows"] == 2 and meta["source"] == "yahoo"
        import json
        import os
        with open(os.path.join(tmp, "snapshot_meta.json")) as fh:
            assert json.load(fh) == meta
        df = pd.read_csv(os.path.join(tmp, "snapshot.csv"))
        assert list(df["ticker"]) == ["AAA", "BBB"]


def test_load_live_table_yahoo_path():
    data.fetch_universe = lambda: pd.DataFrame(
        {"ticker": ["AAA"], "company": ["A"], "sector": ["S"],
         "industry": ["I"]})
    data.fetch_yahoo = lambda tickers: pd.DataFrame(
        {"ticker": ["AAA"], "price": [10.0], "market_cap": [1e9]})
    data.fetch_tv_enrichment = lambda: pd.DataFrame(
        {"ticker": ["AAA"], "fcf": [5e7]})
    out = data.load_live_table()
    assert out["source"] == "yahoo" and out["enriched"]
    assert out["df"].iloc[0]["fcf_yield"] == 5.0


def test_load_live_table_tv_fallback():
    data.fetch_universe = lambda: pd.DataFrame(
        {"ticker": ["AAA"], "company": ["A"], "sector": ["S"],
         "industry": ["I"]})

    def boom(tickers):
        raise RuntimeError("HTTP 429")
    data.fetch_yahoo = boom
    data.fetch_tv_full = lambda: pd.DataFrame(
        {"ticker": ["AAA"], "price": [10.0], "market_cap": [1e9],
         "fcf": [5e7]})
    out = data.load_live_table()
    assert out["source"] == "tradingview" and out["enriched"]
    assert "429" in str(out["yahoo_error"])


if __name__ == "__main__":
    test_snapshot_roundtrip()
    test_load_live_table_yahoo_path()
    test_load_live_table_tv_fallback()
    print("test_snapshot: all tests passed")
