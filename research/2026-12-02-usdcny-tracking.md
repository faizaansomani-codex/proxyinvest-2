# ProxyInvest USD/CNY tracking research

2 December 2026 · Product reference `0ef1a54` · 115 logged runs and diagnostics

## Finding

The stock-only optimizer reproduced the negative daily correlation independently. It remains negative against the official onshore FX quote at 15:00 Beijing. The baseline portfolio has 9.54% annualized volatility, the original FX target has 4.04%, and the portfolio has a negative FX beta of −0.249. The fully invested stock portfolio carries equity risk that the FX target does not carry. Spanning thousands of stocks helped diversify equity risk but supplied little positive FX exposure on this sample.

On the close-aligned comparison, adding two local government-bond ETFs and one RMB share class of a USD bond fund raised correlation from −0.171 to +0.194 and lowered annualized tracking RMSE from 11.02% to 4.16%, a 62% reduction. Beta reached +0.090, so the portfolio captured a small share of the size of daily FX swings. Zero-return cash has 4.08% RMSE on the same close-aligned sample and no defined correlation. Keep both metrics and beta visible when evaluating the next iteration.

## Matched daily comparisons

Every row uses 1,212 returns from the same series of China trading sessions, with price levels from 24 September 2021 through 24 September 2026. The A-share universe contains 4,273 eligible names in each fitted portfolio. Bond ETFs are 511010 and 511260. E Fund 007360 is the RMB share class of a short-duration USD bond fund. All fitted rows use the original long-only, fully invested objective.

| FX reference | Investment universe or control | Correlation | Tracking RMSE | Correlation change | Relative RMSE change |
| --- | --- | ---: | ---: | ---: | ---: |
| FRED New York noon | A-shares | −0.105 | 10.78% | | |
| FRED New York noon | A-shares and bond ETFs | +0.094 | 4.49% | +0.200 | −58.4% |
| FRED New York noon | A-shares, bond ETFs and 007360 | +0.112 | 4.32% | +0.218 | −59.9% |
| CFETS Beijing 15:00 | A-shares | −0.171 | 11.02% | | |
| CFETS Beijing 15:00 | A-shares and bond ETFs | +0.031 | 4.58% | +0.202 | −58.4% |
| CFETS Beijing 15:00 | A-shares, bond ETFs and 007360 capped at 10% | +0.085 | 4.40% | +0.256 | −60.1% |
| CFETS Beijing 15:00 | A-shares, bond ETFs and 007360 capped at 20% | +0.141 | 4.26% | +0.312 | −61.4% |
| CFETS Beijing 15:00 | A-shares, bond ETFs and 007360 | +0.194 | 4.16% | +0.365 | −62.3% |
| CFETS Beijing 15:00 | 007360 standalone NAV | +0.255 | 4.75% | +0.426 | −56.9% |

Changes use the A-share row with the same FX reference. The uncapped close-aligned mix put 29.78% in 511010, 29.19% in 511260, 30.55% in 007360 and the remaining 10.47% in A-shares. The cap applies only to 007360. The standalone NAV comparison isolates the fund exposure.

| Calendar slice | CFETS A-share correlation | Mixed portfolio correlation | Mixed portfolio RMSE |
| --- | ---: | ---: | ---: |
| 2021 partial | −0.307 | +0.252 | 2.36% |
| 2022 | −0.311 | +0.224 | 6.19% |
| 2023 | −0.168 | +0.239 | 4.76% |
| 2024 | −0.007 | +0.088 | 3.46% |
| 2025 | −0.016 | +0.264 | 2.59% |
| 2026 partial | −0.271 | +0.024 | 2.73% |

These slices reuse weights fitted once on the full window. They show how the historical fit varied through time.

## Decisions and stress tests

- **Preserve USD/CNY and align the observation clock.** USD exposure for a China investor is measured in CNY per USD. Inverting the quote mechanically raised fixed-weight correlation to +0.105 by changing the exposure. Pairing the next FX return with the current stock return gave +0.022 and was rejected because it uses a later session. Central parity and ECB alternatives still gave negative correlation. The official CFETS 15:00 series covered every stock price date. At that clock the original weights scored −0.183 and the refit −0.171. The production FRED result was negative in every calendar slice, with a 20-session block-bootstrap interval from −0.149 to −0.057 conditional on the fitted weights.
- **Keep the full eligible universe.** Turning shrinkage off only moved −0.105 to −0.105 at three decimals. Re-including quarantined histories barely moved either metric. Keeping just the top five original weights and refitting brought correlation to −0.020 but raised RMSE from 10.78% to 13.78%. Max-weight caps of 1%, 2% and 5% also increased RMSE. No holding-count cap was selected.
- **Keep the current loss for the main comparison.** An eightfold increase in the target alignment term produced +0.047 correlation but 12.38% RMSE. A correlation-only optimization establishes a +0.115 maximum for any fixed long-only A-share portfolio against FRED on these exact dates. It carries 21.48% RMSE. Scaling that solution down with 97.83% zero-return cash gives 4.01% RMSE and beta +0.013. An unrestricted signed fit reached 1.00 via about 10.36× gross exposure and 4,273 positions. That run illustrates in-sample interpolation.
- **Keep the five-year default.** A one-year refit had +0.094 correlation and 5.73% RMSE versus −0.045 and 8.47% for the original weights over those same 252 sessions. The two- and three-year refits stayed negative. Applying recency weights across the full five years did not help. Resetting the original weights monthly had little effect on the full-period fit before costs.
- **Treat frequency as part of the exposure.** A direct monthly stock-only refit produced +0.150 and 7.85% RMSE versus −0.307 and 11.43% for the original daily portfolio aggregated over the same 59 months. The first restricted monthly solve did not converge, so that row uses the product's projected-gradient solver. For 007360 alone at the China close, weekly correlation was +0.446 with 4.03% RMSE and monthly correlation was +0.526 with 4.36% RMSE. Compounding reduces sensitivity to daily pricing cutoffs, but uses fewer observations and answers a different holding-period question.
- **Separate broad stock coverage from breadth across asset classes.** Adding the two bond ETFs helped on both FX references. Adding gold or international equity ETFs alone to the current universe left FRED correlations negative. The government ETFs and USD bond fund were selected for a research comparison. Their data policy, price adjustments, subscription eligibility and execution timing need verification before any product integration.
- **Keep Brazil as a separate comparison.** The existing Brazil preview had three equities and 59 returns. Its full-window result was −0.300 against its existing FX source and −0.024 against the official PTAX closing sell rate. The old 40/19 split with weight drift returned −0.112 over the last 19 observations. The user's +0.04 run requires its original dates, securities, prices and FX reference to reproduce.
- **Keep this change in the research log.** The FX convention, five-year rule and optimization objective remain the product baseline. All new tests were historical. Daily fixed-weight scores assume rebalancing without costs unless specified. A-share eligibility is based on the snapshot and full-history screen, so the experiment does not establish point-in-time availability or future tracking performance.

## Data and measurement

Pearson correlation uses period simple returns. Tracking RMSE uses root mean square return differences annualized by the square root of 252, 52 or 12 according to the return frequency. The log reports relative RMSE change against the named comparison. The lead/lag control shares a common trimmed sample. ETF comparisons omit unavailable adjacent returns and match the baseline dates. Equity-target conversion was outside the scope of this USD/CNY experiment.

- U.S. Federal Reserve H.10 reference measured at noon New York. [Historical rates](https://www.federalreserve.gov/Releases/H10/hist/)
- China Foreign Exchange Trade System onshore reference at 15:00 Beijing. [Reference rate history](https://www.chinamoney.com.cn/english/hombtbrrthdt/)
- Locally listed ETF research history. [AshareAPI historical data documentation](https://ashareapi.com/en/docs/endpoints/kline/)
- E Fund issuer NAV series and RMB share class. [007360](https://www.efunds.com.cn/fund/007360.shtml) · [Issuer history](https://cdn.efunds.com.cn/market/2.0/his/007360_all.js)
- Banco Central do Brasil official USD/BRL data. [PTAX daily quotes](https://dadosabertos.bcb.gov.br/dataset/dolar-americano-usd-todos-os-boletins-diarios)

[Full experiment ledger](2026-12-02-usdcny-experiments.csv)
