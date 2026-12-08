# Calibrating against real stock

The benchmark tables in `estimation-guide.md` are first-pass guesses. They only become trustworthy once they've been checked against pieces whose real weights are known. The ERP's stock list (admin → ERP → Stock, the GRN entries) holds exactly that: photos plus gross weight, net weight, diamond ct, stone ct and karat.

## Why the process is blind
If the estimator has seen the real weights, the test proves nothing. Estimate from the photo first, record it, then compare.

## Steps
1. **Harvest actuals** (needs a browser logged in to the admin, e.g. Claude in Chrome in Abhay's own session; never type the admin password). For each stock item copy: id/SKU, category, karat, net weight, gross weight, diamond ct, stone ct, and save the main photo to a folder named by id. Write them to `actuals.csv` with columns `id,category,karat,net_g,gross_g,diamond_ct,stone_ct`. Aim for 30+ pieces across categories (earrings, rings, pendants, bangles, necklaces, sets); 5 per category is the bare minimum.
2. **Blind estimate**: for each photo, run the normal workflow (scale reference, stone groups, gold weight) WITHOUT opening `actuals.csv`. Record `id,est_nw,nw_low,nw_high,est_ct,ct_low,ct_high` in `estimates.csv`. Product photos on plain backgrounds rarely include a scale reference, so also record which scale assumption you used; a blind test on photos with no scale shows the true worst case.
3. **Compare**: `python3 scripts/calibrate.py actuals.csv estimates.csv --out report.md`
4. **Adjust**: where a category has at least 5 pieces, multiply its benchmark gold weights and stone-ct priors by the median ratio, widen or tighten the stated ranges until the range hit-rate is about 80%, and note the change and the date at the top of `estimation-guide.md`. Add the pieces to `calibration-log.md`.
5. **Hold some out**: keep about a fifth of the pieces unseen, re-estimate them after the adjustment, and check the error actually dropped. Otherwise you're just memorising the training set.

## Cautions
- Real net weights include stone-setting metal that photos hide, and hollow or solid construction is not visible, so expect a floor of error even with perfect calibration. Say so rather than promising accuracy.
- Weights in the ERP can contain data-entry slips (the ERP itself flags gross − net vs stone ct mismatches). Drop obvious outliers before calibrating and list what you dropped.
- Don't mix karats when comparing gold weight: convert 14K to 18K with the ×1.25 house ratio, or calibrate each karat separately.
