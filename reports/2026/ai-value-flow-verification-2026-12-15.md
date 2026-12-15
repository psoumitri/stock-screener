# AI Value Flow — verification notes (15 Dec 2026)

Independent verification of the source chat
(`ai-value-flow-source-chat-2026-12-15.md`, Meta AI WhatsApp export,
15 Dec 2026) against filings, earnings releases/calls and other
primary sources first, press second. The AI Value Flow tab
(`ai_value_flow.py`) uses only the corrected figures below.

**Overall:** most numbers in the chat are real, but several are
stale, double-counted, or press/analyst estimates presented as
facts. Material corrections: Anthropic's SpaceX rate is superseded
(~$3.1bn/month at full delivery, not $1.25bn, so the $3.43bn/month
total is stale); Anthropic's "~13 GW" double-counts Google/Broadcom
(~10 GW on those components); OpenAI's 30 GW is a target, not
contracted; AMD AI share is ~5–7%, not 2%; and all three lease
figures are one filing out of date.

## 1. SpaceXAI / Colossus rentals

| Claim | Verdict | Evidence |
|---|---|---|
| Anthropic $1.25bn/month, Colossus 1 | Broadly right — superseded/understated | SpaceX S-1, 20 May 2026: $1.25bn/month through May 2029 for capacity "across COLOSSUS and COLOSSUS II" (not Colossus 1 alone), 90-day termination — [SEC](https://www.sec.gov/Archives/edgar/data/1181412/000162828026036936/spaceexplorationtechnologi.htm). Anthropic's later S-1 (26 Oct 2026): May–Oct 2026 agreements up to $120.5bn into 2029, ~$3.1bn/month once all capacity delivered, expected Dec 2026 — [summary, 31 Oct 2026](https://www.capefearadvisors.com/strategy-lab/anthropic-and-spacex-one-relationship-two-records) |
| Google ~110k Nvidia GPUs, $920m/month Oct 2026–Jun 2029, ~$30bn | Confirmed (cancellable) | SpaceX SEC filing reported 6 Jun 2026: $920m/month, ~110,000 Nvidia GPUs + CPUs/memory, ~$30bn nominal; 90-day termination after 31 Dec 2026 — [Engadget, 6 Jun 2026](https://www.engadget.com/2188862/google-spacex-xai-data-center-deal-gemini/) |
| Reflection AI $150m/month | Confirmed as press-reported only | Reuters, 22 Jun 2026 confirms Colossus 2 GB300 deal; $150m/month from 1 Jul 2026 through 2029 is CNBC citing materials viewed; no SpaceX filing naming Reflection found — [Reuters](https://www.reuters.com/business/media-telecom/ai-startup-reflection-signs-computing-power-deal-with-spacex-2026-06-22/) |
| Unnamed 4th customer $1.11bn/month from 1 Dec | Confirmed as CFO statement; identity/start unverified | CFO Bret Johnsen, Goldman Sachs Communacopia, 10 Sep 2026: "about $1.11 billion a month starting December 1st… roughly $13 billion of ARR", unnamed — [Forkast, Sep 2026](https://forkast.news/spacexs-undisclosed-13-3b-tenant-who-is-the-compu) |
| Total $3.43bn/month | Arithmetically right, stale | 1.25+0.92+0.15+1.11 = 3.43 was the Sep 2026 stack. Not a verified Dec run-rate given Anthropic's later ~$3.1bn/month; re-summing (~$5.28bn) would also be unverified. Contracts largely 90-day cancellable |
| Colossus 2 1.25 GW now / 1.78 GW by Mar 2027 | Broadly right — third-party estimate | Epoch AI: current IT power 1,246 MW, projected 1,776 MW, Building 5 expected early Mar 2027 (imagery/cooling estimate, 28 Oct 2026) — [Epoch AI](https://epoch.ai/data/ai-data-centers/directory/colossus-2). Not SpaceX-confirmed |
| SpaceX–xAI merger Feb 2026 | Confirmed | Completed 2 Feb 2026 — [SpaceX S-1](https://www.sec.gov/Archives/edgar/data/1181412/000162828026036936/spaceexplorationtechnologi.htm) |
| SpaceX AI Q3 revenue $7.56bn vs Starlink $5.25bn | Confirmed | Q3 2026 (ended 30 Sep): Super Intelligence $7,560m; Connectivity $5,248m — [SpaceX 8-K, 20 Oct 2026](https://s21.q4cdn.com/184289198/files/doc_financials/2026/q3/Q3-2026-8-K-Earnings-Release-2026-10-20-13-10.pdf) |

## 2. Oracle (fiscal Q2 FY27, ended 30 Nov 2026, reported 14 Dec 2026)

| Claim | Verdict | Evidence |
|---|---|---|
| Google renting OCI GPU clusters + TPU clusters on OCI | Confirmed | Q2 call, 14–15 Dec 2026 — [MarketBeat via TradingView, 15 Dec 2026](https://www.tradingview.com/news/marketbeat:ee2233c97094b:0-what-oracle-orcl-said-on-its-q2-earnings-call/) |
| Meta >100k GPUs | Confirmed as management statement | "Provided Meta with more than 100,000 GPUs" — same call; not independently audited |
| $42bn new Q2 contracts | Confirmed | [Oracle release, 14 Dec 2026](https://investor.oracle.com/investor-news/news-details/2026/Oracle-announces-Strong-Q2-Results-beating-revenue-guidance-by-nearly-1-billion/default.aspx). **Not split by customer — do not allocate** |
| RPO $638bn, +$115bn YoY | Confirmed | Same release; down sequentially from $664bn in Q1 |
| GPU fleet 98% utilised | Confirmed as management statement | Q2 call reporting |
| Stargate Abilene 832 MW / 455k GB200 completed Dec 2026 | Broadly right | Oracle release announces completion ahead of schedule of "gigawatt-scale" Abilene campus; 455,000 GB200 / 832 MW IT load from Magouyrk on call. "Stargate"/1.2 GW design capacity is press labelling |

## 3. Meta

| Claim | Verdict | Evidence |
|---|---|---|
| ~$40bn multi-year third-party cloud, Oct 2025 | Confirmed | Meta Q3 2025 10-Q, vendors unnamed |
| +~$24bn Apr 2026 | Broadly right — wording | Q1 2026 10-Q (filed 30 Apr 2026): "additional multi-year infrastructure contracts" +~$24bn non-cancelable commitments; not solely cloud |
| Google >$10bn / 6 years | Broadly right — press only | Reuters, Aug 2025, unnamed source; no primary confirmation |
| Oracle ~$20bn | Unverified as signed value | ~$20bn was reported *talks* (Sep 2025); Oracle confirmed Meta as customer 16 Oct 2025 with no Meta-specific value |
| 2026 capex $135–145bn | Confirmed | Meta Q3 2026 results, 21 Oct 2026 |
| Prometheus Ohio 833 MW / 1.42 GW planned | Confirmed as Epoch estimate | [Epoch AI](https://epoch.ai/data/ai-data-centers/directory/meta-prometheus); not Meta disclosure |
| Hyperion 2.06 GW by Dec 2029 | Confirmed as Epoch projection | [Epoch AI](https://epoch.ai/data/ai-data-centers/directory/meta-hyperion). Distinct from Meta's 5 GW compute target |
| Hyperion 5 GW ~2032, $50bn+ | Broadly right | [Reuters, 13 Jul 2026](https://www.reuters.com/business/meta-expands-louisiana-data-center-5-gigawatts-compute-capacity-2026-07-13/) |
| Blue Owl JV 80% / Meta 20% | Confirmed | [Meta, 21 Oct 2025](https://about.fb.com/news/2025/10/meta-blue-owl-capital-develop-hyperion-data-center/) |

**Do not sum** $40bn + Google >$10bn + Oracle ~$20bn: the filed
aggregate names no vendors and overlap is undisclosed.

## 4. Capacity / demand

| Claim | Verdict | Evidence |
|---|---|---|
| Epoch owner totals (now/peak GW): Meta 2.90/7.56, Google 3.43/6.23, Amazon 1.87/3.96, Microsoft 1.52/4.17, SpaceXAI 1.61/2.14 | Confirmed as Epoch-derived aggregation | [Gridvara aggregation of Epoch data, 13 Dec 2026, refreshed 15 Dec 2026](https://gridvara.com/blog/who-owns-the-most-ai-compute); partial coverage, approximate IT power, not company disclosure |
| OpenAI ~1.9 GW operating | Broadly right — dated | CFO Sarah Friar, Jan 2026: ~1.9 GW in/end-2025; not a Dec 2026 figure |
| OpenAI ~30 GW contracted | Contradicted as "contracted" | 30 GW is a ~2030 target/plan; OpenAI said Apr 2026 it had secured >10 GW in the US |
| Anthropic ~13 GW (5 AWS + 5 Google + 3.5 Broadcom) | Contradicted — double-count | AWS up to 5 GW confirmed ([Anthropic/Amazon, 20 Apr 2026](https://www.anthropic.com/news/anthropic-amazon-compute)). Google/Broadcom is ~5 GW *total including* ~3.5 GW via Broadcom from 2027 (Broadcom filing, 6 Apr 2026). Components sum ~10 GW |
| Rainier 1.04 GW / ~500k Trainium2 | Broadly right — different scopes/dates | 1.04 GW = Epoch current IT-power estimate. "Nearly 500k Trainium2" was Amazon cluster-wide at activation, 29 Oct 2025; Anthropic reported >1m Trainium2 in use by Apr 2026 |
| Fairwater 369 MW / 2.35 GW planned | Confirmed as Epoch estimate (Wisconsin only) | [Epoch AI](https://epoch.ai/data/ai-data-centers/directory/microsoft-fairwater-wisconsin); excludes Fairwater Atlanta |

## 5. Chips / foundry / memory

Analyst/trade estimates throughout unless stated; definitions
differ materially between sources, so the tab uses one source per
chart and labels it.

| Claim | Verdict | Evidence |
|---|---|---|
| Nvidia ~78% AI chip share | Confirmed as analyst estimate | IDC via BBC: ~78% of global high-end AI-chip market, Q2 2026 |
| Broadcom ~11% | Broadly right — ~12%, method-dependent | Revenue-line comparison (not true market share): Nvidia 81%, Broadcom AI semis 12%, AMD DC 7% |
| AMD ~2% | Contradicted | ~5–7% of 2026 DC AI-accelerator revenue; 2% was 2024 |
| Intel Gaudi ~1% | Broadly right | Gaudi 3 ~1–2% in 2026; some estimates <1% |
| TSMC foundry share ~74% | Confirmed — analyst estimate | [TrendForce, 10 Dec 2026](https://www.trendforce.com/presscenter/news/20261210-13349.html): Q3 2026 share 74% |
| TSMC Q3 revenue $46.7bn | Confirmed — primary | US$46.72bn, TSMC earnings release, 15 Oct 2026 |
| Samsung Foundry 5.4% / $3.43bn | Confirmed — analyst estimate | TrendForce, 10 Dec 2026, Q3 2026, #2 |
| Intel Foundry external $411m Q3; loss −$1.85bn | Confirmed — primary filing | Q3 2026 10-Q (ended 26 Sep 2026): external $411m; Foundry operating loss $1,853m |
| CoWoS wait 52–78 weeks | Broadly right — trade estimate | Late-2025/2026 reporting; TSMC publishes no CoWoS lead times/allocations |
| CoWoS allocation Nvidia ~60% / AMD ~11% | Broadly right — analyst forecast | Morgan Stanley via trade press, Dec 2025, for 2026 |
| CoWoS allocation Broadcom ~20% | Contradicted — ~15% | Same forecast table; non-Nvidia splits contested |
| HBM shares | Confirmed as analyst estimate | Counterpoint Q3 2026 HBM revenue: SK hynix 44%, Samsung 35%, Micron 21% — [Korea JoongAng Daily, 13 Dec 2026](https://www.koreajoongangdaily.com/business/samsung-narrows-gap-with-sk-hynix-in-hbm-market-in-q3-data/13020139) |

## 6. Intel

| Claim | Verdict | Evidence |
|---|---|---|
| Crescent Island inference GPU | Confirmed, later renamed | Intel, OCP 14 Oct 2025: Xe3P, 160GB LPDDR5X, sampling H2 2026. Oct 2026: reportedly GPU D-Series/D270, sampling, no GA date/price |
| Panther Lake 18A at Fab 52 | Confirmed | Intel press kit / Q2 2026 call: yields ahead of expectations, no % given |
| Yields 55–75% | Broadly right — conflated timing, not official | ~55% mid-2025, likely 65–75% entering 2026; CEO reported ~70% Nov 2026, yield type undefined, no filing |
| Broadcom tested 18A and cancelled | Tested/disappointed: press-reported. Cancelled: unverified | Reuters, Sep 2024 (sources); Dec 2024 cancellation unnamed-source, never confirmed; Reuters Mar 2025: still evaluating |
| Nvidia $5bn Intel investment Sep 2026 | Contradicted on year — Sep 2025 | $5bn at $23.28/share, announced 18 Sep 2025 |
| Nvidia halted 18A testing | Press-reported, unnamed sources; not confirmed | Reuters, 24 Dec 2025; deal had no manufacturing commitment |
| First external 18A-P customer, 18 Nov 2026 | Confirmed announcement; identity undisclosed | Tan at TomorrowX, Austin, 18 Nov 2026; name/volume/value/timetable undisclosed. Microsoft same day was first EMIB packaging customer, not identified as 18A-P wafer customer |
| US government ~10% stake | Confirmed — 9.9% initially | 22 Aug 2025: $8.9bn, 433.3m shares at $20.47 = 9.9% |
| Ohio fab delayed to 2030 | Broadly right — corrected schedule | Announced 28 Feb 2025: Mod 1 completion 2030, operations 2030–31; Mod 2 operations 2032 |

## 7. Leases not yet commenced — chat figures all stale

| Claim | Latest filing |
|---|---|
| Oracle $260bn → **$288bn** | $260bn at 31 May 2026 (FY26 10-K). Latest 10-Q ended 31 Aug 2026, filed 11 Sep 2026: $288bn additional lease commitments, substantially all data centres, 15–19yr terms — [SEC](https://www.sec.gov/Archives/edgar/data/1341439/000119312526389274/orcl-20260831.htm) |
| Meta $279bn → **$355.73bn** | $278.99bn at 30 Jun 2026. 10-Q ended 30 Sep 2026, filed 22 Oct 2026: leases not yet commenced ~$355.73bn — [SEC](https://www.sec.gov/Archives/edgar/data/1326801/000162828026066773/meta-20260930.htm) |
| Google $85.2bn → **$130.5bn** | $85.2bn at 30 Jun 2026. Alphabet 10-Q ended 30 Sep 2026, filed 29 Oct 2026: not-yet-commenced lease future payments $130.5bn — [SEC](https://www.sec.gov/Archives/edgar/data/1652044/000165204426000084/goog-20260930.htm) |

## What the tab displays, and what it drops

Displayed (with source/date/confidence on the tab): the four
disclosed rent flows in §1 (Anthropic at the later ~$3.1bn rate,
labelled as a step-up); Oracle Q2 figures in §2; Meta filed
aggregates unsplit in §3; Epoch GW in §4 labelled as estimates;
corrected renter capacity (~10 GW Anthropic, >10 GW OpenAI
secured); chip/foundry/HBM shares in §5, one source per chart;
latest lease figures in §7; SpaceX Q3 segment revenue; Intel
verdict in §6.

Dropped or labelled press-only/unverified: $3.43bn/month as a
current total; Anthropic ~13 GW; OpenAI 30 GW "contracted"; AMD
2%; Broadcom CoWoS ~20%; stale lease figures; "Nvidia $5bn Sep
2026"; Reflection rate, Meta–Google >$10bn and Meta–Oracle ~$20bn
as anything other than press-reported; identity of SpaceXAI's
unnamed $1.11bn/month customer and of Intel's first 18A-P
customer; any per-customer split of Oracle's $42bn or Meta's
$40bn.

## Addendum (15 Dec 2026): multi-layer Sankey model

The tab's headline Sankey is platform → hyperscaler/landlord →
chip + HBM providers → foundry/fab, in GW of peak-planned AI IT
power. Why GW: SpaceXAI is the only landlord with disclosed
$/month rates; Oracle/AWS/Azure/CoreWeave disclose GW, GPU counts,
RPO or contract totals, so a $/month multi-landlord Sankey would
require inventing prices.

Inputs and modelling choices, explicitly:

- Landlord totals are Epoch AI peak-planned IT power by chip
  owner, refreshed 15 Dec 2026 (Gridvara aggregation): Meta
  7.56 GW, Google 6.23, Oracle 5.94 (0.90 now), Microsoft Azure
  4.17, Amazon AWS 3.96, SpaceXAI 2.14, CoreWeave 1.70 tracked
  peak (0.68 now). CoreWeave company-reported figures are larger
  — over 1.7 GW active / over 4.6 GW contracted power at
  30 Sep 2026 (Q3 2026 10-Q) — so neoclouds are understated in
  the Epoch-tracked frontier-campus frame.
- Platform → landlord splits are modelled from the disclosed
  relationships in §1–§4 (e.g. OpenAI mostly Oracle/Azure/
  CoreWeave; Anthropic AWS/Google/SpaceXAI; Meta mostly
  self-build plus Oracle/CoreWeave buffer). No source discloses
  tenant-by-tenant GW; splits are estimates that sum to the
  Epoch landlord totals.
- Landlord → chip mix is estimated per landlord (e.g. SpaceXAI
  and CoreWeave all-Nvidia; Google mostly TPU; AWS mostly
  Trainium; Meta Nvidia + custom MTIA). Then each landlord's
  flow splits 55% chip design / 45% HBM by accelerator
  bill-of-materials value, because HBM is ~45–52% of a Blackwell
  GPU's BOM (BOM teardown estimates, 2026; e.g. Wing VC memory
  triopoly note, Silicon Analysts cost bridge). Without the
  split, chip and HBM providers would double-count the same GW.
- HBM splits by Counterpoint Q3 2026 revenue share (SK hynix
  44 / Samsung 35 / Micron 21) for every landlord — an
  approximation; actual allocations vary by customer.
- Provider → foundry: Nvidia/TPU/Trainium wafers at TSMC;
  custom ASIC mostly TSMC with some Samsung; AMD mostly TSMC;
  Intel accelerators split TSMC (Gaudi) / Intel Foundry; HBM
  made in SK hynix / Samsung / Micron's own fabs. CoWoS
  packaging (mostly TSMC) sits inside the foundry layer.

Resulting shape (31.7 GW total): Nvidia is the largest provider
node, the HBM triopoly together outweighs every other chip
designer, TSMC takes ~54% of the foundry/fab flow, memory fabs
~45%, and Intel Foundry under 0.1 GW — a rounding error. Read
the shape, not the second decimal.
