# ProxyInvest

The local server serves the adapted ProxyInvest V2.6 frontend and calculates full-history replication portfolios from cached prices.

## Open the local preview on Windows

With Python 3.11 or later installed, extract the GitHub ZIP and double-click `preview-windows.cmd`. Choose China for the five-year research archive or Brazil for the smaller preview. China downloads about 1 GB on the first run and needs about 2 GB of free disk space during preparation. The launcher verifies the archive checksum, builds the local cache, then opens the site in your browser. Subsequent launches reuse the cache.

In ProxyInvest, choose **China**, select a currency or equity with a prepared history, and choose **Generate replication portfolio**. Keep the launcher window open. The free archive is dated September 24, 2026 and designated for learning and research. Use a licensed source before sharing a broader deployment.

## China weekly research targets

The Windows launcher prepares the supplementary cache automatically after the China archive is ready. To prepare or refresh it manually after importing China data, run:

```sh
python -m pip install -r requirements.txt
python prepare_weekly.py
python server.py
```

Set the same `PROXYINVEST_DATA` for both commands when using a custom cache location. The target picker loads the available weekly targets after you select China. The current research targets are USD, AUD, CAD, CHF, EUR, GBP, JPY, Apple and Microsoft. The weekly reports include the fitted portfolio, a standalone comparator, a simpler fitted portfolio and target beta. Full and compact allocations include an interactive weight chart and links to asset information. A compact allocation appears when a 3-, 5- or 8-position refit reduces the holding count, increases historical tracking RMSE by at most 2% and lowers correlation by at most 0.02. See the [universe strategy validation](research/2026-12-02-universe-strategy.md). The original USD and Apple API calls default to daily. Pass `frequency=weekly` to request the new model for China.

The preparation step fetches supplemental FX quotes, local ETF and fund histories, and adjusted USD equity history from free endpoints. If an equity feed is unavailable, currency preparation still completes. Runs use cached data. Rebuild the weekly cache if you change the underlying China archive. Results are in-sample over five years. See the [weekly release audit](research/2026-12-02-weekly-release-audit.md) for the changes relative to the original methodology.

## Run the Brazil USD preview

From the project directory:

```sh
python -m pip install -r requirements.txt
python feeds.py Brazil --preview
python server.py
```

Open http://127.0.0.1:8000 and select **Try example**. The preview uses four brapi sandbox stocks and Frankfurter USD/BRL. Run the refresh command again to update the local cache.

## Load longer history

Supply permitted, split- and dividend-adjusted prices in CSV format with columns `date,symbol,adjusted_close`. Use ISO dates and one row per symbol and date. Use the local currency for each market: BRL for Brazil, PKR for Pakistan, and CNY for China. The optional Apple file uses the same columns, symbol AAPL, and USD prices.

```sh
python feeds.py Brazil --backfill brazil.csv --apple apple.csv --source "Source name"
python feeds.py Brazil --update-brazil --apple apple.csv
```

The Brazil update requires an existing imported snapshot and brapi coverage of its symbols. Set `BRAPI_TOKEN` if needed. The update compares overlapping prices after rescaling the new series onto the archive basis. It rejects mismatches above 0.1%, fewer than 10 shared observations when adding new data, and a missing boundary date. This checks continuity. It does not establish that a feed adjusts future dividends correctly. Use only feeds whose terms and return convention cover the intended use.

Pakistan can use a CSV import or documented pyPSX archive access. Set `PYPSX_API_KEY_ID` and `PYPSX_API_SECRET_KEY` and specify the local universe.

```sh
python feeds.py Pakistan --symbols LUCK OGDC MCB --apple apple.csv
```

China imports use an adjusted local-equity file and a validated Shanghai/Shenzhen daily session calendar with a single `date` column. The refresh downloads FRED's USD/CNY reference series. Standard runs use the latest overlapping five-year window by default. Supply `--years` to use a longer window when the same instruments, target and calendar cover it.

```sh
python feeds.py China --backfill china.csv --calendar china-sessions.csv --source "Validated source name"
```

The initial four-stock China check was superseded by a broad research fit. The following commands reproduce the archive import on any supported platform. Download `ashare_pit.duckdb` from the [archive release](https://github.com/noblechang/a-share-data/releases/tag/FREE_DATA_v0) into `data/archive`.

```sh
python -m pip install -r requirements.txt duckdb
python china_archive.py data/archive/ashare_pit.duckdb data/archive --as-of 2026-09-24 --sha256 95601e2f1f5b62595a80e735a52da3a64c7446ebe7f8c984e3394b96f90e4778
python feeds.py China --backfill data/archive/china.csv --calendar data/archive/china-sessions.csv --quality-exclusions data/archive/china-quality-exclusions.csv --as-of 2026-09-24 --source "FREE_DATA_v0 BaoStock research archive" --research --universe "Shanghai and Shenzhen A-share listings in the archive"
python server.py
```

The report compares the optimized fit to an equal-weight portfolio using the same eligible universe and dates. The optimizer uses the same Ledoit–Wolf objective at larger universe sizes. It computes the smaller Gram matrix when the number of stocks exceeds the number of daily returns.

Rerun the applicable refresh command after market close on a schedule appropriate to the provider. Refreshes replace the snapshot atomically after successful retrieval. Set `PROXYINVEST_DATA` to override the default data directory. Apple is refreshed via the supplied file. Runs read the local snapshot and make zero provider calls. Repeating a run on the same snapshot reuses the fitted result in memory. The report response records the snapshot hash. `PROXYINVEST_HOST` and `PROXYINVEST_PORT` override the local server defaults.

## Decision log

| Status | Decision |
|---|---|
| Agreed | Free feeds only. Permit free historical files for backfill where their terms allow it. Use Yahoo Finance for comparison where permitted. |
| Superseded | The previous plan used two years of rolling training and approximately three years of out-of-sample evaluation, researching Brazil and then Pakistan. |
| Agreed | Fit the portfolio on all available validated daily observations in the selected history, with a minimum of five years of overlapping history for standard runs. Report an in-sample historical fit for this iteration. There is no training/test split. |
| Research priority | Validate mainland China first for the next baseline. Start with a liquid Shanghai and Shenzhen A-share universe and CNY per USD as the target. Keep South Korea as the alternate if adjusted A-share data access, quality, or use rights fail. |
| Verified in research | FRED DEXCHUS returned 1,972 nonmissing daily observations from 2019-01-02 to 2026-11-23. BaoStock documents long adjusted A-share history and corporate-action factors. Both SDK connection attempts from the Cloud workspace failed with network receive error 10002007. Equity coverage and usage rights remain unverified. |
| Verified in research | A-Share Data API returned 1,249 forward-adjusted closes per symbol for SH600519, SH600036, SZ000001 and SZ000333 from 2021-10-08 to 2026-11-30. The sampled dates exactly matched the XSHG calendar used for the audit. The private FRED-aligned fit used 1,211 returns from 2021-11-23 to 2026-11-23, with no return dates omitted. |
| Data cross-check | Eastmoney provided a reference price comparison. Three series matched to the returned precision and the fourth had a maximum daily return difference of approximately 0.13% in return units. Providers may share upstream data. Midea's 2025 ex-dividend date was independently checked against the issuer's annual report. No broad universe or shared data rights are claimed. |
| Agreed | A currency run takes daily simple returns of the FX level quoted in local units per unit of foreign currency. An equity run multiplies each corporate-action-adjusted foreign equity price by its corresponding FX observation on aligned valuation dates before taking daily simple returns. Apple is the first equity target. |
| Implemented | For standard historical fits, use one shared window of at least five years for the target and all eligible local holdings. Screen local stocks for full-window coverage and data quality before optimization. The report shows candidate, eligible and held counts and lists data exclusions. A short price series alone does not distinguish a recent listing from absent provider coverage. The screen defines a comparable estimation sample and does not establish a better fit. |
| Implemented | One long-only, fully invested Ledoit–Wolf fit on the shared daily sample. Applying the fitted weights to every daily return represents resetting to those weights daily, with zero transaction costs. Results describe the same period used to fit the weights. |
| Implementation assumption | Standard runs require five years of overlapping history, allowing up to seven calendar days at the start boundary for exchange closures, and at least 1,100 observed dates as a separate coverage check. The labeled Brazil sandbox is the exception. There is no holdings cap. |
| Implementation assumption | China requires an exchange calendar import. Other markets fall back to the union of local stock dates if no calendar is supplied. FX and Apple can carry forward through short calendar gaps, with a maximum of seven days. Reference rates and foreign closes may be observed later in the day than the local close. |
| Implementation assumption | Each eligible stock must span the whole window and have at most 2% missing returns. The common sample itself must retain at least 98% of returns. Omitted returns are left out of both compounded paths and their count is disclosed. The 35% jump flag applies only to the Brazil sandbox. For standard imports, corporate actions and unusual moves must be reconciled upstream. |
| Verified | The Brazil short historical fit uses 59 observed daily returns from September to November 2026. MGLU3 is excluded for an unverified move in the sandbox feed. |
| Broad China research baseline | The checksum-verified archive contains 5,220 current-at-snapshot Shanghai and Shenzhen A-share candidates. Use the archive calendar and back-adjustment factors, require whole-window coverage, and exclude a stock if any adjusted daily return differs from its source reference return by more than 2% on adjacent exchange sessions. The threshold is an operational data check. No shortlist or holdings cap is applied. The archive is dated 2026-09-24 and its stated audience is learning and research. |
| Verified | Across 1,212 daily returns from 2021-09-24 to 2026-09-24, 924 names lacked full-window history and 23 failed the adjustment cross-check. The uncapped fit admitted 4,273 names and assigned positive weight to 74. Annualized tracking RMSE was 10.78% and correlation was −0.11. Equal weight on the same names and dates gave 24.79% RMSE and −0.14 correlation. |
| Open | Five-year adjusted Brazil backfill and use rights for shared reports. B3 archive request returned HTTP 403 and B3 describes the archive as unadjusted for corporate actions. The archive was not used. |
| Open | Apple needs a permitted adjusted USD history source for live runs. pyPSX returned HTTP 401 without a key and its authenticated path remains unverified. Point-in-time historical membership and independent exchange calendars have not been supplied. |

The interface and API are intended for local testing. Confirm the intended audience and provider terms before sharing reports or hosting the application.
