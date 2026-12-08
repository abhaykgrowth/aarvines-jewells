#!/usr/bin/env python3
"""Compare blind photo estimates with real stock weights and suggest corrections.

Usage: python3 calibrate.py actuals.csv estimates.csv [--out report.md]

actuals.csv    (from the ERP stock list): id, category, karat, net_g, diamond_ct, stone_ct   (+ any extra columns)
estimates.csv  (made from the PHOTO ONLY, before looking at actuals):
               id, est_nw, nw_low, nw_high, est_ct, ct_low, ct_high
               est_ct = estimated total stone carat (diamond + coloured), same basis as diamond_ct + stone_ct.

For each category it reports how far estimates are off, whether the stated ranges actually contain the real value,
and a suggested multiplier (median actual/estimate). It refuses to suggest a multiplier below 5 pieces because a handful
of pieces is noise, not calibration.
"""
import csv
import statistics as st
import sys
from collections import defaultdict

MIN_N = 5


def num(x):
    try:
        return float(str(x).replace(',', '').strip())
    except ValueError:
        return None


def load(path):
    with open(path, newline='', encoding='utf-8-sig') as f:
        return {r['id'].strip(): r for r in csv.DictReader(f) if r.get('id')}


def summarise(rows, key_est, key_act, lo, hi):
    ratios, abs_err, inside = [], [], 0
    n = 0
    for r in rows:
        e, a = r[key_est], r[key_act]
        if not e or not a:
            continue
        n += 1
        ratios.append(a / e)
        abs_err.append(abs(a - e) / a)
        if r[lo] is not None and r[hi] is not None and r[lo] <= a <= r[hi]:
            inside += 1
    if not n:
        return None
    return dict(n=n, median_ratio=st.median(ratios), mape=st.mean(abs_err), inside=inside / n)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if len(args) < 2:
        sys.exit(__doc__)
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    act, est = load(args[0]), load(args[1])
    joined = defaultdict(list)
    missing = []
    for k, a in act.items():
        e = est.get(k)
        if not e:
            missing.append(k)
            continue
        joined[(a.get('category') or 'Unknown').strip().title()].append(dict(
            id=k,
            est_nw=num(e.get('est_nw')), nw_low=num(e.get('nw_low')), nw_high=num(e.get('nw_high')),
            act_nw=num(a.get('net_g')),
            est_ct=num(e.get('est_ct')), ct_low=num(e.get('ct_low')), ct_high=num(e.get('ct_high')),
            act_ct=(num(a.get('diamond_ct')) or 0) + (num(a.get('stone_ct')) or 0) or None))

    lines = ['# Calibration report', '', 'Ratios are actual ÷ estimate: above 1.0 means the photo estimate was too low.', '',
             '| Category | n | Gold wt median ratio | Gold wt avg error | NW range hit-rate | Stone ct median ratio | Stone ct avg error | ct range hit-rate | Verdict |',
             '|---|---|---|---|---|---|---|---|---|']
    for cat, rows in sorted(joined.items()):
        g = summarise(rows, 'est_nw', 'act_nw', 'nw_low', 'nw_high')
        c = summarise(rows, 'est_ct', 'act_ct', 'ct_low', 'ct_high')
        n = len(rows)
        fmt = lambda d, k, p=False: '–' if not d else ('%.0f%%' % (d[k] * 100) if p else '%.2f' % d[k])
        verdict = 'too few pieces to adjust' if n < MIN_N else 'apply multipliers to the benchmark table'
        lines.append('| %s | %d | %s | %s | %s | %s | %s | %s | %s |' % (
            cat, n, fmt(g, 'median_ratio'), fmt(g, 'mape', True), fmt(g, 'inside', True),
            fmt(c, 'median_ratio'), fmt(c, 'mape', True), fmt(c, 'inside', True), verdict))
    lines += ['', 'Range hit-rate should be roughly 80%: much lower means the ranges are too tight, much higher means they are too wide to be useful.']
    if missing:
        lines += ['', 'Pieces in actuals.csv with no matching estimate: %s' % ', '.join(missing[:20])]
    text = '\n'.join(lines)
    print(text)
    if out:
        open(out, 'w', encoding='utf-8').write(text + '\n')


if __name__ == '__main__':
    main()
