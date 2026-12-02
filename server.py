"""Local ProxyInvest application and JSON API."""
from bisect import bisect_right
from datetime import date, timedelta
from functools import lru_cache
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from threading import Timer
from urllib.parse import parse_qs, urlsplit
import webbrowser

from feeds import DATA, MARKETS
from model import historical_fit
from weekly import CACHE_NAME, TARGETS, cached_targets, weekly_fit


def snapshot_version(path):
    metadata = path.stat()
    return (metadata.st_ino, metadata.st_size, metadata.st_mtime_ns)


def run(market, target, frequency=""):
    if frequency == "weekly" or (not frequency and target not in {"USD", "AAPL"}):
        if market != "China" or target not in TARGETS:
            raise ValueError("Choose an available weekly target for China.")
        stock_path, cache_path = DATA / "China.json", DATA / CACHE_NAME
        if not stock_path.exists() or not cache_path.exists():
            raise ValueError("Prepare the China research archive and weekly data cache first.")
        return read_weekly(stock_path, cache_path, target, snapshot_version(stock_path), snapshot_version(cache_path))
    if frequency not in ("", "daily"):
        raise ValueError("Choose daily or weekly returns.")
    if market not in MARKETS or target not in {"USD", "AAPL"}:
        raise ValueError("Choose a supported local market and a USD or Apple target.")
    path = DATA / f"{market}.json"
    if not path.exists():
        raise ValueError(f"{market} has no validated market data snapshot yet.")
    return read_fit(path, target, snapshot_version(path))


@lru_cache(maxsize=12)
def read_weekly(stock_path, cache_path, target, stock_version, cache_version):
    stock_data = stock_path.read_bytes()
    supplementary_data = cache_path.read_bytes()
    cache = json.loads(supplementary_data)
    if cache.get("version") != 1:
        raise ValueError("The weekly cache format has changed. Run prepare_weekly.py again.")
    digest = sha256(stock_data)
    digest.update(supplementary_data)
    return {**weekly_fit(json.loads(stock_data), cache, target), "snapshotId": digest.hexdigest()}


@lru_cache(maxsize=8)
def read_fit(path, target, snapshot_version):
    snapshot = path.read_bytes()
    data = json.loads(snapshot)
    if target == "AAPL" and not data["apple"]:
        raise ValueError("Apple adjusted-price history has not been loaded for this market.")
    fx_days = sorted(data["fx"])
    equity_days = sorted(data["apple"])
    starts = [fx_days[0]]
    ends = [fx_days[-1], data["end"]]
    if target == "AAPL":
        starts.append(equity_days[0])
        ends.append(equity_days[-1])
    price_dates = set().union(*(s.keys() for s in data["local"].values()))
    local_dates = data.get("calendar") or price_dates
    lower = max(data["start"], *starts)
    upper = min(*ends, max(price_dates))
    dates = sorted(day for day in local_dates if lower <= day <= upper)
    if dates and not data["preview"] and data.get("years"):
        last = date.fromisoformat(dates[-1])
        year = last.year - data["years"]
        boundary = last.replace(year=year, day=28 if last.month == 2 and last.day == 29 else last.day)
        dates = [day for day in dates if day >= boundary.isoformat()]
    if len(dates) < 16:
        raise ValueError("The market and target have insufficient overlapping daily history.")
    if not data["preview"]:
        first, last = date.fromisoformat(dates[0]), date.fromisoformat(dates[-1])
        anniversary = last.replace(year=last.year - 5, day=28 if last.month == 2 and last.day == 29 else last.day)
        # The first trade on or after the five-year boundary may follow a holiday.
        if first > anniversary + timedelta(days=7) or len(dates) < 1100:
            raise ValueError("A standard fit needs at least five years of overlapping daily history.")
    benchmark = []

    def available(prices, days, day):
        observation = days[bisect_right(days, day) - 1]
        if (date.fromisoformat(day) - date.fromisoformat(observation)).days > 7:
            raise ValueError(f"The benchmark has a stale observation on {day}.")
        return prices[observation]

    for day in dates:
        fx = available(data["fx"], fx_days, day)
        equity = available(data["apple"], equity_days, day) if target == "AAPL" else 1
        benchmark.append(fx * equity)
    evaluation = historical_fit(dates, {
        symbol: [series.get(day) for day in dates] for symbol, series in data["local"].items()
    }, benchmark, preview=data["preview"], quality_exclusions=data.get("qualityExclusions"))
    return {
        **evaluation, "source": data["source"], "fxSource": data.get("fxSource", "Frankfurter USD reference rates"),
        "preview": data["preview"], "research": data.get("research", False),
        "universe": data.get("universe"), "snapshotId": sha256(snapshot).hexdigest(),
        "historyStart": dates[0], "historyEnd": dates[-1],
        "historySessions": len(dates),
    }


class Handler(BaseHTTPRequestHandler):
    def send_body(self, status, content_type, body):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/":
            page = Path(__file__).with_name("index.html").read_bytes()
            return self.send_body(200, "text/html; charset=utf-8", page)
        if url.path == "/api/targets":
            targets = ()
            if (DATA / "China.json").is_file():
                try:
                    targets = cached_targets(json.loads((DATA / CACHE_NAME).read_bytes()))
                except (OSError, ValueError):
                    pass
            return self.send_body(200, "application/json", json.dumps({"chinaWeekly": targets}).encode())
        if url.path != "/api/run":
            return self.send_body(404, "text/plain", b"Not found")
        query = parse_qs(url.query)
        try:
            result = run(query.get("market", [""])[0], query.get("target", [""])[0], query.get("frequency", [""])[0])
            status = 200
        except ValueError as error:
            result, status = {"error": str(error)}, 422
        self.send_body(status, "application/json", json.dumps(result, allow_nan=False).encode())


if __name__ == "__main__":
    address = (os.environ.get("PROXYINVEST_HOST", "127.0.0.1"), int(os.environ.get("PROXYINVEST_PORT", "8000")))
    url = f"http://{address[0]}:{address[1]}"
    with ThreadingHTTPServer(address, Handler) as server:
        print(f"ProxyInvest at {url}", flush=True)
        if os.environ.get("PROXYINVEST_OPEN_BROWSER") == "1":
            Timer(0.1, webbrowser.open, args=(url,)).start()
        server.serve_forever()
