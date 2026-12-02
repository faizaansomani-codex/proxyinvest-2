# ProxyInvest USD/CNY research, second round

2 December 2026 · Product reference 0ef1a54 · 470 logged runs and diagnostics

This round tests whether the optimizer improves on a USD-linked fund an investor can hold directly. Within each comparison, the standalone fund and the portfolio use the same dates, benchmark and return frequency. China’s five-year sample spans 24 September 2021 to 24 September 2026. All fits use long-only, fully invested weights, simple returns and the full matched history. Daily, weekly and monthly portfolios reset to their fitted weights at the stated frequency. Fees and trading costs are excluded.

## China 15:00 spot results

| Return frequency | Strategy | Correlation | Annualized tracking RMSE | Stock weight |
| --- | --- | ---: | ---: | ---: |
| Daily | E Fund 007360 standalone | +0.255 | 4.75% | |
| Daily | Prior A-share portfolio plus bond ETFs and E Fund | +0.194 | 4.16% | |
| Daily | Expanded universe, current model | +0.139 | 4.38% | 7.11% |
| Daily | Two government-bond ETFs plus E Fund | +0.269 | 3.97% | 0% |
| Daily | Expanded universe, variance-preserving shrinkage | +0.271 | 3.97% | 0.78% |
| Weekly | E Fund 007360 standalone | +0.446 | 4.03% | |
| Weekly | Two government-bond ETFs plus E Fund | +0.458 | 3.62% | 0% |
| Weekly | Expanded universe, variance-preserving shrinkage | +0.497 | 3.54% | 3.75% |
| Monthly | E Fund 007360 standalone | +0.526 | 4.36% | |
| Monthly | Two government-bond ETFs plus E Fund | +0.572 | 4.04% | 0% |
| Monthly | Expanded universe, variance-preserving shrinkage | +0.672 | 3.75% | 8.57% |
| Monthly | Expanded universe, no shrinkage | +0.697 | 3.65% | 8.33% |

The main daily comparison has 1,212 observations, the weekly comparison 253 and the monthly comparison 59. The expanded universe keeps all 4,273 eligible A-shares plus two government ETFs and six RMB-denominated USD or global bond funds. The prior round used only one USD-linked fund.

The daily three-fund fit used 58.68% in 511010, 6.65% in 511260 and 34.67% in 007360. Its RMSE improved 16.4% against 007360 alone. Its daily FX beta declined from 0.230 to 0.110. Daily zero-return cash had 4.08% RMSE and undefined correlation. In a paired bootstrap with weights held fixed, the daily and weekly RMSE improvements held across the 95% intervals. The respective correlation improvement intervals were −0.030 to +0.058 and −0.026 to +0.060. The monthly correlation interval was −0.011 to +0.130.

## Central parity and fund valuation

| Daily USD/CNY reference | Strategy | Correlation | Annualized tracking RMSE | Beta |
| --- | --- | ---: | ---: | ---: |
| CFETS central parity | E Fund 007360 standalone | +0.780 | 2.35% | 0.870 |
| CFETS central parity | Government ETFs and E Fund, freshly fitted | +0.772 | 2.11% | 0.652 |
| CFETS central parity | Government ETFs and six bond funds, freshly fitted | +0.775 | 2.10% | 0.652 |
| CFETS central parity | Six bond funds eligible, freshly fitted | +0.782 | 2.33% | 0.866 |
| CFETS central parity | Full expanded universe, freshly fitted | +0.636 | 2.63% | 0.524 |

The central parity fund-only fit held about 79.41% E Fund and 20.59% Hua An. It improved correlation by 0.002 and cut RMSE by about 1% against standalone E Fund. The government ETF mix cut RMSE by 10.6% and lowered correlation by 0.005. On the New York noon FRED reference, the same-date E Fund standalone correlation was +0.017 and the original three-fund universe with A-shares gave +0.112.

The implied FX return from E Fund’s paired RMB and USD share-class NAVs correlated +0.9925 with central parity and +0.4106 with 15:00 spot. HFT’s paired share classes gave +0.9890 and +0.4031, respectively. This arithmetic isolates the FX embedded in the fund NAVs, subject to rounding. Central parity and 15:00 spot represent different observations of USD/CNY. The logs keep the benchmarks separate. [CFETS exchange rate history](https://www.chinamoney.com.cn/english/hombtbrrthdt/) · [HFT issuer valuation and transaction FAQ](https://www.hftfund.com/contents/2024/7/23-9263268b24214624bc00be41c378f2c9.html) · [Federal Reserve H.10](https://www.federalreserve.gov/Releases/H10/hist/)

## Hypotheses and decisions

| Hypothesis | Result and decision |
| --- | --- |
| Additional bond funds improve the full universe | Under the current model, adding the six-fund universe cut the daily correlation by 0.055 and increased RMSE by 5.2% versus the prior mixed universe. Equal weighting of the six scored +0.078 and 5.62%. Keep the standalone and simple blend comparisons. |
| More weight on target covariance rescues the current optimizer | Fourfold emphasis brought the full daily portfolio to +0.215 and 4.31%. Eightfold moved it to +0.218 and 4.52%. Both trailed 007360 on correlation. Some higher-emphasis monthly fits sharply increased RMSE. |
| The shrinkage target penalizes bond funds too heavily when stocks and funds share a universe | The original loss shrinks second moments towards a common variance. A diagonal target preserves each asset’s own variance and shrinks cross-asset terms. It reduced stock weight and improved the fit at each frequency. Lowering common shrinkage and estimating shrinkage on standardized returns gave similar patterns. A nonzero diagonal-target fit is the main candidate for further research. |
| Monthly gains are insensitive to the historical period and rebalance date | The fixed monthly variance-preserving mix scored +0.789 versus +0.596 for E Fund through 2023. From 2024 onward it scored +0.204 versus E Fund’s +0.249, and RMSE was slightly higher. Using midmonth endpoints and fitting all of that history raised the full-window score to +0.820 against +0.574. These are historical fits with about 59 observations. Weekly results were more consistent across the two historical slices, with +0.588 versus +0.538 through 2023 and +0.214 versus +0.153 since 2024. |
| Higher 007360 weight improves both daily metrics | In the two-government-bond ETF mix, fixed 007360 weights of 20%, 40%, and 60% gave correlations of +0.228, +0.275 and +0.277, with RMSE of 4.01%, 3.98% and 4.10%. Correlation gains above 40% were small in this trial. |
| The portfolio can substitute another fund when 007360 is unavailable | A bond-only portfolio with 007360 excluded scored +0.160 daily correlation and 4.12% RMSE, versus +0.110 and 7.02% for the best remaining standalone fund. At weekly frequency the substitute mix scored +0.356 and 3.81%, versus +0.328 and 4.43% for Hua An 002426 alone. Both horizons lost correlation relative to the model with E Fund. |
| Exchange pricing tracks spot more closely than NAV accounting | HFT 501300 market price daily correlation improved to +0.088 versus −0.016 on NAV, but RMSE expanded from 8.18% to 15.42%. Bond ETFs plus HFT market price reached +0.145 and 4.22%, below E Fund standalone on correlation. The issuer has flagged listed price premiums. [HFT exchange premium notice](https://www.hftfund.com/contents/2024/7/18-320ce4d2cf9f40d68f8cb31a07939267.html) |

## Data and limitations

- Eastmoney public unit NAV history provided the RMB share classes. The feed’s adjusted daily return was used on flagged splits or distributions. For 007360, unit NAV returns matched the issuer series at floating-point precision. The previous round used an issuer chart growth field that has one daily discrepancy of about 0.04% versus unit NAV. The benchmark conclusions are unchanged. [Eastmoney NAV history](https://fund.eastmoney.com/pingzhongdata/007360.js) · [E Fund issuer series](https://cdn.efunds.com.cn/market/2.0/his/007360_all.js)
- The six complete-history funds were E Fund 007360, Hua An 002426, China Universal 004419, ICBC Credit Suisse 003385, China Southern 002400 and Fullgoal 100050. Penghua 206006 lacked 24 NAV dates, so it is scored on a separate matched panel of 1,172 daily observations. Franklin 003972 lacked 483 dates and was excluded. HFT 501300 and Dacheng 008751 were tested in the listed-fund comparisons. NAVs were left missing when they were unavailable. [Hua An fund](https://www.huaan.com.cn/funds/002426/index.shtml) · [China Universal fund](https://www.99fund.com/main/products/pofund/004419/fundgk.shtml) · [Dacheng fund disclosure](https://www.dcfund.com.cn/home/working/download/202506/27171311gd5d.pdf)
- HFT exchange prices use the provider’s forward adjustment setting. The Stooq fallback did not return a usable series. The funds have USD-linked bond exposure and can carry credit and duration risk. Subscription limits and publication cutoffs need verification before implementation. [HFT RMB share class disclosure](https://www.hftfund.com/contents/2026/5/26-94d8b7945ffe4995bc1c7c3433f17475.html)
- Fixed-weight slices and block resamples are descriptive checks. Monthly results fit many candidates against few observations and are vulnerable to overfitting. Waiting for robustness evidence before updating production preserves the broad-universe requirement.

## Experiment ledgers

- [Core portfolios and standalone funds](2026-12-02-usdcny-round2-experiments.csv)
- [Exchange price versus NAV and fund-weight sensitivity](2026-12-02-usdcny-listed-fund-experiments.csv)
- [Valuation diagnostics and paired bootstrap](2026-12-02-usdcny-round2-diagnostics.csv)
- [Central parity refits](2026-12-02-usdcny-round2-parity.csv)
- [Shrinkage variants](2026-12-02-usdcny-round2-shrinkage.csv)
- [Period stability and substitute portfolios](2026-12-02-usdcny-round2-stability.csv)
