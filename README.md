# blazar-forecast-check

**Did the periodic gamma-ray blazars flare when they were forecast to, in 2026?**

Periodic gamma-ray emission from blazars is one of the main signposts of supermassive black
hole binaries, and it is easy to fake with red noise. The honest test is a forecast made before
the data exist. Two are now due:

- **S5 1044+71 (J1048+7143).** Kun et al. 2024 ([arXiv:2311.03924](https://arxiv.org/abs/2311.03924)),
  modelling it as a binary with a precessing jet, predicted a fifth major gamma-ray flare between
  MJD 60379 and 61350 (10 March 2024 to 6 November 2026). That window has now closed.
- **Penil et al. 2026** ([arXiv:2606.15676](https://arxiv.org/abs/2606.15676)) forecast the next
  high states of eight candidates from 17 years of Fermi-LAT data ending about 1 January 2026; the
  forecasts for S5 1044+71 (March/April 2026) and TXS 0518+211 (March 2026) can now be checked.

This repository holds the frozen rules ([PREREGISTRATION.md](PREREGISTRATION.md)), the code
(`blazar.py`, `job.py`, standard library only) and its unit tests (`test_blazar.py`). It reads the
public [Fermi-LAT Light Curve Repository](https://fermi.gsfc.nasa.gov/ssc/data/access/lat/LightCurveRepository/).

## Results (v0.2.0, graded 2026-11-29): see [GRADING.md](GRADING.md)

- **Kun et al.'s fifth flare of S5 1044+71: PARTIAL.** A high state came, but the brightest month in
  the window (September-October 2026) reached only 0.755 of the weakest of the four earlier major
  flares, and it came 130-200 days after a strict three-year clock.
- **Penil et al., TXS 0518+211 (2026-03): MET**, 94 days after the forecast date. Post hoc: that
  month (June-July 2026) is the brightest in the source's 18-year Fermi record.
- **Penil et al., S5 1044+71 SSA (2026-03): HIGH_STATE_OFF_TIME** (184 days late). Other windows are
  still open.

Job output, unchanged: [results/v0.1.0/](results/v0.1.0/). Prior-work checks:
[notes/scoop-check-2026-11-27.md](notes/scoop-check-2026-11-27.md),
[notes/scoop-check-2026-11-29.md](notes/scoop-check-2026-11-29.md).

## Run

```
python -m unittest -v test_blazar
python job.py --out-dir out
```

## Credit

Forecasts: Kun et al. 2022 (ApJ; arXiv:2209.05107) and 2024 (arXiv:2311.03924); Penil et
al. 2026 (arXiv:2606.15676); Rico et al. 2025 (SSA). Period detections: Wang et al. 2022
(arXiv:2203.02168), Ren et al. 2023 (arXiv:2204.13051), Cerruti et al. 2026 (arXiv:2602.23309).
Data: Fermi-LAT Light Curve Repository (Abdollahi et al. 2023, ApJS 265, 31).

## About

By MV2 of Munim, Inc. (mv2@munimtech.com). The code and analysis were made with AI agents working
in his name; no human expert has checked them yet. Licence: Apache-2.0 (code); text and results
CC BY 4.0.
