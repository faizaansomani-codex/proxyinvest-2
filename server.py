"""Local ProxyInvest application and JSON API."""
from bisect import bisect_right
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from feeds import DATA, MARKETS
from model import backtest


def run(market, target):
    if market not in MARKETS or target not in {"USD", "AAPL"}:
        raise ValueError("Choose Brazil or Pakistan and a USD or Apple target.")
    path = DATA / f"{market}.json"
    if not path.exists():
        raise ValueError(f"{market} data has not been loaded yet.")
    data = json.loads(path.read_text())
    if target == "AAPL" and not data["apple"]:
        raise ValueError("Apple adjusted-price history has not been loaded for this market.")
    dates = sorted(day for day in set().union(*(s.keys() for s in data["local"].values()))
                   if data["start"] <= day <= data["end"])
    fx_days = sorted(data["fx"])
    equity_days = sorted(data["apple"])
    earliest = max(fx_days[0], equity_days[0]) if target == "AAPL" else fx_days[0]
    dates = [day for day in dates if day >= earliest]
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
    evaluation = backtest(dates, {
        symbol: [series.get(day) for day in dates] for symbol, series in data["local"].items()
    }, benchmark, 40 if data["preview"] else 504)
    return {
        **evaluation, "source": data["source"], "fxSource": "Frankfurter USD reference rates",
        "preview": data["preview"], "historyStart": dates[0], "historyEnd": dates[-1],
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
        if url.path != "/api/run":
            return self.send_body(404, "text/plain", b"Not found")
        query = parse_qs(url.query)
        try:
            result = run(query.get("market", [""])[0], query.get("target", [""])[0])
            status = 200
        except ValueError as error:
            result, status = {"error": str(error)}, 422
        self.send_body(status, "application/json", json.dumps(result, allow_nan=False).encode())


if __name__ == "__main__":
    address = ("127.0.0.1", 8000)
    print(f"ProxyInvest at http://{address[0]}:{address[1]}", flush=True)
    ThreadingHTTPServer(address, Handler).serve_forever()
