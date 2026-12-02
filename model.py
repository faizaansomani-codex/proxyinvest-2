"""Full-history daily replication using the methodology in USDBRL_Math_EN."""
import numpy as np


def project_simplex(values):
    ordered = np.sort(values)[::-1]
    offsets = (np.cumsum(ordered) - 1) / np.arange(1, len(values) + 1)
    threshold = offsets[np.flatnonzero(ordered > offsets)[-1]]
    return np.maximum(values - threshold, 0)


def fit_on_support(scaled, cross, empirical, ridge, curvature, scale):
    from scipy.optimize import minimize

    columns = len(cross)
    diagonal = empirical * np.sum(scaled ** 2, axis=0) + ridge
    active = set(np.argsort(diagonal - 2 * cross)[:60])
    for _ in range(25):
        indices = np.array(sorted(active))
        block = scaled[:, indices]
        # Work in squared-percent units so the solver tolerance is
        # meaningful for the smallest weekly-return instruments.
        hessian = 10000 * (empirical * (block.T @ block) + np.diag(ridge[indices]))
        linear = 10000 * cross[indices]
        result = minimize(
            lambda w: 0.5 * w @ hessian @ w - linear @ w,
            np.full(len(indices), 1 / len(indices)),
            jac=lambda w: hessian @ w - linear,
            method="SLSQP",
            bounds=[(0, 1)] * len(indices),
            constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1, "jac": lambda w: np.ones_like(w)}],
            options={"ftol": 1e-13, "maxiter": 500},
        )
        if not result.success or not np.isclose(result.x.sum(), 1, atol=1e-8, rtol=0):
            return None
        candidate = np.zeros(columns)
        candidate[indices] = result.x
        support = np.flatnonzero(result.x > 1e-8)
        block = hessian[np.ix_(support, support)]
        try:
            solution, budget = np.linalg.solve(block, np.column_stack((linear[support], np.ones(len(support))))).T
        except np.linalg.LinAlgError:
            pass
        else:
            refined = solution - budget * ((solution.sum() - 1) / budget.sum())
            if np.all(refined >= 0):
                candidate.fill(0)
                candidate[indices[support]] = refined
        gradient = curvature(candidate) - cross
        # Test the full simplex, including assets outside this support.
        projected = project_simplex(candidate - gradient / scale)
        if np.linalg.norm(projected - candidate, 1) < 3e-8:
            return candidate
        threshold = np.median(gradient[candidate > 1e-7])
        missing = np.argsort(gradient)
        additions = [i for i in missing if i not in active and gradient[i] < threshold - 1e-12][:35]
        if not additions:
            return None
        active.update(additions)
    return None


def estimate_shrinkage(scaled, gram):
    rows, columns = scaled.shape
    trace = np.trace(gram)
    gram_norm = np.sum(gram ** 2)
    distance = max(0.0, gram_norm - trace ** 2 / columns)
    squared_rows = np.sum(scaled ** 2, axis=1)
    variance = np.sum(squared_rows ** 2) - gram_norm / rows
    return np.clip(variance / distance, 0, 1) if distance else 0


def fit(returns, target, *, preserve_variances=False, fixed_shrinkage=None):
    rows, columns = returns.shape
    # The two Gram matrices have the same nonzero eigenvalues and Frobenius
    # norm. Use the smaller one to calculate Ledoit–Wolf shrinkage, and apply
    # the larger one as two matrix products when the universe is wider.
    scaled = np.ascontiguousarray(returns / np.sqrt(rows))
    cross = scaled.T @ (target / np.sqrt(rows))
    wide = columns > rows
    gram = scaled @ scaled.T if wide else scaled.T @ scaled
    mean = np.trace(gram) / columns
    shrinkage = estimate_shrinkage(scaled, gram) if fixed_shrinkage is None else fixed_shrinkage
    empirical = 1 - shrinkage
    ridge = shrinkage * (np.sum(scaled ** 2, axis=0) if preserve_variances else mean)
    scale = empirical * np.linalg.eigvalsh(gram)[-1] + np.max(ridge)

    def curvature(w):
        if wide:
            return empirical * (scaled.T @ (scaled @ w)) + ridge * w
        return empirical * (gram @ w) + ridge * w

    weights = np.full(columns, 1 / columns)
    if scale <= 0:
        return weights
    if preserve_variances and columns > 60:
        supported = fit_on_support(scaled, cross, empirical, ridge, curvature, scale)
        if supported is not None:
            return supported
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


def tracking_metrics(observed, series, periods=252):
    gap = observed - series
    target_variance = np.var(observed)
    return {
        "correlation": float(np.corrcoef(observed, series)[0, 1]) if target_variance and series.std() else None,
        "trackingError": float(np.sqrt(periods * np.mean(gap ** 2)) * 100),
        "rSquared": float(1 - np.mean(gap ** 2) / target_variance) if target_variance else None,
        "beta": float(np.mean((observed - observed.mean()) * (series - series.mean())) / target_variance)
        if target_variance else None,
    }


def screen_holdings(local, preview=False, quality_exclusions=None):
    symbols = sorted(local)
    levels = np.asarray([local[symbol] for symbol in symbols], dtype=float).T
    with np.errstate(divide="ignore", invalid="ignore"):
        returns = levels[1:] / levels[:-1] - 1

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
    return np.asarray(symbols)[eligible], levels[:, eligible], returns[:, eligible], valid[:, eligible], excluded


def historical_fit(dates, local, target, preview=False, quality_exclusions=None):
    if len(dates) < 16:
        raise ValueError("At least 15 daily returns are required for a short historical preview.")
    target = np.asarray(target, dtype=float)
    target = target[1:] / target[:-1] - 1
    if not np.all(np.isfinite(target)) or np.any(target <= -1):
        raise ValueError("The target contains missing or invalid prices.")
    names, _, sample, valid, excluded = screen_holdings(local, preview, quality_exclusions)
    common = np.all(valid, axis=1)
    if np.sum(common) < 15 or np.mean(common) < .98:
        raise ValueError("The eligible universe shares too few valid return dates. Reconcile missing prices before fitting.")
    observed = target[common]
    sample = sample[common]
    weights = fit(sample, observed)
    portfolio = sample @ weights
    target_index = 100 * np.r_[1, np.cumprod(1 + observed)]
    portfolio_index = 100 * np.r_[1, np.cumprod(1 + portfolio)]
    equal_weight = sample.mean(axis=1)
    return {
        "method": "historical-fit",
        "dates": [dates[0], *np.asarray(dates[1:])[common].tolist()],
        "targetIndex": target_index.tolist(),
        "portfolioIndex": portfolio_index.tolist(),
        "holdings": [{"ticker": str(names[i]), "weight": float(weights[i])}
                     for i in np.argsort(-weights) if weights[i] > 0],
        "metrics": {
            **tracking_metrics(observed, portfolio),
            "maxDrawdown": float(np.min(portfolio_index / np.maximum.accumulate(portfolio_index) - 1) * 100),
        },
        "equalWeightMetrics": tracking_metrics(observed, equal_weight),
        "fitSessions": len(observed),
        "excludedSessions": int(np.sum(~common)),
        "candidateCount": len(local),
        "eligibleCount": len(names),
        "excludedHoldings": excluded,
    }
