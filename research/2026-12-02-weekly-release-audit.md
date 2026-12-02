# China weekly replication release audit

The weekly historical research mode adds USD, AUD, CAD, CHF, EUR, GBP and JPY currency targets and Apple and Microsoft equity targets. It uses the full five-year snapshot. The original daily API is still available for USD and Apple with their original data requirements. The user’s full-history requirement takes precedence over the split and walk-forward sections of USDBRL_Math_EN.

## Changes and relation to the original methodology

| Change | Rationale and audit |
| --- | --- |
| Fit weekly simple returns | Section 2.1 derives the exact portfolio return identity for simple returns. Taking ratios of adjusted levels at shared week endpoints preserves that identity when weights are reset weekly. The daily default in the math document is a deliberate deviation. Weekly fits showed more consistent gains than the monthly fits, which had only 59 observations. Tracking RMSE is annualized by the square root of 52. Partial boundary weeks are removed. |
| Admit local bond funds and ETFs alongside the full stock universe | Section 12.2 proposes nested universes that include local vehicles with global and direct FX content. The model retains all 4,273 validated A-shares and adds two government ETFs and six RMB bond fund share classes. The equity set also includes two Shanghai-listed broad US equity ETFs. The objective chooses portfolio weights without a fixed holding count. |
| Preserve each asset's uncentered second moment | Section 5 uses (1−δ)G + δμI. The weekly variant uses (1−δ)G + δdiag(G), retaining the original analytical intensity calculation as a fixed plug-in estimate. This changes the shrinkage target, and the original derivation of an optimal intensity for μI does not establish optimal intensity for diag(G). Both matrices are positive semidefinite. Preserving the diagonal avoids shrinking low-risk funds and much more volatile stocks toward the same value. |
| Keep the tracking loss and constraints | Sections 2 and 6 motivate the squared return gap and the long-only, fully invested simplex. The cross-moment term and constraints are unchanged. The weekly solver checks candidates across the entire simplex, including holdings outside its temporary numerical working set. The calculation excludes transaction costs, uses all matched weeks, and reports historical fit. |
| Align the target at the price level | Currency levels are always CNY per unit of foreign currency. For equity runs, the latest adjusted US close available by the China close is paired with the local date's 15:00 USD/CNY quote. Their product is the CNY target level, and simple returns follow. A US close from later on the same calendar date is excluded. The close-aligned convention is a valuation rule for historical comparison. |
| Disclose which FX reference was used | CFETS 15:00 Beijing is available for USD, EUR, GBP and JPY in the shared cache. AUD, CAD and CHF use same-date New York noon USD crosses from Federal Reserve H.10. Those observations occur after the China close. The report identifies the source and omits any week with a missing endpoint. Central parity was used as a research check and is a separate rate. |
| Show matched comparators | Every result includes the top-correlated eligible standalone fund, a fitted small blend, and zero-return cash RMSE alongside the broad portfolio. Beta helps detect when lower RMSE comes with a smaller response to the target's moves. The small equity blend uses the two local US equity ETFs. |

## End-to-end release checks

All rows use the actual app API and 242 or 253 matched weeks. The standalone and simple blend use the same observations as the fitted portfolio. Values are correlation / annualized tracking RMSE.

| Target | Weeks | Best-correlated standalone | Simple blend | Broad portfolio |
| --- | ---: | --- | ---: | ---: |
| USD | 253 | 007360 +0.446 / 4.03% | +0.457 / 3.62% | +0.497 / 3.54% |
| AUD | 242 | 100050 +0.072 / 8.68% | -0.035 / 8.07% | +0.588 / 6.43% |
| CAD | 242 | 007360 +0.249 / 5.80% | +0.229 / 5.42% | +0.484 / 4.89% |
| CHF | 242 | 007360 +0.198 / 7.16% | +0.208 / 6.79% | +0.506 / 5.99% |
| EUR | 253 | 002400 +0.098 / 8.27% | +0.052 / 6.60% | +0.421 / 5.93% |
| GBP | 253 | 007360 +0.168 / 7.05% | +0.134 / 6.72% | +0.517 / 5.79% |
| JPY | 253 | 004419 +0.191 / 9.26% | +0.159 / 9.06% | +0.457 / 8.21% |
| AAPL | 253 | 513100 +0.547 / 22.96% | +0.549 / 22.70% | +0.634 / 20.97% |
| MSFT | 253 | 513100 +0.641 / 20.66% | +0.646 / 20.46% | +0.717 / 18.95% |

The release checks verified budget and nonnegative weights, exact equity-time ordering, and dates. Browser automation generated and saved AUD and Microsoft reports. The existing Brazil USD daily endpoint still returned 59 observations. An unsupported Brazil/AUD request returned 422.


## Decision on product scope

- AUD, CAD, CHF, EUR, GBP and JPY improved on the eligible single-fund and small-blend baselines in the prior frozen-model tests. The closer-to-home USD weekly fit gives the user a reference, with a modest correlation improvement and lower RMSE. HKD's incremental result was small and its five-year 15:00 archive was incomplete, so it remains in the research report.
- Apple and Microsoft were screened against the strongest eligible standalone and a fitted two-ETF blend. Adjusted USD histories were tested under same-calendar-day conversion as a diagnostic. The release uses prices observable at the China market close. SPY and QQQ research diagnostics were also run. Local index ETFs already offer strong tracking of those broad exposures, so the release focuses on the two single-company targets.
- The audit uses historical correlations and matched tracking RMSE. A-share survivorship, investor fund access, ETF premiums and halts, fund NAV publication timing, lack of trading costs and missing weeks limit conclusions about actual execution. Exchange-listed US index funds carry diversified index exposure. They are baselines for the equity tests. [Nasdaq 100 ETF disclosure](https://www.sse.com.cn/disclosure/fund/etflist/detail.shtml?fundid=513100) · [S&P 500 ETF disclosure](https://www.sse.com.cn/disclosure/fund/etflist/detail.shtml?fundid=513500)
- Market-data files stay in the ignored local cache. The first setup uses free historical endpoints. Fits make zero provider calls. Public or commercial hosting requires the relevant market data permissions. [CFETS reference rate history](https://www.chinamoney.com.cn/english/hombtbrrthdt/) · [Federal Reserve H.10](https://www.federalreserve.gov/releases/h10/hist/)

[Eight-currency research and standalone comparisons](2026-12-02-multi-currency-validation.md) · [Prior model and shrinkage experiments](2026-12-02-usdcny-round2.md)
