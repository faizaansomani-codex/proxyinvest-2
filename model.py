"""Daily walk-forward replication using the methodology in USDBRL_Math_EN."""
import numpy as np


def project_simplex(values):
    ordered = np.sort(values)[::-1]
    offsets = (np.cumsum(ordered) - 1) / np.arange(1, len(values) + 1)
    threshold = offsets[np.flatnonzero(ordered > offsets)[-1]]
    return np.maximum(values - threshold, 0)


def fit(returns, target):
    rows, columns = returns.shape
    gram = returns.T @ returns / rows
    cross = returns.T @ target / rows
    prior = np.eye(columns) * np.trace(gram) / columns
    distance = np.sum((gram - prior) ** 2)
    variance = (np.sum(np.sum(returns ** 2, axis=1) ** 2) -
                rows * np.sum(gram ** 2)) / rows ** 2
    shrinkage = np.clip(variance / distance, 0, 1) if distance else 0
    hessian = (1 - shrinkage) * gram + shrinkage * prior
    scale = np.linalg.eigvalsh(hessian)[-1]
    weights = np.full(columns, 1 / columns)
    if scale <= 0:
        return weights
    momentum, acceleration = weights, 1.0

    def objective(w):
        return w @ hessian @ w - 2 * cross @ w

    for _ in range(20000):
        candidate = project_simplex(momentum - (hessian @ momentum - cross) / scale)
        if objective(candidate) > objective(weights) + 1e-15:
            acceleration = 1.0
            candidate = project_simplex(weights - (hessian @ weights - cross) / scale)
        residual = project_simplex(candidate - (hessian @ candidate - cross) / scale) - candidate
        if np.linalg.norm(residual, 1) < 1e-9:
            return candidate
        next_acceleration = (1 + np.sqrt(1 + 4 * acceleration ** 2)) / 2
        momentum = candidate + (acceleration - 1) / next_acceleration * (candidate - weights)
        weights, acceleration = candidate, next_acceleration
    raise ValueError("The optimizer did not converge for this training window.")


def backtest(dates, local, target, window, rebalance=21):
    symbols = sorted(local)
    levels = np.asarray([local[symbol] for symbol in symbols], dtype=float).T
    with np.errstate(divide="ignore", invalid="ignore"):
        returns = levels[1:] / levels[:-1] - 1
    returns[(~np.isfinite(returns)) | (np.abs(returns) > .35)] = np.nan
    target = np.asarray(target, dtype=float)
    target = target[1:] / target[:-1] - 1
    if len(target) < window + 15:
        raise ValueError(f"At least {window + 15} aligned daily returns are required.")
    if not np.all(np.isfinite(target)):
        raise ValueError("The target contains missing or invalid prices.")

    def calibrate(stop):
        sample = returns[stop-window:stop]
        eligible = np.mean(~np.isfinite(sample), axis=0) <= .02
        if not eligible.any():
            raise ValueError(f"No holdings passed the data checks at {dates[stop]}.")
        weights = np.zeros(len(symbols))
        weights[eligible] = fit(np.nan_to_num(sample[:, eligible]), target[stop-window:stop])
        return weights

    realized, turnovers = [], []
    missing_held = 0
    for day in range(window, len(target)):
        if (day - window) % rebalance == 0:
            new = calibrate(day)
            if day > window:
                turnovers.append(np.abs(new - weights).sum() / 2)
            weights = new
        missing_held += int(np.sum((weights > 1e-9) & ~np.isfinite(returns[day])))
        daily = np.nan_to_num(returns[day])
        pnl = float(weights @ daily)
        realized.append(pnl)
        weights *= (1 + daily) / (1 + pnl)

    current = calibrate(len(target))
    observed = target[window:]
    portfolio = np.asarray(realized)
    target_index = 100 * np.r_[1, np.cumprod(1 + observed)]
    portfolio_index = 100 * np.r_[1, np.cumprod(1 + portfolio)]
    gap = observed - portfolio
    correlation = float(np.corrcoef(observed, portfolio)[0, 1]) if observed.std() and portfolio.std() else None
    return {
        "dates": dates[window:], "targetIndex": target_index.tolist(),
        "portfolioIndex": portfolio_index.tolist(),
        "holdings": [{"ticker": symbols[i], "weight": float(current[i])}
                     for i in np.argsort(-current) if current[i] > 1e-10],
        "metrics": {
            "correlation": correlation,
            "trackingError": float(np.sqrt(252 * np.mean(gap ** 2)) * 100),
            "cumulativeGap": float(portfolio_index[-1] - target_index[-1]),
            "maxDrawdown": float(np.min(portfolio_index / np.maximum.accumulate(portfolio_index) - 1) * 100),
            "annualizedTurnover": float(np.mean(turnovers) * 252 / rebalance * 100) if turnovers else None,
            "rSquared": float(1 - np.sum(gap ** 2) / np.sum((observed - observed.mean()) ** 2)) if observed.std() else None,
        },
        "trainingSessions": window,
        "evaluationSessions": len(portfolio),
        "missingHeldReturns": missing_held,
    }
