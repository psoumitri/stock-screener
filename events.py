"""Event opportunities — tripwire scanner, scoring framework, state IO.

Daily job (see README.md): scan an extended US universe for price and
volume anomalies, score candidates on the five-factor framework
backtested 2026-12-02 on Bloom Energy + Cerebras
(reports/2026/events-backtest-2026-12-02.md), and keep a rolling state
file so each run reasons incrementally from the previous reports.

The quant scan only narrows the field. Substance and validation are
judgements — the daily agent run reads the news behind the tripwires
and scores those by hand. This module supplies the tripwires, the
scoring arithmetic, the price-health rules and the state file.
"""

import io
import json
import time
from pathlib import Path

import pandas as pd
import requests

from data import UA, fetch_tv_candidates, fetch_universe, fetch_yahoo

REPO_ROOT = Path(__file__).resolve().parent
REPORTS_DIR = REPO_ROOT / "reports"
STATE_PATH = REPORTS_DIR / "events-state.json"

# --- Tripwire thresholds (daily scan) --------------------------------------
MCAP_MIN = 500e6            # $500m — below this, moves are mostly noise
PRICE_MIN = 2.0             # avoid penny stocks
DAY_MOVE_MIN = 0.10         # +10% in a day
VOLUME_RATIO_MIN = 2.5      # volume >= 2.5x 10-day average
HIGH_VOLUME_MIN = 1.5       # volume ratio for the new-high tripwire
NEAR_HIGH = 0.98            # price within 2% of the 52-week high
BATCH = 400                 # tickers per Yahoo quote call

# Yahoo quote field names (returned by fetch_yahoo, unrenamed).
PREV_CLOSE = "regularMarketPreviousClose"
VOLUME = "regularMarketVolume"
AVG_VOL_10D = "averageDailyVolume10Day"

WIKI_EXTENDED_URLS = [
    "https://en.wikipedia.org/wiki/List_of_S%26P_400_companies",
    "https://en.wikipedia.org/wiki/List_of_S%26P_600_companies",
]


def fetch_extended_universe():
    """S&P 500 + MidCap 400 + SmallCap 600 from Wikipedia, plus the
    TradingView >= $15bn scan (catches recent IPOs the index lists
    miss — e.g. Cerebras). Returns ticker/company/sector, deduped."""
    frames = [fetch_universe()[["ticker", "company", "sector"]]]
    for url in WIKI_EXTENDED_URLS:
        try:
            html = requests.get(url, headers=UA, timeout=30).text
            tables = pd.read_html(io.StringIO(html), header=0)
            tab = [t for t in tables
                   if "Symbol" in t.columns and "GICS Sector" in t.columns][0]
            out = tab[["Symbol", "Security", "GICS Sector"]].copy()
            out.columns = ["ticker", "company", "sector"]
            out["ticker"] = out["ticker"].str.replace(".", "-", regex=False)
            frames.append(out)
        except Exception as exc:  # noqa: BLE001 — degrade, don't die
            print(f"extended universe: could not load {url} ({exc})")
    try:
        tv = fetch_tv_candidates()
        frames.append(tv[["ticker", "company", "sector"]])
    except Exception as exc:  # noqa: BLE001
        print(f"extended universe: TradingView scan failed ({exc})")
    uni = pd.concat(frames, ignore_index=True).drop_duplicates("ticker")
    return uni.reset_index(drop=True)


def fetch_quotes_chunked(tickers):
    """Batched Yahoo quotes for a long ticker list (400 per call)."""
    frames = []
    for i in range(0, len(tickers), BATCH):
        chunk = tickers[i:i + BATCH]
        try:
            frames.append(fetch_yahoo(chunk))
        except Exception as exc:  # noqa: BLE001
            print(f"quote chunk {i}-{i + len(chunk)} failed ({exc})")
        time.sleep(1)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def flag_tripwires(df):
    """Pure function: given a quote frame, return the flagged subset.

    Needs price, market_cap, previous close, volume, 10-day average
    volume and 52-week high. Adds day_move, volume_ratio, near_high
    and a "tripwire" column naming the fired rule(s)."""
    out = df.copy()
    out = out[(out["market_cap"] >= MCAP_MIN) & (out["price"] >= PRICE_MIN)]
    out["day_move"] = out["price"] / out[PREV_CLOSE] - 1
    out["volume_ratio"] = out[VOLUME] / out[AVG_VOL_10D]
    out["near_high"] = out["price"] >= NEAR_HIGH * out["high_52w"]

    def _rules(row):
        fired = []
        if row["day_move"] >= DAY_MOVE_MIN:
            fired.append(f"+{row['day_move']:.0%} in a day")
        if row["volume_ratio"] >= VOLUME_RATIO_MIN:
            fired.append(f"volume {row['volume_ratio']:.1f}x average")
        if row["near_high"] and row["volume_ratio"] >= HIGH_VOLUME_MIN:
            fired.append("new 52-week high on volume")
        return "; ".join(fired)

    out["tripwire"] = out.apply(_rules, axis=1)
    trips = out[out["tripwire"] != ""].copy()
    return trips.sort_values("day_move", ascending=False)


def scan_tripwires():
    """Run the daily quant scan. Returns (universe, tripwires)."""
    uni = fetch_extended_universe()
    quotes = fetch_quotes_chunked(uni["ticker"].tolist())
    df = uni.merge(quotes, on="ticker", how="inner")
    return uni, flag_tripwires(df)


# --- Scoring framework (backtest 2026-12-02) -------------------------------
def score_candidate(substance, validation, structure, takeover, valuation):
    """Five factors, 0-2 each. Returns (total, tier).

    Tiers: 5 = watch (emerging); 6-7 = event candidate; 8+ = high
    conviction; below 5 = ignore. Valuation is scored on a
    growth-adjusted basis (P/S divided by revenue growth, or forward
    P/E vs earnings growth) — absolute multiples alone missed Bloom
    Energy in November 2025.
    """
    for value in (substance, validation, structure, takeover, valuation):
        if value not in (0, 1, 2):
            raise ValueError("each factor scores 0, 1 or 2")
    total = substance + validation + structure + takeover + valuation
    if total >= 8:
        tier = "high conviction"
    elif total >= 6:
        tier = "event candidate"
    elif total == 5:
        tier = "watch"
    else:
        tier = "ignore"
    return total, tier


def price_health(price_now, price_at_flag, ipo_price=None,
                 days_since_flag=None):
    """Price-health rule. Returns (status, reason).

    "fading" when the price is down more than 30% from the flag price,
    or below the IPO price within 60 days of listing. The fundamental
    score alone did not catch the Cerebras fade — this rule did.
    """
    if price_now < 0.70 * price_at_flag:
        return ("fading",
                f"down {100 * (1 - price_now / price_at_flag):.0f}% "
                f"from flag price ${price_at_flag:.2f}")
    if (ipo_price is not None and price_now < ipo_price
            and (days_since_flag is None or days_since_flag <= 60)):
        return ("fading", f"below IPO price ${ipo_price:.2f}")
    return ("healthy", "")


# --- State file -------------------------------------------------------------
def load_state(path=STATE_PATH):
    """Rolling watchlist state. Empty skeleton if the file is missing."""
    path = Path(path)
    if not path.exists():
        return {"updated": None, "names": {}, "ipo_watch": [],
                "themes": []}
    return json.loads(path.read_text())


def save_state(state, path=STATE_PATH):
    """Write the state file (creates the reports directory if needed)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2, sort_keys=True))


def list_reports(year=None):
    """Daily event reports, newest first. Paths are repo-relative."""
    reports = sorted(
        REPORTS_DIR.glob("[0-9][0-9][0-9][0-9]/events-????-??-??.md"),
        reverse=True)
    if year is not None:
        reports = [p for p in reports if p.parent.name == str(year)]
    return reports


def latest_report_path():
    """Newest daily event report, or None before the first run."""
    reports = list_reports()
    return reports[0] if reports else None
