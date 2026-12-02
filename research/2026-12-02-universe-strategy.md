# ProxyInvest strategy selection and validation

2 December 2026 · 560 results · China and Brazil · seven targets per market

## What we learned before this matrix

| Test family | Result and implication |
| --- | --- |
| Quote direction, observation clock and history | The negative China USD stock-only finding survived an independent solve and a matched local FX close. Use a documented clock and explicit endpoint matching. Keep a minimum five-year window for the displayed fit. |
| Daily, weekly, monthly and variance estimates | Weekly returns with diagonal-target shrinkage produced a useful compromise. Monthly fits looked strong on 59 observations and were less stable over calendar slices. Keep the released weekly method fixed in this matrix. |
| Stock universe versus local funds | Government bond and USD bond funds materially improved USD tracking. For direct exposure, always score existing funds on their own. USD bond NAV can closely reflect official central parity, whose returns differ from onshore spot. |
| Additional targets | The released broad weekly fit beat standalone and simple blends for the original multi-currency tests. Apple and Microsoft also beat their standalone local ETFs in fitted history. The new later-period diagnostic tests whether these gains carry forward. |
| Basket constraint, shorting and cadence | For China USD, five long-only positions retained most of the 19-position fit. The same limit had a bigger impact on AUD. More shorting increased historical fit and financing/borrow requirements. A minimum weight or drift threshold can reduce small orders. |

## Research design

The comparison used USD, AUD, CAD, EUR, Apple, Microsoft and the S&P 500 ETF SPY in China and Brazil. Results include currency, single equity and index exposures. The price window spans 24 September 2021 to 24 September 2026. Complete week endpoints give 242–253 matched returns for China and 247 for Brazil. Both the target and the comparators always use the same observation pairs within a case.

The optimizer keeps weekly simple returns, the release's squared tracking loss and diagonal-preserving shrinkage, fully invested long-only weights, and price-level conversion for foreign equities. A full-history report fits all matched weeks. A **separate research diagnostic** fits only weeks through December 2023 and applies those frozen weights to the remaining weeks. The shrinkage intensity and weights are fitted exclusively on the earlier returns for that diagnostic. The eligible market lists use retrospective full-window coverage and available membership snapshots, so this is a chronology check with residual universe-selection bias. A subsequently acquired vintage is needed to validate live performance.

A strategy wins on both metrics when correlation is higher and annualized tracking RMSE is lower. The tougher hurdle compares to both the simple fund blend and the lowest-RMSE standalone fund selected in the fit sample. The scorecard also records closeness to the broad fit, defined as at most 2% higher RMSE and at most 0.02 lower correlation. These tolerances are research and presentation choices.

| Method | Matches historical broad fit | Beats simple blend later | Beats simple blend and standalone later |
| --- | ---: | ---: | ---: |
| Full stocks and funds | Reference | 1/14 | 1/14 |
| All funds only | 1/14 | 2/14 | 2/14 |
| Five largest fitted weights, then refit | 8/14 | 5/14 | 4/14 |
| Add and refit up to five holdings | 9/14 | 2/14 | 2/14 |
| Top 30 by trading value plus funds | 6/14 | 3/14 | 1/14 |
| Top 50 by trading value plus funds | 7/14 | 3/14 | 2/14 |
| Top 50 by float size proxy plus funds, China | 0/7 | 5/7 | 3/7 |
| Sector-balanced liquid 50 plus funds, China | 0/7 | 5/7 | 4/7 |
| Liquid 30 with one security per issuer plus funds, Brazil | 7/7 | 1/7 | 1/7 |

The broad strategy beat the simple blend in 11/14 full-history cases and 1/14 later cases. It beat the zero-return cash diagnostic on later-period RMSE in 6/14. The clearest contrast was China USD. The broad historical fit was +0.497 / 3.54%, while the frozen later-date fit was −0.230 / 5.81%. The simple fund blend gave +0.234 / 2.71% on those same later weeks. Brazil USD's frozen full-universe fit scored +0.386 / 13.70%. Brazil SPY's lowest-error standalone beat the broad portfolio on both later-date metrics. The results favor simpler portfolios where they suffice and make a standalone comparison necessary by target.

**Brazil data correction.** The original Brazil matrix used IMAB11 from a feed that reported zero volume throughout 2025 and effectively flat prices. Two alternate bond tickers showed the same provider issue. The Brazil results and combined scorecard were rerun using BOVA11, IVVB11 and GOLD11 as the ETF panel. The corrected counts supersede the initial figures. China data and the app's weekly target coverage were unaffected.

## Universe tests and data limitations

- **Size and liquidity are different.** China floats are estimated before formation from the median of close × volume ÷ turnover fraction, with at least 40 available days. This estimates the capitalization of shares implied by turnover. Verified free-float or total capitalization is required for an official largest-stocks rule. I compared sizes 30, 50 and 100 on the same China weeks. China size screens with funds preserved the broad full-history fit in 0/7 cases at all three sizes. Stock-only screens performed particularly poorly. The China sector-balanced rule takes successive rounds from pre-formation industry groups. [MSCI investability and size methodology](https://www.msci.com/indexes/documents/methodology/1_MSCI_Global_Investable_Market_Indexes_Methodology_20260331.pdf)
- **Liquidity and share classes.** Liquidity ranks use median local trading value over June to September 2021, before the fit window. China had 4,273 eligible stocks with 4,193 ranks. Brazil had 73 eligible stocks from a 76-ticker B3 December 2026 roster. The roster provides a research screen and can omit names that disappeared before snapshot collection. Brazil had enough stocks for top 30 and top 50, and verified comparable market-cap histories were unavailable. The 100-stock and size tests therefore remain open for Brazil. The share-class filter picks the most liquid pre-formation class for each issuer. [B3 Ibovespa methodology and constituents](https://www.b3.com.br/pt_br/market-data-e-indices/indices/indices-amplos/ibovespa-b3.htm)
- **Asset prices and FX.** Brazil local shares and funds use adjusted prices from Yahoo Finance. Brazil FX uses common-clock H.10 BRL and USD crosses. China reuses the archive and cached application rates and funds. US equities and SPY use adjusted US prices from the previous US session multiplied by that day's local FX quote before returns. China EUR and USD use CFETS at 15:00. China AUD and CAD use Fed noon crosses. FX timestamps can differ from exchange closes across regions. A single extreme Brazil daily equity decline, HAPV3, was checked against the reported move and retained. [Federal Reserve H.10](https://www.federalreserve.gov/releases/h10/hist/) · [CFETS reference rates](https://www.chinamoney.com.cn/english/hombtbrrthdt/) · [Hapvida price move](https://exame.com/invest/mercados/hapvida-hapv3-fechamento-13-11-2025/)
- **Why sparsity is an experiment rather than a new objective.** Each tested support is fitted with the same tracking loss and constraints. Forward search and top-weight refits are heuristics. They do not establish the globally optimal basket under a holdings limit. Compare out of time before choosing winners across many variants. [Cardinality-constrained index tracking](https://www.sciencedirect.com/science/article/pii/S0377221702004253) · [Probability of backtest overfitting](https://escholarship.org/uc/item/4w1110bb)

## Strategy for the working version

Keep the broad weekly history as the reference. The app also offers a **Compact alternative** on matched dates when one of the tested top-weight refits with 3, 5 or 8 holdings satisfies both closeness thresholds and reduces the number of holdings. Each refit keeps the full-universe shrinkage intensity. China USD qualifies with five positions. The smaller result is a historical allocation comparison. It uses the same displayed dates and can be viewed in saved reports. The new Brazil five-year comparison and SPY are research results.

| Next experiment | Hypothesis and release decision |
| --- | --- |
| Repeat with historical membership and a later price vintage | Test pre-formation size, liquidity, and industry screens on archived constituents and genuinely unseen dates, including delistings. Freeze candidates and cutoffs before acquiring the next vintage. Require evidence in more than one date regime and report wins by geography and target class. |
| Add a third geography with native fund coverage | Prioritize Japan or South Korea based on verifiable point-in-time ranking, five years of adjusted local assets, and investable local fund history. Validate a subset on an independent price source. Run the same four FX, two equities, and index targets. |
| Test concentration, sleeves and exposure stability | Compare 25%, 35% and 50% single-name caps, one share class per issuer, sector floors, and minimum ticket sizes. Compare 30/50/100 liquid or large stocks, plus mixed sleeves where economically appropriate. Check FX beta, large-move error, currency direction during stress, and how often simple benchmarks win. |
| Test implementation with actual fees and access | Compare no-trade bands and monthly resets, account-size-aware minimum orders, fund availability, bid-ask spreads, direct currency where accessible, and fund premiums. Keep shorting as separate research until broker borrow, collateral and fees are verified. |
| Establish a target-specific release gate | Require a useful net tracking improvement on the same dates against both a standalone and simple blend, with adequate beta and feasible order counts. Keep the simplest qualifying candidate and retain the full historical comparison for transparency. |

## Files

- [560 matched result records](2026-12-02-universe-strategy-results.csv)
- [Win rates by protocol and geography](2026-12-02-universe-strategy-scorecard.csv)
- [Earlier sizing, shorting and trading-cost tests](2026-12-02-portfolio-constraints.md)
- [Current weekly release methodology](2026-12-02-weekly-release-audit.md)
