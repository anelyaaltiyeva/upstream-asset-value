# Where the Value Hides in an Oil Field
### An asset manager's value diagnostic, built as an open model

**Author:** Anelya Altiyeva · MBA candidate, Golden Gate University · Founder, Bizarretti  
**Use case:** Asset-management lecture → open valuation model → Kemper County post-mortem (PM 340, Prof. Ronald Gerola, Golden Gate University)  
**Type:** Illustrative analysis with an open-source model. All field data is synthetic; see [Limitations](#limitations).

---

## Executive summary

An offshore field is worth very little the day it is sanctioned, and most of that value depends on a few levers. I built an open cash-flow model of a typical mid-size offshore oil field (160 MMbbl, 40 kbd, $2.0B development) and ran the diagnostic an incoming asset manager should run in their first weeks. These are the five findings:

1. **The margin is thin, so every lever is leveraged.** Over its life the field earns **$10.2B** of revenue but keeps only **$2.4B** of free cash flow, because costs and tax take **76%**. At a 10% discount rate the NPV is just **$363M**, with an IRR of **13.8%** and capital efficiency (PVPI) of **0.22**.
2. **A 5% move is never 5%.** A 5% higher oil price raises NPV by **35%**. A 5% CAPEX saving adds **17%**. A 5% longer plateau adds only **4%**, and a 5% cut in abandonment cost adds **0.5%**. Management attention should follow the same order.
3. **Schedule hurts more than cost.** First oil one year late cuts NPV by **50%**. Add the 10% CAPEX overrun that usually comes with a delay and **86% of the value is gone**.
4. **The "uptime paradox" is a question of denominator.** Raising production efficiency from 85% to 90% recovers almost no extra oil (145.1 vs 145.2 MMbbl). The gain, **+$68M**, is only **1.7% of PV revenue**, but it is **23% of NPV**. Both numbers are right. Which one you show a board changes the decision.
5. **Three projects stand out among ten.** An opportunity hopper scored on NPV and doability puts a topsides debottleneck, a vessel and logistics re-tender, and an infill well in the "do now" corner, worth about **$140M** of NPV between them. Full-field polymer EOR and power from shore destroy value at $70 oil unless carbon is priced.

**So what:** In the first 90 days, an asset manager should value the asset properly, run 5% sensitivities, defend the schedule, and build an opportunity hopper. Operations should be left to the operations manager.

---

## Exhibit 1: Free cash flow is a big number minus another big number

![Value waterfall](charts/01_value_waterfall.png)

Revenue of $10.2B shrinks to $2.4B of free cash flow after CAPEX ($2.0B), OPEX ($3.7B), abandonment ($0.45B) and tax ($1.6B). When free cash flow is a small difference between two large numbers, a small percentage change on either side moves the result a lot. This one structural fact explains every finding that follows.

## Exhibit 2: Six life stages, six different jobs

![Lifecycle phases](charts/02_lifecycle_phases.png)

| Phase | Years | What the asset manager should focus on |
|---|---|---|
| Pre-production | 0–3 | Schedule and CAPEX discipline, stage gates, reserves range (P90/P50/P10) |
| Ramp-up | 4 | Getting wells and topsides to capacity fast, early surveillance |
| Plateau | 5–10 | Uptime, debottlenecking, infill targets, where losses come from |
| Early decline | 11–15 | Infill wells and tie-backs to fill spare capacity |
| Late decline | 16–20 | OPEX per barrel, late-life uplift, cessation-of-production timing |
| Abandonment | 21–22 | Decommissioning cost, campaign scheduling, liability |

## Exhibit 3: The "Toucan" plot

![Toucan plot](charts/03_toucan_plot.png)

Point-forward NPV per barrel of remaining reserves starts at **$2.5/bbl at sanction**, rises to **$21/bbl in year 5** once CAPEX is sunk, then declines. Two governance points follow from this:

- **Sanction makes value look better.** Point-forward NPV goes from **$363M at sanction to $2.9B at first oil**, without a single extra barrel. Spent capital simply drops out of the calculation. Boards should also track full-cycle economics, or a project that has gone badly can still look excellent.
- **Negative NPV does not mean shut the field.** From year 17, point-forward NPV is negative because abandonment costs are coming. Yet the field still earns cash each year until year 20. Producing while cash-positive is rational. The decision to make here is the timing of cessation and decommissioning.

## Exhibit 4: 5% sensitivities (the tornado)

![Tornado](charts/04_tornado_sensitivities.png)

| Favourable 5% move | Δ NPV10 | Δ % |
|---|---|---|
| Oil price +5% | +$127M | +35% |
| CAPEX −5% | +$63M | +17% |
| Production efficiency +5% (relative) | +$59M | +16% |
| Reserves +5% | +$48M | +13% |
| OPEX −5% | +$44M | +12% |
| Plateau 5% longer | +$13M | +4% |
| ABEX −5% | +$2M | +0.5% |

Price is outside the asset manager's control, so it is best hedged or simply understood. Among the levers the asset manager does control, **CAPEX and uptime matter most**. A **longer plateau with the same reserves adds little**, because it moves volume around in time without adding any.

## Exhibit 5: Schedule kills value faster than cost

![Schedule risk](charts/05_schedule_risk.png)

A one-year delay to first oil cuts NPV10 from $363M to **$180M (−50%)**. A delay plus a 10% CAPEX overrun leaves **$51M (−86%)**. After sanction, cost and schedule are the only levers left. Most teams track cost closely and schedule loosely, and this chart shows why that is the wrong way round. The same pattern explains real megaproject failures such as Mississippi Power's Kemper plant, where a compressed, deadline-driven schedule preceded growth in the total cost estimate from $2.97B (2010) to $7.38B (2017).

## Exhibit 6: The uptime paradox

![Uptime paradox](charts/06_uptime_paradox.png)

Better uptime does not create barrels. It brings them forward. Going from 85% to 90% efficiency adds **+$68M**: **1.7% of PV revenue** but **23% of NPV10**. Both numbers are correct. A rule of thumb that "acceleration is worth little" is true relative to revenue, but on a thin-margin asset the same dollars are a large share of NPV. When you take a case to management, say which denominator you used.

## Exhibit 7: The opportunity hopper

![Opportunity hopper](charts/07_opportunity_hopper.png)

| Opportunity | Category | Δ NPV10 | Doability (1–5) | PVPI | Call |
|---|---|---|---|---|---|
| Topsides debottleneck (+10% capacity) | Facilities | +$57M | 3.4 | 0.7 | **Do now** |
| Vessel & logistics re-tender | Commercial | +$52M | 4.0 | 17.5 | **Do now** |
| Nearby discovery tie-back | Subsurface | +$50M | 2.6 | 0.3 | Mature: reduce cost and risk first |
| Infill well | Subsurface | +$33M | 4.2 | 0.8 | **Do now** |
| Uptime programme 90→93% | Operations | +$22M | 4.5 | 3.7 | Quick win |
| Chemical & water-handling optimisation | Operations | +$20M | 4.7 | 8.3 | Quick win |
| Late-life gas lift | Subsurface | +$13M | 3.8 | 0.7 | Plan for year 12 |
| Campaign decommissioning (ABEX −15%) | Decommissioning | +$5M | 3.6 | n/a | Low value today, rises later |
| Polymer EOR, full field | Subsurface | −$33M | 1.4 | −0.2 | Drop at $70 |
| Power from shore | Facilities | −$49M | 1.8 | −0.3 | Value-negative without a carbon price |

NPVs come from the model. Doability scores are my own judgement. Opportunities are valued one at a time against the base case, so their NPVs should not be added together. The commercial re-tender shows how much value can sit outside engineering: it has the highest capital efficiency on the list.

---

## Case study: Kemper County, the model's lessons in real life

The model shows *why* thin-margin energy projects lose value. Mississippi Power's Kemper County plant shows the same thing happening to a real project whose total cost estimate reached $7.38B. This repo began as my post-mortem of Kemper for PM 340, Introduction to Project Management, taught by Professor Ronald Gerola at Golden Gate University. This section joins the two into one line of reasoning.

![Kemper map](charts/08_kemper_map.png)

![Kemper cost and schedule](charts/09_kemper_cost_schedule.png)

| Principle (asset-management lecture) | Evidence (this model) | Reality (Kemper County) |
|---|---|---|
| Free cash flow is a big number minus a big number | CAPEX −5% → NPV +17% (Ex. 4) | Cost cap agreed with only 10–15% of engineering done; the total project estimate rose from $2.97B (2010) to $7.38B (2017), and the plant under the cost cap from $2.40B to $5.95B |
| "Schedule kills you" | First oil 1 year late → NPV −50%; plus a 10% overrun → −86% (Ex. 5) | Schedule compressed to meet a ~$133M tax-credit deadline; the target date moved five times before the coal side was suspended in June 2017 |
| Use stage gates, even for small projects | Hard, first-of-a-kind projects belong in "mature or reshape" (Ex. 7) | The TRIG gasifier went from a ~6–7 MW test unit to a 524 MW plant (syngas-only; 582 MW peak with natural-gas duct firing) with no intermediate step |
| NPV is point-forward, so check full-cycle | After sanction, point-forward NPV looks 8× better (Ex. 3) | Billions were sunk before the problems were faced; Mississippi Power recorded $6.0B of cumulative pre-tax charges through September 2017 |

**Read this correctly:** the middle column comes from a synthetic offshore oil field. It illustrates the mechanism; it is not an estimate of Kemper's value, which as a regulated coal plant had different revenues, financing and economics.

**Takeaway:** each of Kemper's failures maps to a lever the model ranks as decisive: CAPEX certainty, schedule, and stage-gated scale-up. A 5% sensitivity and a stage-gate review at the 10–15% engineering point would have flagged the risk years before the write-off.

Kemper sources: Southern Company / Mississippi Power Form 10-Q filings (2014–2017, SEC EDGAR); DOE/NETL project fact sheet; NRDC summary of the Mississippi PSC Prudency Evaluation Report (2017); Utility Dive (2017); E&E News (2013, 2015); POWER Magazine (2017); MIT CCS project database; Industrial Info Resources (2017); Weather.com/AP (2017); U.S. Department of Energy project page.

---

## Recommendations: the first 90 days of an asset manager

| Days | Action | Why (exhibit) |
|---|---|---|
| 0–30 | Agree the value metrics with the CEO/CFO: NPV, PVPI, in-year cash, and full-cycle as a check | Ex. 3, 6 |
| 0–30 | Rebuild the economics and run 5% sensitivities on every key input | Ex. 1, 4 |
| 30–60 | Split the asset into life stages; set one priority per stage | Ex. 2 |
| 30–60 | Hold a brainstorm for the opportunity hopper (about 20 ideas), estimate NPV and doability for each, and take the top-right ones into the strategic plan | Ex. 7 |
| 60–90 | Put schedule on the same dashboard as cost for every project; scale a stage-gate process down to projects of $0.25–5M | Ex. 5 |
| Ongoing | Spend time on "important, not urgent" work; delegate day-to-day operations; watch for weak signals (losses, water cut, process-safety indicators) | Ex. 4, 6 |

---

## Methodology

- **Model:** annual, real-terms (2026 $) discounted cash flow from sanction (year 0), mid-year discounting at 10%.
- **Production:** half-year ramp-up, plateau at capacity × efficiency, then exponential decline in proportion to remaining reserves. Lower uptime defers barrels and does not destroy them. Production stops in the last year with positive operating cash flow.
- **Fiscal:** a simplified ring-fenced 40% profit tax. CAPEX and ABEX are deducted when spent, losses are carried forward, and abandonment losses are relieved at the end.
- **Metrics:** NPV10, NPV0, IRR, PVPI (NPV ÷ PV of CAPEX), point-forward NPV, and the Toucan (point-forward NPV ÷ remaining reserves).
- **Sensitivities:** one at a time, a favourable 5% move with everything else held equal.

| Key input (base case) | Value |
|---|---|
| Reserves (P50) | 160 MMbbl (145 MMbbl produced before the economic cut-off) |
| Peak rate / production efficiency | 40 kbd / 90% |
| First oil | Year 4 after sanction |
| Development CAPEX | $2.0B, phased 15/30/35/20% |
| OPEX | $140M/yr fixed + $9/bbl |
| Abandonment | $450M over 2 years |
| Oil price | $70/bbl flat, real |
| Tax / discount rate | 40% / 10% |

## Limitations

- **The field is synthetic.** The inputs are realistic in scale but describe no real asset, so the results show *how the analysis works* and are not a valuation.
- Flat price, no inflation or royalty, and a simplified fiscal regime. A production-sharing contract or a real tax regime will change the results, so rerun the analysis for each asset.
- Sensitivities are one at a time. A full study would add probabilistic (P90/P50/P10) ranges and decision analysis.
- Doability scores are subjective.
- This is not investment advice.

## Run it yourself

```bash
pip install -r requirements.txt
python model/make_charts.py     # rebuilds /charts and /outputs/results.json
python model/field_model.py     # prints the headline metrics
python model/kemper_charts.py    # rebuilds the Kemper map and cost/schedule exhibit
```

Change any input in `FieldInputs` in `model/field_model.py` to test your own asset or fiscal assumptions.

## Credits

The Kemper post-mortem was my research assignment for **PM 340, Introduction to Project Management (Professor Ronald Gerola, Golden Gate University)**. Its project-management frameworks (triple constraint, risk responses, stage gates, lessons learned) come from that course and Schwalbe's *An Introduction to Project Management*, 8th ed.

The analytical framework draws on a webinar on asset management fundamentals given by **Joel Turnbull (Rockflow)** in December 2026, and on his book *Asset Management in the Oil and Gas Industry: How to Maximize Value from the Asset*. The ideas taken from them are the leader/manager split, value metrics beyond NPV, the Toucan plot, 5% sensitivities, life-stage strategy, the opportunity hopper, schedule discipline and stage gates. The model, numbers, charts and the "uptime paradox" analysis are my own. Any errors are mine.

Kemper facts are from public reporting (listed in the case study). The map uses the public US-states GeoJSON from the PublicaMundi MappingAPI repository (`data/us-states.json`); the map locations are approximate. No third-party photos are included.

## License

MIT. Use it, fork it, improve it.
