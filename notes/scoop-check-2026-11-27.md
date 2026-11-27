# Prior-art check, 2026-11-27 (UTC), before the test was frozen

Question: has anyone published whether (a) S5 1044+71 (J1048+7143) produced the fifth major
gamma-ray flare that Kun et al. 2024 predicted for MJD 60379-61350 (2024-03-10 to 2026-11-06),
or (b) any of the 2026 high-state forecasts in Penil et al. 2026 (arXiv:2606.15676, Table 3)
came true?

Searches and what they found:

1. arXiv API, `all:"S5 1044+71" OR all:"J1048+7143" OR all:"TXS 0518+211" OR all:"S3 0458-02"`,
   newest first: arXiv:2606.15676 (Penil et al., forecasts, data to ~2026-01), 2602.23309
   (Cerruti et al., LAT data to 2025-08-04, no 2026 flare, no dated forecast), 2601.14929
   (Ahanger et al., data to 2024-02), 2511.21182 (Das et al., TXS 0518+211, data to MJD 60670),
   2501.12556 (TESS QPOs), 2412.05812 (Rico et al., SSA method), 2311.03924 (Kun et al., the
   fifth-flare window), 2209.05107, 2204.13051, 2203.02168. None tests a 2026 forecast.
2. Web: "S5 1044+71 gamma-ray flare 2026 Fermi ATel": only ATels #4941 and #9928 (2013, 2017)
   and the 2026 papers above; no 2026 ATel.
3. Web: "J1048+7143 fifth gamma-ray flare 2026 prediction precessing jet binary": Kun et al.
   2022, 2024 and the ICRC2025 proceedings PoS(ICRC2025)934 (PDF not machine-readable to us;
   its summary says the model predicted the 2022-2024 flare). No report on the fifth flare.
4. Web: "PG 1553+113 predicted 2025 gamma-ray peak": the 2025 peak was already tested
   (arXiv:2604.05905; Penil et al. 2026), so PG 1553+113 is only a future (2027) target here.
5. arXiv:2605.07680 (Shah & Akbar 2026, v2 2026-11-23), read in HTML: an ML flare-alert backtest
   on J1048.4+7143 with 3-day LAT bins to 2026 March; its only held-out flare onsets are in 2023.
   It does not test the periodicity forecasts or Kun et al.'s window.
6. Penil et al. 2026, Sect. 8.1, read in HTML: their out-of-sample rule uses a window of
   +-0.20 T and a tolerance of max(60 d, 0.20 T), so as written every evaluable forecast
   passes by construction (the tolerance is never smaller than the half-window; their reported
   19/59 supported suggests the implementation differs). We add a flux condition and use only post-2025 data.

Conclusion: no published test of either 2026 forecast was found. To repeat right before any
result is published.
