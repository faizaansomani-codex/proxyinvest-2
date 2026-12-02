"""Explicit data refresh and per-market cached snapshots."""
import argparse
import csv
from datetime import date, datetime, timedelta
import json
import math
import os
import re
import tempfile
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

MARKETS = {
    "Brazil": {"currency": "BRL", "exchange": "B3", "feed": "brapi"},
    "Pakistan": {"currency": "PKR", "exchange": "PSX", "feed": "pyPSX"},
    "China": {"currency": "CNY", "exchange": "Shanghai and Shenzhen", "feed": "validated import"},
}
DATA = Path(os.environ.get("PROXYINVEST_DATA", Path(__file__).parent / "data"))
DEMO_SYMBOLS = ("PETR4", "VALE3", "MGLU3", "ITUB4")


def request(url, params, headers=None):
    outgoing = Request(url + "?" + urlencode(params), headers=headers or {})
    with urlopen(outgoing, timeout=20) as response:
        return json.load(response)


def read_prices(path):
    prices = {}
    with path.open(newline="") as file:
        for row in csv.DictReader(file):
            day = date.fromisoformat(row["date"]).isoformat()
            symbol = row["symbol"].strip().upper()
            price = float(row["adjusted_close"])
            if not symbol or not math.isfinite(price) or price <= 0:
                raise ValueError(f"Invalid price in {path}: {day} {symbol}")
            series = prices.setdefault(symbol, {})
            if day in series:
                raise ValueError(f"Duplicate observation in {path}: {day} {symbol}")
            series[day] = price
    if not prices:
        raise ValueError(f"No prices in {path}")
    return prices


def brazil_prices(symbol):
    if not re.fullmatch(r"[A-Z0-9]+", symbol):
        raise ValueError(f"Invalid B3 ticker: {symbol}")
    params = {"range": "3mo", "interval": "1d"}
    token = os.environ.get("BRAPI_TOKEN")
    headers = {"Authorization": f"Bearer {token}"} if token else None
    payload = request(f"https://brapi.dev/api/quote/{symbol}", params, headers)
    rows = payload["results"][0]["historicalDataPrice"]
    return {
        datetime.fromtimestamp(row["date"], ZoneInfo("America/Sao_Paulo")).date().isoformat():
        float(row["adjustedClose"]) for row in rows
        if row.get("adjustedClose") and row.get("close")
    }


def pakistan_prices(symbol, start, end, headers):
    if not re.fullmatch(r"[A-Z0-9.-]+", symbol):
        raise ValueError(f"Invalid PSX ticker: {symbol}")
    params = {"start": start, "end": end, "total_return": "true", "limit": 10000}
    prices = {}
    while True:
        page = request(f"https://paper-api.pypsx.com/v1/historical/{symbol}", params, headers)
        for row in page["data"]:
            price = float(row["tr_close"])
            if not math.isfinite(price) or price <= 0:
                raise ValueError(f"Invalid PSX total-return price: {symbol} {row['date']}")
            prices[row["date"]] = price
        if not page.get("next_cursor"):
            break
        params["cursor"] = page["next_cursor"]
    if not prices:
        raise ValueError(f"No PSX data returned for {symbol}.")
    return prices


def join_history(symbol, archive, recent):
    if not recent or max(recent) <= max(archive):
        return archive
    overlap = sorted(archive.keys() & recent.keys())
    if len(overlap) < 10:
        raise ValueError(f"{symbol}: at least 10 overlapping sessions are required for a join.")
    scale = archive[overlap[-1]] / recent[overlap[-1]]
    if any(abs(recent[day] * scale / archive[day] - 1) > .001 for day in overlap):
        raise ValueError(f"{symbol}: archive and update prices disagree on the overlap.")
    last_archived = max(archive)
    if last_archived not in recent:
        raise ValueError(f"{symbol}: the update does not cover the archive boundary.")
    return {**archive, **{day: price * scale for day, price in recent.items() if day > last_archived}}


def china_fx(start, end):
    query = urlencode({"id": "DEXCHUS", "cosd": start, "coed": end})
    with urlopen("https://fred.stlouisfed.org/graph/fredgraph.csv?" + query, timeout=20) as response:
        rows = csv.DictReader(response.read().decode("utf-8-sig").splitlines())
        return {row["observation_date"]: float(row["DEXCHUS"])
                for row in rows if row["DEXCHUS"] not in ("", ".")}


def refresh(market, backfill, apple, preview, source, symbols, update_brazil, years=5, calendar=None, research=False, as_of=None, universe=None, quality_exclusions=None):
    today = date.today()
    end = as_of or today - timedelta(days=1)
    if end >= today:
        raise ValueError("The snapshot end must precede today.")
    if years < 5 and not preview:
        raise ValueError("Request at least five years for a standard dataset.")
    # Include a buffer for local holidays and publication lag at either end.
    start = end.replace(year=end.year - years, day=28 if end.month == 2 and end.day == 29 else end.day) - timedelta(days=14)
    if market == "China" and not calendar:
        raise ValueError("Provide --calendar with validated local trading sessions for China.")
    sessions = []
    if calendar:
        with calendar.open(newline="") as file:
            sessions = sorted({date.fromisoformat(row["date"]).isoformat() for row in csv.DictReader(file)})
        if not sessions:
            raise ValueError("The exchange calendar is empty.")
    existing_path = DATA / f"{market}.json"
    existing = json.loads(existing_path.read_text()) if existing_path.exists() else {}
    if update_brazil:
        if market != "Brazil" or preview or symbols or backfill or not existing or existing["preview"]:
            raise ValueError("--update-brazil requires an imported Brazil history snapshot.")
        local = {symbol: join_history(symbol, series, brazil_prices(symbol))
                 for symbol, series in existing["local"].items()}
        source = existing["source"]
        if not source.endswith(" + brapi updates"):
            source += " + brapi updates"
    elif preview:
        if market != "Brazil" or backfill or apple:
            raise ValueError("The brapi preview uses its four Brazil sandbox symbols.")
        # The sandbox permits one simultaneous request.
        local = {symbol: brazil_prices(symbol) for symbol in DEMO_SYMBOLS}
        source = "brapi free sandbox, provider-adjusted close"
        start = max(date.fromisoformat(min(series)) for series in local.values())
    elif symbols:
        if market != "Pakistan" or backfill:
            raise ValueError("--symbols selects the Pakistan API feed.")
        key = os.environ.get("PYPSX_API_KEY_ID")
        secret = os.environ.get("PYPSX_API_SECRET_KEY")
        if not key or not secret:
            raise ValueError("Set PYPSX_API_KEY_ID and PYPSX_API_SECRET_KEY for Pakistan.")
        headers = {"PYPSX-API-KEY-ID": key, "PYPSX-API-SECRET-KEY": secret}
        local = {symbol: pakistan_prices(symbol, start, end, headers)
                 for symbol in dict.fromkeys(s.upper() for s in symbols)}
        source = "pyPSX archive, dividend-reinvested and split-adjusted"
    elif backfill and source:
        local = read_prices(backfill)
    else:
        raise ValueError("Provide --backfill and --source for the historical dataset.")

    currency = MARKETS[market]["currency"]
    if market == "China":
        fx = china_fx(start, end)
        fx_source = "Federal Reserve H.10 via FRED (DEXCHUS)"
    else:
        rows = request("https://api.frankfurter.dev/v2/rates", {
            "base": "USD", "quotes": currency, "from": start, "to": end,
        })
        fx = {row["date"]: row["rate"] for row in rows if row["quote"] == currency}
        fx_source = "Frankfurter USD reference rates"
    exclusions = {}
    if quality_exclusions:
        with quality_exclusions.open(newline="") as file:
            exclusions = {row["symbol"].strip().upper(): row["reason"].strip() for row in csv.DictReader(file)}
    data = {
        "start": start.isoformat(), "end": end.isoformat(), "local": local,
        "fx": fx, "fxSource": fx_source, "calendar": sessions,
        "source": source, "preview": preview, "years": years, "research": research, "universe": universe, "qualityExclusions": exclusions,
        "apple": read_prices(apple)["AAPL"] if apple else existing.get("apple", {}) if not preview else {},
    }
    if not data["fx"]:
        raise ValueError(f"No {currency} FX data returned.")
    DATA.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=DATA, delete=False) as file:
        json.dump(data, file, allow_nan=False)
    os.replace(file.name, DATA / f"{market}.json")
    print(f"{market}: {len(local)} securities and {len(data['fx'])} FX rows cached.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("market", choices=MARKETS)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--backfill", type=Path)
    parser.add_argument("--apple", type=Path)
    parser.add_argument("--source")
    parser.add_argument("--symbols", nargs="+")
    parser.add_argument("--update-brazil", action="store_true")
    parser.add_argument("--years", type=int, default=5)
    parser.add_argument("--calendar", type=Path)
    parser.add_argument("--research", action="store_true", help="Label the snapshot as a research universe.")
    parser.add_argument("--as-of", type=date.fromisoformat, help="End date of a completed historical snapshot.")
    parser.add_argument("--universe", help="Description of the equity candidate universe.")
    parser.add_argument("--quality-exclusions", type=Path, help="CSV with symbol and reason columns.")
    opts = parser.parse_args()
    refresh(opts.market, opts.backfill, opts.apple, opts.preview, opts.source, opts.symbols, opts.update_brazil, opts.years, opts.calendar, opts.research, opts.as_of, opts.universe, opts.quality_exclusions)
