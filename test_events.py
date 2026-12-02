"""Tests for events.py — scoring, price health, tripwires, state IO.

Run: python test_events.py (pure tests, no network, no Streamlit run).
The live scan is exercised separately — see README.md.
"""

import json
import tempfile
from pathlib import Path

import pandas as pd

from events import (flag_tripwires, load_state, price_health, save_state,
                    score_candidate)


def _quote_frame():
    return pd.DataFrame([
        # BE on 1 Dec 2026: +18% on the day, volume ~4.2x average.
        {"ticker": "BE", "price": 227.22, "market_cap": 67.2e9,
         "regularMarketPreviousClose": 192.42,
         "regularMarketVolume": 41_522_200,
         "averageDailyVolume10Day": 10_000_000, "high_52w": 351.28},
        # New 52-week high on 2x volume (+10% day).
        {"ticker": "NEWCO", "price": 99.0, "market_cap": 2.0e9,
         "regularMarketPreviousClose": 90.0,
         "regularMarketVolume": 3_000_000,
         "averageDailyVolume10Day": 1_500_000, "high_52w": 100.0},
        # Quiet name: no rule fires.
        {"ticker": "QUIET", "price": 50.0, "market_cap": 5.0e9,
         "regularMarketPreviousClose": 49.5,
         "regularMarketVolume": 1_000_000,
         "averageDailyVolume10Day": 1_200_000, "high_52w": 80.0},
        # Big move but a penny stock — excluded by the price floor.
        {"ticker": "PENNY", "price": 1.50, "market_cap": 600e6,
         "regularMarketPreviousClose": 1.0,
         "regularMarketVolume": 50_000_000,
         "averageDailyVolume10Day": 1_000_000, "high_52w": 2.0},
        # Big move but below the $500m market-cap floor.
        {"ticker": "TINY", "price": 25.0, "market_cap": 100e6,
         "regularMarketPreviousClose": 20.0,
         "regularMarketVolume": 5_000_000,
         "averageDailyVolume10Day": 1_000_000, "high_52w": 30.0},
    ])


def test_scoring():
    # Backtest cases (see reports/2026/events-backtest-2026-12-02.md).
    assert score_candidate(2, 1, 1, 1, 1) == (6, "event candidate")  # BE Nov 25
    assert score_candidate(2, 2, 1, 1, 1) == (7, "event candidate")  # BE Apr 26
    assert score_candidate(2, 2, 1, 2, 0) == (7, "event candidate")  # CBRS pre-IPO
    assert score_candidate(2, 2, 2, 2, 2) == (10, "high conviction")
    assert score_candidate(1, 1, 1, 1, 1) == (5, "watch")
    assert score_candidate(1, 0, 1, 0, 0) == (2, "ignore")
    try:
        score_candidate(3, 1, 1, 1, 1)
    except ValueError:
        pass
    else:
        raise AssertionError("factor > 2 should raise ValueError")


def test_price_health():
    assert price_health(227.22, 103.55)[0] == "healthy"  # BE today
    status, _ = price_health(116.77, 185.0, ipo_price=185.0,
                             days_since_flag=30)  # CBRS fade
    assert status == "fading"
    assert price_health(65.0, 100.0)[0] == "fading"  # -35% from flag
    # Below IPO price but more than 60 days out: not a fade by this rule.
    assert price_health(150.0, 185.0, ipo_price=185.0,
                        days_since_flag=90)[0] == "healthy"


def test_tripwires():
    trips = flag_tripwires(_quote_frame())
    assert set(trips["ticker"]) == {"BE", "NEWCO"}
    be = trips[trips["ticker"] == "BE"].iloc[0]
    assert "+18% in a day" in be["tripwire"]
    assert "volume 4.2x average" in be["tripwire"]
    newco = trips[trips["ticker"] == "NEWCO"].iloc[0]
    assert "new 52-week high on volume" in newco["tripwire"]


def test_state_roundtrip():
    state = {"updated": "2026-12-02",
             "names": {"BE": {"stage": "surging", "score": 7}},
             "ipo_watch": [], "themes": []}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "events-state.json"
        save_state(state, path)
        assert load_state(path) == state
        assert json.loads(path.read_text())["names"]["BE"]["score"] == 7


if __name__ == "__main__":
    test_scoring()
    test_price_health()
    test_tripwires()
    test_state_roundtrip()
    print("all events tests passed")
