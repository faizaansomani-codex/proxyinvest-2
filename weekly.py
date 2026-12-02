"""Weekly historical replication on a validated China snapshot."""
from bisect import bisect_left
from collections import defaultdict
from datetime import date

import numpy as np

from model import estimate_shrinkage, fit, screen_holdings, tracking_metrics

CLOSE_CURRENCIES = ("USD", "EUR", "GBP", "JPY")
NOON_CURRENCIES = ("AUD", "CAD", "CHF")
EQUITIES = ("AAPL", "MSFT")
TARGETS = (*CLOSE_CURRENCIES, *NOON_CURRENCIES, *EQUITIES)
BOND_ETFS = ("511010", "511260")
BOND_FUNDS = ("007360", "002426", "004419", "003385", "002400", "100050")
EQUITY_ETFS = ("513100", "513500")
CACHE_NAME = "China-weekly.json"
COMPACT_SIZES = (3, 5, 8)
COMPACT_CORRELATION_LOSS = .02
COMPACT_RMSE_INCREASE = .02


def cached_targets(cache):
    if cache.get("version") != 1:
        return ()
    available = (*cache.get("spot", {}), *cache.get("noon", {}), *cache.get("equity", {}))
    return tuple(target for target in TARGETS if target in available)


def five_year_dates(snapshot):
    if snapshot.get("preview") or not snapshot.get("calendar"):
        raise ValueError("Weekly fits need a validated China snapshot and trading calendar.")
    end = date.fromisoformat(min(snapshot["end"], max(snapshot["calendar"])))
    start = end.replace(year=end.year - 5, day=28 if (end.month, end.day) == (2, 29) else end.day)
    dates = sorted(d for d in snapshot["calendar"] if start.isoformat() <= d <= end.isoformat())
    if len(dates) < 1100 or (date.fromisoformat(dates[0]) - start).days > 7:
        raise ValueError("Weekly fits need five years of overlapping market history.")
    return dates


def weekly_endpoints(dates):
    weeks = defaultdict(list)
    for i, day in enumerate(dates[1:], 1):
        weeks[date.fromisoformat(day).isocalendar()[:2]].append(i)
    # Remove the boundary weeks, which can be partial.
    complete = list(weeks.values())[1:-1]
    return np.array([week[0] - 1 for week in complete]), np.array([week[-1] for week in complete])


def equity_in_cny(prices, fx, dates):
    observations = sorted(prices)
    values = {}
    for day in dates:
        index = bisect_left(observations, day) - 1
        if index < 0 or day not in fx:
            continue
        observed_day = observations[index]
        if (date.fromisoformat(day) - date.fromisoformat(observed_day)).days <= 7:
            values[day] = prices[observed_day] * fx[day]
    return values


def compact_alternative(returns, target, names, weights, full_metrics, shrinkage):
    correlation = full_metrics["correlation"]
    if correlation is None:
        return None
    active = np.argsort(-weights)
    active = active[weights[active] > 1e-8]
    for size in COMPACT_SIZES:
        if size >= len(active):
            break
        ids = active[:size]
        subset = returns[:, ids]
        compact = fit(subset, target, preserve_variances=True, fixed_shrinkage=shrinkage)
        metrics = tracking_metrics(target, subset @ compact, 52)
        if (metrics["correlation"] is not None
                and metrics["correlation"] >= correlation - COMPACT_CORRELATION_LOSS
                and metrics["trackingError"] <= full_metrics["trackingError"] * (1 + COMPACT_RMSE_INCREASE)):
            return {
                "holdings": [{"ticker": names[ids[i]], "weight": float(compact[i])}
                             for i in np.argsort(-compact) if compact[i] > 0],
                "metrics": metrics,
            }
    return None


def weekly_fit(snapshot, cache, target):
    if target not in cached_targets(cache):
        raise ValueError("The selected target has no validated weekly price history in the current cache.")
    dates = five_year_dates(snapshot)
    if (dates[0], dates[-1]) != (cache.get("start"), cache.get("end")):
        raise ValueError("Rebuild the weekly cache for the current China stock snapshot.")
    equity = target in EQUITIES
    fund_names = (*BOND_ETFS, *BOND_FUNDS, *(EQUITY_ETFS if equity else ()))
    stocks = {symbol: [series.get(day) for day in dates] for symbol, series in snapshot["local"].items()}
    stock_names, stock_levels, _, valid, excluded = screen_holdings(
        stocks, quality_exclusions=snapshot.get("qualityExclusions")
    )
    if valid.all(axis=1).mean() < .98:
        raise ValueError("The eligible China stock histories do not share enough valid daily observations.")
    fund_levels = np.array([[cache["funds"][symbol].get(day, np.nan) for symbol in fund_names] for day in dates])
    if equity:
        fx = cache["spot"]["USD"]
        target_levels = equity_in_cny(cache["equity"][target], fx, dates)
    else:
        target_levels = cache["spot" if target in CLOSE_CURRENCIES else "noon"][target]
    lo, hi = weekly_endpoints(dates)
    target_array = np.array([target_levels.get(day, np.nan) for day in dates])
    prices = np.column_stack((stock_levels, fund_levels))
    with np.errstate(divide="ignore", invalid="ignore"):
        weekly_returns = prices[hi] / prices[lo] - 1
        weekly_target = target_array[hi] / target_array[lo] - 1
    valid_returns = np.isfinite(weekly_returns) & (weekly_returns > -1)
    matched = (valid_returns.all(axis=1) & np.isfinite(weekly_target) & (weekly_target > -1))
    if target in NOON_CURRENCIES:
        # Give the New York currency comparisons a single shared calendar.
        for symbol in NOON_CURRENCIES:
            quote = cache["noon"][symbol]
            matched &= [dates[a] in quote and dates[b] in quote for a, b in zip(lo, hi)]
    if np.sum(matched) < 230 or matched.mean() < .90:
        raise ValueError("The weekly inputs do not share sufficient complete weeks across the five-year window.")
    x, y = weekly_returns[matched], weekly_target[matched]
    names = [*map(str, stock_names), *fund_names]
    scaled = x / np.sqrt(len(y))
    gram = scaled @ scaled.T if x.shape[1] > len(y) else scaled.T @ scaled
    shrinkage = estimate_shrinkage(scaled, gram)
    w = fit(x, y, preserve_variances=True, fixed_shrinkage=shrinkage)
    returns = x @ w
    fit_metrics = tracking_metrics(y, returns, 52)
    index = 100 * np.r_[1, np.cumprod(1 + returns)]
    compare = x[:, -len(fund_names):]
    fund_metrics = [tracking_metrics(y, column, 52) for column in compare.T]
    strongest = max(
        range(len(fund_names)),
        key=lambda i: fund_metrics[i]["correlation"] if fund_metrics[i]["correlation"] is not None else -2,
    )
    simple_funds = EQUITY_ETFS if equity else (*BOND_ETFS, "007360")
    simple = compare[:, [fund_names.index(symbol) for symbol in simple_funds]]
    simple_returns = simple @ fit(simple, y, preserve_variances=True)
    return {
        "method": "historical-fit", "frequency": "weekly", "research": True, "preview": False,
        "dates": [dates[lo[matched][0]], *np.asarray(dates)[hi[matched]].tolist()],
        "historyStart": dates[0], "historyEnd": dates[-1], "historySessions": len(dates),
        "targetIndex": (100 * np.r_[1, np.cumprod(1 + y)]).tolist(),
        "portfolioIndex": index.tolist(),
        "holdings": [{"ticker": names[i], "weight": float(w[i])}
                     for i in np.argsort(-w) if w[i] > 0],
        "metrics": {**fit_metrics,
                    "maxDrawdown": float(np.min(index / np.maximum.accumulate(index) - 1) * 100)},
        "compact": compact_alternative(x, y, names, w, fit_metrics, shrinkage),
        "equalWeightMetrics": tracking_metrics(y, x.mean(1), 52),
        "standalone": {"ticker": fund_names[strongest], **fund_metrics[strongest]},
        "simpleBlend": {"tickers": list(simple_funds), **tracking_metrics(y, simple_returns, 52)},
        "cashMetrics": tracking_metrics(y, np.zeros_like(y), 52),
        "fitSessions": len(y), "excludedSessions": int((~matched).sum()),
        "candidateCount": len(stocks) + len(fund_names), "eligibleCount": len(names),
        "excludedHoldings": excluded,
        "source": snapshot["source"] + " · Eastmoney fund and ETF histories" + (" · Yahoo Finance equity history" if equity else ""),
        "fxSource": "Federal Reserve H.10 New York noon crosses" if target in NOON_CURRENCIES else "CFETS 15:00 Beijing spot",
        "universe": "China A-shares, locally listed ETFs and RMB bond funds",
        "targetConvention": (
            "Latest available US adjusted close before the China session, multiplied by USD/CNY at 15:00 Beijing before taking returns."
            if equity else "Simple returns of CNY per unit of foreign currency."
        ),
    }
