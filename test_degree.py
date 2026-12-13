"""Unit checks for degree_scores() in data.py.

Run: python3 test_degree.py   (no network, no Streamlit server)

The AAPL/MSFT/GOOGL rows use the 2026-12-11 close figures from the
13 Dec 2026 analysis: the binary gates tie Apple and Microsoft at
1/4; degree scoring must separate them (Microsoft far closer on
earnings distance and growth, Apple far ahead on cash backing), and
Alphabet's shrinking forward EPS must zero its growth score.
"""

import math

import pandas as pd

from data import degree_scores

ROWS = [
    # ticker, fwd_pe, p_book, p_fcf, roe, roic, fcf($bn), mcap($bn),
    # eps_ttm, eps_fwd
    ("AAPL", 32.0, 43.9, 36.2, 142.3, 96.8, 136.1e9, 4920e9, 8.98, 10.58),
    ("MSFT", 18.2, 6.94, 54.5, 34.2, 27.0, 60.0e9, 3270e9, 19.16, 24.17),
    ("GOOGL", 17.5, 5.01, 167.4, 44.3, 24.0, 19.7e9, 3310e9, 18.94, 15.36),
    ("NEGFCF", 12.0, 2.0, -5.0, 20.0, 15.0, -2.0e9, 100e9, 5.0, 6.0),
    ("NEGEQ", 10.0, -1.5, 9.0, -30.0, 8.0, 5.0e9, 50e9, 4.0, 4.4),
    ("NOEPS", 15.0, 2.5, 12.0, 18.0, None, 8.0e9, 80e9, None, None),
    ("VALUE", 9.0, 1.5, 8.0, 25.0, 20.0, 10.0e9, 80e9, 6.0, 7.2),
]
COLS = ["ticker", "fwd_pe", "p_book", "p_fcf", "roe", "roic", "fcf",
        "market_cap", "eps_ttm", "eps_fwd"]


def main():
    df = degree_scores(pd.DataFrame(ROWS, columns=COLS))
    by = df.set_index("ticker")
    print(df[["ticker", "degree_score", "score_earn", "score_cash",
              "score_backing", "score_quality", "score_growth",
              "score_book", "gates_passed"]].to_string(index=False))
    print()
    for _, r in df.iterrows():
        if r["degree_flags"]:
            print(f"{r['ticker']}: {r['degree_flags']}")

    # Binary gates tie AAPL and MSFT at 1/4; degree must separate them.
    assert by.loc["AAPL", "gates_passed"] == "1/4"
    assert by.loc["MSFT", "gates_passed"] == "1/4"
    assert by.loc["MSFT", "score_earn"] > by.loc["AAPL", "score_earn"] + 20
    assert by.loc["AAPL", "score_backing"] > by.loc["MSFT", "score_backing"] + 50
    # Alphabet: forward EPS shrinks -> growth 0; cash trough flagged.
    assert by.loc["GOOGL", "score_growth"] == 0
    assert "capex trough" in by.loc["GOOGL", "degree_flags"]
    assert "one-off" in by.loc["GOOGL", "degree_flags"]
    # Composite ordering on 11 Dec figures: AAPL > MSFT > GOOGL.
    assert by.loc["AAPL", "degree_score"] > by.loc["MSFT", "degree_score"]
    assert by.loc["MSFT", "degree_score"] > by.loc["GOOGL", "degree_score"]
    # Apple's P/B is buyback-distorted: book dropped, flagged, not zeroed.
    assert math.isnan(by.loc["AAPL", "score_book"])
    assert "buybacks" in by.loc["AAPL", "degree_flags"]
    # Edge cases.
    assert by.loc["NEGFCF", "score_cash"] == 0
    assert math.isnan(by.loc["NEGEQ", "score_book"])
    assert "Negative book equity" in by.loc["NEGEQ", "degree_flags"]
    assert math.isnan(by.loc["NOEPS", "score_growth"])
    assert by.loc["NOEPS", "degree_score"] > 0  # composite still computed
    # A clean value stock scores high and passes 4/4.
    assert by.loc["VALUE", "gates_passed"] == "4/4"
    assert by.loc["VALUE", "degree_score"] >= 80
    # All scores within 0-100.
    score_cols = ["degree_score", "score_earn", "score_cash",
                  "score_backing", "score_quality", "score_growth",
                  "score_book"]
    for c in score_cols:
        vals = df[c].dropna()
        assert vals.between(0, 100).all(), c
    print("\nAll degree-score checks passed.")


if __name__ == "__main__":
    main()
