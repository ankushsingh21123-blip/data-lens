"""Descriptive statistics and simple ML helpers written from scratch (no numpy/pandas)."""
import math

def _clean(values):
    out = []
    for v in values:
        try:
            out.append(float(v))
        except (TypeError, ValueError):
            continue
    return out

def mean(xs):
    xs = _clean(xs)
    return sum(xs) / len(xs) if xs else None

def median(xs):
    xs = sorted(_clean(xs))
    n = len(xs)
    if not n:
        return None
    mid = n // 2
    return xs[mid] if n % 2 else (xs[mid - 1] + xs[mid]) / 2

def variance(xs, sample=True):
    xs = _clean(xs)
    n = len(xs)
    if n < 2:
        return 0.0
    m = sum(xs) / n
    return sum((x - m) ** 2 for x in xs) / (n - 1 if sample else n)

def std(xs, sample=True):
    return math.sqrt(variance(xs, sample))

def quantile(xs, q):
    xs = sorted(_clean(xs))
    if not xs or not 0 <= q <= 1:
        return None
    pos = q * (len(xs) - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return xs[lo]
    return xs[lo] + (xs[hi] - xs[lo]) * (pos - lo)

def describe(xs):
    xs_c = _clean(xs)
    if not xs_c:
        return None
    return {
        "count": len(xs_c),
        "mean": round(mean(xs_c), 4),
        "median": round(median(xs_c), 4),
        "std": round(std(xs_c), 4),
        "min": min(xs_c),
        "max": max(xs_c),
        "q25": round(quantile(xs_c, 0.25), 4),
        "q75": round(quantile(xs_c, 0.75), 4),
    }

def pearson(x, y):
    pairs = [(float(a), float(b)) for a, b in zip(x, y) if _clean([a]) and _clean([b])]
    n = len(pairs)
    if n < 2:
        return None
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    mx, my = mean(xs), mean(ys)
    num = sum((a - mx) * (b - my) for a, b in pairs)
    den = math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys))
    return round(num / den, 4) if den else 0.0

def linear_regression(x, y):
    """Simple OLS from scratch. Returns slope, intercept, r_squared."""
    pairs = [(float(a), float(b)) for a, b in zip(x, y) if _clean([a]) and _clean([b])]
    n = len(pairs)
    if n < 2:
        return None
    xs = [p[0] for p in pairs]
    ys = [p[1] for p in pairs]
    mx, my = mean(xs), mean(ys)
    sxx = sum((a - mx) ** 2 for a in xs)
    if not sxx:
        return None
    sxy = sum((a - mx) * (b - my) for a, b in pairs)
    slope = sxy / sxx
    intercept = my - slope * mx
    ss_tot = sum((b - my) ** 2 for b in ys)
    ss_res = sum((b - (slope * a + intercept)) ** 2 for a, b in pairs)
    r2 = 1 - ss_res / ss_tot if ss_tot else 1.0
    return {"slope": round(slope, 6), "intercept": round(intercept, 6), "r_squared": round(r2, 4), "n": n}

def histogram(xs, bins=10):
    xs = _clean(xs)
    if not xs or bins < 1:
        return None
    lo, hi = min(xs), max(xs)
    if lo == hi:
        return [{"lo": lo, "hi": hi, "count": len(xs)}]
    width = (hi - lo) / bins
    counts = [0] * bins
    for x in xs:
        idx = min(int((x - lo) / width), bins - 1)
        counts[idx] += 1
    return [{"lo": round(lo + i * width, 4), "hi": round(lo + (i + 1) * width, 4), "count": counts[i]} for i in range(bins)]
