"""AI Value Flow — who pays whom across the AI compute stack.

Static, dated, sourced snapshot (as of 15 Dec 2026), not a live feed.
Every figure carries its source, date and confidence so the tab can
show its working the way the rest of the app does. The source chat
and the claim-by-claim verification live in reports/2026/:
ai-value-flow-source-chat-2026-12-15.md and
ai-value-flow-verification-2026-12-15.md.

Honest limits, up front:
- Rent flows are disclosed monthly rates at different dates, mostly
  cancellable on 90 days' notice. Their widths must not be read as a
  verified December 2026 run-rate total.
- Capacity (GW) figures are Epoch AI estimates of IT power, not
  company disclosure, and cover frontier AI campuses only.
- Chip/foundry/HBM shares are analyst estimates; methods differ, so
  each chart uses one source and says so.
- Filed aggregates that name no vendors (Meta's ~$40bn third-party
  cloud arrangements, Oracle's $42bn of new Q2 contracts) are never
  split or summed with press-reported per-vendor figures.
"""

AS_OF = "15 Dec 2026"

# --- The layers, top (demand) to bottom (physical bottleneck) -----------
# Money flows down this stack; compute flows back up. "Collects rent"
# is the investment question: who gets paid by everyone below/above
# without carrying the next layer's risk.
LAYERS = [
    {
        "layer": "1. Users & products",
        "who": "ChatGPT, Claude, Gemini, Muse, Copilot, Grok; "
               "enterprise API customers",
        "collects": "Subscription / API revenue — the only layer "
                    "paid by end users",
        "bottleneck": "Willingness to pay vs inference cost",
    },
    {
        "layer": "2. Labs / models",
        "who": "OpenAI, Anthropic (pure renters); Google, Meta, "
               "Microsoft, Amazon, SpaceXAI (also landlords)",
        "collects": "Model/API margin, if any, after compute rent",
        "bottleneck": "Compute access — they rent the layer below",
    },
    {
        "layer": "3. Landlords / data centres",
        "who": "Oracle, SpaceXAI, CoreWeave (neutral); AWS, Azure, "
               "GCP, Meta (mostly self-build + buffer renting)",
        "collects": "Compute rent — $/month per GPU cluster",
        "bottleneck": "Energised power and delivery speed",
    },
    {
        "layer": "4. Chip design",
        "who": "Nvidia, Broadcom (custom ASICs), AMD, Google TPU, "
               "Amazon Trainium, Meta MTIA, Microsoft Maia, Intel",
        "collects": "Accelerator margin — Nvidia above all",
        "bottleneck": "Leading-edge supply allocation",
    },
    {
        "layer": "5. Foundry, packaging, memory",
        "who": "TSMC (foundry + CoWoS packaging); SK hynix, Samsung, "
               "Micron (HBM); Samsung / Intel Foundry (challengers)",
        "collects": "Wafer, packaging and HBM rent from every designer",
        "bottleneck": "TSMC CoWoS capacity and HBM supply",
    },
    {
        "layer": "6. Power, land, shells",
        "who": "Utilities, developers (e.g. Crusoe), JV capital "
               "(e.g. Blue Owl at Hyperion)",
        "collects": "Power and lease payments, often off the "
                    "operator's balance sheet",
        "bottleneck": "Grid connections — years, not quarters",
    },
]

# --- Disclosed compute-rent flows, $bn/month (tenant -> landlord) -------
# Only flows with a disclosed monthly rate belong in the Sankey.
# Everything else is an unweighted relationship in RELATIONSHIPS.
RENT_FLOWS = [
    {
        "tenant": "Anthropic", "landlord": "SpaceXAI",
        "bn_per_month": 3.1,
        "label": "~$3.1bn/mo at full delivery (expected Dec 2026); "
                 "original May 2026 rate $1.25bn/mo",
        "confidence": "Filed (Anthropic S-1, Oct 2026; SpaceX S-1, "
                      "20 May 2026)",
        "note": "Up to $120.5bn into 2029; 90-day cancellation after "
                "initial periods ending Jan/Mar 2027. Do not add the "
                "$1.25bn and $3.1bn rates together — the second "
                "supersedes the first.",
    },
    {
        "tenant": "Google", "landlord": "SpaceXAI",
        "bn_per_month": 0.92,
        "label": "$920m/mo, Oct 2026–Jun 2029, ~110k Nvidia GPUs",
        "confidence": "Filed (SpaceX filing reported 6 Jun 2026)",
        "note": "~$30bn nominal over the term; either party may "
                "terminate on 90 days' notice after 31 Dec 2026.",
    },
    {
        "tenant": "Unnamed customer", "landlord": "SpaceXAI",
        "bn_per_month": 1.11,
        "label": "~$1.11bn/mo from 1 Dec 2026 (identity undisclosed)",
        "confidence": "Management statement (SpaceX CFO, "
                      "10 Sep 2026)",
        "note": "Actual December start not independently verified. "
                "Do not assume it is Meta or anyone else.",
    },
    {
        "tenant": "Reflection AI", "landlord": "SpaceXAI",
        "bn_per_month": 0.15,
        "label": "$150m/mo, Colossus 2 GB300s (press-reported)",
        "confidence": "Press-reported (Reuters deal, 22 Jun 2026; "
                      "rate via CNBC)",
        "note": "No SpaceX filing naming Reflection found.",
    },
]

# --- Who builds / rents for whom (unweighted; scale in words) -----------
RELATIONSHIPS = [
    ("OpenAI", "Oracle", "Stargate Abilene: 832 MW IT load, "
     "455k GB200s, delivered ahead of schedule",
     "Oracle Q2 FY27 release/call, 14 Dec 2026"),
    ("OpenAI", "Microsoft (Azure)", "Fairwater Wisconsin: "
     "369 MW now, 2.35 GW projected (Epoch estimate)",
     "Epoch AI, Dec 2026"),
    ("OpenAI", "CoreWeave / Crusoe", "Neocloud buffer + Stargate "
     "shell developer; OpenAI owns almost no data centres",
     "Company disclosures; >10 GW secured in US (Apr 2026), "
     "30 GW is a ~2030 target, not contracted"),
    ("Anthropic", "Amazon (AWS)", "Up to 5 GW; Project Rainier "
     "~1.04 GW current IT power (Epoch estimate)",
     "Anthropic/Amazon, 20 Apr 2026; Epoch AI"),
    ("Anthropic", "Google + Broadcom", "~5 GW total including "
     "~3.5 GW via Broadcom from 2027 — not 5 + 3.5",
     "Broadcom filing, 6 Apr 2026"),
    ("Anthropic", "SpaceXAI", "All of Colossus 1 plus Colossus 2 "
     "capacity; see rent Sankey",
     "SpaceX S-1; Anthropic S-1"),
    ("Google", "Oracle (OCI)", "Rents GPU clusters for Gemini; "
     "large-scale TPU clusters deployed on OCI (no $ disclosed)",
     "Oracle Q2 call, 14 Dec 2026"),
    ("Google", "SpaceXAI", "~110k Nvidia GPUs; see rent Sankey",
     "SpaceX filing, Jun 2026"),
    ("Meta", "Oracle (OCI)", ">100,000 GPUs provided for Muse "
     "agent (management statement; $ not split)",
     "Oracle Q2 call, 14 Dec 2026"),
    ("Meta", "Google", ">$10bn / 6 years reported — press only, "
     "inside Meta's unnamed-vendor filed aggregate; do not sum",
     "Reuters, Aug 2025 (unnamed source)"),
    ("Meta", "Itself (Prometheus + Hyperion)", "Prometheus "
     "833 MW now / 1.42 GW projected (Epoch); Hyperion 5 GW / "
     ">$50bn, Blue Owl JV funds 80%, Meta 20%",
     "Epoch AI; Reuters 13 Jul 2026; Meta 21 Oct 2025"),
    ("Microsoft", "CoreWeave", "Buffer renting alongside "
     "self-build for OpenAI/Azure", "Press/company reporting"),
    ("Everyone in layer 3", "Nvidia / Broadcom / TSMC",
     "GPUs, custom ASICs and wafers/packaging for every landlord",
     "See chip section"),
]

# --- AI IT power by owner, GW (Epoch AI estimate, refreshed 15 Dec 2026)
# Frontier AI campuses only, partial coverage — not total cloud.
CAPACITY_GW = [
    # company, now, peak planned, role
    ("Google", 3.43, 6.23, "Landlord + tenant"),
    ("Meta", 2.90, 7.56, "Mostly self-build + buffer tenant"),
    ("Amazon", 1.87, 3.96, "Landlord (Anthropic + AWS)"),
    ("SpaceXAI", 1.61, 2.14, "Landlord (Grok + renting out)"),
    ("Microsoft", 1.52, 4.17, "Landlord (OpenAI + Azure)"),
]

# Pure renters: contracted/secured capacity, corrected (see notes).
RENTER_CAPACITY = [
    ("Anthropic", "~10 GW", "Up to 5 GW AWS + ~5 GW Google/Broadcom "
     "(incl. 3.5 GW via Broadcom from 2027). The often-quoted "
     "~13 GW double-counts Broadcom."),
    ("OpenAI", ">10 GW secured (US)", "Apr 2026 statement; ~1.9 GW "
     "operating was an end-2025 figure. 30 GW is a ~2030 target, "
     "not contracted capacity."),
]

# --- Chip design / foundry / HBM shares (analyst estimates) -------------
# One source per chart; definitions differ between sources.
AI_CHIP_SHARE = [  # % of high-end AI chip market, analyst estimates
    ("Nvidia", 78), ("Broadcom (custom ASIC)", 11), ("AMD", 6),
    ("Intel (Gaudi)", 1), ("Other / in-house", 4),
]
AI_CHIP_SHARE_NOTE = (
    "Analyst estimates, Q2–Q3 2026: Nvidia ~78% (IDC via BBC); "
    "Broadcom ~11–12% and AMD ~5–7% (revenue-line comparisons; "
    "AMD 2% was 2024); Intel Gaudi ~1%. Shares are shown rounded "
    "to sum to 100 and are not company disclosure."
)

FOUNDRY_SHARE = [  # % of foundry revenue, Q3 2026, TrendForce
    ("TSMC", 74.0), ("Samsung", 5.4), ("Others (SMIC, UMC, GF, "
     "Intel Foundry external, …)", 20.6),
]
FOUNDRY_NOTE = (
    "TrendForce, 10 Dec 2026 (Q3 2026). TSMC Q3 revenue $46.72bn "
    "(company release, 15 Oct 2026). Intel Foundry external revenue "
    "was $411m in Q3 2026 with a $1.85bn operating loss (Intel 10-Q) "
    "— under 1% of TSMC's revenue."
)

HBM_SHARE = [  # % of HBM revenue, Q3 2026, Counterpoint
    ("SK hynix", 44), ("Samsung", 35), ("Micron", 21),
]

BOTTLENECKS = [
    ("Power / grid connection", "Years-long waits; energised "
     "capacity is why rivals rent from each other as buffer."),
    ("TSMC CoWoS packaging", "Trade estimates: 52–78-week waits; "
     "2026 allocation roughly Nvidia ~60%, Broadcom ~15%, "
     "AMD ~11% (analyst forecast, not TSMC disclosure)."),
    ("HBM memory", "Second bottleneck after CoWoS; three "
     "suppliers only (see HBM shares)."),
    ("Delivery speed", "Oracle: <35 days from power availability "
     "to revenue; SpaceXAI brought clusters online in ~2–3 months "
     "per its filings. Speed is the landlords' product."),
]

# --- Financing: leases not yet commenced (latest filings) ---------------
LEASES_NOT_COMMENCED = [
    # company, $bn, as of, source
    ("Meta", 355.73, "30 Sep 2026", "Meta 10-Q, filed 22 Oct 2026"),
    ("Oracle", 288.0, "31 Aug 2026", "Oracle 10-Q, filed 11 Sep 2026"),
    ("Alphabet (Google)", 130.5, "30 Sep 2026",
     "Alphabet 10-Q, filed 29 Oct 2026"),
]
LEASES_NOTE = (
    "Future payments under leases not yet commenced (mainly data "
    "centres and energy), off balance sheet until they start. "
    "Earlier figures in circulation (Meta $279bn, Oracle $260bn, "
    "Google $85.2bn) are one filing out of date."
)

KEY_NUMBERS = [
    ("Oracle RPO", "$638bn", "+$115bn YoY, down from $664bn in Q1; "
     "$42bn new Q2 contracts (Google, Meta, others — unsplit). "
     "Oracle, 14 Dec 2026."),
    ("Oracle GPU utilisation", "98%", "Management statement, "
     "Q2 FY27 call, 14 Dec 2026."),
    ("SpaceX AI revenue", "$7.56bn in Q3 2026", "vs Connectivity "
     "(Starlink) $5.25bn. SpaceX 8-K, 20 Oct 2026."),
    ("Meta 2026 capex", "$135–145bn", "Meta Q3 2026 results, "
     "21 Oct 2026. Plus ~$40bn third-party cloud arrangements "
     "filed Oct 2025 (vendors unnamed) and ~$24bn additional "
     "infrastructure contracts Apr 2026 — do not sum with "
     "press-reported per-vendor deals."),
    ("Intel", "Option, not participant (yet)", "Gaudi ~1% AI share; "
     "Foundry external $411m vs TSMC $46.72bn in Q3 2026; first "
     "external 18A-P customer signed 18 Nov 2026 (unnamed); "
     "Nvidia $5bn investment was Sep 2025, US government 9.9% "
     "stake Aug 2025."),
]

CORRECTIONS = [
    "Anthropic → SpaceXAI $1.25bn/month is superseded by "
    "~$3.1bn/month at full delivery; the $3.43bn/month SpaceX "
    "hosting total is a stale September stack, not a December "
    "run-rate.",
    "Anthropic ~13 GW double-counts Google/Broadcom; components "
    "sum to ~10 GW.",
    "OpenAI 30 GW is a ~2030 target, not contracted; >10 GW "
    "secured in the US (Apr 2026).",
    "AMD AI share ~5–7%, not 2% (that was 2024). Broadcom CoWoS "
    "allocation ~15%, not ~20%.",
    "Lease figures $260bn / $279bn / $85.2bn are superseded — "
    "see latest filings above.",
    "Nvidia's $5bn Intel investment was September 2025, not 2026; "
    "Ohio fab operations 2030–31 (Mod 1) / 2032 (Mod 2).",
]


def rent_totals(flows=RENT_FLOWS):
    """Arithmetic totals of disclosed rates, by landlord and tenant.

    These are sums of dated, mostly cancellable contract rates —
    labelled as such wherever shown, never as verified run-rates.
    """
    by_landlord, by_tenant = {}, {}
    for f in flows:
        by_landlord[f["landlord"]] = (by_landlord.get(f["landlord"], 0.0)
                                      + f["bn_per_month"])
        by_tenant[f["tenant"]] = (by_tenant.get(f["tenant"], 0.0)
                                  + f["bn_per_month"])
    return by_landlord, by_tenant


def validate():
    """Cheap invariants so a bad edit fails tests, not the tab."""
    for f in RENT_FLOWS:
        assert f["bn_per_month"] > 0, f
        assert f["tenant"] != f["landlord"], f
        assert f["confidence"] and f["label"], f
    for company, now, peak, _role in CAPACITY_GW:
        assert 0 < now <= peak, company
    assert abs(sum(v for _n, v in AI_CHIP_SHARE) - 100) < 0.5
    assert abs(sum(v for _n, v in FOUNDRY_SHARE) - 100) < 0.5
    assert abs(sum(v for _n, v in HBM_SHARE) - 100) < 0.5
    return True


def rent_sankey():
    """Plotly Sankey of disclosed rent flows ($bn/month)."""
    import plotly.graph_objects as go

    tenants = [f["tenant"] for f in RENT_FLOWS]
    landlords = sorted({f["landlord"] for f in RENT_FLOWS})
    labels = tenants + landlords
    index = {name: i for i, name in enumerate(labels)}
    fig = go.Figure(go.Sankey(
        arrangement="snap",
        node={"label": labels, "pad": 24, "thickness": 18},
        link={
            "source": [index[f["tenant"]] for f in RENT_FLOWS],
            "target": [index[f["landlord"]] for f in RENT_FLOWS],
            "value": [f["bn_per_month"] for f in RENT_FLOWS],
            "customdata": [f["label"] for f in RENT_FLOWS],
            "hovertemplate": "%{source.label} → %{target.label}<br>"
                             "$%{value:.2f}bn/month<br>%{customdata}"
                             "<extra></extra>",
        },
    ))
    fig.update_layout(
        title="Disclosed compute rent, $bn/month (tenant → landlord)",
        height=420, margin={"l": 10, "r": 10, "t": 50, "b": 10},
    )
    return fig
