# SPDX-License-Identifier: Apache-2.0
# blazar-forecast-check: download Fermi-LAT LCR light curves and grade the forecasts.
# By MV2 of Munim, Inc. (mv2@munimtech.com); made with AI agents working in his name.
"""Usage: python job.py --out-dir OUT [--targets targets.json] [--raw-dir DIR]

Rules: PREREGISTRATION.md (frozen 2026-11-27 before any post-2025 light curve of the
targets was looked at). Standard library only.
"""
import argparse
import json
import os
import sys
import time
import urllib.parse
import urllib.request

import blazar as B

LCR = ("https://fermi.gsfc.nasa.gov/ssc/data/access/lat/LightCurveRepository/queryDB.php?"
       "typeOfRequest=lightCurveData&source_name={name}&cadence=monthly&flux_type=photon"
       "&index_type=fixed&ts_min=4")
T0 = time.time()


def log(msg):
    print("[%7.1fs] %s" % (time.time() - T0, msg), flush=True)


def fetch(fgl, raw_dir):
    path = os.path.join(raw_dir, fgl.replace(" ", "_").replace("+", "p") + "_monthly.json")
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        with open(path) as fh:
            return json.load(fh), path, "cached"
    url = LCR.format(name=urllib.parse.quote(fgl))
    last_err = None
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "blazar-forecast-check/0.1 (research)"})
            with urllib.request.urlopen(req, timeout=120) as r:
                body = r.read()
            js = json.loads(body.decode("utf-8"))
            if not js.get("flux"):
                raise ValueError("no 'flux' array in response (%d bytes)" % len(body))
            with open(path, "wb") as fh:
                fh.write(body)
            return js, path, "downloaded"
        except Exception as e:  # noqa: BLE001
            last_err = repr(e)
            log("fetch %s attempt %d failed: %s" % (fgl, attempt + 1, last_err))
            time.sleep(10 * (attempt + 1))
    raise RuntimeError("could not fetch %s: %s" % (fgl, last_err))


def write_csv(path, bins):
    with open(path, "w") as fh:
        fh.write("mjd,flux,flux_lo,flux_hi,ts\n")
        for b in bins:
            fh.write("%.3f,%.6e,%.6e,%.6e,%.2f\n" % (b["mjd"], b["flux"], b["lo"], b["hi"], b["ts"]))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--targets", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "targets.json"))
    ap.add_argument("--raw-dir", default=None)
    a = ap.parse_args(argv)
    os.makedirs(a.out_dir, exist_ok=True)
    raw_dir = a.raw_dir or os.path.join(a.out_dir, "raw")
    os.makedirs(raw_dir, exist_ok=True)
    with open(a.targets) as fh:
        cfg = json.load(fh)

    results = {"rules": "PREREGISTRATION.md (2026-11-27)", "train_end_mjd": B.TRAIN_END_MJD,
               "targets": [], "fetch_log": []}
    gates = {}
    lines = []
    for t in cfg["targets"]:
        try:
            js, path, how = fetch(t["fgl"], raw_dir)
        except Exception as e:  # noqa: BLE001
            results["fetch_log"].append({"fgl": t["fgl"], "ok": False, "error": str(e)})
            log("FAILED %s: %s" % (t["fgl"], e))
            if t["grade_now"]:
                gates["G1_" + t["name"]] = "FAIL (no data)"
            continue
        bins, n_ul = B.parse_lcr(js)
        last = B.last_tag_mjd(js)
        results["fetch_log"].append({"fgl": t["fgl"], "ok": True, "how": how, "file": os.path.basename(path),
                                     "n_detected": len(bins), "n_upper_limits": n_ul, "last_tag_mjd": last})
        slug = t["fgl"].replace("4FGL ", "").replace("+", "p").replace(".", "_")
        write_csv(os.path.join(a.out_dir, "lightcurve_%s.csv" % slug), bins)
        log("%s (%s): %d detected bins, %d upper limits, last tag MJD %.1f"
            % (t["name"], t["fgl"], len(bins), n_ul, last))
        rec = {"name": t["name"], "fgl": t["fgl"], "period_yr": t["period_yr"], "n_detected": len(bins),
               "n_upper_limits": n_ul, "last_tag_mjd": last, "forecasts": []}
        if t["grade_now"]:
            ok = len(bins) >= 150 and last >= 61300.0
            gates["G1_" + t["name"]] = "PASS" if ok else "FAIL (%d bins, last %.1f)" % (len(bins), last)
        for method in ("PF", "SSA"):
            for i, ym in enumerate(t.get(method, [])):
                tp = B.month_to_mjd(ym)
                f = {"method": method, "index": i + 1, "month": ym, "t_pred": tp}
                if tp - 0.2 * t["period_yr"] * B.DAYS_PER_YEAR > last:
                    f["outcome"] = "FUTURE"
                    rec["forecasts"].append(f)
                    continue
                f["penil_rule"] = B.penil_rule(bins, tp, t["period_yr"])
                f["oos"] = B.oos_forecast(bins, tp, t["period_yr"], last_mjd=last)
                f["outcome"] = f["oos"]["outcome"]
                q = f["oos"]["q75_train"]
                width = f["oos"]["window"][1] - max(B.TRAIN_END_MJD, f["oos"]["window"][0])
                f["base_rate_q75"] = B.base_rate(bins, width, q)
                rec["forecasts"].append(f)
                lines.append("%s %s %s (t_pred %.0f): %s" % (t["name"], method, ym, tp, f["outcome"]))
                log(lines[-1])
        if t.get("kun"):
            k = B.kun_forecast(bins, last_mjd=last)
            k["base_rate_q_major"] = B.base_rate(bins, B.KUN_WINDOW[1] - B.KUN_WINDOW[0], k["q_major"])
            q75 = B.quantile_nearest_rank([b["flux"] for b in bins if b["mjd"] <= B.TRAIN_END_MJD], B.Q_HIGH)
            g2 = all(p["flux_peak"] is not None and p["flux_peak"] >= q75 for p in k["previous_peaks"])
            gates["G2_kun_previous_flares_recovered"] = "PASS" if g2 else "FAIL"
            rec["kun"] = k
            lines.append("%s Kun et al. flare 5 (MJD %.0f-%.0f): %s" % (t["name"], B.KUN_WINDOW[0], B.KUN_WINDOW[1], k["outcome"]))
            log(lines[-1])
        results["targets"].append(rec)

    results["gates"] = gates
    results["outcome_lines"] = lines
    with open(os.path.join(a.out_dir, "results.json"), "w") as fh:
        json.dump(results, fh, indent=1)
    with open(os.path.join(a.out_dir, "summary.md"), "w") as fh:
        fh.write("# blazar-forecast-check results\n\n")
        fh.write("Gates: %s\n\n" % json.dumps(gates))
        for ln in lines:
            fh.write("- %s\n" % ln)
    log("GATES %s" % json.dumps(gates))
    log("OUTCOME " + " | ".join(lines))
    return 0 if all(v == "PASS" for v in gates.values()) else 2


if __name__ == "__main__":
    sys.exit(main())
