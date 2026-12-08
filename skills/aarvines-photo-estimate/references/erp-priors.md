# ERP-trained priors and photo calibration (v1.2)

Source: Aarvines ERP export of 8 Dec 2026, 270 products (250 are 14KT). Round-1 blind test: 82 products photographed
on the website, estimated from the photo alone, then compared with real ERP weights. 19 of them were held out.

## Honest finding
- Photo-only gold weight error (MAPE) was ~46% - no better than just guessing the category median (45%).
  Product photos have no scale reference and cannot show hollow vs solid build, so a photo alone barely beats a prior.
- Photo estimates were systematically HEAVY for rings (x0.75), bracelets (x0.76) and sets (x0.67), about right for
  earrings (x0.93), and LIGHT for pendants (x1.32). Total carats were over-estimated overall (median actual/estimate 0.87).
- A 50/50 geometric blend of the calibrated photo estimate and the category prior cut holdout gold error from
  ~50% to ~27% (n=19, small sample - treat as indicative).

## Method now used (hybrid)
1. Read the photo as before (scale cues, stone grouping) -> raw photo gold weight and carats.
2. Gold: calibrated = raw x factor (Ring 0.75, Bracelet 0.76, Set 0.67, Earring 0.93, Pendant 1.32, else 1.0).
3. Blend: gold_nw = sqrt(calibrated x prior_median) (geometric mean). Range = prior p25..p75, widened to include the calibrated photo value.
4. Carats: blend the same way with the prior median, then sanity-check against visible stone count. State a +/-50% range.
5. 18KT: multiply the 14KT net weight by 1.25. Prior sizes for 18KT are thin (n<=3 except chains) - say so.
6. If the customer gives any scale (finger size, earlobe, a coin, real dimensions) or a real weight, trust that over the prior.

## Priors from real stock (14KT unless noted) - net gold g and total stone ct (diamond+gemstone)
| Category | n | Gold p25 / median / p75 | Stone ct p25 / median / p75 |
|---|---|---|---|
| Ring | 91 | 2.49 / 3.15 / 4.68 | 0.73 / 1.12 / 3.15 |
| Bracelet | 67 | 5.46 / 6.88 / 8.84 | 2.65 / 4.67 / 9.12 |
| Earring (pair) | 56 | 1.92 / 2.58 / 3.51 | 0.42 / 0.72 / 2.54 |
| Pendant | 17 | 4.06 / 4.56 / 5.24 | 0.40 / 0.65 / 1.46 |
| Set | 12 | 5.62 / 11.52 / 16.94 | 1.85 / 5.69 / 6.70 |
| Nosepin | 5 | 0.25 / 0.28 / 0.29 | 0.06 / 0.07 / 0.08 |
| Chain (18KT) | 8 | 5.17 / 5.96 / 11.62 | none |
Full table: erp-priors.json. The earlier guide's statement-earring weights of 7-14 g were far too heavy versus real stock (median 2.58 g); prefer these priors.

## Still to do
Round 2 on the 19 holdout pieces with fresh blind agents using this hybrid, and re-fit after more pieces are logged
(use scripts/calibrate.py; needs >=5 per category).
