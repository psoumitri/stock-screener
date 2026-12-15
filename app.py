"""S&P 500 stock screener — Streamlit + Plotly.

PRIMARY data source: Yahoo Finance, via yfinance's own session —
one batched quote call for all ~500 S&P 500 names (no per-ticker
.info loops; that is exactly what rate-limited the old app).
Universe + GICS sectors come from Wikipedia.

SECONDARY enrichment (best-effort): one TradingView stock scan adds
the four fields Yahoo's quote object does not carry — return on
equity, debt/equity, price/free-cash-flow and operating margin, plus
6-month return. If that call fails, the app still works on Yahoo
alone and the enrichment-only filters are hidden.

Layout: one screen per job, in the order you use them. The Screener
tab holds the presets, all the filters and the results table — nothing
hides in the sidebar, so it works the same on an iPad as on a desktop.
Fallen angels and Event opportunities are the idea lists; AI Value
Flow is the dated, sourced map of who pays whom across the AI
compute stack (static snapshot in ai_value_flow.py, not a live
feed); Index rebalancing is the quarterly index mechanics, kept
last. Sector medians live inside the Screener tab, not as a tab of
their own.

See README.md for the honest limitations.
"""

import datetime

import pandas as pd
import plotly.express as px
import streamlit as st

from data import (SP500_ADD_MCAP_MIN, addition_watchlist, degree_scores,
                   fetch_tv_candidates, fetch_tv_enrichment, fetch_tv_full,
                   fetch_universe, fetch_yahoo, next_sp500_share_update,
                   removal_scores)
from ai_value_flow import (AI_CHIP_SHARE, AI_CHIP_SHARE_NOTE, AS_OF,
                           BOTTLENECKS, CAPACITY_GW, CORRECTIONS,
                           FOUNDRY_NOTE, FOUNDRY_SHARE, HBM_SHARE,
                           KEY_NUMBERS, LAYERS, LEASES_NOT_COMMENCED,
                           LEASES_NOTE, RELATIONSHIPS, RENT_FLOWS,
                           MULTILAYER_NOTE, RENTER_CAPACITY,
                           multilayer_sankey, rent_sankey, rent_totals)
from events import latest_report_path, list_reports, load_state

ALL_SECTORS = "All sectors"

# Wide defaults = "no filter". A filter is only applied when its control
# is set stricter than the wide default, so "All stocks" really shows
# the whole index.
WIDE = {
    "fwd_pe_max": 100.0, "pb_max": 20.0, "pfcf_max": 200.0,
    "roe_min": -20.0, "de_max": 5.0, "div_min": 0.0, "opm_min": -20.0,
    "mcap_min": 0.0, "ret6m_min": -100.0, "from52w_max": 100.0,
    "degree_min": 0.0,
}
# Filters that only exist when the TradingView enrichment loaded.
ENRICHED_ONLY = {"pfcf_max", "roe_min", "de_max", "opm_min", "degree_min"}

PRESETS = {
    "All stocks": {},
    "Value + cash flow": {"fwd_pe_max": 18.0, "pb_max": 3.0,
                          "pfcf_max": 18.0, "roe_min": 12.0},
    # Same lens, scored by distance from the gates instead of pass/fail:
    # near-misses rank instead of tying at 1 of 4.
    "Value by degree": {"degree_min": 60.0},
    "Quality": {"roe_min": 20.0, "opm_min": 20.0, "de_max": 1.0},
    "Dividends": {"div_min": 2.0, "de_max": 1.5},
    "Momentum": {"ret6m_min": 10.0, "from52w_max": 5.0},
}


def apply_preset(name, enriched):
    for key, value in WIDE.items():
        if key in ENRICHED_ONLY and not enriched:
            st.session_state[key] = value  # leave wide: filter unavailable
        else:
            st.session_state[key] = PRESETS.get(name, {}).get(key, value)
    st.session_state["preset"] = name


st.set_page_config("S&P 500 stock screener", layout="wide")
st.title("S&P 500 stock screener")
st.caption(
    "Value, quality, dividends and momentum across the whole index — "
    "one Yahoo scan, no logins, no API keys."
)

if st.button("Refresh data"):
    st.cache_data.clear()

try:
    with st.spinner("Fetching the S&P 500 list and Yahoo prices…"):
        universe = fetch_universe()
        yahoo = fetch_yahoo(universe["ticker"].tolist())
        fetched_at = datetime.datetime.now(datetime.timezone.utc)
    source = "yahoo"
except Exception as exc:  # noqa: BLE001 — fall back to TradingView
    yahoo = None
    yahoo_error = exc

if yahoo is not None:
    try:
        with st.spinner("Adding cash-flow and quality data…"):
            tv = fetch_tv_enrichment()
        enriched = True
    except Exception as exc:  # noqa: BLE001 — degrade, don't die
        tv = None
        enriched = False
        enrich_error = exc
    df = universe.merge(yahoo, on="ticker", how="left", suffixes=("", "_yahoo"))
    if enriched:
        df = df.merge(tv, on="ticker", how="left")
        df["fcf_yield"] = df["fcf"] / df["market_cap"] * 100
else:
    # Yahoo refused the connection (it 401s from some shared cloud IPs).
    # One TradingView scan can supply the whole table instead — the only
    # casualty is the 52-week change column.
    try:
        with st.spinner("Yahoo refused the connection — "
                         "loading the table from TradingView instead…"):
            tv_full = fetch_tv_full()
        source = "tradingview"
        enriched = True
        df = universe.merge(tv_full, on="ticker", how="left")
        df["fcf_yield"] = df["fcf"] / df["market_cap"] * 100
        fetched_at = datetime.datetime.now(datetime.timezone.utc)
    except Exception as exc:  # noqa: BLE001 — both sources down: stop
        st.error(
            "Could not fetch data from Yahoo Finance "
            f"({yahoo_error}) or TradingView ({exc}). "
            "Please try Refresh in a minute."
        )
        st.stop()

df["vs_52w_high"] = (df["price"] / df["high_52w"] - 1) * 100
df["market_cap_bn"] = df["market_cap"] / 1e9
df["ret_6m"] = df["ret_6m"] if enriched else df["ret_52w"]

# Degree scoring (2026-12-13): distance from the value+cash-flow gates,
# not just pass/fail. EPS column names differ by source — Yahoo's quote
# carries epsForward/epsTrailingTwelveMonths, the TradingView fallback
# already returns eps_fwd/eps_ttm. Normalise defensively so a stale
# cache missing a column degrades the score instead of crashing.
if "eps_fwd" not in df.columns:
    df["eps_fwd"] = df.get("epsForward")
if "eps_ttm" not in df.columns:
    df["eps_ttm"] = df.get("epsTrailingTwelveMonths")
if enriched:
    df = degree_scores(df)

if source == "yahoo":
    st.caption(
        f"Data as of {fetched_at:%Y-%m-%d %H:%M} UTC · "
        f"{len(df)} stocks · Primary source: Yahoo Finance (one batched quote "
        f"call). {'Enriched with TradingView (ROE, debt, price/FCF, margins, '
        f'6m return).' if enriched else 'TradingView enrichment failed to load '
        f'(' + str(enrich_error) + ') — showing Yahoo data only.'}"
    )
else:
    st.warning(
        "Yahoo Finance refused the connection from this server "
        f"({yahoo_error}), so this table is TradingView data. Forward P/E "
        "is price ÷ next-fiscal-year forecast EPS, and the 52-week change "
        "column is unavailable."
    )
    st.caption(
        f"Data as of {fetched_at:%Y-%m-%d %H:%M} UTC · "
        f"{len(df)} stocks · Source: TradingView (Yahoo fallback)."
    )
if source == "yahoo" and not enriched:
    st.warning(
        "Cash-flow and quality data (ROE, debt/equity, price/FCF, margins) "
        "could not be loaded, so those filters are hidden. Valuation, "
        "dividends and momentum below are all Yahoo data and work normally."
    )

# Preset state only (no UI here): the preset buttons live in the Screener
# tab, next to the filters they set.
if "preset" not in st.session_state:
    apply_preset("All stocks", enriched)

# --- Shared table presentation -------------------------------------------
# One display format for every stock table: pinned Ticker/Company so the
# stock stays identified when scrolling right, and a per-column heatmap
# (green = attractive on a value screen) like the old sp-finance app.
COLUMN_LABELS = {
    "ticker": "Ticker", "company": "Company", "sector": "Sector",
    "price": "Price ($)", "market_cap_bn": "Market cap ($bn)",
    "fwd_pe": "Forward P/E", "pe_ttm": "Trailing P/E",
    "p_book": "Price/book", "div_yield": "Div yield (%)",
    "ret_6m": "6m return (%)", "ret_52w": "52w change (%)",
    "vs_52w_high": "vs 52w high (%)",
    "p_fcf": "Price/FCF", "fcf_yield": "FCF yield (%)",
    "roe": "ROE (%)", "op_margin": "Op margin (%)",
    "debt_equity": "Debt/equity",
    "vs_threshold": "vs $22.7bn (×)", "removal_score": "Removal score",
    "addition_score": "Addition score", "gates": "Gates passed",
    "failed_gate": "Failed gate",
    "degree_score": "Degree score", "gates_passed": "Gates",
    "score_earn": "Earn score", "score_cash": "Cash score",
    "score_backing": "Backing score", "score_quality": "Quality score",
    "score_growth": "Growth score", "score_book": "Book score",
    "cash_gap_pp": "Cash gap (pp)", "degree_flags": "Degree notes",
}

TABLE_CONFIG = {
    "Ticker": st.column_config.TextColumn("Ticker", pinned=True),
    "Company": st.column_config.TextColumn("Company", pinned=True),
    "Price ($)": st.column_config.NumberColumn(format="$%.2f"),
    "Market cap ($bn)": st.column_config.NumberColumn(format="%.1f"),
    "Forward P/E": st.column_config.NumberColumn(format="%.1f"),
    "Trailing P/E": st.column_config.NumberColumn(format="%.1f"),
    "Price/book": st.column_config.NumberColumn(format="%.2f"),
    "Price/FCF": st.column_config.NumberColumn(format="%.1f"),
    "FCF yield (%)": st.column_config.NumberColumn(format="%.1f"),
    "ROE (%)": st.column_config.NumberColumn(format="%.1f"),
    "Div yield (%)": st.column_config.NumberColumn(format="%.2f"),
    "Op margin (%)": st.column_config.NumberColumn(format="%.1f"),
    "Debt/equity": st.column_config.NumberColumn(format="%.2f"),
    "6m return (%)": st.column_config.NumberColumn(format="%.1f"),
    "52w change (%)": st.column_config.NumberColumn(format="%.1f"),
    "vs 52w high (%)": st.column_config.NumberColumn(format="%.1f"),
    "vs $22.7bn (×)": st.column_config.NumberColumn(format="%.2f"),
    "Removal score": st.column_config.NumberColumn(format="%.0f"),
    "Addition score": st.column_config.NumberColumn(format="%.0f"),
    "Gates passed": st.column_config.TextColumn("Gates passed"),
    "Failed gate": st.column_config.TextColumn("Failed gate"),
    "Degree score": st.column_config.NumberColumn(format="%.0f"),
    "Gates": st.column_config.TextColumn("Gates"),
    "Earn score": st.column_config.NumberColumn(format="%.0f"),
    "Cash score": st.column_config.NumberColumn(format="%.0f"),
    "Backing score": st.column_config.NumberColumn(format="%.0f"),
    "Quality score": st.column_config.NumberColumn(format="%.0f"),
    "Growth score": st.column_config.NumberColumn(format="%.0f"),
    "Book score": st.column_config.NumberColumn(format="%.0f"),
    "Cash gap (pp)": st.column_config.NumberColumn(format="%.1f"),
    "Degree notes": st.column_config.TextColumn("Degree notes", width="large"),
}

# Green = attractive. Valuation and leverage read "lower is better";
# profitability, cash flow and returns read "higher is better". "vs 52w
# high" reads "lower is better" too: a deeper fall from the high is the
# cheap signal, and it is the defining column of the Fallen angels tab.
# Price and market cap stay uncoloured (a $5 stock is not cheaper than
# a $500 one, and size is not a value signal). The sector summary uses
# the same sets with its "Median …" column names.
HEATMAP_LOWER_BETTER = {"Forward P/E", "Trailing P/E", "Price/book",
                        "Price/FCF", "Debt/equity", "vs 52w high (%)",
                        "Median forward P/E", "Median price/FCF",
                        "Removal score", "Cash gap (pp)"}
HEATMAP_HIGHER_BETTER = {"FCF yield (%)", "ROE (%)", "Op margin (%)",
                         "Div yield (%)", "6m return (%)", "52w change (%)",
                         "Median ROE (%)", "Median div yield (%)",
                         "Median 52w change (%)", "Addition score",
                         "Degree score", "Earn score", "Cash score",
                         "Backing score", "Quality score", "Growth score",
                         "Book score", "Median degree score"}


def _heat_color(t: float, reverse: bool = False) -> str:
    """Soft RdYlGn background for a 0..1 score (no matplotlib needed).

    The text colour is set explicitly to near-black: the backgrounds are
    pale (blended toward white), and without it the numbers inherit the
    theme text colour — unreadable light-on-pale text in dark theme.
    """
    if reverse:
        t = 1.0 - t
    # Stops: red -> pale yellow -> green, blended toward white for readability.
    stops = [(215, 48, 39), (255, 255, 191), (26, 152, 80)]
    if t <= 0.5:
        a, b, f = stops[0], stops[1], t / 0.5
    else:
        a, b, f = stops[1], stops[2], (t - 0.5) / 0.5
    rgb = [round(a[i] + (b[i] - a[i]) * f) for i in range(3)]
    rgb = [round(0.45 * c + 0.55 * 255) for c in rgb]
    return (f"background-color: #{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}; "
            "color: #1a1a1a")


def _missing_style(series):
    """Light-grey cell with dark text for missing values.

    Streamlit's number columns always render a missing value as dim grey
    "None", whatever the data says (a Styler na_rep does not survive).
    A pale cell with dark text reads in either theme; grey also marks
    "no data" without borrowing the heatmap's green/red meaning.
    """
    return [
        "background-color: #e5e5e5; color: #1a1a1a" if pd.isna(v) else ""
        for v in series
    ]


def _heatmap(show):
    """Per-column green/red heatmap on a display frame (robust to outliers)."""
    def _col_style(series, lower_better):
        vals = series.dropna()
        if vals.nunique() <= 1:
            return [""] * len(series)
        lo, hi = vals.quantile(0.05), vals.quantile(0.95)
        if lo == hi:
            return [""] * len(series)
        out = []
        for v in series:
            if pd.isna(v):
                out.append("")
            else:
                t = min(max((v - lo) / (hi - lo), 0.0), 1.0)
                out.append(_heat_color(t, reverse=lower_better))
        return out

    styled = show.style
    for col in show.columns:
        if col in HEATMAP_LOWER_BETTER:
            styled = styled.apply(_col_style, subset=[col], lower_better=True)
        elif col in HEATMAP_HIGHER_BETTER:
            styled = styled.apply(_col_style, subset=[col], lower_better=False)
    # Missing values in every column, not just the heatmapped ones.
    for col in show.columns:
        styled = styled.apply(_missing_style, subset=[col])
    # Missing values render as dim grey "None" in dark theme; a plain dash
    # inherits the theme text colour and reads in either theme. (Note: for
    # number columns Streamlit renders the missing value itself, so the
    # dash alone does not take — the grey cell above is what makes it
    # readable.)
    styled = styled.format(na_rep="—")
    return styled


def result_columns(frame) -> list:
    """Display columns for a stock table, in order."""
    cols = ["ticker", "company", "sector"]
    if "degree_score" in frame.columns:
        cols += ["degree_score", "gates_passed"]
    cols += ["price", "market_cap_bn",
             "fwd_pe", "pe_ttm", "p_book", "div_yield", "ret_6m"]
    if "ret_52w" in frame.columns:  # absent in TradingView fallback mode
        cols.append("ret_52w")
    cols.append("vs_52w_high")
    if enriched:
        cols += ["p_fcf", "fcf_yield", "roe", "op_margin", "debt_equity"]
    if "degree_score" in frame.columns:
        cols += ["cash_gap_pp", "score_earn", "score_cash",
                 "score_backing", "score_quality", "score_growth",
                 "score_book", "degree_flags"]
    return cols


def render_stock_table(frame, cols_show):
    """Render a stock table with heatmap + pinned Ticker/Company.

    Returns the plain (unstyled) display frame for CSV download.
    """
    show = frame[cols_show].copy().rename(columns=COLUMN_LABELS)
    st.dataframe(_heatmap(show), width="stretch", hide_index=True,
                 column_config=TABLE_CONFIG)
    return show


# --- Tabs: one screen per job, in the order you use them ------------------
tab_screen, tab_angels, tab_events, tab_flow, tab_rebal = st.tabs(
    ["Screener", "Fallen angels", "Event opportunities",
     "AI Value Flow", "Index rebalancing"])

with tab_screen:
    # Presets first: pick a lens, then refine it with the filters below.
    st.subheader("Presets", divider=True)
    cols = st.columns(len(PRESETS))
    for col, name in zip(cols, PRESETS):
        if col.button(name, width="stretch",
                      type="primary" if st.session_state["preset"] == name else "secondary"):
            apply_preset(name, enriched)
            st.rerun()

    # Every filter in one place, in the main area — nothing hides in the
    # sidebar, so the screen works the same on an iPad as on a desktop.
    # Tap "Filters" shut for the full table.
    with st.expander("Filters", expanded=True):
        # GICS sectors from Wikipedia; never sort a mix of text and blanks.
        sectors = sorted(s for s in df["sector"].dropna().unique().tolist()
                         if isinstance(s, str))
        chosen_sectors = st.multiselect(
            "Sectors:",
            options=[ALL_SECTORS] + sectors,
            default=[ALL_SECTORS],
            help="Pick one or more sectors, or leave 'All sectors' selected for the whole index.",
        )
        c1, c2, c3 = st.columns(3)
        with c1:
            st.slider("Max forward P/E", 5.0, 100.0, key="fwd_pe_max")
            st.slider("Max price / book", 0.5, 20.0, key="pb_max")
            if enriched:
                st.slider("Max price / free cash flow", 5.0, 200.0,
                          key="pfcf_max")
                st.slider("Min degree score", 0.0, 100.0, key="degree_min",
                          help="Distance-weighted value+cash-flow score "
                               "(0-100). 60 is roughly 'at the gates on "
                               "balance'. See 'How the degree score works' "
                               "under Results.")
        with c2:
            if enriched:
                st.slider("Min return on equity (%)", -20.0, 60.0,
                          key="roe_min")
                st.slider("Max debt / equity", 0.0, 5.0, key="de_max")
                st.slider("Min operating margin (%)", -20.0, 60.0,
                          key="opm_min")
            st.slider("Min dividend yield (%)", 0.0, 10.0, key="div_min")
        with c3:
            st.slider("Min market cap ($bn)", 0.0, 100.0, key="mcap_min")
            st.slider("Min 6-month return (%)", -100.0, 100.0,
                      key="ret6m_min")
            st.slider("Max % below 52-week high", 0.0, 100.0,
                      key="from52w_max")

    # --- Apply filters -----------------------------------------------------
    out = df.copy()
    if ALL_SECTORS not in chosen_sectors and chosen_sectors:
        out = out[out["sector"].isin(chosen_sectors)]
    s = st.session_state
    if s["fwd_pe_max"] < WIDE["fwd_pe_max"]:
        out = out[out["fwd_pe"] <= s["fwd_pe_max"]]
    if s["pb_max"] < WIDE["pb_max"]:
        out = out[out["p_book"] <= s["pb_max"]]
    if enriched:
        if s["degree_min"] > WIDE["degree_min"]:
            out = out[out["degree_score"] >= s["degree_min"]]
        if s["pfcf_max"] < WIDE["pfcf_max"]:
            out = out[out["p_fcf"] <= s["pfcf_max"]]
        if s["roe_min"] > WIDE["roe_min"]:
            out = out[out["roe"] >= s["roe_min"]]
        if s["de_max"] < WIDE["de_max"]:
            out = out[out["debt_equity"] <= s["de_max"]]
        if s["opm_min"] > WIDE["opm_min"]:
            out = out[out["op_margin"] >= s["opm_min"]]
    if s["div_min"] > WIDE["div_min"]:
        out = out[out["div_yield"] >= s["div_min"]]
    if s["mcap_min"] > WIDE["mcap_min"]:
        out = out[out["market_cap_bn"] >= s["mcap_min"]]
    if s["ret6m_min"] > WIDE["ret6m_min"]:
        out = out[out["ret_6m"] >= s["ret6m_min"]]
    if s["from52w_max"] < WIDE["from52w_max"]:
        out = out[out["vs_52w_high"] >= -s["from52w_max"]]

    # Sort: degree score first by default (it is the ranking the
    # "Value by degree" preset exists for); the table headers also sort.
    sort_options = {
        "Degree score (high first)": ("degree_score", False),
        "Market cap (high first)": ("market_cap_bn", False),
        "Forward P/E (low first)": ("fwd_pe", True),
        "6m return (high first)": ("ret_6m", False),
        "Deepest fall from 52w high": ("vs_52w_high", True),
    }
    if not enriched:
        sort_options.pop("Degree score (high first)")
    sort_by = st.selectbox("Sort results by", list(sort_options),
                           key="sort_by")
    sort_col, sort_asc = sort_options[sort_by]
    if sort_col in out.columns:
        out = out.sort_values(sort_col, ascending=sort_asc,
                              na_position="last")

    # --- At a glance: what the current screen actually found ---------------
    st.subheader("Results", divider=True)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Stocks passing", f"{len(out)} of {len(df)}")
    if len(out):
        med_pe = out["fwd_pe"].median()
        k2.metric("Median forward P/E",
                  f"{med_pe:.1f}x" if pd.notna(med_pe) else "—")
        if enriched:
            med_pfcf = out["p_fcf"].median()
            med_roe = out["roe"].median()
            k3.metric("Median price / FCF",
                      f"{med_pfcf:.1f}x" if pd.notna(med_pfcf) else "—")
            k4.metric("Median ROE",
                      f"{med_roe:.1f}%" if pd.notna(med_roe) else "—")
        else:
            med_div = out["div_yield"].median()
            med_6m = out["ret_6m"].median()
            k3.metric("Median div yield",
                      f"{med_div:.2f}%" if pd.notna(med_div) else "—")
            k4.metric("Median 6m return",
                      f"{med_6m:+.1f}%" if pd.notna(med_6m) else "—")
    else:
        k2.metric("Median forward P/E", "—")
        k3.metric("Median price / FCF" if enriched else "Median div yield",
                  "—")
        k4.metric("Median ROE" if enriched else "Median 6m return", "—")

    if enriched and "degree_score" in out.columns and len(out):
        med_deg = out["degree_score"].median()
        n_deg = int((out["degree_score"] >= 60).sum())
        st.caption(
            f"Degree score: median {med_deg:.0f} in this selection · "
            f"{n_deg} stock{'s' if n_deg != 1 else ''} score 60+ "
            f"(at the gates on balance). The Gates column keeps the old "
            f"pass/fail count for comparison."
        )

    show = render_stock_table(out, result_columns(out))
    st.download_button(
        "Download results as CSV",
        show.to_csv(index=False).encode("utf-8"),
        file_name="sp500_screener.csv",
        mime="text/csv",
    )

    if enriched:
        with st.expander("How the degree score works"):
            st.markdown(
                "The binary gates (forward P/E ≤ 18, P/B ≤ 3, P/FCF ≤ 18, "
                "ROE ≥ 12%) treat 18.2x and 32x forward earnings as the "
                "same failure. The degree score instead measures "
                "**distance** from each gate on a log scale: exactly at a "
                "gate scores 60, half the gate multiple scores 90, double "
                "scores 30. Six components, weighted:\n"
                "- **Earn (25)** — forward P/E vs 18x\n"
                "- **Cash (25)** — price/FCF vs 18x; non-positive FCF "
                "scores 0\n"
                "- **Backing (15)** — forward earnings yield minus FCF "
                "yield. Near zero means earnings are cash; a 5pp gap "
                "scores 0 (earnings absorbed by capex)\n"
                "- **Quality (15)** — ROIC (else ROE) above 12%\n"
                "- **Growth (10)** — PEG from forward vs trailing EPS; "
                "shrinking forward EPS scores 0\n"
                "- **Book (10)** — P/B vs 3x, dropped (not zeroed) when "
                "buybacks or negative equity make P/B meaningless — "
                "see Degree notes\n\n"
                "The composite renormalises over the components present "
                "and needs both Earn and Cash. Caveats: FCF is trailing "
                "twelve months, so a capex trough depresses Cash and "
                "Backing together (flagged in Degree notes); forward EPS "
                "is a single consensus figure, so Growth inherits its "
                "one-offs. A score is a ranking aid, not a valuation."
            )

    with st.expander(
            "Chart — forward P/E vs "
            + ("ROE" if enriched else "52-week change")):
        y_col, y_label = ("roe", "Return on equity (%)") if enriched \
            else ("ret_52w", "52-week change (%)")
        chart = out.dropna(subset=["fwd_pe", y_col])
        chart = chart[(chart["fwd_pe"] > 0) & (chart["fwd_pe"] <= 80)]
        if y_col == "roe":
            chart = chart[(chart["roe"] >= -20) & (chart["roe"] <= 100)]
        if len(chart):
            fig = px.scatter(
                chart, x="fwd_pe", y=y_col, size="market_cap_bn",
                color="sector", hover_name="company", hover_data=["ticker"],
                labels={"fwd_pe": "Forward P/E (Yahoo)",
                        y_col: y_label,
                        "market_cap_bn": "Market cap ($bn)",
                        "sector": "Sector"},
                title="Cheaper (left) and more profitable (top) is the value sweet spot"
                if enriched else "Cheaper (left) and stronger momentum (top)",
            )
            fig.update_layout(height=520)
            st.plotly_chart(fig, width="stretch")
        else:
            st.info("No stocks in the current selection fit the chart ranges.")

    with st.expander("Sector medians — full index, before your filters"):
        st.caption("Medians across the full index, using GICS sectors "
                   "from Wikipedia.")
        agg = {"stocks": ("ticker", "count"),
               "median_fwd_pe": ("fwd_pe", "median"),
               "median_div_yield": ("div_yield", "median")}
        if "ret_52w" in df.columns:  # absent in TradingView fallback mode
            agg["median_52w_change"] = ("ret_52w", "median")
        if enriched:
            agg["median_roe"] = ("roe", "median")
            agg["median_pfcf"] = ("p_fcf", "median")
            agg["median_degree"] = ("degree_score", "median")
        summary = (
            df.groupby("sector").agg(**agg).sort_values("stocks", ascending=False)
            .reset_index().rename(columns={
                "sector": "Sector", "stocks": "Stocks",
                "median_fwd_pe": "Median forward P/E",
                "median_div_yield": "Median div yield (%)",
                "median_52w_change": "Median 52w change (%)",
                "median_roe": "Median ROE (%)",
                "median_pfcf": "Median price/FCF",
                "median_degree": "Median degree score",
            })
        )
        fmt = {
            "Median forward P/E": st.column_config.NumberColumn(format="%.1f"),
            "Median div yield (%)": st.column_config.NumberColumn(format="%.2f"),
            "Median 52w change (%)": st.column_config.NumberColumn(format="%.1f"),
        }
        if enriched:
            fmt["Median ROE (%)"] = st.column_config.NumberColumn(format="%.1f")
            fmt["Median price/FCF"] = st.column_config.NumberColumn(format="%.1f")
            fmt["Median degree score"] = st.column_config.NumberColumn(format="%.0f")
        st.dataframe(_heatmap(summary), width="stretch",
                     hide_index=True, column_config=fmt)

with tab_angels:
    st.subheader("Fallen angels", divider=True)
    st.write(
        "In bonds, a fallen angel is a borrower downgraded from investment "
        "grade to junk. For stocks, this section borrows the idea: a big, "
        "still-profitable company whose shares have fallen hard from their "
        "highs and now trade cheaply — a former darling, not a broken "
        "business. A watchlist, not a buy list: a cheap fallen angel can "
        "keep falling if the reason for the fall is structural. Check "
        "*why* it fell before anything else."
    )
    med_pe = df["fwd_pe"].median()
    with st.expander("What qualifies — all six must hold"):
        st.markdown(
            "A stock qualifies when **all** of these hold:\n"
            "- **Down ≥ 25% from its 52-week high** — the fall (adjustable below)\n"
            "- **6-month return is negative** — the fall is recent, not one bad day\n"
            "- **ROE ≥ 12%** — still a quality business (adjustable below)\n"
            "- **Operating margin ≥ 10%** — still profitable\n"
            f"- **Forward P/E below the index median ({med_pe:.1f}x today)** — now cheap\n"
            "- **Market cap ≥ $10bn** — a real, established name"
        )
    if not enriched:
        st.info(
            "Fallen angels need ROE and margins from the TradingView "
            "enrichment, which failed to load — showing Yahoo data only, "
            "so this section is unavailable right now."
        )
    else:
        a1, a2 = st.columns(2)
        dd_min = a1.slider("Minimum fall from 52-week high (%)",
                           10, 50, 25, step=5)
        roe_min = a2.slider("Minimum ROE (%)", 0, 30, 12, step=1)
        angels = df[
            (df["vs_52w_high"] <= -dd_min)
            & (df["ret_6m"] < 0)
            & (df["roe"] >= roe_min)
            & (df["op_margin"] >= 10)
            & (df["fwd_pe"] < med_pe)
            & (df["market_cap_bn"] >= 10)
        ].sort_values("vs_52w_high")
        st.subheader(f"{len(angels)} fallen angels", divider=True)
        if len(angels):
            angels_show = render_stock_table(angels, result_columns(angels))
            st.download_button(
                "Download fallen angels as CSV",
                angels_show.to_csv(index=False).encode("utf-8"),
                file_name="sp500_fallen_angels.csv",
                mime="text/csv",
            )
        else:
            st.info("No stocks meet the definition at these settings — "
                    "try a smaller fall or a lower ROE.")

with tab_events:
    st.subheader("Event opportunities", divider=True)
    st.write(
        "Innovation-recognition ideas from the daily run: companies whose "
        "technology solves a real bottleneck, validated by a credible "
        "customer — the Bloom Energy / Cerebras pattern. Candidates are "
        "scored 0–10 on substance, validation, market structure, takeover "
        "plausibility and growth-adjusted valuation. A watchlist, not a "
        "buy list — the framework flags the company, not the entry. Never "
        "chase a +20% spike day or an IPO open."
    )
    state = load_state()
    names = state.get("names", {})
    if names:
        try:
            live = fetch_yahoo(list(names))
            prices = dict(zip(live["ticker"], live["price"]))
        except Exception:  # noqa: BLE001 — fall back to stored prices
            prices = {}
        rows = []
        for ticker, entry in names.items():
            now = prices.get(ticker, entry.get("last_price"))
            flag = entry.get("price_at_flag")
            ret = ((now / flag - 1) * 100
                   if now and flag else None)
            rows.append({
                "Ticker": ticker,
                "Company": entry.get("company", ""),
                "Stage": entry.get("stage", ""),
                "Score": entry.get("score", ""),
                "First flagged": entry.get("first_flagged", ""),
                "Price at flag ($)": flag,
                "Price now ($)": now,
                "Return since flag (%)": ret,
                "Kill switch": entry.get("kill_switch", ""),
            })
        watch = pd.DataFrame(rows)
        st.dataframe(
            watch, width="stretch", hide_index=True,
            column_config={
                "Price at flag ($)": st.column_config.NumberColumn(
                    format="$%.2f"),
                "Price now ($)": st.column_config.NumberColumn(
                    format="$%.2f"),
                "Return since flag (%)": st.column_config.NumberColumn(
                    format="%.1f"),
                "Score": st.column_config.NumberColumn(format="%.0f"),
            })
    else:
        st.info("No names on the watchlist yet — the first daily run "
                "populates it.")
    latest = latest_report_path()
    if latest is not None:
        st.subheader(f"Latest daily report — {latest.stem}", divider=True)
        st.markdown(latest.read_text())
    else:
        st.info("No daily report yet. The first morning run writes one "
                "here.")
    reports = list_reports()
    if len(reports) > 1:
        with st.expander("Past daily reports"):
            for path in reports[1:]:
                st.write(f"- {path.parent.name}/{path.name}")
    with st.expander("Framework — how names are scored"):
        st.markdown(
            "**Five factors, 0–2 each (total /10).** Substance: does it "
            "solve a real bottleneck? Validation: a named credible "
            "customer with a large committed order? Market structure: "
            "small enough that recognition moves it? Takeover "
            "plausibility: strategic fit, cash-rich acquirers, a recent "
            "precedent deal? Valuation: cheap on a growth-adjusted basis "
            "(P/S divided by revenue growth)?\n\n"
            "**Tiers:** 5 = watch (emerging); 6–7 = event candidate; 8+ "
            "= high conviction. **Stages:** emerging → recognised → "
            "surging → crowded / fading.\n\n"
            "**Price-health rule:** a flagged name down >30% from its "
            "flag price, or below its IPO price within 60 days of "
            "listing, is downgraded to fading. **IPO rule:** if a new "
            "listing opens >50% above its IPO price, it is watch-only — "
            "don't chase the open."
        )

with tab_flow:
    st.subheader("AI Value Flow", divider=True)
    st.write(
        "How value flows across the AI compute stack — who needs "
        "compute, who builds it, who supplies the chips, and who "
        "collects rent at each layer. Money flows down the stack; "
        "compute flows back up. The old map (Google builds for "
        "Google, Meta for Meta) is dead: everyone builds for "
        "themselves **and** rents from everyone else, including "
        "direct competitors, because energised power — not chips — "
        "is the bottleneck, and buffer capacity beats ownership "
        "when a site comes online late."
    )
    st.caption(
        f"Dated snapshot as of {AS_OF}, not a live feed. Every "
        "figure is sourced and labelled by confidence in "
        "ai_value_flow.py; the source chat and claim-by-claim "
        "verification are in reports/2026/ "
        "(ai-value-flow-source-chat-2026-12-15.md and "
        "ai-value-flow-verification-2026-12-15.md). A map for "
        "understanding the web, not a buy list."
    )

    st.subheader("The whole stack in one picture", divider=True)
    st.write(
        "Platform / lab on the left, foundry on the right, every "
        "layer in between: platform → hyperscaler/landlord → "
        "chip + HBM providers → foundry/fab. Who the capacity is "
        "for, who builds and operates it, whose chips and memory "
        "fill it, and whose fabs those are made in. Read the "
        "shape: the pure renters "
        "(OpenAI, Anthropic) spread across every landlord; Google, "
        "Meta, Microsoft, Amazon and SpaceXAI appear in both the "
        "platform and hyperscaler columns (Google the lab rents "
        "from Google Cloud, Oracle and SpaceXAI alike); and "
        "almost every ribbon, whatever platform it started from, "
        "ends at TSMC or a memory fab — Intel Foundry is a "
        "rounding error."
    )
    st.plotly_chart(multilayer_sankey(), width="stretch")
    st.caption(MULTILAYER_NOTE)
    st.caption(
        "Why GW, not dollars, for this picture? SpaceXAI is the "
        "only landlord with disclosed $/month contract rates — "
        "Oracle, AWS, Azure and CoreWeave disclose GW, GPU counts, "
        "RPO or contract totals, not monthly rent — so the "
        "disclosed-rent Sankey below can only show SpaceXAI on "
        "the right without inventing prices. GW of peak-planned "
        "capacity is the common unit that lets every layer appear."
    )

    st.subheader("The layers — who collects rent where", divider=True)
    st.dataframe(
        pd.DataFrame(LAYERS).rename(columns={
            "layer": "Layer", "who": "Who", "collects": "Collects",
            "bottleneck": "Bottleneck"}),
        width="stretch", hide_index=True)
    st.write(
        "**The pattern:** Oracle and SpaceXAI collect compute rent "
        "from everyone in layer 2; TSMC collects wafer/packaging "
        "rent from everyone in layer 4. The pure renters (OpenAI, "
        "Anthropic) own almost nothing and finance compute with "
        "contracted rent; the hyperscalers self-fund most of their "
        "build but still rent buffer capacity. Intel collects rent "
        "from almost no one in AI yet — it is the insurance policy "
        "(second-source foundry option), not a participant."
    )

    st.subheader("Disclosed compute rent — tenant → landlord ($ only)",
                 divider=True)
    st.plotly_chart(rent_sankey(), width="stretch")
    by_landlord, _by_tenant = rent_totals()
    st.caption(
        "Widths are disclosed monthly contract rates at different "
        "dates, mostly cancellable on 90 days' notice — do not "
        "read their sum ("
        + ", ".join(f"{k} ${v:.2f}bn/month of disclosed rates"
                    for k, v in by_landlord.items())
        + ") as a verified December run-rate. Anthropic's rate "
        "stepped up from $1.25bn/month (May 2026) to ~$3.1bn/month "
        "at full delivery; only the later rate is drawn."
    )
    st.dataframe(
        pd.DataFrame([{
            "Tenant": f["tenant"], "Landlord": f["landlord"],
            "$bn/month": f["bn_per_month"], "Terms": f["label"],
            "Confidence": f["confidence"], "Note": f["note"],
        } for f in RENT_FLOWS]),
        width="stretch", hide_index=True,
        column_config={"$bn/month": st.column_config.NumberColumn(
            format="$%.2f")})

    st.subheader("Who builds / rents for whom", divider=True)
    st.write(
        "Unweighted — most of these deals disclose capacity or "
        "GPU counts, not a monthly rate, and filed aggregates "
        "that name no vendors are never split across rows."
    )
    st.dataframe(
        pd.DataFrame(RELATIONSHIPS, columns=[
            "Tenant / buyer", "Landlord / supplier", "Scale",
            "Evidence"]),
        width="stretch", hide_index=True)

    st.subheader("Capacity — AI IT power by owner (GW)",
                 divider=True)
    cap = pd.DataFrame(CAPACITY_GW, columns=[
        "Company", "Now (GW)", "Peak planned (GW)", "Role"])
    fig = px.bar(
        cap.melt(id_vars=["Company", "Role"],
                 value_vars=["Now (GW)", "Peak planned (GW)"],
                 var_name="When", value_name="GW"),
        x="Company", y="GW", color="When", barmode="group",
        title="Epoch AI estimate, refreshed 15 Dec 2026 — frontier "
              "AI campuses only, not total cloud")
    st.plotly_chart(fig, width="stretch")
    st.dataframe(cap, width="stretch", hide_index=True)
    st.write("**Pure renters (contracted/secured, corrected):**")
    for name, amount, note in RENTER_CAPACITY:
        st.write(f"- **{name}: {amount}.** {note}")

    st.subheader("Chips — design, foundry, memory", divider=True)
    st.write(
        "Everything funnels through one box in the middle: TSMC "
        "foundry and CoWoS packaging, with HBM as the second "
        "bottleneck. Designers queue at the same line."
    )
    col_design, col_foundry, col_hbm = st.columns(3)
    with col_design:
        st.plotly_chart(px.bar(
            pd.DataFrame(AI_CHIP_SHARE, columns=["Designer", "%"]),
            x="%", y="Designer", orientation="h",
            title="AI chip share % (analyst est.)"), width="stretch")
    with col_foundry:
        st.plotly_chart(px.bar(
            pd.DataFrame(FOUNDRY_SHARE, columns=["Foundry", "%"]),
            x="%", y="Foundry", orientation="h",
            title="Foundry revenue share % Q3 2026"), width="stretch")
    with col_hbm:
        st.plotly_chart(px.bar(
            pd.DataFrame(HBM_SHARE, columns=["HBM supplier", "%"]),
            x="%", y="HBM supplier", orientation="h",
            title="HBM revenue share % Q3 2026"), width="stretch")
    st.caption(AI_CHIP_SHARE_NOTE)
    st.caption(FOUNDRY_NOTE)
    st.write("**Bottlenecks:**")
    for name, note in BOTTLENECKS:
        st.write(f"- **{name}.** {note}")

    st.subheader("Financing — leases not yet commenced",
                 divider=True)
    st.write(
        "Much of the web is financed by leases, JVs and "
        "commitments that sit off balance sheet until the data "
        "centre starts. Latest filed figures:"
    )
    leases = pd.DataFrame(LEASES_NOT_COMMENCED, columns=[
        "Company", "$bn", "As of", "Source"])
    st.plotly_chart(px.bar(
        leases, x="Company", y="$bn",
        title="Future payments, leases not yet commenced ($bn)"),
        width="stretch")
    st.dataframe(
        leases, width="stretch", hide_index=True,
        column_config={"$bn": st.column_config.NumberColumn(
            format="$%.1f")})
    st.caption(LEASES_NOTE)

    st.subheader("Key numbers", divider=True)
    st.dataframe(
        pd.DataFrame(KEY_NUMBERS, columns=[
            "Item", "Figure", "Detail / source"]),
        width="stretch", hide_index=True)

    with st.expander("Corrections to the source chat — read before "
                     "quoting it"):
        st.markdown(
            "The source chat (reports/2026/"
            "ai-value-flow-source-chat-2026-12-15.md) was verified "
            "claim by claim; the full evidence table is in "
            "reports/2026/ai-value-flow-verification-2026-12-15.md. "
            "Material corrections:\n\n"
            + "\n".join(f"- {c}" for c in CORRECTIONS)
            + "\n\nPress-reported figures (Reflection AI rate, "
            "Meta–Google >$10bn, Meta–Oracle ~$20bn talks) are "
            "labelled as such and never summed into filed "
            "aggregates. Analyst estimates (chip shares, CoWoS "
            "allocation/waits, Epoch GW) carry their method and "
            "date wherever shown."
        )


with tab_rebal:
    st.subheader("Index rebalancing", divider=True)
    third_friday, effective_monday = next_sp500_share_update()
    st.write(
        "Who gets in and out of the S&P 500, and when — built from the "
        "published S&P Dow Jones Indices methodology, not from a black box."
    )
    st.info(
        f"**Next quarterly share/float update: Friday "
        f"{third_friday:%d %B %Y}** (new shares effective Monday "
        f"{effective_monday:%d %B %Y}). Announcements typically come about "
        f"a week before. **But note: the S&P 500 has no scheduled "
        f"reconstitution.** The Index Committee changes members as needed, "
        f"at any time — most changes are driven by mergers, not by a "
        "calendar. The eligibility tests below apply to **additions only**: "
        f"a member that shrinks or posts a loss is not automatically "
        f"removed. Passing the tests makes a company eligible, not "
        f"selected — and no model can predict committee discretion or M&A. "
        f"The scores here are our transparent model estimates, not S&P's "
        f"view."
    )

    # --- Removal watchlist: current members most likely to be swapped out
    st.subheader("Removal watchlist — members at risk", divider=True)
    st.write(
        "When a larger eligible company needs a seat, the committee swaps "
        "out a small member — usually a small, loss-making, falling one. "
        "Removal score (0–100) = 60 pts for small size (smallest member "
        "scores highest), 25 pts for negative trailing earnings, 15 pts "
        "for a falling 6-month return. A high score means 'most likely to "
        "be displaced', not 'will be removed'."
    )
    removal = removal_scores(df)
    watch = removal.sort_values(
        ["removal_score", "market_cap"], ascending=[False, True]).head(15)
    removal_show = render_stock_table(
        watch, ["ticker", "company", "sector", "market_cap_bn",
                "vs_threshold", "pe_ttm", "ret_6m", "removal_score"])
    st.download_button(
        "Download removal watchlist as CSV",
        removal_show.to_csv(index=False).encode("utf-8"),
        file_name="sp500_removal_watchlist.csv",
        mime="text/csv",
    )

    # --- Addition watchlist: non-members passing the numeric gates
    st.subheader("Addition watchlist — candidates for a seat", divider=True)
    st.write(
        "Non-members from one TradingView scan of the whole US market "
        "(market cap ≥ $15bn, NYSE/NASDAQ/AMEX, common stock, primary "
        "listing). 'Passes the numeric tests' is not 'eligible': domicile "
        "(US incorporation) and the 12-month IPO seasoning are **not "
        "screened** — no free data field carries them — and several large "
        "names below are incorporated outside the US, so they would fail "
        "the domicile test despite passing the numbers."
    )
    try:
        candidates = fetch_tv_candidates()
        cand = candidates[
            ~candidates["ticker"].isin(set(universe["ticker"]))].copy()
        cand["market_cap_bn"] = cand["market_cap"] / 1e9
        passing, near = addition_watchlist(cand)
        st.write(
            f"{len(passing)} of {len(cand)} non-members pass all six "
            f"numeric gates. Addition score (0–100) = 40 pts for size "
            f"(log-scaled vs $22.7bn), 30 pts for earnings yield, 30 pts "
            f"for liquidity headroom."
        )
        if len(passing):
            top_add = passing.sort_values(
                ["addition_score", "market_cap"],
                ascending=[False, False]).head(15)
            add_show = render_stock_table(
                top_add, ["ticker", "company", "sector", "market_cap_bn",
                          "pe_ttm", "addition_score", "gates"])
            st.download_button(
                "Download addition watchlist as CSV",
                add_show.to_csv(index=False).encode("utf-8"),
                file_name="sp500_addition_watchlist.csv",
                mime="text/csv",
            )
        else:
            st.info("No non-member passes all six gates right now.")
        if len(near):
            st.subheader("Near misses — failing exactly one gate",
                         divider=True)
            near_show = render_stock_table(
                near.sort_values("market_cap", ascending=False).head(8),
                ["ticker", "company", "sector", "market_cap_bn",
                 "pe_ttm", "failed_gate"])
            st.download_button(
                "Download near misses as CSV",
                near_show.to_csv(index=False).encode("utf-8"),
                file_name="sp500_addition_near_misses.csv",
                mime="text/csv",
            )
    except Exception as exc:  # noqa: BLE001 — degrade, don't die
        st.warning(
            "Could not load the candidate scan from TradingView "
            f"({exc}). The removal watchlist above still works; "
            "try Refresh in a minute."
        )

    with st.expander("Methodology — how the scores are built"):
        st.markdown(
            "**Addition eligibility (S&P Dow Jones Indices, U.S. Indices "
            "Methodology, July 2026). All six gates must pass:**\n"
            "- Total company market cap ≥ **$22.7bn** (set 1 July 2025, "
            "reviewed quarterly)\n"
            "- Float-adjusted market cap ≥ **$11.35bn** (50% of the "
            "threshold); investable weight factor (free float) ≥ **0.10**\n"
            "- Float-adjusted liquidity ratio ≥ **0.75** (annual dollar "
            "value traded / float-adjusted market cap)\n"
            "- ≥ **250,000 shares** traded in each of the six months "
            "before evaluation\n"
            "- Positive GAAP net income from continuing operations in the "
            "most recent quarter **and** the sum of the last four quarters\n"
            "- IPO seasoning ≥ **12 months** (no exceptions since June "
            "2026, including for MegaCaps); US-domiciled, SEC-reporting, "
            "listed on NYSE/Nasdaq/Cboe BZX; single share class for new "
            "members\n\n"
            "**How the gates are tested here (free, unauthenticated data):** "
            "market cap and price from TradingView; float market cap = "
            "float shares × price; IWF ≈ float market cap / total market "
            "cap (TradingView's 'shares_outstanding' is blank without a "
            "login); liquidity ≈ 30-day average daily volume × price × "
            "252 / float market cap; monthly volume ≈ 30-day average "
            "volume × 21 trading days; the GAAP earnings test is proxied "
            "by trailing diluted EPS > 0 — it is a proxy, not GAAP net "
            "income. **Not screened at all:** domicile, IPO seasoning, "
            "sector balance, and committee discretion.\n\n"
            "**Removal score (0–100):** 60 pts size (smallest member "
            "scores highest), 25 pts negative trailing earnings, 15 pts "
            "falling 6-month return. **Addition score (0–100, passers "
            "only):** 40 pts size (log10 of market cap / $22.7bn, capped "
            "at $227bn), 30 pts earnings yield (1 / trailing P/E, capped "
            "at 8%), 30 pts liquidity headroom (ratio 0.75 → 0, 3.0 → 30).\n\n"
            "**Recent changes for context:** September 2026 added Bloom "
            "Energy and Illumina, removed Molson Coors, Trade Desk and "
            "Builders FirstSource; June 2026 added Marvell and Flex. "
            "Other indices work differently — the Nasdaq-100 "
            "reconstitutes annually in December, the Russell indexes "
            "annually in June — and are not covered here yet."
        )

st.caption(
    "Not investment advice. Data: Yahoo Finance (one batched quote call; "
    "universe and sectors from Wikipedia). ROE, debt/equity, price/FCF, "
    "margins and 6-month return come from a TradingView scan and are "
    "best-effort — if that scan fails, the app keeps working on Yahoo "
    "data alone. If Yahoo itself refuses the connection, the whole table "
    "comes from TradingView instead, with forward P/E as price ÷ "
    "next-fiscal-year forecast EPS and no 52-week change column. "
    "Year-on-year revenue growth is not available from either source "
    "without a login, so it is not a filter. The Index rebalancing tab "
    "adds S&P 500 addition/removal watchlists built from the published "
    "S&P methodology — scores are transparent model estimates, not "
    "S&P's view, and domicile and IPO seasoning are not screened. The "
    "Event opportunities tab is a daily agent-run watchlist — a tripwire "
    "scan of an extended US universe plus five-factor scoring; its "
    "reports live in reports/."
)
