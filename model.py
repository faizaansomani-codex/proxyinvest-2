"""Full-history daily replication using the methodology in USDBRL_Math_EN."""
import numpy as np


def project_simplex(values):
    ordered = np.sort(values)[::-1]
    offsets = (np.cumsum(ordered) - 1) / np.arange(1, len(values) + 1)
    threshold = offsets[np.flatnonzero(ordered > offsets)[-1]]
    return np.maximum(values - threshold, 0)


def fit(returns, target):
    rows, columns = returns.shape
    # The two Gram matrices have the same nonzero eigenvalues and Frobenius
    # norm. Use the smaller one to calculate Ledoit–Wolf shrinkage, and apply
    # the larger one as two matrix products when the universe is wider.
    scaled = np.ascontiguousarray(returns / np.sqrt(rows))
    cross = scaled.T @ (target / np.sqrt(rows))
    wide = columns > rows
    gram = scaled @ scaled.T if wide else scaled.T @ scaled
    trace = np.trace(gram)
    mean = trace / columns
    gram_norm = np.sum(gram ** 2)
    distance = max(0.0, gram_norm - trace * mean)
    squared_rows = np.sum(scaled ** 2, axis=1)
    variance = (np.sum(squared_rows ** 2) - gram_norm / rows)
    shrinkage = np.clip(variance / distance, 0, 1) if distance else 0
    empirical, ridge = 1 - shrinkage, shrinkage * mean
    scale = empirical * np.linalg.eigvalsh(gram)[-1] + ridge

    def curvature(w):
        if wide:
            return empirical * (scaled.T @ (scaled @ w)) + ridge * w
        return empirical * (gram @ w) + ridge * w

    weights = np.full(columns, 1 / columns)
    if scale <= 0:
        return weights
    momentum, acceleration = weights, 1.0

    def objective(w):
        return w @ curvature(w) - 2 * cross @ w

    for _ in range(20000):
        candidate = project_simplex(momentum - (curvature(momentum) - cross) / scale)
        if objective(candidate) > objective(weights) + 1e-15:
            acceleration = 1.0
            candidate = project_simplex(weights - (curvature(weights) - cross) / scale)
        residual = project_simplex(candidate - (curvature(candidate) - cross) / scale) - candidate
        if np.linalg.norm(residual, 1) < 1e-9:
            return candidate
        next_acceleration = (1 + np.sqrt(1 + 4 * acceleration ** 2)) / 2
        momentum = candidate + (acceleration - 1) / next_acceleration * (candidate - weights)
        weights, acceleration = candidate, next_acceleration
    raise ValueError("The optimizer did not converge for this training window.")


def historical_fit(dates, local, target, preview=False, quality_exclusions=None):
    symbols = sorted(local)
    if len(dates) < 16:
        raise ValueError("At least 15 daily returns are required for a short historical preview.")
    levels = np.asarray([local[symbol] for symbol in symbols], dtype=float).T
    with np.errstate(divide="ignore", invalid="ignore"):
        returns = levels[1:] / levels[:-1] - 1
        target = np.asarray(target, dtype=float)
        target = target[1:] / target[:-1] - 1
    if not np.all(np.isfinite(target)) or np.any(target <= -1):
        raise ValueError("The target contains missing or invalid prices.")

    valid = np.isfinite(returns) & (returns > -1)
    # Only the legacy sandbox uses an automatic jump flag. Imported data must
    # already have unresolved corporate actions reconciled by the operator.
    jumps = np.any(valid & (np.abs(returns) > .35), axis=0) if preview else np.zeros(len(symbols), bool)
    spans_window = np.all(np.isfinite(levels[[0, -1], :]), axis=0)
    gaps = np.mean(~valid, axis=0) > .02
    quality_exclusions = quality_exclusions or {}
    verified = np.array([symbol not in quality_exclusions for symbol in symbols])
    eligible = spans_window & ~gaps & ~jumps & verified
    excluded = []
    for i in np.flatnonzero(~eligible):
        if not spans_window[i]:
            reason = "History does not span the selected window"
        elif not verified[i]:
            reason = quality_exclusions[symbols[i]]
        elif jumps[i]:
            reason = "Unverified daily move above 35% in the sandbox feed"
        else:
            reason = "Over 2% of daily returns are missing"
        excluded.append({"ticker": symbols[i], "reason": reason})
    if not eligible.any():
        raise ValueError("No holdings passed the full-window data checks.")

    sample = returns[:, eligible]
    common = np.all(valid[:, eligible], axis=1)
    if np.sum(common) < 15 or np.mean(common) < .98:
        raise ValueError("The eligible universe shares too few valid return dates. Reconcile missing prices before fitting.")
    observed = target[common]
    sample = sample[common]
    weights = fit(sample, observed)
    portfolio = sample @ weights
    names = np.asarray(symbols)[eligible]
    target_index = 100 * np.r_[1, np.cumprod(1 + observed)]
    portfolio_index = 100 * np.r_[1, np.cumprod(1 + portfolio)]
    def tracking_metrics(series):
        gap = observed - series
        return {
            "correlation": float(np.corrcoef(observed, series)[0, 1]) if observed.std() and series.std() else None,
            "trackingError": float(np.sqrt(252 * np.mean(gap ** 2)) * 100),
            "rSquared": float(1 - np.sum(gap ** 2) / np.sum((observed - observed.mean()) ** 2)) if observed.std() else None,
        }

    equal_weight = sample.mean(axis=1)
    return {
        "method": "historical-fit",
        "dates": [dates[0], *np.asarray(dates[1:])[common].tolist()],
        "targetIndex": target_index.tolist(),
        "portfolioIndex": portfolio_index.tolist(),
        "holdings": [{"ticker": str(names[i]), "weight": float(weights[i])}
                     for i in np.argsort(-weights) if weights[i] > 0],
        "metrics": {
            **tracking_metrics(portfolio),
            "maxDrawdown": float(np.min(portfolio_index / np.maximum.accumulate(portfolio_index) - 1) * 100),
        },
        "equalWeightMetrics": tracking_metrics(equal_weight),
        "fitSessions": len(observed),
        "excludedSessions": int(np.sum(~common)),
        "candidateCount": len(symbols),
        "eligibleCount": len(names),
        "excludedHoldings": excluded,
    }
