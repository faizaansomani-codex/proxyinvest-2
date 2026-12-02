# Portfolio durability, trading burden, and Japan validation

2 December 2026 · 1,946 result rows · 84 longer market/target/period comparisons plus seven later Japan checks

## Design

The same seven targets were tested in China, Brazil and Japan. They were USD, AUD, CAD, EUR, Apple, Microsoft and SPY. Adjusted foreign asset prices were converted into local currency before calculating simple weekly returns. The optimizer kept the weekly squared tracking loss, analytical shrinkage intensity with a diagonal target, and the fully invested long-only constraint. Each rule used the same fit sample and loss within a case.

Four expanding historical fits cut off at the ends of 2022, 2023, 2024 and 2025. Each fit was scored on the following calendar year, with 33–53 matched weeks per case, and with the final 2026 window ending in September. The nine-week Japan check used the later observations through 27 November 2026 and weights fitted through September. These are historical diagnostics. The first batch uses pre-formation rankings and retrospective coverage filters. Japan has an official historical membership reconstruction, but the historical returns of constituents missing from the feed remain a source of survivor bias. The shorter extended sample was unavailable to the prior matrix, and its outcomes are already historical.

Predeclared comparisons include full stock-and-fund, funds only, a simple fund blend, the best standalone selected on fit-sample RMSE, top-weight refits of 3/5/8, liquidity filters of 30/50/100 where supported, and a five-position search with a 50% maximum and 1% minimum weight. The constrained search starts from three eligible funds and includes the 50 most liquid stocks as candidates. Each result has a weekly-reset version and a monthly-reset version, with drift between rebalances.

## Results

A win requires higher correlation and lower net tracking RMSE than **both** the simple blend and the selected standalone. Net results use illustrative fees of 0.25% of all traded notional, plus 0.005% of account value per order of at least 0.1% of the portfolio. The simulation deducts fees from returns and reports drag separately. It does not include the initial purchase, taxes, spreads inferred from real fills, or custody. Published fees differ by broker and market. [B3 cash-equity fees](https://www.b3.com.br/pt_br/produtos-e-servicos/tarifas/listados-a-vista-e-derivativos/renda-variavel/tarifas-de-acoes-e-fundos-de-investimento/a-vista/) · [Rakuten cash equity commission schedules](https://www.rakuten-sec.co.jp/web/domestic/stock/commission.html)

| Portfolio rule | Weekly wins | Monthly wins | Median monthly modeled fee drag |
| --- | ---: | ---: | ---: |
| Broad stocks and funds | 8/84 | 8/84 | 0.59% |
| Top-weight refit 3 | 9/84 | 7/84 | 0.23% |
| Top-weight refit 5 | 10/84 | 12/84 | 0.31% |
| Top-weight refit 8 | 8/84 | 8/84 | 0.40% |
| Top 30 liquid stocks plus funds | 15/84 | 15/84 | 0.28% |
| Top 50 liquid stocks plus funds | 15/84 | 15/84 | 0.31% |
| Five positions with 50% cap and 1% floor | **17/84** | **18/84** | **0.28%** |

The 100-stock rule is scored only in China and Japan and won 8/56 with either cadence. The broad portfolio beat zero-return cash on net tracking RMSE in 40/84 monthly cases. The five-position cap-and-floor rule did best under this comparison and still beat both fund benchmarks in only 18/84 monthly cases. Keep it as a challenger for tests on new price vintages. Averages are descriptive because targets, markets and calendar returns overlap.

**Japan.** I reversed 31 published component additions/deletions from the current Nikkei list to reconstruct its September 2021 membership. Of 225 names, 219 passed usable-history checks. The test included TOPIX, local gold, local S&P 500, unhedged U.S. Treasury and Japanese government bond ETFs. Four FX and three equity/index targets had 245 matched weekly observations. The broad model won 0/28 monthly comparisons against both local fund baselines. Funds only won 4/28 and the constrained five-position approach won 1/28. In the nine later weeks, funds only won 1/7 and the broad model won 0/7. The evidence supports a local fund comparison before any Japan launch. [Nikkei components](https://indexes.nikkei.co.jp/en/nkave/index/component?idx=nk225) · [Nikkei dated component changes](https://indexes.nikkei.co.jp/nkave/archives/file/history_of_nikkei_stock_average_component_changes_en.pdf) · [JPX listed ETFs](https://www.jpx.co.jp/english/equities/products/etfs/)

**Brazil correction.** Three bond ETF series from the available provider reported stale prices and zero volume through 2025. IMAB11 appeared in the prior result file and affected its standalone benchmark. I removed that series, rebuilt both Brazil runs with the usable BOVA11, IVVB11 and GOLD11 panel, and updated the previous scorecard. The prior broad result versus the simple blend changes from 14/14 to 11/14 in sample and from 6/14 to 1/14 on the later period. A verified bond ETF price history remains a data requirement for a fair fixed-income comparison. [Corrected strategy matrix](2026-12-02-universe-strategy.md)

## Product decisions

- Keep the current full and compact allocations as historical comparisons. Display the simple blend and standalone metrics alongside them. The current scores do not support making a universal optimized basket the recommended option.
- Monthly resets reduced median order burden and fee drag for compact baskets. The application continues to fit weekly returns. Evaluate calendar-month versus minimum-trade activation against broker and fund terms before presenting an execution schedule.
- Finish investor-specific benchmarking with local fund eligibility, investable direct FX settlement histories and actual spreads. The rate series establish the target and serve as a quote reference. They do not establish executable direct currency performance.
- Each holding displays its percentage and allocation amount, with a donut chart shared by the main and compact reports. Long tails are grouped in the chart and every asset remains visible in the list. Listed China and Brazil holdings link to Yahoo Finance. China mutual funds link to Eastmoney; Pakistan tickers link to the exchange's issuer pages.

[All 1,946 rows](2026-12-02-portfolio-durability-results.csv) · [Win rates by market, target type and cadence](2026-12-02-portfolio-durability-scorecard.csv)
