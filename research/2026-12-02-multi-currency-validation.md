# ProxyInvest weekly multi-currency validation

2 December 2026 · China investor · 20 currency and benchmark comparisons · 360 logged rows

Each results cell shows weekly return correlation and annualized tracking RMSE. A higher correlation indicates closer movement direction. Beta measures how much of the currency move the portfolio historically captured.

## Findings

The broad weekly fit beat the leading eligible standalone asset, the fitted three-fund and eight-fund benchmarks, and the standalone fund with lowest RMSE in every matched historical comparison. Its RMSE was also below the zero-return cash diagnostic in all 20 comparisons. This supports transferring the method across targets within the same China universe. It leaves future-window performance and comparison with actual currency deposits open.

AUD showed the largest lift over its best-correlation standalone fund at both the New York spot and central parity references. CAD and CHF produced similar portfolio correlations across the two references. Against spot, the fitted beta for AUD, CAD and CHF remained about 0.38, 0.24 and 0.26. The holdings reproduced a fraction of the size of weekly currency moves even where correlation rose materially.

In the conditional paired intervals, the correlation lift over the best-correlation fund stayed above zero for AUD, CAD, CHF, EUR, GBP and JPY in every benchmark available for each currency. USD and HKD intervals included zero at every available clock. All 20 conditional RMSE comparison intervals favored the broad portfolio. No adjustment for multiple comparisons was applied.

## Decision log

- **Test cross-target transfer with the prior optimizer fixed.** The mixed China universe kept the 4,273 eligible A-shares, two China government-bond ETFs and six RMB-denominated bond funds. Every portfolio used full investment, nonnegative weights and the weekly variance-preserving shrinkage method selected in the previous round. Only the target changed within each benchmark group. The five-year input span is 24 September 2021 to 24 September 2026. Complete calendar weeks provide the return windows. The ledger records exact dates and matched observation counts.
- **Keep stronger and simpler benchmarks visible.** The equal-weight mix and the three-fund fit use government ETFs 511010 and 511260 and E Fund 007360. The ledger also scores each of the eight standalone funds, the lowest-RMSE standalone fund, the best-correlation A-share, an eight-fund fit and an A-share-only fit. Selecting the best single fund or stock uses the same sample as the portfolio. That provides a descriptive comparison.
- **Use consistent FX clocks within each group.** The 15:00 Beijing CFETS archive covered USD, EUR, GBP and JPY for 253 complete weeks. It did not cover AUD, CAD or CHF in the public hourly series. HKD returned 375 usable daily observations in the five-year query and was excluded from the 15:00 test. New York noon spot crosses use the published H.10 CNY per USD rate and each same-date USD pair, giving 242 matched complete weeks after removing 11 weeks with missing FX endpoints. Central parity covers the eight currencies over 253 matched weeks through the CFETS feed via Frankfurter. Inverse quotes were converted to CNY per unit of foreign currency before taking simple returns. No FX endpoints were carried forward. [CFETS intraday history](https://www.chinamoney.com.cn/english/hombtbrrthdt/) · [CFETS central parity](https://www.chinamoney.com.cn/english/bmkcpr/) · [Federal Reserve H.10](https://www.federalreserve.gov/releases/h10/hist/)
- **Treat confidence intervals as conditional.** The paired interval uses 2,000 resamples in four-observation blocks and compares the same weights and best standalone fund across draws. The model and comparators are fitted or selected in-sample. Spot results from the two observation clocks and the central parity results draw on largely overlapping economic history. Annualized tracking RMSE uses weekly return differences and a factor of the square root of 52. Cash is a zero-return diagnostic and has undefined correlation.
- **Distinguish funds from direct foreign currency.** This round uses the same available research universe for all currencies. The bond funds mainly provide USD or global bond exposure. No dedicated AUD, CAD or CHF tracker was included. Bank of China lists deposits in all eight currencies, subject to branch availability and product terms. The deposit comparison requires accessible conversion rates, terms and costs to score it realistically. [Bank of China deposit terms](https://www.boc.cn/english/individuals/pbk/dps/202601/t20260105_25639104.html)

The live model and data routing were left unchanged.


## CFETS 15:00 Beijing spot

| Target | Best-correlation single fund | Equal three-fund mix | Three-fund fit | Broad weekly fit | Cash RMSE | Broad FX beta | Stock weight |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| USD/CNY | 007360 +0.446 / 4.03% | +0.419 / 3.69% | +0.457 / 3.62% | +0.497 / 3.54% | 4.05% | 0.26 | 3.75% |
| EUR/CNY | 002400 +0.098 / 8.27% | +0.057 / 6.65% | +0.052 / 6.60% | +0.421 / 5.93% | 6.49% | 0.20 | 19.05% |
| GBP/CNY | 007360 +0.168 / 7.05% | +0.112 / 6.76% | +0.134 / 6.72% | +0.517 / 5.79% | 6.71% | 0.29 | 26.10% |
| JPY/CNY | 004419 +0.191 / 9.26% | +0.157 / 9.08% | +0.159 / 9.06% | +0.457 / 8.21% | 9.13% | 0.21 | 19.91% |

## Fed H.10 New York noon

| Target | Best-correlation single fund | Equal three-fund mix | Three-fund fit | Broad weekly fit | Cash RMSE | Broad FX beta | Stock weight |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| USD/CNY | 007360 +0.409 / 4.06% | +0.377 / 3.59% | +0.409 / 3.53% | +0.460 / 3.44% | 3.85% | 0.24 | 4.60% |
| AUD/CNY | 100050 +0.072 / 8.68% | -0.040 / 8.12% | -0.035 / 8.07% | +0.588 / 6.43% | 7.82% | 0.38 | 29.89% |
| CAD/CNY | 007360 +0.249 / 5.80% | +0.209 / 5.46% | +0.229 / 5.42% | +0.484 / 4.89% | 5.50% | 0.24 | 14.79% |
| CHF/CNY | 007360 +0.198 / 7.16% | +0.191 / 6.83% | +0.208 / 6.79% | +0.506 / 5.99% | 6.95% | 0.26 | 19.64% |
| EUR/CNY | 007360 +0.167 / 6.53% | +0.123 / 6.14% | +0.135 / 6.10% | +0.453 / 5.45% | 6.07% | 0.23 | 16.49% |
| GBP/CNY | 007360 +0.231 / 6.77% | +0.130 / 6.64% | +0.194 / 6.56% | +0.530 / 5.66% | 6.61% | 0.30 | 26.50% |
| JPY/CNY | 004419 +0.285 / 8.53% | +0.220 / 8.58% | +0.237 / 8.54% | +0.499 / 7.63% | 8.74% | 0.25 | 20.39% |
| HKD/CNY | 007360 +0.407 / 4.01% | +0.362 / 3.55% | +0.399 / 3.48% | +0.461 / 3.36% | 3.76% | 0.24 | 5.07% |

## CFETS central parity

| Target | Best-correlation single fund | Equal three-fund mix | Three-fund fit | Broad weekly fit | Cash RMSE | Broad FX beta | Stock weight |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| USD/CNY | 007360 +0.658 / 2.85% | +0.551 / 2.77% | +0.659 / 2.50% | +0.698 / 2.39% | 3.30% | 0.52 | 3.00% |
| AUD/CNY | 100050 +0.042 / 9.02% | -0.099 / 8.48% | -0.107 / 8.39% | +0.586 / 6.65% | 8.09% | 0.37 | 31.83% |
| CAD/CNY | 007360 +0.221 / 5.81% | +0.188 / 5.41% | +0.212 / 5.36% | +0.493 / 4.80% | 5.42% | 0.25 | 13.43% |
| CHF/CNY | 007360 +0.118 / 7.97% | +0.087 / 7.63% | +0.102 / 7.58% | +0.504 / 6.55% | 7.58% | 0.27 | 21.16% |
| EUR/CNY | 002400 +0.116 / 8.23% | +0.028 / 6.75% | +0.036 / 6.68% | +0.465 / 5.84% | 6.54% | 0.25 | 19.30% |
| GBP/CNY | 007360 +0.162 / 7.16% | +0.087 / 6.91% | +0.120 / 6.85% | +0.539 / 5.79% | 6.81% | 0.32 | 25.72% |
| JPY/CNY | 003385 +0.195 / 9.95% | +0.155 / 9.26% | +0.161 / 9.24% | +0.471 / 8.30% | 9.32% | 0.22 | 18.58% |
| HKD/CNY | 007360 +0.637 / 2.94% | +0.523 / 2.84% | +0.634 / 2.58% | +0.682 / 2.44% | 3.31% | 0.50 | 3.41% |

## Full results

[Experiment ledger with matched fund benchmarks and assumptions](2026-12-02-multi-currency-experiments.csv)
