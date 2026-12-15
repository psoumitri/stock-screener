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
    ("Microsoft", 1.52, 4.17, "Landlord (OpenAI + Azure)"),
    ("SpaceXAI (Epoch)", 1.61, 2.14, "Landlord (Grok + renting out)"),
    ("Oracle", 0.90, 5.94, "Neutral landlord (OpenAI, Google, Meta)"),
    ("CoreWeave (Epoch tracked)", 0.68, 1.70,
     "Neocloud; company reports 1.7 GW active / 4.6 GW contracted"),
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


def _rgba(hex_colour, alpha):
    """'#4C78A8', 0.45 -> 'rgba(76,120,168,0.45)' for Sankey links."""
    h = hex_colour.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r},{g},{b},{alpha})"


# Stage colours, shared by both Sankeys: platform blue, landlord
# orange, chip/HBM green, foundry purple. Links are tinted by their
# source stage so each layer's flow reads as one colour band.
STAGE_COLOURS = ["#4C78A8", "#F58518", "#54A24B", "#B279A2"]
# HBM providers get their own colour within the chip+HBM column:
# green = chip design, teal = HBM memory.
HBM_COLOUR = "#1B9AAA"


# --- Multi-layer Sankey: platform -> landlord -> chip -> foundry --------
# One picture of the whole stack. Flow unit: GW of peak-planned AI IT
# power (Epoch AI owner totals, refreshed 15 Dec 2026), allocated
# across tenants and chip mixes by a transparent model — because no
# source discloses tenant-by-tenant GW or landlord chip mixes.
# Landlord totals are Epoch peak figures; tenant splits and chip
# mixes are estimates from the disclosed relationships above and
# are labelled modelled wherever shown. Read the shape (who depends
# on whom, and how completely everything funnels to TSMC), not the
# second decimal.
#
# Why GW, not dollars: SpaceXAI is the only landlord with
# disclosed $/month contract rates (RENT_FLOWS above, kept as
# evidence; no longer charted — it only ever showed SpaceXAI).
# Oracle, AWS, Azure and CoreWeave disclose GW, GPU counts, RPO or
# contract totals — not monthly rent — so a $/month Sankey including
# them would require inventing prices. GW is the common unit that
# lets every layer appear in one picture.
MULTILAYER_NOTE = (
    "Modelled allocation of Epoch AI peak-planned IT power "
    "(31.7 GW across these seven landlords, refreshed 15 Dec 2026). "
    "Landlord totals are Epoch estimates; platform splits and chip "
    "mixes are estimated from disclosed relationships (see "
    "verification notes) — shape, not accounting. CoreWeave's Epoch "
    "tracked peak (1.70 GW) is narrower than its company-reported "
    "4.6 GW contracted power (Q3 2026), so neoclouds are "
    "understated here. Foundry flow is leading-edge AI wafers: "
    "TSMC's ~74% share of all foundry revenue understates its "
    "share of this flow. The chip+HBM layer splits each "
    "landlord's flow 55% chip design / 45% HBM by accelerator "
    "bill-of-materials value (HBM ~45-52% of a Blackwell GPU's "
    "BOM), with HBM split by Counterpoint Q3 2026 revenue share "
    "(SK hynix 44 / Samsung 35 / Micron 21) and made in the "
    "memory makers' own fabs. CoWoS packaging rent (mostly "
    "TSMC) sits inside the foundry layer. Intel Foundry's "
    "external wins (Microsoft EMIB packaging; an unnamed first "
    "18A-P wafer customer signed Nov 2026) carry no disclosed "
    "volume, so they are not in these GW flows — the Intel "
    "Foundry sliver shown is Intel's own chips."
)

# (platform, landlord, GW peak-planned, basis)
PLATFORM_TO_LANDLORD = [
    ("Meta", "Meta (self-build)", 7.56, "Epoch peak; Prometheus + Hyperion"),
    ("Meta", "Oracle (OCI)", 0.75, ">100k GPUs provided (Oracle Q2 call)"),
    ("Meta", "CoreWeave / neoclouds", 0.34, "Buffer renting (modelled)"),
    ("OpenAI", "Oracle (OCI)", 4.44, "Stargate: Abilene + 4.5 GW expansion"),
    ("OpenAI", "Microsoft Azure", 2.92, "Fairwater WI + Atlanta (Epoch user data)"),
    ("OpenAI", "CoreWeave / neoclouds", 0.85, "CoreWeave Denton/Helios etc. (Epoch)"),
    ("Anthropic", "Amazon AWS", 2.97, "Up to 5 GW contracted; Rainier first"),
    ("Anthropic", "Google Cloud", 2.50, "~5 GW Google/Broadcom incl. 3.5 via Broadcom"),
    ("Anthropic", "SpaceXAI", 0.86, "Colossus 1 + 2 capacity; $3.1bn/mo at full delivery"),
    ("Google", "Google Cloud", 3.73, "Self-build TPU campuses (Epoch peak, net of Anthropic)"),
    ("Google", "Oracle (OCI)", 0.75, "GPU clusters rented; TPU clusters on OCI"),
    ("Google", "SpaceXAI", 0.64, "~110k Nvidia GPUs, $920m/mo"),
    ("Microsoft", "Microsoft Azure", 1.25, "Copilot/Azure own demand (modelled)"),
    ("Microsoft", "CoreWeave / neoclouds", 0.51, "Buffer renting (modelled)"),
    ("Amazon", "Amazon AWS", 0.99, "AWS customers/own (modelled)"),
    ("Grok (SpaceXAI)", "SpaceXAI", 0.43, "Own models on Colossus (modelled)"),
    ("Other tenants", "SpaceXAI", 0.21, "Unnamed $1.11bn/mo + Reflection AI"),
]

# Landlord peak totals implied above (Epoch AI, GW): Meta 7.56,
# Google 6.23, Oracle 5.94, Azure 4.17, AWS 3.96, SpaceXAI 2.14,
# CoreWeave 1.70. Chip mix per landlord, % of its GW (estimated):
LANDLORD_CHIP_MIX = {
    "Meta (self-build)": [("Nvidia", 60), ("Custom ASIC (Broadcom/Marvell)", 30),
                          ("AMD", 9), ("Intel", 1)],
    "Google Cloud": [("Google TPU", 70), ("Nvidia", 30)],
    "Oracle (OCI)": [("Nvidia", 90), ("AMD", 5), ("Google TPU", 5)],
    "Microsoft Azure": [("Nvidia", 75), ("Custom ASIC (Broadcom/Marvell)", 15),
                        ("AMD", 10)],
    "Amazon AWS": [("Amazon Trainium", 60), ("Nvidia", 35), ("AMD", 5)],
    "SpaceXAI": [("Nvidia", 100)],
    "CoreWeave / neoclouds": [("Nvidia", 100)],
}

CHIP_VALUE_SHARE = 0.55
HBM_VALUE_SHARE = 0.45

# Chip/HBM provider -> foundry/fab, % (estimated).
# Gaudi was made at TSMC; Intel's own accelerators are the small
# Intel Foundry slice. Samsung's AI role is mainly HBM + base dies,
# hence the small wafer share here vs its 35% HBM share.
CHIP_TO_FOUNDRY = {
    "Nvidia": [("TSMC", 100)],
    "Google TPU": [("TSMC", 100)],
    "Amazon Trainium": [("TSMC", 100)],
    "Custom ASIC (Broadcom/Marvell)": [("TSMC", 90), ("Samsung Foundry", 10)],
    "AMD": [("TSMC", 95), ("Samsung Foundry", 5)],
    "Intel": [("TSMC", 50), ("Intel Foundry", 50)],
    # HBM is made in the memory makers' own fabs (base dies aside).
    "SK hynix (HBM)": [("SK hynix fab", 100)],
    "Samsung (HBM)": [("Samsung Memory", 100)],
    "Micron (HBM)": [("Micron fab", 100)],
}

_STAGE_X = [0.01, 0.36, 0.68, 0.99]
_STAGE_NAMES = ["Platform / lab", "Hyperscaler / landlord",
                "Chip + HBM providers", "Foundry / fab"]


def multilayer_flows():
    """All Sankey links as (stage, source, target, GW, basis)."""
    links = []
    landlord_gw = {}
    for platform, landlord, gw, basis in PLATFORM_TO_LANDLORD:
        links.append((0, platform, landlord, gw, basis))
        landlord_gw[landlord] = landlord_gw.get(landlord, 0.0) + gw
    chip_gw = {}
    for landlord, total in landlord_gw.items():
        # Split each landlord's flow between chip design (55%) and
        # HBM (45%) by accelerator bill-of-materials value: HBM is
        # ~45-52% of a Blackwell GPU's BOM (see verification
        # notes). Without the split, chip and HBM providers would
        # double-count the same GW.
        for chip, pct in LANDLORD_CHIP_MIX[landlord]:
            gw = total * pct / 100.0 * CHIP_VALUE_SHARE
            links.append((1, landlord, chip, gw,
                          f"{pct}% of {landlord} chip mix x "
                          f"{CHIP_VALUE_SHARE:.0%} chip value share "
                          "(modelled)"))
            chip_gw[chip] = chip_gw.get(chip, 0.0) + gw
        for provider, pct in HBM_SHARE:
            name = f"{provider} (HBM)"
            gw = total * pct / 100.0 * HBM_VALUE_SHARE
            links.append((1, landlord, name, gw,
                          f"HBM {HBM_VALUE_SHARE:.0%} of value x "
                          f"{pct}% HBM share (Counterpoint Q3 2026)"))
            chip_gw[name] = chip_gw.get(name, 0.0) + gw
    for chip, total in chip_gw.items():
        for foundry, pct in CHIP_TO_FOUNDRY[chip]:
            links.append((2, chip, foundry, total * pct / 100.0,
                          f"{pct}% of {chip} wafers (estimated)"))
    return links


def multilayer_totals():
    """Node totals per stage, for labels and conservation tests."""
    totals = [{}, {}, {}, {}]
    for stage, source, target, gw, _basis in multilayer_flows():
        # Outflow defines stages 0-2; inflow defines the foundry stage.
        # (Counting both would double intermediate nodes.)
        if stage == 0:
            totals[0][source] = totals[0].get(source, 0.0) + gw
        totals[stage + 1][target] = totals[stage + 1].get(target, 0.0) + gw
    return totals


def _spread_centres(centres, min_gap=0.048, lo=0.015, hi=0.985):
    """Push node centres apart to a minimum gap, keeping order.

    Node heights are proportional to GW, so tiny nodes (Grok
    0.4 GW, Intel 0.04 GW) sit a few pixels apart and their
    two-line labels print over each other. Spreading centres
    slightly distorts position vs thickness, but every label
    stays legible — the right trade for this chart.
    """
    ys = list(centres)
    for _ in range(50):
        moved = False
        for i in range(1, len(ys)):
            if ys[i] - ys[i - 1] < min_gap:
                shift = (min_gap - (ys[i] - ys[i - 1])) / 2
                ys[i - 1] -= shift
                ys[i] += shift
                moved = True
        if ys[0] < lo:
            ys = [y + (lo - ys[0]) for y in ys]
            moved = True
        if ys[-1] > hi:
            ys = [y - (ys[-1] - hi) for y in ys]
            moved = True
        if not moved:
            break
    return ys


def _stage_order(totals):
    """Node order per stage, largest first — except the chip+HBM
    column, where chip designers form the top section and HBM
    providers the section below, each largest first."""
    stages = []
    for stage, t in enumerate(totals):
        if stage in (2, 3):
            stages.append(sorted(
                t, key=lambda n: (_is_memory(stage, n), -t[n])))
        else:
            stages.append(sorted(t, key=t.get, reverse=True))
    return stages


_MEMORY_FABS = {"SK hynix fab", "Samsung Memory", "Micron fab"}


def _is_memory(stage, name):
    """Lower-section nodes: HBM providers (stage 2) and memory
    fabs (stage 3). Samsung appears in both sections of stage 3
    as separate nodes — logic foundry above, memory below."""
    if stage == 2:
        return "(HBM)" in name
    if stage == 3:
        return name in _MEMORY_FABS
    return False


def _node_centres(stage, names, totals):
    """Vertical centre per node. The chip+HBM column gets a real
    gap between its sections — chips in the top band, HBM in the
    bottom band — so the smallest chip node (Intel) cannot drift
    into the HBM section when labels are spread."""
    total = sum(totals[stage].values())
    if stage not in (2, 3):
        centres, y = [], 0.02
        for name in names:
            share = totals[stage][name] / total
            centres.append(min(0.98, y + share / 2))
            y += share
        return _spread_centres(centres)
    chips = [n for n in names if not _is_memory(stage, n)]
    hbm = [n for n in names if _is_memory(stage, n)]
    centres = {}
    for group, lo, hi in ((chips, 0.02, 0.50), (hbm, 0.58, 0.98)):
        group_total = sum(totals[stage][n] for n in group)
        y = lo
        for name in group:
            share = (totals[stage][name] / group_total) * (hi - lo)
            centres[name] = y + share / 2
            y += share
    ordered = _spread_centres([centres[n] for n in names],
                              min_gap=0.042)
    return ordered


def multilayer_sankey():
    """Plotly Sankey: platform (left) -> landlord -> chip -> foundry."""
    import plotly.graph_objects as go

    links = multilayer_flows()
    totals = multilayer_totals()
    # Order nodes within each stage by size, largest first.
    stages = _stage_order(totals)
    labels, xs, ys, colours = [], [], [], []
    stage_colours = STAGE_COLOURS
    index = {}
    for stage, names in enumerate(stages):
        total = sum(totals[stage].values())
        centres = _node_centres(stage, names, totals)
        for name, centre in zip(names, centres):
            index[(stage, name)] = len(labels)
            gw = totals[stage][name]
            # 0.04 GW must not round to a misleading "0.0 GW";
            # small nodes get a one-line label to save height.
            gw_text = f"{gw:.2f}" if gw < 0.1 else f"{gw:.1f}"
            if gw < 2:
                labels.append(f"{name} {gw_text} GW")
            else:
                labels.append(f"{name}<br>{gw_text} GW")
            xs.append(_STAGE_X[stage])
            ys.append(centre)
            colours.append(HBM_COLOUR if _is_memory(stage, name)
                           else stage_colours[stage])
    fig = go.Figure(go.Sankey(
        arrangement="fixed",
        node={"label": labels, "x": xs, "y": ys, "pad": 26,
              "thickness": 16, "color": colours},
        link={
            "color": [_rgba(stage_colours[s], 0.45)
                      for s, _src, _t, _g, _b in links],
            "source": [index[(s, src)] for s, src, _t, _g, _b in links],
            "target": [index[(s + 1, tgt)] for s, _src, tgt, _g, _b in links],
            "value": [round(gw, 3) for _s, _src, _t, gw, _b in links],
            "customdata": [basis for _s, _src, _t, _g, basis in links],
            "hovertemplate": "%{source.label} → %{target.label}<br>"
                             "%{value:.2f} GW peak-planned<br>"
                             "%{customdata}<extra></extra>",
        },
    ))
    fig.update_layout(
        title="AI value flow — platform → hyperscaler → chip + HBM "
              "providers → foundry (GW peak-planned, modelled)",
        height=840, margin={"l": 10, "r": 10, "t": 110, "b": 10},
        # Dark labels: white text on pale ribbons was hard to read.
        font={"size": 13, "color": "#111111"},
        annotations=[
            {"x": x, "y": 1.035, "xref": "paper", "yref": "paper",
             "text": f"<b>{name}</b>", "showarrow": False}
            for x, name in zip(_STAGE_X, _STAGE_NAMES)
        ],
    )
    return fig


# Epoch AI owner IT power, operating now (GW, 15 Dec 2026).
# Peak-planned equivalents are the landlord totals in the flows.
LANDLORD_NOW_GW = {
    "Google Cloud": 3.43, "Meta (self-build)": 2.90,
    "Amazon AWS": 1.87, "SpaceXAI": 1.61,
    "Microsoft Azure": 1.52, "Oracle (OCI)": 0.90,
    "CoreWeave / neoclouds": 0.68,
}


def _flows_now():
    """Peak flows scaled to operating-now: each landlord's flows
    scale by Epoch now/peak, preserving platform splits and chip
    mixes. Modelled — Epoch publishes landlord totals, not the
    platform allocation of current capacity."""
    peak = multilayer_flows()
    totals = multilayer_totals()
    ratio = {name: LANDLORD_NOW_GW[name] / totals[1][name]
             for name in LANDLORD_NOW_GW}
    provider_now, provider_peak = {}, {}
    for s, src, tgt, gw, _b in peak:
        if s == 1:
            provider_now[tgt] = provider_now.get(tgt, 0) + gw * ratio[src]
            provider_peak[tgt] = provider_peak.get(tgt, 0) + gw
    out = []
    for s, src, tgt, gw, basis in peak:
        if s == 0:
            out.append((s, src, tgt, gw * ratio[tgt],
                        basis + " (scaled to operating now)"))
        elif s == 1:
            out.append((s, src, tgt, gw * ratio[src], basis))
        else:
            out.append((s, src, tgt,
                        gw * provider_now[src] / provider_peak[src],
                        basis))
    return out


def _sankey_dataset(links):
    totals = [{}, {}, {}, {}]
    for stage, source, target, gw, _basis in links:
        if stage == 0:
            totals[0][source] = totals[0].get(source, 0) + gw
        elif stage == 2:
            totals[2][source] = totals[2].get(source, 0) + gw
            totals[3][target] = totals[3].get(target, 0) + gw
        elif stage == 1:
            totals[1][source] = totals[1].get(source, 0) + gw
    stages = _stage_order(totals)
    display = []
    for stage in (0, 1):
        centres = _node_centres(stage, stages[stage], totals)
        display += [(stage, stage, n, c)
                    for n, c in zip(stages[stage], centres)]
    for stage in (2, 3):
        centres = _node_centres(stage, stages[stage], totals)
        display += [(stage, stage, n, c)
                    for n, c in zip(stages[stage], centres)
                    if not _is_memory(stage, n)]
    centres = _node_centres(2, stages[2], totals)
    display += [(4, 2, n, c) for n, c in zip(stages[2], centres)
                if _is_memory(2, n)]
    grand = sum(totals[0].values())
    nodes, index = [], {}
    for disp_stage, src_stage, name, centre in display:
        gw = totals[src_stage][name]
        gw_text = f"{gw:.2f}" if gw < 0.1 else f"{gw:.1f}"
        index[(src_stage, name)] = len(nodes)
        nodes.append({
            "id": len(nodes), "stage": disp_stage, "name": name,
            "label": f"{name} {gw_text} GW", "gw": gw,
            "share": gw / grand, "cy": centre,
            "colour": (HBM_COLOUR if disp_stage == 4
                       else STAGE_COLOURS[disp_stage]),
        })
    shown = [(s, src, tgt, gw, basis) for s, src, tgt, gw, basis
             in links if not (s == 2 and "(HBM)" in src)]
    return {
        "nodes": nodes,
        "links": [{
            "source": index[(s, src)], "target": index[(s + 1, tgt)],
            "value": round(gw, 3), "basis": basis,
            "colour": (HBM_COLOUR if "(HBM)" in tgt
                       else STAGE_COLOURS[s]),
        } for s, src, tgt, gw, basis in shown],
        "totalGw": round(grand, 1),
    }


def multilayer_sankey_html(height=1080, theme=None):
    """Interactive HTML/SVG version of the multi-layer Sankey.

    Plotly's Sankey hover only darkens the single link segment
    under the cursor — it cannot trace a flow through the layers,
    and labels sit on pale ribbons. This self-contained SVG (no
    CDN, no dependencies) does the job properly:
    - hovering any ribbon or node highlights its whole path
      (everything upstream and downstream of it) at full opacity
      with a bright white edge, and dims the rest;
    - labels are dark, larger, and haloed;
    - a tooltip shows GW and the basis for each flow.
    Layout reuses the same spread node centres as the Plotly
    version so tiny-node labels cannot collide.
    """
    import json as _json

    payload = {
        "datasets": {
            "peak": _sankey_dataset(multilayer_flows()),
            "now": _sankey_dataset(_flows_now()),
        },
        "stageNames": ["Platform", "Hyperscaler", "Chips",
                       "Foundry"],
        "stageNamesFull": _STAGE_NAMES + ["HBM (own fabs)"],
        "height": height,
    }
    theme_class = {"dark": "avf-dark", "light": "avf-light"}.get(
        theme, "")
    return (_SANKEY_HTML
            .replace("__THEME_CLASS__", theme_class)
            .replace("__PAYLOAD__", _json.dumps(payload)))


_SANKEY_HTML = r"""
<div id="avf-wrap" class="__THEME_CLASS__" style="font-family:system-ui,-apple-system,'Segoe UI',sans-serif;overflow-x:auto;">
<div id="avf-title" style="font-weight:700;font-size:17px;margin:2px 0 8px;">
AI value flow — platform → hyperscaler → chips → foundry, with HBM below
<span style="font-weight:400;font-size:13px;opacity:.75;">(GW, modelled — top: chips → foundry; below: HBM makers, each in its own fabs; hover to trace a path)</span></div>
<div style="margin:4px 0 8px;">
<button id="avf-peak" class="avf-btn avf-on">Peak-planned (~2029)</button>
<button id="avf-now" class="avf-btn">Operating now</button>
<span id="avf-total" style="font-size:13px;opacity:.75;margin-left:8px;"></span>
</div>
<svg id="avf-svg" width="100%" style="min-width:980px;display:block;" role="img" aria-label="Multi-layer Sankey diagram"></svg>
<div id="avf-tip" style="position:fixed;pointer-events:none;opacity:0;transition:opacity .12s;
background:rgba(20,20,20,.92);color:#fff;padding:8px 10px;border-radius:8px;
font-size:13px;line-height:1.35;max-width:340px;z-index:50;"></div>
</div>
<style>
/* The component iframe background does not follow Streamlit's
   theme, so the chart carries its own panel background. */
#avf-wrap{--avf-bg:#ffffff;--avf-text:#14202e;
background:var(--avf-bg);color:var(--avf-text);
padding:14px 16px;border-radius:12px;box-sizing:border-box;}
@media (prefers-color-scheme:dark){
#avf-wrap{--avf-bg:#0e1117;--avf-text:#f2f5f8;}}
#avf-wrap.avf-dark{--avf-bg:#0e1117;--avf-text:#f2f5f8;}
#avf-wrap.avf-light{--avf-bg:#ffffff;--avf-text:#14202e;}
.avf-btn{font:inherit;font-size:13px;padding:4px 12px;margin-right:6px;
border-radius:999px;border:1px solid rgba(128,128,128,.6);
background:transparent;color:inherit;cursor:pointer;}
.avf-btn.avf-on{background:#4C78A8;color:#fff;border-color:#4C78A8;}
#avf-svg text{fill:currentColor;font-size:14px;}
#avf-svg .stage{font-weight:700;font-size:14.5px;}
#avf-svg .link{stroke:rgba(255,255,255,.35);stroke-width:.5;cursor:pointer;
transition:opacity .15s;}
#avf-svg .node{cursor:pointer;transition:opacity .15s;
stroke:var(--avf-bg);stroke-width:2;}
#avf-svg .label{transition:opacity .15s;pointer-events:none;}
#avf-svg.dim .link{opacity:.07;}
#avf-svg.dim .node,#avf-svg.dim .label{opacity:.25;}
#avf-svg.dim .link.hot{opacity:.96;stroke:#fff;stroke-width:1.6;}
#avf-svg.dim .node.hot,#avf-svg.dim .label.hot{opacity:1;}
#avf-svg.dim .node.hot{filter:brightness(1.12);}
#avf-svg .linklabel{font-size:12px;font-weight:700;opacity:0;
pointer-events:none;transition:opacity .15s;text-anchor:middle;}
#avf-svg .linklabel.big{opacity:.92;}
#avf-svg.dim .linklabel{opacity:0;}
#avf-svg.dim .linklabel.hot{opacity:1;}
/* Dark: saturated ribbons, softened dimming, readable values. */
#avf-wrap.avf-dark #avf-svg .link{fill-opacity:.62;stroke:rgba(0,0,0,.5);}
#avf-wrap.avf-dark #avf-svg.dim .link{opacity:.05;}
#avf-wrap.avf-dark #avf-svg.dim .link.hot{opacity:1;fill-opacity:1;
stroke:rgba(255,255,255,.85);stroke-width:1.2;}
#avf-wrap.avf-dark #avf-svg.dim .node,
#avf-wrap.avf-dark #avf-svg.dim .label{opacity:.38;}
#avf-wrap.avf-dark #avf-svg .linklabel{fill:#ffffff;
text-shadow:0 1px 3px rgba(0,0,0,.75);}
@media (prefers-color-scheme:dark){
#avf-wrap:not(.avf-light) #avf-svg .link{fill-opacity:.62;stroke:rgba(0,0,0,.5);}
#avf-wrap:not(.avf-light) #avf-svg.dim .link{opacity:.05;}
#avf-wrap:not(.avf-light) #avf-svg.dim .link.hot{opacity:1;fill-opacity:1;
stroke:rgba(255,255,255,.85);stroke-width:1.2;}
#avf-wrap:not(.avf-light) #avf-svg.dim .node,
#avf-wrap:not(.avf-light) #avf-svg.dim .label{opacity:.38;}
#avf-wrap:not(.avf-light) #avf-svg .linklabel{fill:#ffffff;
text-shadow:0 1px 3px rgba(0,0,0,.75);}}
</style>
<script>
(function(){
function avfDetectTheme(){
  // Streamlit's reported theme can be wrong on first load, and
  // body background is often transparent (rgba(0,0,0,0) reads as
  // black). Inspect the app container elements, require a real
  // alpha, and re-check periodically so theme switches apply.
  try{
    const doc=window.parent.document;
    const els=[doc.querySelector('[data-testid="stAppViewContainer"]'),
               doc.querySelector('.stApp'), doc.body,
               doc.documentElement];
    for(const el of els){
      if(!el) continue;
      const m=getComputedStyle(el).backgroundColor
        .match(/\d+(\.\d+)?/g);
      if(!m||m.length<3) continue;
      if(m.length>=4 && parseFloat(m[3])<0.5) continue;
      const lum=(0.2126*m[0]+0.7152*m[1]+0.0722*m[2])/255;
      const wrap=document.getElementById('avf-wrap');
      wrap.classList.remove('avf-dark','avf-light');
      wrap.classList.add(lum<0.5?'avf-dark':'avf-light');
      return;
    }
  }catch(e){/* cross-origin: server/OS theme applies */}
}
avfDetectTheme();
setInterval(avfDetectTheme,1000);
const P=__PAYLOAD__;
let avfMode='peak';
const svg=document.getElementById('avf-svg');
const tip=document.getElementById('avf-tip');
const NS='http://www.w3.org/2000/svg';
function el(name,attrs){const e=document.createElementNS(NS,name);
for(const k in attrs)e.setAttribute(k,attrs[k]);return e;}
function draw(){
  const D=Object.assign({},P,P.datasets[avfMode]);
  document.getElementById('avf-total').textContent=
    D.totalGw+' GW '+(avfMode==='peak'?'peak-planned, mostly 2028-29':'operating now, Dec 2026')+
    ' (Epoch AI, modelled splits)';
  document.getElementById('avf-peak').classList.toggle('avf-on',avfMode==='peak');
  document.getElementById('avf-now').classList.toggle('avf-on',avfMode==='now');
  const W=svg.clientWidth||1100, H=D.height;
  svg.setAttribute('viewBox','0 0 '+W+' '+H);
  svg.setAttribute('height',H);
  svg.innerHTML='';
  const colX=[8,W*0.345,W*0.675,W-18,W*0.675];
  const top=78, plotH=H-top-8, nodeW=16;
  const nodes=D.nodes.map(n=>Object.assign({},n,{
    x:colX[n.stage], cy:top+n.cy*plotH,
    h:Math.max(3,n.share*plotH*0.66)}));
  nodes.forEach(n=>{n.y0=n.cy-n.h/2; n.y1=n.cy+n.h/2;
    n.outY=n.y0; n.inY=n.y0;});
  // stack link endpoints within each node, ordered by the other end
  const links=D.links.map((l,i)=>Object.assign({},l,{id:i,
    s:nodes[l.source], t:nodes[l.target]}));
  const bySource={}, byTarget={};
  links.forEach(l=>{(bySource[l.source]=bySource[l.source]||[]).push(l);
    (byTarget[l.target]=byTarget[l.target]||[]).push(l);});
  Object.values(bySource).forEach(group=>{
    group.sort((a,b)=>a.t.cy-b.t.cy);
    group.forEach(l=>{const h=Math.max(1.2,l.value/l.s.gw*l.s.h);
      l.sy0=l.s.outY; l.sy1=l.s.outY+h; l.s.outY+=h;});});
  Object.values(byTarget).forEach(group=>{
    group.sort((a,b)=>a.s.cy-b.s.cy);
    group.forEach(l=>{const h=Math.max(1.2,l.value/l.t.gw*l.t.h);
      l.ty0=l.t.inY; l.ty1=l.t.inY+h; l.t.inY+=h;});});
  const linkEls=[], nodeEls=[], labelEls=[], linkLabelEls=[];
  links.forEach(l=>{
    const x0=l.s.x+nodeW, x1=l.t.x, mx=(x0+x1)/2;
    const d=`M${x0},${l.sy0} C${mx},${l.sy0} ${mx},${l.ty0} ${x1},${l.ty0}`+
            ` L${x1},${l.ty1} C${mx},${l.ty1} ${mx},${l.sy1} ${x0},${l.sy1} Z`;
    const p=el('path',{d:d,fill:l.colour,'fill-opacity':.48,'class':'link'});
    p.dataset.id=l.id;
    svg.appendChild(p); linkEls.push(p);
    // Flow value at the ribbon midpoint: always shown for large
    // flows, revealed for the rest when its path is highlighted,
    // so from -> to values are readable without hovering each one.
    const frac=[0.34,0.5,0.5][l.s.stage];
    const lx=x0+(x1-x0)*frac;
    const ease=frac*frac*(3-2*frac);
    const ly=((l.sy0+l.sy1)/2)*(1-ease)+((l.ty0+l.ty1)/2)*ease+4;
    const lt=el('text',{'class':'linklabel'+(l.value>=4.5?' big':''),
      x:lx, y:ly});
    lt.textContent=l.value.toFixed(l.value<0.1?2:1)+' GW';
    linkLabelEls.push(lt);  // appended later, above ribbons
  });
  nodes.forEach(n=>{
    const r=el('rect',{x:n.x,y:n.y0,width:nodeW,height:n.h,
      fill:n.colour,'class':'node',rx:2});
    r.dataset.id=n.id; svg.appendChild(r); nodeEls.push(r);
    const t=el('text',{'class':'label',
      x:n.stage===3?n.x-6:n.x+nodeW+6, y:n.cy+4.5,
      'text-anchor':n.stage===3?'end':'start'});
    t.textContent=n.label; svg.appendChild(t); labelEls.push(t);
  });
  linkLabelEls.forEach(lt=>svg.appendChild(lt));
  // One divider across the right half: logic (chips -> foundry)
  // above, collapsed HBM makers below.
  const chipNodes=nodes.filter(n=>n.stage===2);
  const hbmNodes=nodes.filter(n=>n.stage===4);
  if(chipNodes.length&&hbmNodes.length){
    const yDiv=(Math.max(...chipNodes.map(n=>n.y1))+
                Math.min(...hbmNodes.map(n=>n.y0)))/2;
    svg.appendChild(el('line',{x1:colX[2]-26,x2:W-2,
      y1:yDiv,y2:yDiv,stroke:'rgba(120,120,120,.55)',
      'stroke-width':1,'stroke-dasharray':'5 4'}));
    const dl=el('text',{x:(colX[2]+W)/2,y:yDiv+24,'class':'stage','text-anchor':'middle'});
    dl.textContent='HBM — made in own fabs';
    svg.appendChild(dl);
  }
  // Stage headers last, so node bars/ribbons can never cover them.
  D.stageNames.forEach((name,s)=>{
    const t=el('text',{x:colX[s]+(s===3?nodeW:0),y:30,'class':'stage',
      'text-anchor':s===3?'end':'start'});
    t.textContent=name; svg.appendChild(t);
  });
  // adjacency for path tracing
  const out={}, into={};
  links.forEach(l=>{(out[l.source]=out[l.source]||[]).push(l);
    (into[l.target]=into[l.target]||[]).push(l);});
  function trace(nodeIds){
    const hotLinks=new Set(), hotNodes=new Set(nodeIds);
    const walk=(id,dir)=>{const next=dir==='down'?out[id]:into[id];
      (next||[]).forEach(l=>{if(hotLinks.has(l.id))return;
        hotLinks.add(l.id);
        const other=dir==='down'?l.target:l.source;
        hotNodes.add(other); walk(other,dir);});};
    nodeIds.forEach(id=>{walk(id,'down'); walk(id,'up');});
    return {hotLinks,hotNodes};
  }
  function highlight(nodeIds){
    const {hotLinks,hotNodes}=trace(nodeIds);
    svg.classList.add('dim');
    linkEls.forEach((p,i)=>p.classList.toggle('hot',hotLinks.has(i)));
    linkLabelEls.forEach((p,i)=>p.classList.toggle('hot',hotLinks.has(i)));
    nodeEls.forEach((r,i)=>r.classList.toggle('hot',hotNodes.has(i)));
    labelEls.forEach((t,i)=>t.classList.toggle('hot',hotNodes.has(i)));
  }
  function clear(){svg.classList.remove('dim');
    svg.querySelectorAll('.hot').forEach(e=>e.classList.remove('hot'));
    tip.style.opacity=0;}
  function showTip(html,ev){tip.innerHTML=html; tip.style.opacity=1;
    tip.style.left=Math.min(ev.clientX+14,innerWidth-360)+'px';
    tip.style.top=(ev.clientY+14)+'px';}
  linkEls.forEach((p,i)=>{const l=links[i];
    p.addEventListener('mouseenter',ev=>{highlight([l.source,l.target]);
      showTip('<b>'+l.s.name+' → '+l.t.name+'</b><br>'+
        l.value.toFixed(2)+' GW peak-planned<br>'+l.basis,ev);});
    p.addEventListener('mousemove',ev=>showTip(tip.innerHTML,ev));
    p.addEventListener('mouseleave',clear);});
  nodeEls.forEach((r,i)=>{const n=nodes[i];
    r.addEventListener('mouseenter',ev=>{highlight([n.id]);
      showTip('<b>'+n.label+'</b><br>'+D.stageNamesFull[n.stage],ev);});
    r.addEventListener('mousemove',ev=>showTip(tip.innerHTML,ev));
    r.addEventListener('mouseleave',clear);});
}
document.getElementById('avf-peak').onclick=()=>{avfMode='peak';draw();};
document.getElementById('avf-now').onclick=()=>{avfMode='now';draw();};
draw();
let timer; addEventListener('resize',()=>{clearTimeout(timer);
  timer=setTimeout(draw,150);});
})();
</script>
"""
