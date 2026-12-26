# Winter Coat Allocation Lab

If a charity had 1,000 donated children's winter coats and 1,500 requests, how could it use the stock efficiently without sacrificing geographic fairness?

![Winter coat allocation simulation: matches and minimum area coverage](winter_coat_allocation.svg)

## Result (illustrative simulation)

| One-batch policy | Matched coats | Requests fulfilled | Lowest local fulfilment |
|---|---:|---:|---:|
| Equal split | 856 | 57.1% | 30.9% |
| Needs-proportional | 906 | 60.4% | 48.5% |
| Size- and capacity-aware allocation | 1,000 | 66.7% | 48.5% |
| Balanced allocation + targeted capacity | 1,000 | 66.7% | 60.0% |

The last policy requires 33 additional hypothetical handling slots across four areas (6, 7, 12 and 8). It does not require additional coats, because the original stock is already fully matched. A 60% minimum is a chosen illustrative service target. The lower bound on additional capacity (sum of each area's shortfall relative to the target) is sufficient in this scenario, as verified by re-optimising.

## Real public data and synthetic inputs

- [DWP, Children in Low Income Families, FYE 2025](https://www.gov.uk/government/statistics/children-in-low-income-families-local-area-statistics-2022-to-2025), Table 2, relative under-16 low income after housing costs, London local authorities, 26 March 2026 release. The 33 local-authority rows sum to 522,201; the separate published London regional estimate is 522,210. Use the local rows for the allocation weights. Code keys are unique. Source counts are not requests for coats.
- 1,500 **synthetic** requests apportioned by DWP counts (largest remainder); 32 authorities have a nonzero simulated request count. No personal records.
- Three illustrative age/size classes: 0–4, 5–9 and 10–15, not actual garment sizes. Requests split with seeded Dirichlet variation. Donation inventory 470, 330 and 200 coats. Handling caps drawn from 30–80 coats per local authority; not real charity capacities.
- [Wrap Up London](https://www.handsonlondon.org.uk/wrap-uplondon) demonstrates that collection, sorting and redistribution through local partners already exist. [reCirculate London](https://www.recirculatelondon.com/referrals) requests clothing sizes and says donated sizes cannot be guaranteed. Neither is a partner or data provider in this project.

## Method

Compare two transparent, one-pass fixed-dispatch baselines: split each size class equally by area with simulated demand, or proportionally to simulated request volume. Count only size-matched requests that fit receiving capacity; any leftover coats remain unmatched within this batch. These baselines do not represent actual charity methods.

A mixed-integer linear programme allocates coats by area and size. Constraints: nonnegative integers, requests by size, available stock by size, and receiving capacity for each area. Stage 1 maximises matched coats. Stage 2 fixes the total and maximises the minimum fraction of simulated requests fulfilled across active authorities. Stage 3 keeps both targets and minimises total absolute deviation from the overall coverage share.

Stress tests include 30% lower receiving capacity, different donation mix and 2,000 requests. Under 30% lower capacity the model still matches 1,000 but the lowest area's fulfilment falls to 33%, illustrating throughput is not equity. Real deployment would need current referral/size counts, garment quality, partner capacity, costs, access and validation. Neither the matched figures nor the four bottleneck locations are real outcomes.

## Reproduce
Python 3.12, NumPy, pandas, SciPy, matplotlib.
- `python extract.py` (optional; reconstructs the included DWP CSV from the official ODS).
- `python allocate.py` (optimisation, checks, CSV and JSON).
- `python visual.py` (LinkedIn-sized chart).
- `python test_allocation.py` (independent sanity checks).

This independent scenario is motivated by a previous university redistribution brief; it does not claim affiliation with any charitable organisation or implement an actual distribution.
