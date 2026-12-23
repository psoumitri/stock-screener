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
    assert out["origin"] == "live" and not out["snapshot"]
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
    assert out["origin"] == "live" and not out["snapshot"]
    assert out["source"] == "tradingview" and out["enriched"]
    assert "429" in str(out["yahoo_error"])


def _utc(y, m, d, hh=21, mm=30):
    return datetime.datetime(y, m, d, hh, mm,
                             tzinfo=datetime.timezone.utc)


def test_data_freshness():
    # 2026-12-14 is a Monday; snapshot taken Mon 21:30 UTC.
    fetched = _utc(2026, 12, 14)
    same = data.data_freshness(fetched, now=_utc(2026, 12, 14, 23, 30))
    assert same["age_hours"] == 2.0
    assert same["trading_days_old"] == 0 and not same["stale"]
    # Next trading day: still fresh.
    tue = data.data_freshness(fetched, now=_utc(2026, 12, 15, 9, 0))
    assert tue["trading_days_old"] == 1 and not tue["stale"]
    assert abs(tue["age_hours"] - 11.5) < 1e-9
    # Two trading days on: stale.
    wed = data.data_freshness(fetched, now=_utc(2026, 12, 16, 9, 0))
    assert wed["trading_days_old"] == 2 and wed["stale"]


def test_data_freshness_weekend():
    # Friday 2026-12-18 snapshot: fresh through the weekend and
    # Monday, stale on Tuesday.
    fetched = _utc(2026, 12, 18)
    for day in (19, 20, 21):  # Sat, Sun, Mon
        out = data.data_freshness(fetched, now=_utc(2026, 12, day, 9, 0))
        assert not out["stale"], day
    tue = data.data_freshness(fetched, now=_utc(2026, 12, 22, 9, 0))
    assert tue["trading_days_old"] == 2 and tue["stale"]
    # Age in hours still counts the weekend.
    mon = data.data_freshness(fetched, now=_utc(2026, 12, 21, 21, 30))
    assert mon["age_hours"] == 72.0


def test_snapshot_origins():
    meta = {"source": "yahoo", "enriched": True,
            "fetched_at": "2026-12-15T21:30:00+00:00", "rows": 1}
    df = pd.DataFrame({"ticker": ["AAA"]})
    remote = data._snapshot_result(df, meta, origin="remote_snapshot")
    seed = data._snapshot_result(df, meta, origin="seed_snapshot")
    assert remote["origin"] == "remote_snapshot" and remote["snapshot"]
    assert seed["origin"] == "seed_snapshot" and seed["snapshot"]
    assert data.ORIGIN_LABELS["live"] == "live fetch"
    assert data.ORIGIN_LABELS["remote_snapshot"] == "daily snapshot"
    assert data.ORIGIN_LABELS["seed_snapshot"] == \
        "bundled seed snapshot"


if __name__ == "__main__":
    test_snapshot_roundtrip()
    test_load_live_table_yahoo_path()
    test_load_live_table_tv_fallback()
    test_data_freshness()
    test_data_freshness_weekend()
    test_snapshot_origins()
    print("test_snapshot: all tests passed")
