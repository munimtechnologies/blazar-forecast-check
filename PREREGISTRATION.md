# Pre-registration: did the periodic blazars flare when forecast in 2026?

Frozen 2026-11-27 (UTC), before any Fermi-LAT light curve of the target sources from 2026
was downloaded or looked at by us. By MV2 of Munim, Inc. (mv2@munimtech.com). This study
was designed and coded with AI agents working in his name; no human expert has checked it yet.

## Why

Gamma-ray periodicity in blazars is a leading signpost of supermassive black hole binaries,
and also a famous source of false alarms: red-noise light curves produce apparent cycles.
The cleanest test is a forecast made before the data exist. Two published forecasts fall
due in 2026:

1. **Kun et al. 2024** (ApJL; arXiv:2311.03924), modelling S5 1044+71 (J1048+7143) as a
   binary whose jet precesses, predicted that "a 5th gamma-ray flare is expected to arrive
   between MJD 60379 (2024 March 10) and MJD 61350 (2026 Nov 6)", if the jet stays close to
   our line of sight. That window has just closed. Their data ended in mid-2023, so all of it
   is out of sample for them.
2. **Penil et al. 2026** (arXiv:2606.15676, Table 3) forecast the next high states of eight
   candidates from 17.3 yr of Fermi-LAT Light Curve Repository (LCR) data in 30-day bins
   (212 bins, i.e. data to about 2026-01-01). Four forecasts fall in 2026: S5 1044+71
   (2026-04 by phase folding, 2026-03 by SSA), TXS 0518+211 (2026-03), S3 0458-02 (2026-10) and
   87GB 164812.2+524023 (2026-10). They describe this group as "candidates for continued
   monitoring". S5 1044+71 and PG 1553+113 are the two strongest cases in their sample.

As far as our searches found (notes/scoop-check-2026-11-27.md), nobody has published a test of
either 2026 forecast.

## What we already knew when freezing (disclosure)

- Cerruti et al. 2026 (arXiv:2602.23309) use LAT data to 2025-08-04 and list S5 1044+71 maxima
  near MJD 55550, 56660, 57770, 58880 and 59990 (spacing about 1110 d); they give no 2026 date.
- Shah & Akbar 2026 (arXiv:2605.07680 v2, ApJ) use 3-day LAT bins of S5 1044+71 to 2026 March;
  in their held-out span after MJD 60000 their two flare onsets are both in 2023. We read this
  before freezing; it hints that no large flare had begun by March 2026, but it does not
  measure the 2026 flux level.
- We looked at the LCR JSON format using 3C 279 (not a target).

## Data

Fermi-LAT LCR (Abdollahi et al. 2023), per target, `cadence=monthly` (30-day bins),
`flux_type=photon`, `index_type=fixed`, `ts_min=4` (Penil et al.'s choices). A bin is a
detection if it has a flux, TS >= 4 and fit_convergence = 0. Times: MJD = 51910 + MET/86400 of
the LCR time tag. Training span (what Penil et al. had): tags <= MJD 61043.0 (2026-01-01).
Forecast months are read as the 15th of the month. Period T as in their Table 3.

## Gates

- **G1** (each graded source): at least 150 detected bins and a time tag at or after MJD 61300.
- **G2** (S5 1044+71): the monthly peak inside each of Kun et al.'s four flares (Table 2 centre
  +- duration/2) is at or above the training-span 75th percentile. If a gate fails we fix the
  cause and rerun with a new version, and say so.

## Test K: Kun et al.'s fifth flare (S5 1044+71), primary

Q_major = the smallest of the four previous major-flare monthly peaks (G2), i.e. a flare as
strong as the weakest of the four. Within MJD 60379-61350:
- **MET**: some detected bin >= Q_major.
- **PARTIAL**: the maximum is between 0.5 and 1.0 Q_major.
- **MISSED**: the maximum is below 0.5 Q_major.
- **NOT_EVALUABLE**: no tag within 30 d of MJD 61350 yet, or fewer than 8 detections in the window.
Context reported, not graded: the fraction of 971-day windows slid in 30-day steps through
2008-2025 that contain a bin >= Q_major (how often such a window catches a major flare by chance).

## Test P: Penil et al.'s 2026 forecasts, out of sample

For each forecast t_pred with W = 0.20 T: only detected bins after MJD 61043 inside
[t_pred - W, t_pred + W] count. q75 = 75th percentile (nearest rank) of training-span detections.
- **MET**: the new-bin maximum is >= q75 and lies within 0.10 T of t_pred.
- **HIGH_STATE_OFF_TIME**: >= q75 but more than 0.10 T away.
- **MISSED**: no new bin in the window reaches q75.
- **NOT_EVALUABLE**: window not closed (no tag within 30 d of t_pred + W) or fewer than 4 new
  detections; interim values are then reported without an outcome.
Graded now: S5 1044+71 PF 2026-04 and SSA 2026-03, TXS 0518+211 PF 2026-03. Interim only:
S3 0458-02 and 87GB 164812.2+524023 (windows close mid-2027). Recorded as future: PG 1553+113
(2027-06 / 2027-03), S4 1144+40, OJ 014, PKS 0215+015, and every second-cycle forecast.

We also report Penil et al.'s own rule as written in their Sect. 8.1 (window W = 0.20 T, peak =
window maximum, compatible if |t_obs - t_pred| <= max(60 d, 0.20 T)). Note: the tolerance max(60 d, 0.20 T) is
never smaller than the half-window W = 0.20 T, and the window maximum lies inside the window, so
as written every evaluable forecast passes that rule by construction (their reported 19 of 59
supported suggests the implementation differs from the text in some way we cannot see). This is why test P adds a flux condition, a stricter 0.10 T timing
tolerance and out-of-sample data only.

## Running

`python -m unittest -v test_blazar` then `python job.py --out-dir OUT`. The job runs once; its
output is committed unchanged under `results/v0.1.0/`. If no compute is free by 2026-12-04,
the same code may be run by hand (identical rules), and we will say so.
