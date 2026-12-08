---
name: aarvines-photo-estimate
description: Estimate diamond/gemstone size, carat weight and type plus gold weight from a photo or screenshot of a jewellery piece, then price it and produce an Aarvines "Price Quotation" PDF in 14K/18K, lab-grown/natural/synthetic variants. Use this whenever Abhay shares a photo, WhatsApp screenshot, Instagram/Pinterest reference or customer-sent design and wants an estimate, ballpark, quote, "how much would this cost", "estimate the carat/gold weight", or to price a custom piece from a picture, even if he does not say "estimate" or name the skill. Not for formal invoices (aarvines-invoice-creator) or quotes where weights are already known (aarvines-client-estimate).
---

# Aarvines Photo Estimate

Turns a picture of a piece into a defensible ballpark: what stones are on it, roughly how many carats, roughly how many grams of gold, and what that costs at Aarvines rates. The output is a branded Price Quotation PDF for internal use or for forwarding to a client.

A photo cannot give true weights. The job is to produce a **reasoned estimate with honest ranges**, so that Abhay can quote confidently and nobody is surprised when the CAD comes back. Never present a photo estimate as a measured fact.

## Workflow

### 1. Confirm what is being quoted
Ask only for what is missing (don't re-ask what Abhay already said):
- **Karat and colour**: 14K / 18K (default 14K), yellow / white / rose. Rose and white use the same per-gram rate as yellow of that karat.
- **Stone types per stone group**: lab-grown diamond, natural diamond, synthetic gemstone (emerald, ruby, etc.), natural gemstone. If he asks for "both natural and lab-grown" or "14K and 18K", that means separate options, one card each.
- **Rates**: the defaults in `references/estimation-guide.md` ("House rates") are the last ones Abhay gave. Rates change between requests, so state the ones you are using at the top of your reply and apply any he gives you. The existing `aarvines-client-estimate` skill also confirms making and stone rates per request, so follow the same habit.
- **Pair or single, and size**: any scale reference he knows (earring height in mm, ring size, chain length).

### 2. Read the photo
Work through `references/estimation-guide.md`. In short:
1. Identify the piece type and its construction (pavé, claw/shared-prong, bezel/kundan, channel, chain, hollow or solid).
2. Find a **scale reference** in the shot (earlobe, finger, fingernail, neck, box, coin). State which one you used and the dimension you assumed for it, because every carat figure scales with the cube of the size. If nothing in the photo gives scale, say so and still give a best guess with a wider range.
3. Split the stones into **groups** (e.g. pavé melee, pear/marquise, baguette, centre stone, polki slices) and for each give count, size in mm, and carat via the mm-to-carat tables (round, fancy shapes, or the volume formula for flat polki and cabochons).
4. Estimate **net gold weight** from the benchmark table and the piece's visible metal (open-back cage vs solid, frame thickness, drops).
5. Give a low / most-likely / high for gold weight and for each stone group's carats.

### 3. Get the live gold rate
`aarvinesjewells.com/gold-rate-today` is JS-rendered, so curl/WebFetch return nothing. Run:
```bash
node scripts/get_gold_rate.js
```
It prints JSON with 24K/22K/18K/14K rates and the "Updated" timestamp (Playwright is pre-installed in the cloud sandbox). If that fails, use Claude in Chrome the way `aarvines-client-estimate` describes, and if neither works, ask Abhay for the rate instead of reusing an old one silently. Always put the rate and its timestamp in the quote.

### 4. Build the quote
Write a spec JSON (schema below) and run:
```bash
python3 scripts/build_quote.py spec.json /home/user/Aarvines-Estimate-<Short-Name>-<yyyy-mm-dd>.pdf
```
The script does the arithmetic (gold = NW × rate, making = NW × ₹/g, stones = ct × ₹/ct, GST on the subtotal), draws the maroon/cream/gold template, uses Indian digit grouping and the rupee-safe fonts, and prints each total. Quote those printed totals; don't redo the sums by hand.

Pick `mode`:
- `single`: one piece, with a stone schedule and a light / likely / heavy cost summary. Best for one big piece.
- `alternatives`: several options of which the client picks one (e.g. 14K vs 18K, natural vs lab-grown). No grand total.
- `combined`: the client is buying all the pieces. Adds a grand total.

For 14K vs 18K of the same design, scale weight with the house ratio (18K net weight = 14K × 1.25).

If thumbnails help, crop the reference photo with PIL into small JPGs and set `image`. Drop `image` when there is no photo.

### 5. Deliver
Look at the rendered PDF before sending (`pdftoppm -r 80 -png`), check the totals match what the script printed, then send the PDF with the file tool. Save a copy in `/mnt/user-data/outputs/` if that folder exists. In chat, give a short summary table of totals plus the assumptions most worth challenging; the PDF carries the breakdown. This is a quote for conversation, not a system record: do not post it to the ERP or invoicing system.

### 6. Feed the calibration log
Photo estimates only get better when compared with real pieces. For a proper accuracy check against ERP stock (photos plus real weights), follow `references/calibration-howto.md`; `scripts/calibrate.py` does the comparison. After the quote, append a row to `references/calibration-log.md` (piece, photo scale used, estimated NW and ct). When Abhay later shares actual weights from the ERP or CAD, fill in the actual columns and adjust the benchmark table in the guide. Ask him for actuals whenever a quoted piece gets made.

## Spec JSON schema

```json
{
  "prepared_for": "Client enquiry (WhatsApp)",
  "date_label": "8 December 2026",
  "subtitle": "Estimated from a reference photo",
  "item_summary": "Item: ... (HTML <b> allowed)",
  "karat": "14K", "gold_rate": 7773,
  "gold_rate_note": "Gold rate source: IBJA benchmark via aarvinesjewells.com/gold-rate-today, as of <weekday, date at time> — subject to daily change.",
  "making_per_g": 1500, "gst": 0.03,
  "mode": "single | alternatives | combined",
  "footnotes": ["extra assumptions, e.g. polki pricing, rose-gold alloy"],
  "items": [{
    "title": "Design name", "short": "Short row label (multi-item)", "subtitle": "one line",
    "image": "/path/thumb.jpg",
    "karat": "18K", "gold_rate": 9717,
    "nw": 9.0, "nw_range": [7, 12],
    "stones": [{
      "label": "Lab-grown polki pears", "category": "Lab-grown diamonds",
      "count": "~30", "size": "9–20 mm", "ct": 26, "ct_range": [16, 36], "rate": 15000,
      "note": "shown on multi-item cards"
    }]
  }]
}
```
`karat`/`gold_rate` on an item override the top-level values (use this for 14K and 18K options in the same PDF). `category` groups stones on the card (e.g. "Lab-grown diamonds", "Synthetic emerald"). Ranges are optional; when given, the card and summary show a light-to-heavy range. Worked examples are in `references/examples/` (a single polki choker and a combined four-piece order).

## Honesty rules (why they matter)
- A photo cannot tell natural from lab-grown, grade colour/clarity, or confirm that red/green stones are real or synthetic. Price whatever Abhay specified, and say in the quote that origin is unverified.
- Large white "polki" or flat-cut stones are the biggest cost driver on traditional pieces and the least certain number. Call that out whenever they appear.
- If the scale is a guess, say so in the reply and widen the ranges. A confident wrong number costs more than a wide honest one.
- Reference pieces are usually another maker's. Final weights come from Aarvines' own CAD, so say that.

## Calibration (read before estimating)
Before giving gold weight or carats, read `references/erp-priors.md`. Photo-only estimates were no better than the category median in the ERP test, so always blend the photo reading with the stock prior (hybrid method there) and show a range, not a single figure. Tell the user the estimate is indicative unless a scale or real weight is given.
