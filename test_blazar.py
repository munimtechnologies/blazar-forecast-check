# SPDX-License-Identifier: Apache-2.0
"""Unit tests for blazar.py (synthetic data only; no network). python -m unittest -v test_blazar"""
import math
import unittest

import blazar as B


def mk(mjds_fluxes):
    return [{"mjd": m, "flux": f, "lo": f * 0.9, "hi": f * 1.1, "ts": 25.0} for m, f in mjds_fluxes]


def periodic(t_start=54698.0, n=222, period_d=1132.0, peak=60000.0, base=1e-7, amp=6e-7, width=90.0):
    out = []
    for i in range(n):
        t = t_start + 30.0 * i
        ph = ((t - peak) / period_d) % 1.0
        d = min(ph, 1 - ph) * period_d
        out.append((t, base + amp * math.exp(-0.5 * (d / width) ** 2)))
    return mk(out)


class TestTime(unittest.TestCase):
    def test_met(self):
        self.assertAlmostEqual(B.met_to_mjd(0), 51910.0)
        self.assertAlmostEqual(B.met_to_mjd(240883201), 54698.0, places=3)

    def test_month(self):
        self.assertEqual(B.date_to_mjd(2026, 1, 1), 61041)
        self.assertEqual(B.date_to_mjd(2026, 11, 6), 61350)   # Kun et al. window end
        self.assertEqual(B.date_to_mjd(2024, 3, 10), 60379)   # Kun et al. window start
        self.assertEqual(B.month_to_mjd("2026-04"), 61145.0)


class TestParse(unittest.TestCase):
    def test_parse(self):
        js = {"ts": [[240883201, 30.0], [243475201, 2.0], [246067201, 9.0]],
              "flux": [[240883201, 3e-7], [243475201, 1e-8], [246067201, 2e-7]],
              "flux_error": [[240883201, 2.5e-7, 3.5e-7], [243475201, 0, 2e-8], [246067201, 1.5e-7, 2.5e-7]],
              "flux_upper_limits": [[248659201, 5e-8]],
              "fit_convergence": [[240883201, 0], [243475201, 0], [246067201, 1]]}
        bins, nul = B.parse_lcr(js)
        self.assertEqual(len(bins), 1)          # TS<4 dropped, non-converged dropped
        self.assertEqual(nul, 1)
        self.assertAlmostEqual(bins[0]["flux"], 3e-7)
        self.assertAlmostEqual(B.last_tag_mjd(js), B.met_to_mjd(248659201))


class TestStats(unittest.TestCase):
    def test_quantile(self):
        self.assertEqual(B.quantile_nearest_rank([1, 2, 3, 4], 0.75), 3)
        self.assertEqual(B.quantile_nearest_rank(list(range(1, 101)), 0.75), 75)

    def test_penil_rule_degenerate(self):
        bins = periodic()
        r = B.penil_rule(bins, 61145.0, 3.1)
        self.assertTrue(r["evaluable"])
        self.assertTrue(r["passes_by_construction"])
        self.assertTrue(r["compatible"])       # always, by construction, when 0.2T >= 60 d


class TestOOS(unittest.TestCase):
    def test_met_on_time(self):
        P = 3.1 * 365.25
        bins = periodic(period_d=P, peak=61145.0 - 3 * P)       # peaks repeat exactly at t_pred
        r = B.oos_forecast(bins, 61145.0, 3.1, last_mjd=61400.0)
        self.assertEqual(r["outcome"], "MET")

    def test_missed(self):
        P = 3.1 * 365.25
        bins = [b for b in periodic(period_d=P, peak=61145.0 - 3 * P)]
        for b in bins:
            if b["mjd"] > B.TRAIN_END_MJD:
                b["flux"] = 1e-7                                   # flat after training
        r = B.oos_forecast(bins, 61145.0, 3.1, last_mjd=61400.0)
        self.assertEqual(r["outcome"], "MISSED")

    def test_off_time(self):
        P = 3.1 * 365.25
        bins = periodic(period_d=P, peak=61145.0 - 3 * P)
        for b in bins:
            if b["mjd"] > B.TRAIN_END_MJD:
                b["flux"] = 7e-7 if abs(b["mjd"] - 61330.0) < 16 else 1e-7
        r = B.oos_forecast(bins, 61145.0, 3.1, last_mjd=61400.0)
        self.assertEqual(r["outcome"], "HIGH_STATE_OFF_TIME")

    def test_not_closed(self):
        bins = periodic()
        r = B.oos_forecast(bins, 61145.0, 3.1, last_mjd=61300.0)
        self.assertEqual(r["outcome"], "NOT_EVALUABLE")


class TestKun(unittest.TestCase):
    def _bins(self, flare5):
        pts = []
        for i in range(222):
            t = 54698.0 + 30.0 * i
            f = 1e-7
            for fl in B.KUN_FLARES:
                if abs(t - fl["centre"]) < 60:
                    f = 8e-7 if fl["k"] != 2 else 6e-7
            if flare5 and abs(t - 61100.0) < 40:
                f = 6.5e-7
            pts.append((t, f))
        return mk(pts)

    def test_threshold(self):
        peaks, q = B.kun_thresholds(self._bins(False))
        self.assertAlmostEqual(q, 6e-7)
        self.assertEqual(len(peaks), 4)

    def test_met_and_missed(self):
        self.assertEqual(B.kun_forecast(self._bins(True), last_mjd=61330.0)["outcome"], "MET")
        self.assertEqual(B.kun_forecast(self._bins(False), last_mjd=61330.0)["outcome"], "MISSED")
        self.assertEqual(B.kun_forecast(self._bins(True), last_mjd=61200.0)["outcome"], "NOT_EVALUABLE")

    def test_base_rate(self):
        r = B.base_rate(self._bins(False), 971.0, 6e-7)
        self.assertGreater(r["n_windows"], 100)
        self.assertGreater(r["fraction_hit"], 0.5)


if __name__ == "__main__":
    unittest.main()
