# AI Value Flow — source chat (15 Dec 2026)

Provenance: WhatsApp chat export with Meta AI, saved by Anu to
Google Drive (Investments/Analysis/chat.md) on 15 Dec 2026 and
copied here verbatim as the source for the AI Value Flow tab.
Figures in this chat were verified independently before use —
see ai-value-flow-verification-2026-12-15.md in this folder.
Several figures below are stale, double-counted or
press-reported; do not quote them without the verification notes.

---

WhatsApp Chat Export: Meta AI
Export date: 15 December 2026 at 10:54


15 December 2026
[10:03] You: ok - i don't quite follow the web of who is building data centers for whom. google hires data centers from spacex and oracle ? and meta ? is there a clear map, by company of compute capacity they need on one end .. and the suppliers on the other end ?

[10:03] Meta AI: Yes — you're hearing it right, and it's confusing because the old map is dead.

Old map was simple: Google builds for Google, Meta builds for Meta, Amazon builds for AWS customers.

New map is: Everyone builds for themselves AND rents from everyone else, including their direct competitors. Google renting from Oracle and SpaceX is not a bug, it's the system.

Here's the clear map, in 3 layers.
The 3 layers
Layer 1 — Who NEEDS compute (the labs) They don't own data centres. They rent.

Layer 2 — Who BUILDS / OWNS data centres (the landlords) Hyperscalers + developers + neoclouds. They build the shell, power, cooling, and fill it with chips.

Layer 3 — Who SUPPLIES the chips / power Nvidia, Broadcom, TSMC, plus utilities. They sell to everyone in Layer 2.

The confusion comes because Layer 1 and Layer 2 overlap. Google, Meta, Amazon, Microsoft are both labs and landlords. OpenAI and Anthropic are only labs — they own almost nothing.
Layer 1: Demand — who needs it, how much
This is AI-only capacity, not total cloud. From Epoch AI facility data, Dec 2026: Who needs it | AI IT power now | Peak planned | What they need it for Meta | 2.90 GW | 7.56 GW | Muse / Llama training + Instagram / WhatsApp inference Google | 3.43 GW | 6.23 GW | Gemini + Search / YouTube + TPU cloud Amazon | 1.87 GW | 3.96 GW | Anthropic (primary) + AWS customers + Trainium Microsoft | 1.52 GW | 4.17 GW | OpenAI (primary) + Copilot + Azure customers SpaceXAI (xAI + SpaceX) | 1.61 GW | 2.14 GW | Grok + renting to others OpenAI | ~1.9 GW operating, 9-10 GW planned | 10 GW+ Stargate | GPT / ChatGPT — owns almost no data centres itself Anthropic | ~0.65 GW leased sites + ~13 GW contracted | 13 GW+ | Claude — owns zero data centres, rents everything Total cloud capacity is bigger — AWS ∼6.2 GW, Azure ∼5.4 GW, Google ∼4.7 GW, Meta ∼3.1 GW — but that's all cloud, not just AI. The AI-only numbers above are the frontier campuses.

Key point: OpenAI and Anthropic are the biggest renters in the world, even though they are two of the biggest users. OpenAI has ∼1.9 GW operating but 30 GW contracted. Anthropic has 5 GW from AWS + 5 GW from Google + 3.5 GW from Broadcom in 2027 — all built by others.
Layer 2: Supply — who builds for whom
This is the web you asked for: Supplier / Landlord | Builds for / Rents to | How Amazon / AWS | Anthropic (primary), AWS customers | Project Rainier, New Carlisle, Indiana — 1.04 GW now, 1.93 GW planned, ~500k Trainium2 chips active, scaling to 1M+. Amazon builds, Anthropic rents. Amazon also builds its own 6.2 GW cloud. Microsoft / Azure | OpenAI (primary), Copilot customers | Fairwater, Wisconsin + Atlanta — 369 MW now, 2.35 GW planned, billed as "world's most powerful AI data centres." Microsoft builds, OpenAI rents, then Microsoft resells OpenAI via Copilot. Google / GCP | Anthropic, Meta, Google itself | Google builds its own TPU campuses (New Albany, Goodnight — 1.01 GW planned), but also rents out TPU capacity to Anthropic and Meta, and rents in GPU capacity from others (see below). Meta | Meta itself (mostly) | Prometheus, Ohio — 833 MW now, 1.42 GW planned, ~962k H100e, first phase complete, trained Muse Wonder. Hyperion, Louisiana — 0 MW now, 2.06 GW by Dec 2029, 5 GW by ~2032, $50B+. Meta is 80% owned by Blue Owl JV — Meta owns 20%, leases it back. Meta builds for itself, almost never for others. Oracle / OCI | OpenAI (Stargate), Google, Meta, Microsoft (formerly) | Abilene, Texas — Stargate flagship, 832 MW IT load, 455k GB200 GPUs, completed ahead of schedule Dec 2026. Oracle is the neutral landlord: it will build for anyone, even competitors. RPO $638bn, +$115bn YoY. GPU fleet 98% utilised. SpaceXAI (SpaceX + xAI) | Anthropic, Google, Reflection AI, + 1 unnamed, Grok itself | Colossus 1, Memphis — rented entirely to Anthropic for $1.25bn / month. Colossus 2 — 1.25 GW now, 1.78 GW by Mar 2027, largest AI campus in operation. Google rents ~110k Nvidia GPUs for $920m / month, Oct 2026 - Jun 2029, $30bn total. Reflection AI pays $150m / month. 4th customer pays $1.11bn / month from Dec 1. Total hosting: **$3.43bn / month, ~$41bn / year**. CoreWeave / Neoclouds | OpenAI, Microsoft, Meta | CoreWeave is the classic neocloud: borrows to buy Nvidia GPUs, rents them by the hour. >1 GW active power. No own models, no own cloud — just GPUs. Crusoe / Developers | OpenAI (Stargate), Oracle | Crusoe builds the shell in Abilene, Oracle fills it, OpenAI rents it. Developer ≠ landlord ≠ user.
So, to your specific question:
Does Google hire data centres from SpaceX and Oracle? Yes. Both. As of yesterday.

Google → SpaceX: $920m / month for ∼110k Nvidia GPUs at Colossus, Oct 2026 - Jun 2029. Musk said Nov 28 Google has "expressed interest" in more SpaceX capacity.
Google → Oracle: Announced Dec 14 on Oracle's Q2 call — Google will rent GPU clusters from OCI for Gemini demand, and deploy large-scale TPU clusters on OCI. So Google's own TPUs will run inside Oracle's data centres.
Why would Google, which builds TPUs, rent GPUs? Because Gemini demand spiked faster than Google could build. Oracle co-CEO Clay Magouyrk said it plainly: "You end up with more efficiency by sharing that kind of buffer than you would otherwise... execution is also not perfect, so outside capacity can fill gaps when a company's own sites come online late." Google is using Oracle + SpaceX as a buffer for peak, not as a replacement for self-build.

Does Meta hire from Oracle and Google? Yes.

Meta → Oracle: >100,000 GPUs for Muse agent, part of Oracle's $42bn in new Q2 contracts. Oracle's GPU fleet is 98% utilised, driven by Gemini + Muse.
Meta → Google + Oracle: Meta filed ∼$40bn in multi-year third-party cloud capacity arrangements in Oct 2025, plus ∼$24bn more in Apr 2026. Press reports put Google at >$10bn / 6 years, Oracle at ∼$20bn — but Meta never names vendors, so don't sum them. The filed $40bn includes those deals.
Meta → Itself: Prometheus + Hyperion are Meta's self-builds, $135-145bn capex in 2026 alone. But even Meta, with 2.9 GW of AI power, still rents $40bn from others because Hyperion won't be online until 2029-2032.

Does Meta hire from SpaceX? Not disclosed. SpaceX's 4th customer ($1.11bn / month) is unnamed — it could be Meta, but no source confirms it. Don't assume it.

Does SpaceX hire from anyone? No — SpaceX is now a net supplier. It merged with xAI in Feb 2026, so Grok now runs on SpaceX data centres, and SpaceX rents the excess to Anthropic and Google. In Q3, SpaceX's AI segment (Super Intelligence) made $7.56bn revenue, more than Starlink's $5.25bn. AI is now SpaceX's largest business.
The map, in one sentence per company
Amazon: Builds for Anthropic + AWS. Rents almost nothing. Self-sufficient.
Microsoft: Builds for OpenAI + Azure. Rents from CoreWeave as buffer. Self-sufficient, but OpenAI-dependent.
Google: Builds TPUs for itself + Anthropic + Meta. Rents GPUs from Oracle + SpaceX as buffer. The most balanced — both landlord and tenant.
Meta: Builds Prometheus + Hyperion for itself. Rents $40bn from Google + Oracle as buffer. The most self-build lab, but still needs buffer.
Oracle: Builds for everyone, owns no models. The neutral landlord — OpenAI, Google, Meta all pay it. That's why its RPO is $638bn.
SpaceXAI: Builds for Grok + rents to Anthropic + Google. The new landlord — went from rocket company to largest AI landlord in 18 months.
OpenAI: Builds nothing. Rents from Microsoft + Oracle + CoreWeave + Crusoe. The pure renter — 30 GW contracted, ∼1.9 GW operating.
Anthropic: Builds nothing. Rents from Amazon + Google + SpaceX + Broadcom. The pure renter — 13 GW contracted, owns zero data centres.
Why this web exists — and why it's fragile
Power is the bottleneck, not chips. You can order GPUs, you can't order a grid connection (7-year wait). So if Google's Wyoming site is late, it rents Oracle's Abilene site that is already energised. Buffer > ownership.
Everyone is both competitor and customer. Google competes with Oracle in cloud, but rents from Oracle for Gemini. Amazon competes with Anthropic's investors, but builds for Anthropic. That's why the numbers are so opaque — no one wants to admit dependence.
Off-balance-sheet risk: Oracle has $260bn of lease commitments not on its balance sheet, Meta has $279bn in unstarted leases, Google has $85.2bn. The web is financed by leases, RVGs, and JVs (Blue Owl owns 80% of Hyperion), not by cash on balance sheet. That's the quality risk we flagged with AVGO's RVGs — it's the whole system.

Want me to draw this as a clean one-page map — Demand on left, Suppliers on right, with the $ amounts on each arrow (e.g. Google → SpaceX $920m/mo, Anthropic → SpaceX $1.25bn/mo, Meta → Oracle 100k GPUs) — so you can see the web at a glance?

[10:12] You: yes

[10:12] Meta AI: Here it is — illustration, not to scale, but the arrows are the point: The arrows in the middle get messy because that's the reality — everyone is renting from everyone. Here's the clean read, top to bottom, so the map is usable:

Pure renters (own almost nothing)

OpenAI → Oracle (Stargate Abilene: 832 MW, 455k GB200s), Microsoft (Azure Fairwater), CoreWeave / Crusoe
Anthropic → Amazon (AWS: 5 GW, Rainier 1.04 GW), Google (5 GW TPU), SpaceX ($1.25bn/mo — all of Colossus 1)

Both landlord + tenant (the buffer)

Google → Oracle (GPU clusters for Gemini), SpaceX ($920m/mo, ∼110k GPUs)
Meta → Oracle (>100k GPUs for Muse), Google (∼$10bn / 6 yrs, part of $40bn buffer)

Mostly self-build

Amazon builds for Anthropic + AWS, Microsoft builds for OpenAI + Azure, Meta builds Prometheus (833 MW now) + Hyperion (5 GW by ∼2032, Blue Owl owns 80%)

Neutral landlords

Oracle: RPO $638bn, 98% GPU utilisation, builds for OpenAI + Google + Meta
SpaceXAI: Colossus 1 + 2, 1.25 GW now, $3.43bn/mo total hosting from Anthropic + Google + Reflection AI + 1 unnamed

Layer 3 — suppliers to everyone: Nvidia (GPUs) • Broadcom (Custom XPUs + Networking) • TSMC (Fabs) • Utilities (Entergy, AEP, Williams)

The takeaway for our quality lens: the hyperscalers (Google, Meta, Amazon, Microsoft) are self-funding this build with FCF. The pure renters (OpenAI, Anthropic) and the neutral landlords (Oracle, SpaceX, CoreWeave) are financing it with leases, RVGs, and debt. That's why AVGO + TSM sit in quality Tier 2 — they get paid by everyone in Layer 2, without carrying the lease risk in Layer 1.

Want me to do a second version that splits it into two maps — one for OpenAI/Anthropic only, one for Google/Meta only — so the arrows don't cross?

[10:46] You: this is good. but can you make a sankey diagram ?

[10:47] Meta AI: Here it is — cleaner Sankey, right side re-ordered so the ribbons don't tangle as much: Read it left to right:

Thickest ribbons = biggest rent flows

OpenAI → Oracle: Stargate Abilene, 832 MW
Anthropic → AWS: 5 GW, Rainier
Anthropic → Google: 5 GW TPU
Anthropic → SpaceX: $1.25bn/mo, all of Colossus 1
Google → SpaceX: $920m/mo
Meta → Oracle: >100k GPUs for Muse

The pattern the Sankey makes obvious:

Oracle is the only box that gets thick ribbons from everyone — OpenAI + Google + Meta. That's why it's the neutral landlord.
SpaceX gets thick ribbons from Anthropic + Google, even though it started as a rocket company.
Google + Meta appear on both sides — they are on the left as demand, and on the right as supply. That's the buffer model.
OpenAI + Anthropic appear only on the left. They own almost nothing, they rent everything.

That's the whole web in one picture: the labs that own nothing pay rent to the landlords that build everything, and the hyperscalers in the middle do both.

Want me to add the $ amounts as totals on the right — e.g. total rent collected per landlord per year — so you can compare Oracle vs SpaceX vs AWS at a glance?

[10:48] You: not the prettiest, but fine. can you then show me the similar flow of chips or hardware .. ? is intel anywhere in this game now .. ? include foundary as another layer ..

[10:48] Meta AI: Here it is — same Sankey style, but with Foundry as the middle layer: Again, not pretty, but the shape is the story: everything funnels through one box in the middle.
How to read it
1 — Design (left)

Nvidia: 78% of AI chips — Blackwell / Rubin
Broadcom: 11% — custom ASICs for Google (TPU), Meta (MTIA), OpenAI
Google: designs TPU, Broadcom / MediaTek help co-design it
AMD: 2% — MI355X / MI450
Amazon / Meta / Microsoft: Trainium / MTIA / Maia — all custom, all via Broadcom / Marvell
Intel: ∼1% — Gaudi 3, now pivoting to Crescent Island for inference
Marvell / MediaTek: custom I/O, inference TPU 8t

2 — Foundry (middle) — the bottleneck

TSMC: 74% share, $46.7bn Q3, 90%+ of leading-edge — everyone above goes through TSMC
Samsung: 5.4%, $3.43bn — HBM4 + 4nm base dies
Intel Foundry: $411m external revenue Q3, -$1.85bn loss — not a real foundry yet for outsiders
SMIC / UMC / GF: 5.1% / 3.7% / mature — not leading edge

3 — Who gets it (right)

Hyperscaler data centres (Google / Meta / AWS / Azure / Oracle / SpaceX)
OpenAI / Anthropic — rent, own no fabs, own no chips
Enterprise / on-device
Intel Internal — Panther Lake CPUs on 18A

The real bottleneck isn't even in the Sankey: it's TSMC CoWoS packaging, 52-78 week wait, and HBM memory from SK Hynix / Samsung / Micron. Nvidia controls ∼60% of CoWoS allocation, Broadcom ∼20%, AMD ∼11%. Everyone queues at the same TSMC line.
Is Intel anywhere in this game now? Short answer: Almost nowhere in AI, and barely in Foundry — but it's not dead.
As a chip designer: No

Gaudi 3: ∼1% AI chip share in 2026, effectively discontinued as a training chip. The irony: Gaudi was made at TSMC 5nm, not at Intel.
Intel's data centre revenue is still mostly Xeon CPUs, not accelerators. CPUs matter for agentic / inference, but they're not the AI bottleneck.
New bet: Crescent Island GPU for inference, sampling now. Unproven.

As a foundry: Not yet, but first signs

Q3 2026: $411m external foundry revenue, -$1.85bn operating loss. For context, TSMC did $46.7bn in the same quarter. Intel Foundry is <1% of TSMC.
18A is real technically: First GAA + PowerVia at scale, Panther Lake CPUs shipping from Fab 52, Arizona, yields 55-75% and improving. That's a genuine achievement — first leading-edge node made in the US.
Commercially, it failed in 2025-26: Broadcom tested 18A and cancelled on yields. Nvidia took a $5bn investment in Intel in Sept 2026 but halted 18A testing for AI accelerators. No anchor customer for 14A.
Nov 18, 2026: Intel announced it signed its first external 18A-P customer (unnamed, rumoured to be a large hyperscaler / Broadcom / Apple / Microsoft — Intel won't confirm). That's the first real proof point, but revenue is at least a year away.
US Government is now a top shareholder (∼10% via CHIPS Act conversion), and CEO Lip-Bu Tan said: no more building capacity before customers commit. Ohio megafab delayed to 2030.

What Intel is in this game:

A US geopolitical hedge — the only US company that could become a second source to TSMC. That's why Nvidia invested $5bn and why the US government owns a stake. It's an option, not a business yet.
A CPU supplier — Xeon still runs most servers, even if GPUs do the AI math.
A packaging / advanced substrate player — Intel's Foveros packaging is credible, even if its foundry isn't.

On our quality lens, Intel fails all 5 tests right now: FCF negative in Foundry, no pricing power (customers walk away), no workflow moat, levered balance sheet with government ownership, governance in transition. It's a speculative turnaround option, not quality.

The clean takeaway for the two Sankeys together:

Data centre Sankey: Oracle + SpaceX collect rent from everyone.
Chip Sankey: TSMC collects rent from everyone.
Intel collects rent from almost no one — except itself, for its own CPUs.

If Intel's 18A-P customer turns out to be Broadcom or Google, and 14A gets an anchor in 2027, that changes. Until then, Intel is the insurance policy in the chip flow, not a participant.

Want me to add a 4th layer to this chip Sankey — Memory (HBM) — because that's actually the second bottleneck after CoWoS, and it's where Samsung does matter?
