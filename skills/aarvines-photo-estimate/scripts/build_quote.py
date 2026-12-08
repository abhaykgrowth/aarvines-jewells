#!/usr/bin/env python3
"""Build an Aarvines "Price Quotation" PDF from a JSON spec (see SKILL.md for the schema).

Usage: python3 build_quote.py spec.json out.pdf
Prints one line per item with the totals so the numbers can be quoted in chat.
"""
import json
import os
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, HRFlowable, Image, KeepTogether, PageTemplate,
                                Paragraph, Spacer, Table, TableStyle)

# ---- fonts: built-in Helvetica has no U+20B9 rupee glyph, so register TTFs ----
D = '/usr/share/fonts/truetype/dejavu/'
pdfmetrics.registerFont(TTFont('Sans', D + 'DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('Sans-B', D + 'DejaVuSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('Serif', D + 'DejaVuSerif.ttf'))
pdfmetrics.registerFont(TTFont('Serif-B', D + 'DejaVuSerif-Bold.ttf'))


def _reg(name, path, fallback):
    pdfmetrics.registerFont(TTFont(name, path if os.path.exists(path) else fallback))


# DejaVu has no italic, so use FreeSansOblique for rupee-bearing italics (verified to contain ₹)
_reg('Sans-I', '/usr/share/fonts/truetype/freefont/FreeSansOblique.ttf', D + 'DejaVuSans.ttf')
_reg('Serif-I', '/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf', D + 'DejaVuSerif.ttf')

MAROON = colors.HexColor('#7A1D2E')
CREAM = colors.HexColor('#FBF1E2')
GOLD = colors.HexColor('#C9A227')
BORDER = colors.HexColor('#E7D9BE')
MUTED = colors.HexColor('#6B6B6B')
DEEP = colors.HexColor('#F1E1BE')


def inr(n):
    """Indian digit grouping: ₹1,54,095."""
    n = int(round(n))
    s = str(abs(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ','.join(parts) + ',' + tail
    return ('-' if n < 0 else '') + '₹' + s


def ctf(x):
    s = ('%.2f' % x).rstrip('0')
    return s[:-1] if s.endswith('.') else s


def S(name, **kw):
    base = dict(fontName='Sans', fontSize=9, leading=12, textColor=colors.black)
    base.update(kw)
    return ParagraphStyle(name, **base)


ST = dict(
    mono=S('mono', fontName='Serif-B', fontSize=28, leading=30, alignment=TA_CENTER, textColor=MAROON),
    wm=S('wm', fontName='Serif-I', fontSize=17, leading=21, alignment=TA_CENTER, textColor=MAROON),
    title=S('title', fontName='Serif-B', fontSize=24, leading=28, alignment=TA_CENTER, textColor=MAROON),
    sub=S('sub', fontSize=8.5, alignment=TA_CENTER, textColor=MUTED),
    ml=S('ml', fontName='Sans-B', fontSize=9.5, leading=14),
    mr=S('mr', fontName='Sans-B', fontSize=9.5, leading=14, alignment=TA_RIGHT),
    item=S('item', fontSize=9, leading=13),
    ct=S('ct', fontName='Serif-B', fontSize=12, leading=15.5, textColor=MAROON),
    cs=S('cs', fontName='Sans-I', fontSize=8, leading=11, textColor=MUTED),
    sp=S('sp', fontSize=8.5, leading=12.5),
    tot=S('tot', fontName='Serif-B', fontSize=20, leading=24, alignment=TA_RIGHT, textColor=MAROON),
    cap=S('cap', fontSize=7.3, leading=10, alignment=TA_RIGHT, textColor=MUTED),
    ln=S('ln', fontSize=8.3, leading=12.3, alignment=TA_RIGHT),
    rg=S('rg', fontName='Sans-I', fontSize=7.8, leading=10.5, alignment=TA_RIGHT, textColor=MUTED),
    h2=S('h2', fontName='Serif-B', fontSize=13, leading=17, textColor=MAROON),
    ft=S('ft', fontName='Sans-I', fontSize=6.9, leading=9.3, textColor=MUTED),
    th=S('th', fontName='Sans-B', fontSize=8.3, leading=11, textColor=colors.white),
    thr=S('thr', fontName='Sans-B', fontSize=8.3, leading=11, textColor=colors.white, alignment=TA_RIGHT),
    td=S('td', fontSize=8.3, leading=11),
    tdr=S('tdr', fontSize=8.3, leading=11, alignment=TA_RIGHT),
    tdrb=S('tdrb', fontName='Sans-B', fontSize=8.3, leading=11, alignment=TA_RIGHT, textColor=MAROON),
    tdb=S('tdb', fontName='Sans-B', fontSize=8.5, leading=11, textColor=MAROON),
)

W, H = A4
CW = W - 80


# ---------------- pricing ----------------
def price(item, spec, scenario='mid'):
    """scenario: 'low' | 'mid' | 'high' — picks the matching end of each range the item provides."""
    karat = item.get('karat') or spec['karat']
    rate = item.get('gold_rate') or spec['gold_rate']
    making_rate = item.get('making_per_g', spec.get('making_per_g', 1500))
    gst_rate = spec.get('gst', 0.03)
    nw = item['nw']
    if scenario != 'mid' and item.get('nw_range'):
        nw = item['nw_range'][0 if scenario == 'low' else 1]
    gold = nw * rate
    making = nw * making_rate
    cats = {}
    stones_total = 0.0
    for st in item['stones']:
        ct = st['ct']
        if scenario != 'mid' and st.get('ct_range'):
            ct = st['ct_range'][0 if scenario == 'low' else 1]
        val = ct * st['rate']
        stones_total += val
        c = cats.setdefault(st['category'], dict(ct=0.0, val=0.0, rates=set()))
        c['ct'] += ct
        c['val'] += val
        c['rates'].add(st['rate'])
    sub = gold + making + stones_total
    gst = sub * gst_rate
    return dict(karat=karat, rate=rate, making_rate=making_rate, nw=nw, gold=gold, making=making,
                stones=stones_total, cats=cats, gst=gst, total=sub + gst)


def has_range(item):
    return bool(item.get('nw_range') or any(s.get('ct_range') for s in item['stones']))


# ---------------- page chrome ----------------
def make_on_page(banner):
    def on_page(c, doc):
        c.saveState()
        c.setFillColor(MAROON)
        c.rect(0, H - 22, W, 22, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont('Sans-B', 7.6)
        c.drawCentredString(W / 2, H - 14.5, banner)
        c.setFillColor(CREAM)
        c.rect(0, 0, W, 44, stroke=0, fill=1)
        c.setStrokeColor(GOLD)
        c.setLineWidth(1.4)
        c.line(0, 44, W, 44)
        c.setFillColor(MAROON)
        c.setFont('Sans-B', 8)
        c.drawString(40, 28, 'Aarvines Jewells · Golf Course Road, Gurugram, India')
        c.setFont('Sans', 7.6)
        c.drawString(40, 16, '+91 96673 30138 · info@aarvinesjewells.com · aarvinesjewells.com')
        c.setFont('Serif-I', 9)
        c.drawRightString(W - 40, 28, 'Wear Your Story. Shine Together.')
        c.setFont('Sans', 7.6)
        c.drawRightString(W - 40, 16, 'Page %d' % doc.page)
        c.restoreState()
    return on_page


# ---------------- cards ----------------
def card(item, spec, big=False):
    o = price(item, spec)
    thumb_w = 175 if big else 100
    spec_lines = [Paragraph(item['title'], ST['ct']), Paragraph(item.get('subtitle', ''), ST['cs']), Spacer(1, 3)]
    nwr = item.get('nw_range')
    spec_lines.append(Paragraph('Net weight (approx.): %s g%s' % (
        ctf(o['nw']) if o['nw'] % 1 else '%d' % o['nw'],
        ' <font color="#6B6B6B">(%s–%s g)</font>' % (ctf(nwr[0]), ctf(nwr[1])) if nwr else ''), ST['sp']))
    spec_lines.append(Paragraph('Gold purity: %s' % o['karat'], ST['sp']))
    for cat, c in o['cats'].items():
        rng = [s['ct_range'] for s in item['stones'] if s['category'] == cat and s.get('ct_range')]
        rtxt = ''
        if rng and len(rng) == len([s for s in item['stones'] if s['category'] == cat]):
            rtxt = ' <font color="#6B6B6B">(%s–%s ct)</font>' % (ctf(sum(r[0] for r in rng)), ctf(sum(r[1] for r in rng)))
        spec_lines.append(Paragraph('%s: %s ct%s' % (cat, ctf(c['ct']), rtxt), ST['sp']))
    for st in item['stones']:
        if not big and st.get('note'):
            spec_lines.append(Paragraph('<font color="#6B6B6B">%s</font>' % st['note'], ST['sp']))

    right = [Paragraph(inr(o['total']), ST['tot']), Paragraph('all-inclusive, GST paid', ST['cap']), Spacer(1, 3),
             Paragraph('Gold (%sg × %s) … %s' % (ctf(o['nw']), inr(o['rate']), inr(o['gold'])), ST['ln'])]
    for cat, c in o['cats'].items():
        if len(c['rates']) == 1:
            right.append(Paragraph('%s (%sct × %s) … %s' % (cat, ctf(c['ct']), inr(list(c['rates'])[0]), inr(c['val'])), ST['ln']))
        else:
            right.append(Paragraph('%s (%sct) … %s' % (cat, ctf(c['ct']), inr(c['val'])), ST['ln']))
    right.append(Paragraph('Making (%sg × %s/g) … %s' % (ctf(o['nw']), inr(o['making_rate']), inr(o['making'])), ST['ln']))
    right.append(Paragraph('GST (%s%% of subtotal) … %s' % (ctf(spec.get('gst', 0.03) * 100), inr(o['gst'])), ST['ln']))
    if has_range(item):
        lo, hi = price(item, spec, 'low'), price(item, spec, 'high')
        right.append(Paragraph('Range (light–heavy build): %s – %s' % (inr(lo['total']), inr(hi['total'])), ST['rg']))

    cells, widths = [], []
    inner_w = CW - 28
    if item.get('image'):
        th = thumb_w * 0.66 if big else thumb_w
        cells.append(Image(item['image'], width=thumb_w, height=th))
        widths.append(thumb_w + 10)
    cells += [spec_lines, right]
    rest = inner_w - sum(widths)
    widths += [rest * 0.40, rest * 0.60]
    inner = Table([cells], colWidths=widths)
    inner.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0),
                               ('RIGHTPADDING', (0, 0), (-1, -1), 0), ('TOPPADDING', (0, 0), (-1, -1), 0),
                               ('BOTTOMPADDING', (0, 0), (-1, -1), 0)]))
    outer = Table([[inner]], colWidths=[CW])
    outer.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, -1), CREAM), ('BOX', (0, 0), (-1, -1), 0.7, BORDER),
                               ('LEFTPADDING', (0, 0), (-1, -1), 14), ('RIGHTPADDING', (0, 0), (-1, -1), 14),
                               ('TOPPADDING', (0, 0), (-1, -1), 10), ('BOTTOMPADDING', (0, 0), (-1, -1), 10)]))
    return KeepTogether([outer, Spacer(1, 8)])


def grid(rows, widths, last_bold=False):
    t = Table(rows, colWidths=widths, repeatRows=1)
    style = [('BACKGROUND', (0, 0), (-1, 0), MAROON),
             ('ROWBACKGROUNDS', (0, 1), (-1, -2 if last_bold else -1), [colors.white, CREAM]),
             ('BOX', (0, 0), (-1, -1), 0.5, BORDER), ('INNERGRID', (0, 0), (-1, -1), 0.4, BORDER),
             ('TOPPADDING', (0, 0), (-1, -1), 4), ('BOTTOMPADDING', (0, 0), (-1, -1), 4)]
    if last_bold:
        style += [('BACKGROUND', (0, -1), (-1, -1), DEEP), ('LINEABOVE', (0, -1), (-1, -1), 1, GOLD)]
    t.setStyle(TableStyle(style))
    return t


def hdr(cols):
    return [Paragraph(c, ST['th'] if i == 0 else ST['thr']) for i, c in enumerate(cols)]


def build(spec, out):
    items = spec['items']
    mode = spec.get('mode') or ('single' if len(items) == 1 else 'alternatives')
    banner = spec.get('banner', 'AFFORDABLE LUXURY · 100% TRANSPARENT PRICING · LAB-GROWN & NATURAL')
    doc = BaseDocTemplate(out, pagesize=A4, leftMargin=40, rightMargin=40, topMargin=36, bottomMargin=58,
                          title='Aarvines Jewells - Price Quotation', author='Aarvines Jewells')
    doc.addPageTemplates([PageTemplate(id='p', frames=[Frame(40, 58, CW, H - 94, leftPadding=0, rightPadding=0,
                                                             topPadding=0, bottomPadding=0)], onPage=make_on_page(banner))])
    story = [Paragraph('AJ', ST['mono']), Paragraph('Aarvines Jewells', ST['wm']), Spacer(1, 2),
             Paragraph('PRICE QUOTATION', ST['title']),
             Paragraph('Indicative ballpark only · %s · Prepared %s' % (spec.get('subtitle', 'Estimated from a reference photo'), spec['date_label']), ST['sub']),
             Spacer(1, 6), HRFlowable(width='100%', thickness=0.8, color=GOLD), Spacer(1, 8)]

    # gold-rate line(s) for the meta block
    rates = []
    for it in items:
        r = (it.get('karat') or spec['karat'], it.get('gold_rate') or spec['gold_rate'])
        if r not in rates:
            rates.append(r)
    rate_txt = ' · '.join('%s ₹%s/g' % (k, '{:,}'.format(v)) for k, v in rates)
    left = [Paragraph('Prepared for: %s' % spec.get('prepared_for', 'Internal reference'), ST['ml']), Spacer(1, 3),
            Paragraph(spec.get('item_summary', ''), ST['item'])]
    right = [Paragraph('Gold rate used: %s' % rate_txt, ST['mr']),
             Paragraph('Making: %s/g (NW) · GST: %s%%' % (inr(spec.get('making_per_g', 1500)), ctf(spec.get('gst', 0.03) * 100)), ST['mr'])]
    meta = Table([[left, right]], colWidths=[CW - 200, 200])
    meta.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 0),
                              ('RIGHTPADDING', (0, 0), (-1, -1), 0), ('TOPPADDING', (0, 0), (-1, -1), 0)]))
    story += [meta, Spacer(1, 10)]

    for it in items:
        story.append(card(it, spec, big=(mode == 'single')))

    if mode == 'single':
        it = items[0]
        o = price(it, spec)
        story += [Paragraph('Estimated Stone Schedule (from photo)', ST['h2']), Spacer(1, 4)]
        rows = [hdr(['Stone group', 'Approx. count', 'Approx. size', 'Est. carat', 'Rate / ct', 'Value'])]
        tot_ct = 0.0
        for st in it['stones']:
            rows.append([Paragraph(st['label'], ST['td'])] + [Paragraph(x, ST['tdr']) for x in (
                str(st.get('count', '')), st.get('size', ''), ctf(st['ct']) + ' ct', inr(st['rate']), inr(st['ct'] * st['rate']))])
            tot_ct += st['ct']
        rows.append([Paragraph('Total stones', ST['tdb']), Paragraph('', ST['tdr']), Paragraph('', ST['tdr']),
                     Paragraph('<b>%s ct</b>' % ctf(tot_ct), ST['tdr']), Paragraph('', ST['tdr']),
                     Paragraph(inr(o['stones']), ST['tdrb'])])
        story += [grid(rows, [CW * 0.37, CW * 0.11, CW * 0.17, CW * 0.11, CW * 0.11, CW * 0.13], True), Spacer(1, 8)]

        story += [Paragraph('Cost Summary', ST['h2']), Spacer(1, 4)]
        rows = [hdr(['Scenario', 'Net Wt (g)', 'Gold Value', 'Making', 'Stones', 'GST', 'Total'])]
        scen = [('Most likely', 'mid')]
        if has_range(it):
            scen = [('Light build', 'low'), ('Most likely', 'mid'), ('Heavy build', 'high')]
        for name, sc in scen:
            p = price(it, spec, sc)
            rows.append([Paragraph(('<b>%s</b>' % name) if sc == 'mid' else name, ST['td']),
                         Paragraph(ctf(p['nw']), ST['tdr']), Paragraph(inr(p['gold']), ST['tdr']),
                         Paragraph(inr(p['making']), ST['tdr']), Paragraph(inr(p['stones']), ST['tdr']),
                         Paragraph(inr(p['gst']), ST['tdr']), Paragraph(inr(p['total']), ST['tdrb'])])
        story += [grid(rows, [CW * 0.20, CW * 0.10, CW * 0.15, CW * 0.12, CW * 0.17, CW * 0.11, CW * 0.15]), Spacer(1, 6)]
    else:
        story += [Paragraph('Order Summary' if mode == 'combined' else 'Option Comparison', ST['h2']), Spacer(1, 4)]
        rows = [hdr(['Item', 'Net Wt (g)', 'Gold Value', 'Making', 'Stones', 'GST', 'Total'])]
        tot = dict(nw=0, gold=0, making=0, stones=0, gst=0, total=0)
        for it in items:
            p = price(it, spec)
            for k in tot:
                tot[k] += p[k]
            rows.append([Paragraph(it.get('short', it['title']), ST['td']), Paragraph(ctf(p['nw']), ST['tdr']),
                         Paragraph(inr(p['gold']), ST['tdr']), Paragraph(inr(p['making']), ST['tdr']),
                         Paragraph(inr(p['stones']), ST['tdr']), Paragraph(inr(p['gst']), ST['tdr']),
                         Paragraph(inr(p['total']), ST['tdrb'])])
        if mode == 'combined':
            rows.append([Paragraph('GRAND TOTAL', ST['tdb']), Paragraph('<b>%s</b>' % ctf(tot['nw']), ST['tdr']),
                         Paragraph('<b>%s</b>' % inr(tot['gold']), ST['tdr']), Paragraph('<b>%s</b>' % inr(tot['making']), ST['tdr']),
                         Paragraph('<b>%s</b>' % inr(tot['stones']), ST['tdr']), Paragraph('<b>%s</b>' % inr(tot['gst']), ST['tdr']),
                         Paragraph(inr(tot['total']), ST['tdrb'])])
        story += [grid(rows, [CW * 0.30, CW * 0.08, CW * 0.13, CW * 0.11, CW * 0.13, CW * 0.10, CW * 0.15], mode == 'combined'),
                  Spacer(1, 6)]

    foot = [spec.get('gold_rate_note', 'Gold rate source: IBJA benchmark via aarvinesjewells.com/gold-rate-today — subject to daily change.'),
            'Making computed as a flat %s per gram of net weight; GST computed at %s%% of subtotal (gold + making + stones).' % (
                inr(spec.get('making_per_g', 1500)), ctf(spec.get('gst', 0.03) * 100))]
    if mode == 'combined':
        foot.append('The grand total assumes all items are ordered; each card can also be read as a stand-alone quote.')
    elif mode == 'alternatives' and len(items) > 1:
        foot.append('These options are alternatives for the same enquiry (client selects one) — not a combined order, so no grand total is shown.')
    foot.append('<b>All weights, stone counts and sizes are estimated from photographs with no scale reference</b> and could be off by 30% or more'
                '; they must be confirmed from the CAD/mould and actual weighed stones. Stone origin, colour and clarity cannot be verified from a photo.')
    foot += spec.get('footnotes', [])
    foot.append('This is an indicative estimate for internal reference — not a tax invoice. Final pricing is subject to CAD/mould finalization '
                'and the live gold rate on the day an order is confirmed.')
    story.append(Paragraph(' '.join(foot), ST['ft']))
    doc.build(story)

    for it in items:
        p = price(it, spec)
        print('%s | NW %s g | %s | total %s' % (it['title'], ctf(p['nw']), p['karat'], inr(p['total'])))
    if mode == 'combined':
        print('GRAND TOTAL', inr(sum(price(i, spec)['total'] for i in items)))


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    spec = json.load(open(sys.argv[1]))
    build(spec, sys.argv[2])
    print(sys.argv[2])
