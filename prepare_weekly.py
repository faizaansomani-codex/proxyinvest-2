"""Backfill the supplementary China research data into the local cache."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import date, datetime, timedelta, timezone
from io import StringIO
import json
import math
import os
import re
from tempfile import NamedTemporaryFile
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from feeds import DATA
from weekly import BOND_ETFS, BOND_FUNDS, CACHE_NAME, CLOSE_CURRENCIES, EQUITIES, EQUITY_ETFS, five_year_dates

CFETS_PAGE = "https://www.chinamoney.com.cn/english/hombtbrrthdt/"
FED_CODES = {"USD": "DEXCHUS", "AUD": "DEXUSAL", "CAD": "DEXCAUS", "CHF": "DEXSZUS"}


def fetch(url, params=None, *, post=False, referer=None):
    headers = {"User-Agent": "Mozilla/5.0"}
    if referer:
        headers["Referer"] = referer
    address = f"{url}?{urlencode(params)}" if params else url
    with urlopen(Request(address, data=b"" if post else None, headers=headers), timeout=30) as response:
        return response.read().decode("utf-8-sig")


def cfets(symbol, start, end):
    rates = {}
    current = start
    while current <= end:
        last = min(current + timedelta(days=360), end)
        params = {"lang": "en", "indexType": 1, "currencyCode": f"{symbol}.CNY",
                  "startDateTool": current.strftime("%d %b %Y"), "endDateTool": last.strftime("%d %b %Y")}
        payload = json.loads(fetch("https://www.chinamoney.com.cn/ags/ms/cm-u-bk-fx/RefRateHis",
                                   params, post=True, referer=CFETS_PAGE))
        for row in payload["records"]:
            if row["rateOf15hour"] not in ("---", "/", ""):
                day = datetime.strptime(row["dealDate"], "%d %b %Y").date().isoformat()
                rates[day] = float(row["rateOf15hour"]) / (100 if symbol == "JPY" else 1)
        current = last + timedelta(days=1)
    return rates


def fred(code, start, end):
    payload = fetch("https://fred.stlouisfed.org/graph/fredgraph.csv",
                    {"id": code, "cosd": start.isoformat(), "coed": end.isoformat()})
    return {day: float(value) for day, value in list(csv.reader(StringIO(payload)))[1:]
            if value not in ("", ".", "NA")}


def nav(symbol, start, end):
    page = fetch(f"https://fund.eastmoney.com/pingzhongdata/{symbol}.js")
    match = re.search(r"Data_netWorthTrend\s*=\s*(\[.*?\]);", page, re.S)
    if not match:
        raise ValueError(f"Missing NAV data for {symbol}.")
    rows = json.loads(match[1])
    result, prior, level = {}, None, 1.
    zone = timezone(timedelta(hours=8))
    for row in rows:
        day = datetime.fromtimestamp(row["x"] / 1000, zone).date()
        if day > end:
            break
        price = float(row["y"])
        if prior is not None:
            level *= 1 + float(row["equityReturn"]) / 100 if row["unitMoney"] else price / prior
        prior = price
        if day >= start:
            result[day.isoformat()] = level
    return result


def etf(symbol, start, end):
    params = {"secid": f"1.{symbol}", "fields1": "f1,f2,f3,f4,f5,f6",
              "fields2": "f51,f52,f53,f54,f55,f56,f57,f58,f59,f60,f61",
              "klt": 101, "fqt": 1, "beg": start.strftime("%Y%m%d"), "end": end.strftime("%Y%m%d"), "lmt": 2000}
    data = json.loads(fetch("https://push2his.eastmoney.com/api/qt/stock/kline/get", params))["data"]
    return {fields[0]: float(fields[2]) for row in data["klines"] if (fields := row.split(","))}


def adjusted_us(symbol, start, end):
    stamp = lambda day: int(datetime.combine(day, datetime.min.time(), timezone.utc).timestamp())
    params = {"period1": stamp(start - timedelta(days=10)), "period2": stamp(end + timedelta(days=1)),
              "interval": "1d", "events": "history", "includeAdjustedClose": "true"}
    body = json.loads(fetch(f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}", params))
    chart = body["chart"]["result"][0]
    if chart["meta"]["exchangeTimezoneName"] != "America/New_York":
        raise ValueError(f"Unexpected trading timezone for {symbol}.")
    return {datetime.fromtimestamp(t, timezone.utc).date().isoformat(): p
            for t, p in zip(chart["timestamp"], chart["indicators"]["adjclose"][0]["adjclose"]) if p is not None}


def prepare():
    dates = five_year_dates(json.loads((DATA / "China.json").read_bytes()))
    start, end = date.fromisoformat(dates[0]), date.fromisoformat(dates[-1])
    jobs = {
        "spot": {c: (cfets, c) for c in CLOSE_CURRENCIES},
        "fred": {c: (fred, series) for c, series in FED_CODES.items()},
        "funds": {**{c: (etf, c) for c in BOND_ETFS}, **{c: (nav, c) for c in BOND_FUNDS}},
        "equityFunds": {c: (etf, c) for c in EQUITY_ETFS},
        "equity": {c: (adjusted_us, c) for c in EQUITIES},
    }
    with ThreadPoolExecutor(max_workers=5) as pool:
        pending = {group: {symbol: pool.submit(fn, key, start, end) for symbol, (fn, key) in entries.items()}
                   for group, entries in jobs.items()}
        result = {}
        for group, entries in pending.items():
            result[group] = {}
            for symbol, future in entries.items():
                try:
                    series = future.result()
                    if len(set(dates) & series.keys()) < 1100 or any(not math.isfinite(v) or v <= 0 for v in series.values()):
                        raise ValueError("Invalid or insufficient five-year data.")
                    result[group][symbol] = series
                except (OSError, ValueError, TypeError, KeyError, IndexError) as error:
                    if group not in ("equity", "equityFunds"):
                        raise ValueError(f"{group} {symbol}: {error}") from error
                    print(f"Weekly equity research input {symbol} unavailable: {error}")
    equity_funds = result.pop("equityFunds")
    if len(equity_funds) == len(EQUITY_ETFS):
        result["funds"].update(equity_funds)
    else:
        result["equity"] = {}
    fed = result.pop("fred")
    usd = fed.pop("USD")
    result["noon"] = {
        c: {d: usd[d] * (rates[d] if c == "AUD" else 1 / rates[d]) for d in usd.keys() & rates.keys()}
        for c, rates in fed.items()
    }
    result.update(start=dates[0], end=dates[-1], version=1)
    with NamedTemporaryFile(mode="w", dir=DATA, encoding="utf-8", delete=False) as handle:
        temporary = handle.name
        json.dump(result, handle, allow_nan=False, separators=(",", ":"))
    os.replace(temporary, DATA / CACHE_NAME)
    print(f"{DATA / CACHE_NAME} prepared for {dates[0]} to {dates[-1]}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    try:
        prepare()
    except (OSError, ValueError, TypeError, KeyError, IndexError) as error:
        parser.exit(1, f"Weekly data could not be prepared: {error}\n")
