> **v1.2 note:** the gold-weight benchmarks below were first-pass guesses and proved too heavy against real ERP stock. Use `erp-priors.md` (real medians + calibration factors) as the primary source.

# Estimation guide

Starting-point numbers for reading a jewellery photo. **They are unvalidated first-pass benchmarks**, built from six photo estimates in Nov–Dec 2026 and standard gem charts; none has yet been checked against a finished piece. Treat them as priors and overwrite them from `calibration-log.md` as real weights come in.

## Contents
1. House rates (last stated by Abhay)
2. Finding scale in a photo
3. mm → carat tables
4. Flat-cut (polki), cabochon and large coloured stones
5. Gold weight benchmarks
6. What a photo cannot tell you

## 1. House rates (last stated by Abhay, Nov–Dec 2026)
Rates change per request; confirm or accept new ones.

| Item | Rate |
|---|---|
| Lab-grown diamond | ₹15,000/ct (he has quoted "standard 15,000–20,000/ct average"; latest instruction: 15,000) |
| Natural diamond, round melee | ₹50,000/ct |
| Natural diamond, pear and marquise | ₹70,000/ct |
| Synthetic gemstones (ruby, emerald, etc.) | ₹1,000/ct |
| Making | ₹1,500 per gram of net weight |
| GST | 3% of (gold + making + stones) |
| Gold | live per-gram rate for the karat, from `scripts/get_gold_rate.js` |
| 18K vs 14K weight | 18K net weight ≈ 14K × 1.25 (internal guidance) |

Natural pricing for other shapes (baguette, large rounds, centre stones) has not been given. Ask rather than guess.

## 2. Finding scale in a photo
Dimensions are approximate; say which one you assumed.
- Earlobe (worn earring): roughly 18–22 mm tall.
- Adult fingernail: about 10–12 mm wide; finger width about 16–19 mm.
- Choker or necklace on a neck: front panel of a choker about 15–18 cm wide; a necklace chain 16–18 in (40–46 cm).
- Earring box on a white-gold stud shot: ask for the box size; don't assume.
- Hand-held product videos: thumbnail-to-fingertip about 15 mm.
- No reference: assume a typical size for the type (statement earring 3–4 cm, stud 6–10 mm, pendant 15–25 mm) and widen the range.

Because carat weight scales with the cube of the dimension, a 10% size error is about 30% on carats. Say this to Abhay when scale is a guess.

## 3. mm → carat tables (diamond, ct)
Use these for diamonds and diamond-like stones; for coloured stones see section 4.

**Round brilliant**: 1.0 mm 0.005 · 1.2 0.008 · 1.3 0.010 · 1.5 0.015 · 1.7 0.020 · 2.0 0.030 · 2.2 0.040 · 2.5 0.060 · 3.0 0.10 · 3.5 0.16 · 4.0 0.25 · 4.5 0.33 · 5.0 0.50 · 5.5 0.65 · 6.5 1.00

**Marquise (L×W mm)**: 5×2.5 0.12 · 6×3 0.20 · 7×3.5 0.33 · 8×4 0.48 · 10×5 0.90

**Pear (L×W mm)**: 4×2.5 0.07 · 5×3 0.15 · 6×4 0.25 · 7×4.5 0.35 · 8×5 0.50

**Baguette / step cut** (approx.): 3×1.5 mm about 0.05 · 4×2 mm about 0.10

**Counting pavé**: coverage area (mm²) × about 0.75 packing ÷ (diameter² × about 1.3) gives stones. E.g. 1.2 mm stones fill about 1.9 mm² each. Check the count against what you can actually see; photos usually show about half the stones.

## 4. Flat-cut (polki), cabochon and coloured stones
Carat from volume: **ct = volume (mm³) × density (g/cm³) × 0.005**.
- Diamond 3.52, moissanite 3.22, ruby/sapphire 4.0, emerald 2.72 (synthetic emerald about the same).
- Polki / flat-cut slice: volume ≈ 0.6 × L × W × thickness (pear/oval outline) with thickness about 0.8–1.2 mm. A 18×11 mm pear polki is about 2–3 ct; a 12×8 mm one about 1 ct.
- Emerald-cut or cushion centre stone: volume ≈ 0.7 × L × W × depth.

Polki and flat-cut stones add up quickly on bridal sets. On the Dec 2026 polki choker they were ~26 ct of a ~28 ct diamond estimate, and the quote's biggest and least certain line. Always show a range there.

## 5. Gold weight benchmarks (14K net weight unless stated; all unvalidated)
Derive from the visible metal; scale up for solid, thick frames; down for open-back, thin cage work.

| Piece | 14K NW | 18K NW (×1.25) | Notes |
|---|---|---|---|
| Solitaire stud pair (prong) | ~2.5 g | ~3.1 g | from Abhay's own quote on 25 Nov 2026 |
| Fine station/bar necklace, 16–18 in | ~4.5 g | ~5.5 g | Move-style bar, 4 stations |
| Pavé statement stud pair, ~2.5 cm | ~7 g | ~9 g | swirl pavé example |
| Marquise flower drop earrings, pair | ~7 g | ~9 g | |
| Multi-row cage hoops, pair | ~8 g | ~10 g | open structure |
| Large spiral cluster earrings, pair (~4 cm) | ~11 g | ~14 g | ruby spiral + diamond cluster |
| Polki/kundan bridal choker | ~45 g (range 35–65) | ~56 g | heavy bezel/frames and many drops |

Check: gold is about 13 g/cm³ (14K) or 15.6 g/cm³ (18K), so a 2 mm wire of 40 mm length is about 0.2 g. Use that to sanity-check a surprising result.

## 6. What a photo cannot tell you
- Natural vs lab-grown, and colour/clarity grade. Price what Abhay specified.
- Whether red/green/blue stones are real, synthetic or glass.
- True gold weight (hollow vs solid back, wall thickness, settings seen from behind).
- Stone depth, so carat is always an inference from face size.
Say these in the quote's footnote and in your reply when they materially affect the number.
