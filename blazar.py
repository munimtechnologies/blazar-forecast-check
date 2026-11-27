# SPDX-License-Identifier: Apache-2.0
# blazar-forecast-check: grading logic (standard library only).
# By MV2 of Munim, Inc. (mv2@munimtech.com); made with AI agents working in his name.
"""Out-of-sample test of published gamma-ray flare forecasts for periodic blazar candidates.

All rules are fixed in PREREGISTRATION.md (2026-11-27). This module holds the pure
functions; job.py does the downloads and writes the outputs.
"""
import math

MET_EPOCH_MJD = 51910.0          # Fermi MET 0 = 2001-01-01 00:00:00 UTC
DAYS_PER_YEAR = 365.25
TRAIN_END_MJD = 61043.0          # Penil et al. 2026 used 212 30-day LCR bins, i.e. data to ~2026-01-01
Q_HIGH = 0.75                    # "high state" quantile of training-span detected fluxes
TIMING_FRACTION = 0.10           # strict timing tolerance, fraction of the period

# Kun et al. 2024 (ApJL; arXiv:2311.03924) Table 2: centres and durations (MJD, days) of
# the four major gamma-ray flares of J1048+7143 (S5 1044+71), and their window for flare 5.
KUN_FLARES = [
    {"k": 1, "centre": 56554.0, "duration": 568.0},
    {"k": 2, "centre": 57721.0, "duration": 450.0},
    {"k": 3, "centre": 58842.0, "duration": 385.0},
    {"k": 4, "centre": 59958.0, "duration": 756.0},
]
KUN_WINDOW = (60379.0, 61350.0)  # "between MJD 60379 (2024 March 10) and MJD 61350 (2026 Nov 6)"


def met_to_mjd(met):
    return MET_EPOCH_MJD + float(met) / 86400.0


def month_to_mjd(yyyy_mm):
    """Mid-month (the 15th, 00:00 UTC) of a 'YYYY-MM' forecast, as MJD."""
    y, m = (int(x) for x in yyyy_mm.split("-"))
    return float(date_to_mjd(y, m, 15))


def date_to_mjd(y, m, d):
    # Fliegel-Van Flandern JD at noon, minus 2400000.5 gives MJD of 00:00 UTC.
    a = (14 - m) // 12
    yy = y + 4800 - a
    mm = m + 12 * a - 3
    jdn = d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - yy // 100 + yy // 400 - 32045
    return jdn - 2400001


def parse_lcr(js):
    """Turn an LCR lightCurveData JSON object into a list of detected bins.

    Each bin: {"mjd", "flux", "lo", "hi", "ts"}. A bin counts as detected if it has a
    'flux' entry, its TS is >= 4 and its fit converged (fit_convergence == 0) when given.
    Returns (detected_bins, n_upper_limits).
    """
    ts = {int(round(t)): v for t, v in js.get("ts", [])}
    conv = {int(round(t)): v for t, v in js.get("fit_convergence", [])}
    err = {int(round(r[0])): (r[1], r[2]) for r in js.get("flux_error", []) if len(r) >= 3}
    out = []
    for t, f in js.get("flux", []):
        key = int(round(t))
        tsv = ts.get(key)
        if tsv is None or tsv < 4:
            continue
        if conv.get(key, 0) != 0:
            continue
        lo, hi = err.get(key, (float("nan"), float("nan")))
        out.append({"mjd": met_to_mjd(t), "flux": float(f), "lo": float(lo), "hi": float(hi), "ts": float(tsv)})
    out.sort(key=lambda b: b["mjd"])
    return out, len(js.get("flux_upper_limits", []))


def last_tag_mjd(js):
    """Time tag (MJD) of the latest bin of any kind (detection or upper limit)."""
    tags = [t for t, _ in js.get("ts", [])] + [r[0] for r in js.get("flux_upper_limits", []) if r]
    return met_to_mjd(max(tags)) if tags else float("-inf")


CLOSE_SLACK_DAYS = 30.0          # a window counts as closed once a bin is tagged within 30 d of its end


def is_closed(last_mjd, window_end):
    return last_mjd >= window_end - CLOSE_SLACK_DAYS


def quantile_nearest_rank(values, q):
    """Nearest-rank quantile: sorted ascending, element ceil(q*n)-1 (q in (0, 1])."""
    s = sorted(values)
    if not s:
        return float("nan")
    idx = max(0, min(len(s) - 1, int(math.ceil(q * len(s))) - 1))
    return s[idx]


def in_range(bins, lo, hi):
    return [b for b in bins if lo <= b["mjd"] <= hi]


def window_max(bins):
    return max(bins, key=lambda b: b["flux"]) if bins else None


def penil_rule(bins, t_pred, period_yr):
    """Penil et al. 2026 Sect. 8.1 as written: window +-W (W = 0.20 T), evaluable with >= 2
    measurements, observed peak = maximum flux in the window, compatible if
    |t_obs - t_pred| <= max(60 d, 0.20 T). Uses ALL bins (in- and out-of-sample)."""
    T = period_yr * DAYS_PER_YEAR
    W = 0.20 * T
    tol = max(60.0, 0.20 * T)
    win = in_range(bins, t_pred - W, t_pred + W)
    if len(win) < 2:
        return {"evaluable": False, "n": len(win), "W_days": W, "tol_days": tol}
    m = window_max(win)
    d = m["mjd"] - t_pred
    return {"evaluable": True, "n": len(win), "W_days": W, "tol_days": tol,
            "t_obs": m["mjd"], "flux_obs": m["flux"], "dt_days": d,
            "compatible": abs(d) <= tol,
            "passes_by_construction": tol >= W}


def oos_forecast(bins, t_pred, period_yr, train_end=TRAIN_END_MJD, last_mjd=None):
    """Our out-of-sample grade of a Penil forecast (PREREGISTRATION.md, test P).

    Only bins after train_end inside the Penil window count. q75 is computed from detected
    training-span bins. Outcomes: NOT_EVALUABLE (< 4 new bins in the window or the window
    not yet closed), MET (new-bin maximum >= q75 and within 0.10 T of t_pred),
    HIGH_STATE_OFF_TIME (>= q75 but further than 0.10 T), MISSED (no new bin >= q75).
    """
    T = period_yr * DAYS_PER_YEAR
    W = 0.20 * T
    train = [b["flux"] for b in bins if b["mjd"] <= train_end]
    q75 = quantile_nearest_rank(train, Q_HIGH)
    lo, hi = t_pred - W, t_pred + W
    new = [b for b in in_range(bins, lo, hi) if b["mjd"] > train_end]
    if last_mjd is None:
        last_mjd = bins[-1]["mjd"] if bins else float("-inf")
    last = last_mjd
    res = {"t_pred": t_pred, "W_days": W, "window": [lo, hi], "q75_train": q75,
           "n_train": len(train), "n_new_in_window": len(new), "last_bin_mjd": last,
           "window_closed": is_closed(last, hi)}
    if not res["window_closed"]:
        m = window_max(new)
        res["outcome"] = "NOT_EVALUABLE"
        res["why"] = "window not yet closed"
        if m:
            res.update({"interim_t_max": m["mjd"], "interim_flux_max": m["flux"],
                        "interim_over_q75": m["flux"] / q75 if q75 == q75 and q75 > 0 else None})
        return res
    if len(new) < 4:
        res["outcome"] = "NOT_EVALUABLE"
        res["why"] = "fewer than 4 detected new bins in the window"
        return res
    m = window_max(new)
    res.update({"t_max": m["mjd"], "flux_max": m["flux"], "dt_days": m["mjd"] - t_pred,
                "over_q75": m["flux"] / q75 if q75 > 0 else None,
                "n_new_ge_q75": sum(1 for b in new if b["flux"] >= q75)})
    if m["flux"] < q75:
        res["outcome"] = "MISSED"
    elif abs(m["mjd"] - t_pred) <= TIMING_FRACTION * T:
        res["outcome"] = "MET"
    else:
        res["outcome"] = "HIGH_STATE_OFF_TIME"
    return res


def kun_thresholds(bins, flares=KUN_FLARES):
    """Peak monthly flux inside each Kun flare (centre +- duration/2); Q_major is the
    smallest of these, i.e. a flare as strong as the weakest of the four major ones."""
    peaks = []
    for f in flares:
        win = in_range(bins, f["centre"] - f["duration"] / 2.0, f["centre"] + f["duration"] / 2.0)
        m = window_max(win)
        peaks.append({"k": f["k"], "n": len(win), "t_peak": m["mjd"] if m else None,
                      "flux_peak": m["flux"] if m else None})
    vals = [p["flux_peak"] for p in peaks if p["flux_peak"] is not None]
    return peaks, (min(vals) if len(vals) == len(flares) else float("nan"))


def kun_forecast(bins, window=KUN_WINDOW, flares=KUN_FLARES, last_mjd=None):
    """Test K (PREREGISTRATION.md): a fifth major flare = a detected bin in Kun's window
    with flux >= Q_major. Outcomes MET / PARTIAL (>= half of Q_major but < Q_major) / MISSED /
    NOT_EVALUABLE (window not closed, Q_major undefined, or < 8 detected bins in window)."""
    peaks, qmaj = kun_thresholds(bins, flares)
    win = in_range(bins, window[0], window[1])
    if last_mjd is None:
        last_mjd = bins[-1]["mjd"] if bins else float("-inf")
    last = last_mjd
    res = {"previous_peaks": peaks, "q_major": qmaj, "window": list(window),
           "n_in_window": len(win), "last_bin_mjd": last}
    if qmaj != qmaj or not is_closed(last, window[1]) or len(win) < 8:
        res["outcome"] = "NOT_EVALUABLE"
        return res
    m = window_max(win)
    res.update({"t_max": m["mjd"], "flux_max": m["flux"], "over_q_major": m["flux"] / qmaj,
                "n_ge_q_major": sum(1 for b in win if b["flux"] >= qmaj)})
    if m["flux"] >= qmaj:
        res["outcome"] = "MET"
    elif m["flux"] >= 0.5 * qmaj:
        res["outcome"] = "PARTIAL"
    else:
        res["outcome"] = "MISSED"
    return res


def base_rate(bins, width_days, threshold, end=TRAIN_END_MJD, step=30.0):
    """Chance calibration: fraction of windows of the given width, slid in 30-day steps
    across the training span, that contain a detected bin >= threshold."""
    train = [b for b in bins if b["mjd"] <= end]
    if not train or threshold != threshold:
        return None
    start, stop = train[0]["mjd"], end - width_days
    n = hit = 0
    t = start
    while t <= stop:
        n += 1
        if any(b["flux"] >= threshold for b in in_range(train, t, t + width_days)):
            hit += 1
        t += step
    return {"n_windows": n, "fraction_hit": (hit / n) if n else None, "width_days": width_days}
