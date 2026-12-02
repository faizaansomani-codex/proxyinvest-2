# ProxyInvest

The local server serves the adapted ProxyInvest V2.6 frontend and calculates walk-forward portfolios from cached prices.

## Run the Brazil USD preview

From the project directory:

```sh
python -m pip install -r requirements.txt
python feeds.py Brazil --preview
python server.py
```

Open http://127.0.0.1:8000 and select **Try example**. The preview uses four brapi sandbox stocks and Frankfurter USD/BRL. Run the refresh command again to update the local cache.

## Load longer history

Supply permitted, split- and dividend-adjusted prices in CSV format with columns `date,symbol,adjusted_close`. Use ISO dates and one row per symbol and date. Brazil prices must be BRL and Pakistan prices PKR. The optional Apple file uses the same columns, symbol AAPL, and USD prices.

```sh
python feeds.py Brazil --backfill brazil.csv --apple apple.csv --source "Source name"
python feeds.py Brazil --update-brazil --apple apple.csv
```

The Brazil update requires an existing imported snapshot and brapi coverage of its symbols. Set `BRAPI_TOKEN` if needed. The update compares overlapping prices after rescaling the new series onto the archive basis. It rejects mismatches above 0.1%, fewer than 10 shared observations when adding new data, and a missing boundary date. This checks continuity. It does not establish that a feed adjusts future dividends correctly. Use only feeds whose terms and return convention cover the intended use.

Pakistan can use a CSV import or documented pyPSX archive access. Set `PYPSX_API_KEY_ID` and `PYPSX_API_SECRET_KEY` and specify the local universe.

```sh
python feeds.py Pakistan --symbols LUCK OGDC MCB --apple apple.csv
```

Rerun the applicable refresh command after market close on a schedule appropriate to the provider. Refreshes replace the snapshot atomically after successful retrieval. Set `PROXYINVEST_DATA` to override the default data directory. Apple is refreshed via the supplied file. The local server does not need access to remote API credentials.

## Decision log

| Status | Decision |
|---|---|
| Agreed | Free feeds only. Permit free historical files for backfill where their terms allow it. Use Yahoo Finance for comparison where permitted. |
| Agreed | Target five years of overlapping daily data, two years of rolling training and approximately three years of out-of-sample evaluation. Brazil first and Pakistan second. The broader research catalog keeps the 17 original countries plus Vietnam, Morocco, and conditional candidate Malaysia. |
| Agreed | A currency run targets local units per USD. An equity run multiplies each USD equity price by the corresponding FX observation before taking simple returns. Apple is the first equity target. |
| Implemented | Long-only, fully invested Ledoit–Wolf simplex portfolio using the uncentered second moment. Monthly-style rebalancing every 21 local sessions with weight drift between rebalances and zero transaction costs. The report uses annualized RMSE and displays the latest fitted allocation. |
| Implementation assumption | 504 training sessions and at least 15 evaluation sessions for a historical run. The short preview uses 40 training sessions and is labeled separately. No manual holdings cap. |
| Implementation assumption | Trading-session dates are inferred from the union of available local stock dates. FX and Apple benchmark observations can carry forward for up to seven calendar days. Training ends before the evaluated session. Same-date foreign closes are used for benchmark comparison and become eligible for the next fit. |
| Implementation assumption | Daily local returns larger than 35% in absolute value are flagged. Assets with over 2% missing training returns are excluded in that window. Remaining missing returns are scored as zero, and missing held returns are counted in the report. |
| Verified | brapi and Frankfurter supplied 60 aligned Brazil sessions from 2026-09-01 to 2026-11-27. The USD preview evaluated 19 sessions after training. Frankfurter also returned five-year BRL and PKR date ranges. BCB PTAX responded to a separate smoke test. |
| Open | Five-year adjusted Brazil backfill and use rights for shared reports. B3 archive request returned HTTP 403 and B3 describes the archive as unadjusted for corporate actions. The archive was not used. |
| Open | Apple needs a permitted adjusted USD history source for live runs. pyPSX returned HTTP 401 without a key and its authenticated path remains unverified. Point-in-time historical membership and independent exchange calendars have not been supplied. |

The interface and API are intended for local testing. Confirm the intended audience and provider terms before sharing reports or hosting the application.
