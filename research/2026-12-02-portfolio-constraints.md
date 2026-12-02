# China weekly portfolio size and shorting audit

2 December 2026 · ProxyInvest release 491d079 · 465 logged fits and sensitivity checks

The primary target was USD/CNY at 15:00 Beijing on the same 253 weeks as the live research model. AUD/CNY used the same 242 matched New York noon weeks as its released fit and served as a second target. Each portfolio uses a single full-history fit. The starting pool includes all 4,273 eligible A-shares plus the eight release funds. ETF hedge experiments also use adjusted histories for China index ETFs 510300 and 510500.

## USD/CNY results

| Portfolio | Positions | Actual short exposure | Correlation | Annualized tracking RMSE | FX beta | Annualized one-way turnover |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| E Fund 007360 standalone | 1 | 0% | +0.446 | 4.03% | 0.39 | 0% |
| Current broad long-only | 19 | 0% | +0.497 | 3.54% | 0.26 | 9.60% |
| Best two-fund long-only | 2 | 0% | +0.457 | 3.62% | 0.23 | 4.68% |
| Three-position long-only | 3 | 0% | +0.471 | 3.59% | 0.24 | 6.01% |
| Four-position long-only | 4 | 0% | +0.482 | 3.56% | 0.25 | 7.14% |
| Five-position long-only | 5 | 0% | +0.485 | 3.56% | 0.25 | 7.63% |
| Five positions with shorting restricted to local index ETFs | 5 | 6.32% | +0.558 | 3.39% | 0.35 | 12.90% |
| Five positions with broader short candidates | 5 | 5.00% | +0.612 | 3.22% | 0.41 | 13.39% |
| Broad long-short with 5% short budget | 86 | 5% | +0.738 | 2.81% | | 23.26% |
| Broad long-short with 10% short budget | 131 | 10% | +0.860 | 2.22% | 0.58 | 37.83% |
| Broad long-short with 20% short budget | 240 | 20% | +0.961 | 1.25% | | 66.63% |

The five-position long-only mix achieved 0.6% higher RMSE and 0.012 less correlation than the current model. It held roughly 50.55% in 511010, 47.43% in 007360 and 2.02% across three A-shares. Round-number allocations of 50.5%, 47.5%, 1%, 0.5% and 0.5% gave +0.485 and 3.56%. Board lots and actual minimum order sizes still matter.

The compact index-hedged fit shorts 6.32% in CSI 300 ETF 510300, with 106.32% long exposure and about 112.64% gross. It improved correlation by 0.062 and lowered RMSE by 4.1% versus the current model. The broader five-position signed fit used two stock shorts; their borrow availability was not verified. The conditional four-week block-resampling intervals for correlation improvement were +0.013 to +0.124 for the index-hedged basket and +0.049 to +0.197 for the broader short basket at a 5% budget. The full-history holdings and benchmark are fixed across resamples. These intervals indicate sensitivity within the sample.

## Hypotheses and decisions

- **Shorting expands the feasible set.** Preserve the release's uncentered diagonal-shrinkage loss and change the weight constraint to net 100% with an upper bound on total short exposure. Gross equals 100% plus twice actual shorts. The large signed results show the historical tracking ceiling under hypothetical financing and borrow. Searching more than 4,000 instruments across 253 weeks makes the 86–240 position fits particularly exposed to in-sample selection. A 30% unrestricted exploratory fit was stopped due to solve time after the 20% case established the ceiling pattern.
- **A small basket can be chosen from the full universe.** I compared cutting and renormalizing the existing weights, refitting those names, forward addition, backward deletion, and exhaustive combinations within the eight funds. The broad sparse searches are heuristics, and each restricted solution keeps the original shrinkage penalty. Forward and backward search agreed on the USD four- and five-position solutions. A 0.5% filter on the original portfolio followed by refitting yielded five holdings and +0.484 / 3.56%. A 1% filter reduced it to three and +0.457 / 3.62%.
- **Choose concentration and ticket constraints during asset selection.** Simply capping weights on an unrestricted shortlist can force too much exposure into names that were chosen as small positions. When selection enforced a 1% position minimum and a 40% concentration cap, the five-name USD solution achieved +0.477 / 3.58%. This reduces reliance on any one fund at a small historical tracking penalty. The corresponding 35% cap gave +0.467 / 3.60%.
- **A fixed basket limit does not transfer across targets.** AUD went from +0.588 / 6.43% with 58 holdings to +0.474 / 6.95% with five and +0.527 / 6.73% with eight. A 0.5% minimum filter and refit gave +0.575 / 6.48% with 22 holdings. AUD's discards were materially more expensive in tracking terms than USD's. The compact AUD fund-heavy signed model gave approximately zero correlation.
- **Reducing rebalancing can matter as much as reducing the basket.** In the five-position long-only USD fit, monthly resets changed correlation and RMSE from +0.485 / 3.56% to +0.489 / 3.55%, and one-way annual turnover from 7.63% to 3.86%. Only resetting after a 0.5% absolute weight change delivered +0.487 / 3.55% with 2.66% turnover. These are separate cadence simulations using the same fitted weights.
- **Distinguish order count, spend and tracking.** The illustrative CNY 100,000 account case charged CNY 5 per rebalance order and 0.25% of traded notional. Annualized modeled drag declined from 4.86% for 19 positions reset weekly to 1.33% for five positions weekly, 0.32% for five monthly, and 0.12% for the five-position 0.5% band. The order count includes trades as small as 0.0001% of NAV, so results are an illustration rather than a broker quote or executable schedule. Initial build costs are excluded. For signed cases the ledger also varies annual borrow fees through 6%. Costs can reduce bias and lower RMSE even while hurting performance, so fee drag is reported separately.
- **Keep shorting separate from the standard portfolio.** The tests equate short proceeds with additional long exposure in the return model. Actual collateral, proceeds restrictions, security availability, recalls and fees can make that allocation infeasible. The Shanghai exchange credit-account rules include suitability and asset requirements, including a CNY 500,000 average securities-asset floor for ordinary clients. The CNY 100,000 illustration measures portfolio size and does not establish account eligibility. [SSE margin trading and securities lending rules](https://www.sse.com.cn/lawandrules/sselawsrules2025/trade/specific/margin/c/c_20250616_10782015.shtml) · [SSE eligible securities update](https://www.sse.com.cn/lawandrules/sselawsrules2025/trade/specific/margin/c/c_20261016_10834885.shtml)

The reasonable next product choice is a compact long-only alternative with an explicit comparison against the full basket, using a size that depends on tracking deterioration and the investor's minimum ticket or concentration limit. The smaller signed results justify further research for investors with verified access. The app remains long-only.

## Experiment ledgers

- [Primary long-only and shorting experiments](2026-12-02-portfolio-constraints-experiments.csv)
- [Further compact signed search](2026-12-02-compact-signed-search.csv)
- [Caps applied to the original sparse support](2026-12-02-portfolio-concentration.csv)
- [Position selection with caps enforced](2026-12-02-portfolio-concentration-search.csv)
- [Fixed-weight slices, cadence, and fee sensitivities](2026-12-02-portfolio-constraints-sensitivities.csv)
- [Compact operating-cost comparisons](2026-12-02-compact-portfolio-operating-costs.csv)
- [Paired historical block resampling](2026-12-02-portfolio-constraints-bootstrap.csv)
