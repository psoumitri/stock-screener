# Event Opportunities — Backtest Report

**Date:** 2 December 2026
**Purpose:** Test the proposed event-opportunities framework against the two examples Soumitri named — Bloom Energy (BE) and Cerebras (CBRS). Three questions: would it have flagged BE at the Oracle deal, would it have flagged CBRS pre-IPO, and would it have caught the CBRS fade?
**Verdict in one line:** Yes to all three — but the framework flags the *company*, not the entry, and two of its rules only work because of choices that are fitted on just these two examples. More backtest names needed before trusting it live.

---

## The framework (v1, as refined by this backtest)

Five factors, scored 0–2 each, total /10. A name also carries a one-line kill switch and a stage.

| Factor | 2 | 1 | 0 |
|---|---|---|---|
| 1. Innovation substance | Solves a real, named bottleneck with a differentiated product | Real product, bottleneck less clear | Me-too / narrative only |
| 2. Validation | Named credible customer/partner with a large, committed order | Named customer, small or uncommitted | No named validator |
| 3. Market structure | Small/mid cap, tight float or high short interest — recognition can move it | Mid cap, normal float | Large cap / crowded |
| 4. Takeover plausibility | Strategic fit + cash-rich acquirers + a recent precedent deal | Fit plausible, no precedent | No plausible acquirer |
| 5. Valuation headroom (growth-adjusted) | Cheap on P/S ÷ revenue growth (or forward P/E vs earnings growth) | Fair on a growth-adjusted basis | Expensive even after growth |

**Tiers:** 5 = Watch (emerging). 6–7 = Event candidate. 8+ = high conviction.
**Stages:** emerging → recognised → surging → crowded / fading.
**Price-health rule:** a flagged name down >30% from its flag price, or (for IPOs) below its IPO price within 60 days, is downgraded to "fading" pending new validation. Downgrade, don't delete.
**IPO rule:** if a new listing opens >50% above its IPO price, it is watch-only. Don't chase the open.

Two refinements came out of this backtest (see Findings): the two-tier threshold (≥5 watch / ≥7 candidate) and scoring valuation on a growth-adjusted basis rather than absolute multiples.

---

## Test 1 — Bloom Energy at the AEP deal (November 2025)

**The event.** Bloom signed a supply agreement with American Electric Power for up to 1 GW of solid-oxide fuel cells (initial 100 MW) to power AI data centres. Price action: 13 Nov 2025 close $103.55 on 28.9m shares vs a ~14.3m daily average (2.0x volume); 14 Nov $111.89 (+8.0%) on 23.9m shares.

**Score at the time**

| Factor | Score | Reason |
|---|---|---|
| Substance | 2 | Fuel cells solve the binding bottleneck: grid-connection delays. Dispatchable onsite power, faster than waiting years for interconnection. |
| Validation | 1 | AEP is a major utility and the deal is commercial (not an MoU), but only 100 MW initial against a 1 GW option. |
| Market structure | 1 | ~$24bn market cap at ~$104 (mid cap). Float normal. |
| Takeover | 1 | Energy majors / hyperscalers plausible acquirers; no precedent deal yet. |
| Valuation (growth-adj.) | 1 | P/S ~13–16x on ~$1.5–1.9bn TTM revenue looks expensive absolutely, but revenue was accelerating hard (Q3 2025 $0.52bn → Q4 $0.78bn). Growth-adjusted, fair. |
| **Total** | **6/10** | **Event candidate** |

**What happened next.** The deal was expanded in January 2026 to ~$2.65bn with a 20-year offtake (shares +13% after hours, +8.3% intraday); price reached $145–150 by mid-January, $156 on 2 Feb, $166 on 2 Mar. Oracle then committed to up to 2.8 GW on 13 Apr 2026 (first direct hyperscaler deal; 1.2 GW contracted), shares +6% that day and +24% on 14 Apr to $219.03 on 25.0m shares (2.6x average volume). AEP later committed ~$4bn to a 702 MW Cheyenne facility with the output pre-sold to Google on a 20-year PPA. The SpaceX Starbase permit filing (4.3 GW) on 1 Dec 2026 took the stock to $227.22; the 52-week high is $351.28.

**Re-score at the Oracle deal (14 Apr 2026):** substance 2, validation 2 (named hyperscaler, gigawatt-scale, contracted), structure 1, takeover 1, valuation 1 (P/S ~17x, growth-adjusted fair) = **7/10, event candidate**, flagged at $167–219.

**Outcome vs the framework.** Flagging BE in November 2025 at ~$104 captures the whole move to $227 today (+118%), with a round trip through $351 (+238%). Flagging only at Oracle captures $219 → $227 (+4%) today, +60% at the high. The November flag is the valuable one; the April flag is late and volatile.

**Honest caveat.** On the *original* unrefined valuation factor (absolute multiples), BE scores 0 in November 2025 and totals 5/10 — below the candidate threshold. It is the growth adjustment that gets it over the line. That adjustment is principled (PEG logic), but it is also fitted on this one example. See Findings.

---

## Test 2 — Cerebras pre-IPO (April–May 2026)

**The signals available before the IPO.** S-1 first filed Sept 2024, shelved over CFIUS scrutiny of the G42 investment, refiled April/May 2026 (S-1/A 4 May 2026). Series H Feb 2026 at ~$23bn private valuation. 2025 revenue $510m, +76% YoY, swung to $237.8m net income from a $481.6m loss. Customers: OpenAI, G42, Mohamed bin Zayed University of AI, AWS; multi-year deals with OpenAI and AWS signed in 2026; $24.6bn remaining performance obligations at Dec 2025. Direct precedent: Nvidia acquired Groq for $20bn in Dec 2025.

**Score pre-IPO**

| Factor | Score | Reason |
|---|---|---|
| Substance | 2 | Wafer-scale engine, purpose-built for AI inference — the bottleneck as models shift from training to answering prompts. |
| Validation | 2 | OpenAI (multi-billion commitments) + AWS, named and contracted. |
| Market structure | 1 | Tiny float (30m shares offered), 20x oversubscribed — explosive, but starting valuation huge. |
| Takeover | 2 | Groq/Nvidia $20bn five months earlier is a direct precedent; inference silicon is acquirable. |
| Valuation (growth-adj.) | 0 | ~$56bn fully diluted on $510m revenue = ~110x sales; even divided by 76% growth that is ~1.45x — expensive. |
| **Total** | **7/10** | **Event candidate (IPO watch)** |

**Kill switch written at flag time:** customer concentration (G42 was ~all revenue in 2024; OpenAI concentration now) and valuation (110x sales leaves no room for disappointment).

**What happened.** Priced $185 on 13 May (range raised twice, $115–125 → $150–160), opened $350–385, closed day one $311.07 (+68%), $5.55bn raised. Day two closed $279.72 (-10%). By 25 June it closed $168.52 — below the IPO price and -46% from the day-one close. It recovered to $221 by 30 June, then drifted to $116.77 on 1 Dec 2026 (-62.5% from the day-one close), market cap $28.4bn, revenue growth still 55.3%, forward P/E 62.8x.

**Outcome vs the framework.** The IPO watch flags the company correctly. But the IPO rule does the real work: it opened +89% above its IPO price, so the framework says watch-only, don't chase. Anyone who chased the open is down 62% by December. The framework's value here is negative — it keeps you out, rather than getting you in.

---

## Test 3 — Would it have caught the Cerebras fade?

**June 2026 check.** By 25 June: -46% from the day-one close, below the IPO price. The price-health rule triggers (down >30% from flag; below IPO price within 60 days) → downgraded to "fading", thesis under review. It then bounced to $221 by 30 June — so the downgrade whipsaws; the rule says downgrade, don't delete, and re-test on new validation.

**Honest finding.** The fundamental score alone would *not* have caught the fade: the deals were intact, revenue was still growing 55%, and the score stays ~6–7. What catches it is the price rule plus the kill switch written at flag time (concentration + valuation), both of which were visible *before* the IPO. The fade was a price and positioning event, not a thesis event — and by December the market had halved the company anyway.

---

## Findings (what the backtest actually teaches)

1. **It flags both names at the right moments.** BE at the first validation event (Nov 2025), CBRS on the IPO watch. Pass.
2. **It catches the fade — but only via the price-health rule**, not the fundamental score. The score is a thesis tool; the price rule is the risk tool. Both are needed.
3. **The threshold and the growth adjustment are doing real work.** With absolute valuation (no growth adjustment), BE scores 5/10 in November — Watch only — and only becomes a candidate (6/10) at the Oracle deal in April. The growth adjustment is what promotes it to candidate in November. That is a better framework — but it is fitted on two examples. Before going live, run it against 3–4 more historical cases, including at least one that fizzled (false-positive check) and one takeover that happened without a prior flag.
4. **The framework flags the company, not the entry.** BE at $219 in April and CBRS at the $350 open are both "flagged" names where the entry determines the outcome. The IPO rule and the "don't chase a +20% spike day" discipline matter as much as the score.
5. **Incremental memory is what makes the SpaceX event useful.** BE was already flagged; the 1 Dec permit filing is an escalation (recognised → surging), not a new idea — and the framework notes the permit is not a signed contract, and at 42x forward earnings the name is crowded, not a fresh buy.

---

## GitHub size limits (verified against GitHub docs, Dec 2026)

- Recommended: repository ideally under 1 GB, strongly under 5 GB; on-disk `.git` recommended ≤ 10 GB.
- Hard blocks: any single file over 100 MB is refused (warning over 50 MB); any single push over 2 GB is rejected.
- Our volume: one daily markdown report (~10–15 KB) + one state JSON (~5 KB) ≈ 20 KB/day ≈ 7 MB/year. The repo today is under 1 MB of code. At this rate we reach 1 GB in roughly 140 years. **No size concern.**
- One real constraint: no more than 3,000 entries in a single directory — so reports must be sharded by year (`reports/2026/`, `reports/2027/`), which also keeps each folder readable. Push rate (recommended ≤ 6 pushes/minute) is irrelevant at 1–2 pushes a day.

---

## Data sources for this report

- BE / CBRS price, volume, financials: Yahoo Finance (yfinance), closes as of 1 Dec 2026 unless stated.
- BE–AEP agreement, $2.65bn expansion, Oracle 2.8 GW deal, SpaceX 4.3 GW permit: Reuters, TheStreet, TipRanks, Finviz, Ainvest, Data Center Dynamics (Nov 2025 – Dec 2026).
- Cerebras IPO, S-1, financials, Groq acquisition: TechCrunch, Nasdaq, HPCwire, MicroVentures, SEC S-1/A (May 2026), Hashrate Index.
- GitHub limits: GitHub Docs, "Repository limits" and "About large files on GitHub".
