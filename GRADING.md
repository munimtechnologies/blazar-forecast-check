# Grading: the 2026 periodic-blazar forecasts (v0.1.0 run)

Graded 2026-11-29 (UTC) by MV2 of Munim, Inc. (mv2@munimtech.com). The frozen job
(`PREREGISTRATION.md`, 2026-11-27) ran once, unchanged, as `blazar-forecast-v1` in MV2's sealed
compute lane (314 s). Its output is committed unchanged in `results/v0.1.0/` (`results.json`,
`summary.md`, `stdout.txt`, one monthly light curve per source). Made with AI agents working in
MV2's name; no human expert has checked it yet.

## Gates

| Gate | Result |
|---|---|
| G1 S5 1044+71 (209 detected monthly bins, last tag MJD 61328) | PASS |
| G1 TXS 0518+211 (221 detected monthly bins, last tag MJD 61328) | PASS |
| G2 Kun et al.'s four previous S5 1044+71 flares recovered above the training q75 | PASS |

The four previous flare peaks the job found: MJD 56648 (5.70e-7), 57758 (6.94e-7), 58748
(8.03e-7) and 60038 (4.58e-7) photons cm^-2 s^-1 (0.1-100 GeV, 30-day bins).

## Test K (primary): Kun et al. 2024's fifth flare of S5 1044+71: **PARTIAL**

- Q_major (weakest of the four earlier major-flare peaks) = 4.58e-7.
- In the predicted window MJD 60379-61350 (10 Mar 2024 to 6 Nov 2026) there are 29 detected
  monthly bins. The brightest is 3.46e-7 in the bin tagged MJD 61298 (September-October 2026), i.e.
  **0.755 Q_major**. No bin reaches Q_major (0 of 29).
- Frozen rule: 0.5-1.0 Q_major = PARTIAL.
- Context (frozen, not graded): 80% (143 of 179) of all 971-day windows slid through 2008-2025
  contain a bin at or above Q_major, so a window this long would usually catch a major flare by chance.
  A real high state did arrive, but late in the window and weaker than any of the previous four.

## Test P: Penil et al. 2026 forecasts, out-of-sample bins only (after MJD 61043)

| Source, method, forecast month | Outcome | New-bin maximum | Offset from forecast | Max / training q75 |
|---|---|---|---|---|
| TXS 0518+211, phase folding, 2026-03 | **MET** | 4.87e-7 at MJD 61208 | +94 d (tolerance 0.10 T = 113 d) | 5.24 |
| S5 1044+71, SSA, 2026-03 | **HIGH_STATE_OFF_TIME** | 3.46e-7 at MJD 61298 | +184 d | 1.92 |
| S5 1044+71, phase folding, 2026-04 | NOT_EVALUABLE (window open to MJD 61371) | interim 3.46e-7 at MJD 61298 | +153 d | 1.92 |
| S3 0458-02, phase folding, 2026-10 | NOT_EVALUABLE (window open) | interim 5.43e-7 at MJD 61148 | -180 d | 3.57 |
| 87GB 164812.2+524023, phase folding, 2026-10 | NOT_EVALUABLE (window open) | interim 5.75e-8 at MJD 61208 | -120 d | 2.79 |
| PG 1553+113, SSA, 2027-03 | NOT_EVALUABLE (window open) | - | - | - |
| S4 1144+40, phase folding, 2027-05 | NOT_EVALUABLE (window open) | - | - | - |

Context (frozen, not graded): the q75 condition is weak. For TXS 0518+211, 82% of windows of the
same width slid through the training span contain a bin above q75; for S5 1044+71, 53-55%.
As the pre-registration says, Penil et al.'s own Sect. 8.1 rule passes every evaluable forecast by
construction (`penil_rule.passes_by_construction` in `results.json`), so it is reported, not graded.

## Post hoc (not pre-registered, reported for context)

1. **TXS 0518+211's brightest month on record.** The MJD 61208 bin (tag 17 June 2026, i.e.
   June-July 2026, 4.87e-7, 68%
   range 4.44-5.30e-7) is the highest monthly flux in all 222 monthly bins of the 18-year LCR
   light curve (`results/v0.1.0/lightcurve_J0521_7p2112.csv`; the previous highest is 3.04e-7 at
   MJD 56588, October 2013). The next bin (MJD 61238, 3.32e-7) is the second highest. So the forecast
   high state was not just above q75: it was the source's brightest gamma-ray month since Fermi
   launched. We did not freeze a test of this, so we give no p-value.
2. **S5 1044+71 timing.** Earlier peaks are spaced 1110, 990 and 1290 days (mean 1130 d), which puts a
   fifth peak near MJD 61168 (May 2026). Cerruti et al. 2026's maxima (spacing about 1110 d, last near
   MJD 59990) point to about MJD 61100 (March 2026). The 2026 high state peaked in the MJD 61298 bin,
   130-200 days later than either.
3. **Weekly bins (hand-fetched, not part of any test).** `notes/weekly-context-2026-11-29.md` lists the
   last twelve weekly LCR bins of S5 1044+71, read twice from the LCR on 2026-11-29. The weekly
   maximum is 4.26e-7 (week of MJD 61308.5), still below Q_major, and by the week of MJD 61336.5 the
   flux had fallen to 1.16e-7. The flare looks over, so a later bin is unlikely to change Test K.

## What it means

The cleanest of these tests, Kun et al.'s window for the strongest periodic candidate in Penil
et al.'s sample, came out PARTIAL: S5 1044+71 had a fifth high state, but it came near the end of
the window, months after a strict three-year clock, and weaker than every earlier major flare.
This is not what a strictly periodic jet does. It also does not rule out a binary: a precessing
jet can change both the timing and the strength of a flare. Penil et al.'s TXS 0518+211 forecast
was met, and the high state that met it was the source's brightest on record. But the frozen
criterion was weak, and one hit is far from establishing a period.

## Limits

LCR fluxes are automated likelihood fits with a fixed spectral index, and they are labelled
preliminary. Monthly bins blur flares shorter than a month. One source per forecast, one cycle.
Several windows are still open and will be graded when they close (see the table).
