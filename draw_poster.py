#!/usr/bin/env python3
"""THE SUNDAY LEDGER — news-image-20261206 poster renderer.
Fresh broadsheet-ledger concept: newsprint paper, big serif masthead, black
ticker-tape numbers band, ruled ledger entries numbered 01-50, a WORLD CLOCK
strip with clock dials, 3 lead ledger entries, 3x3 medium grid, THE LEDGER
digest (38 ruled lines, 3 columns), FRIDAY'S MARKETS strip, DATE CHECK.
Deterministic: stdlib + Pillow only, fixed layout, no network, no time calls.
Renders entry.png (1024x1024 RGB, <= 1 MiB).
"""
import hashlib
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 230)
INK = (20, 25, 30)
NAVY = (18, 48, 86)
RED = (178, 34, 34)
GREY = (96, 94, 88)
RULE = (150, 130, 90)

F = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(F + name, size)

F_TITLE = font("DejaVuSerif-Bold.ttf", 46)
F_DATE = font("DejaVuSans-Bold.ttf", 30)
F_SUB = font("DejaVuSans.ttf", 14)
F_NUM = font("DejaVuSans-Bold.ttf", 15)
F_SECT = font("DejaVuSans-Bold.ttf", 16)
F_LEAD_HEAD = font("DejaVuSans-Bold.ttf", 13)
F_LEAD_B = font("DejaVuSans.ttf", 13)
F_MED_H = font("DejaVuSans-Bold.ttf", 14)
F_MED_B = font("DejaVuSans.ttf", 11)
F_DIG = font("DejaVuSans.ttf", 12)
F_DIG_B = font("DejaVuSans-Bold.ttf", 12)
F_FOOT = font("DejaVuSans.ttf", 10)
F_STAMP = font("DejaVuSans-Bold.ttf", 10)
F_MKT = font("DejaVuSans-Bold.ttf", 13)
F_TOP = font("DejaVuSans-Bold.ttf", 10)

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)
TRUNC = []

def tw(text, f):
    return d.textlength(text, font=f)

def wrap(text, f, maxw):
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if tw(t, f) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines

def fit_lines(text, f, maxw, maxlines, where):
    lines = wrap(text, f, maxw)
    if len(lines) > maxlines:
        lines = lines[:maxlines]
        while lines and tw(lines[-1] + "...", f) > maxw:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1] + "..."
        TRUNC.append((where, text))
    return lines

def stamp(x, y, label, color):
    w_ = tw(label, F_STAMP) + 10
    d.rounded_rectangle([x, y, x + w_, y + 16], radius=3, fill=color)
    d.text((x + 5, y + 2), label, font=F_STAMP, fill=(255, 255, 255))
    return w_

def rule(y, color=INK, width=2):
    d.line([(28, y), (W - 28, y)], fill=color, width=width)

# ---- frame ----
d.rectangle([6, 6, W - 7, H - 7], outline=INK, width=3)
d.rectangle([12, 12, W - 13, H - 13], outline=RULE, width=1)

# ---- masthead ----
d.text((28, 16), "THE WORLD IN ONE PAGE  ·  EST. 2026", font=F_TOP, fill=GREY)
d.text((28, 34), "THE SUNDAY LEDGER", font=F_TITLE, fill=INK)
d.text((28, 92), "SUNDAY  6  DECEMBER  2026", font=F_DATE, fill=RED)
d.text((28, 126), "Fifty stories from one Sunday, entered in the ledger  ·  All times UTC  ·  Compiled 01:30 UTC",
       font=F_SUB, fill=GREY)
d.line([(28, 146), (W - 28, 146)], fill=INK, width=2)
d.line([(28, 150), (W - 28, 150)], fill=INK, width=1)

# ---- numbers ticker band (black) ----
d.rectangle([28, 156, W - 28, 180], fill=INK)
tick = "50 STORIES  ·  11 REGIONS  ·  3 LEADS  ·  1 EXECUTION  ·  26 DEAD  ·  8 HOSTAGES KILLED  ·  600,000+ TROOPS  ·  NASDAQ -2.37%"
_nsize = 15
while tw(tick, font("DejaVuSans-Bold.ttf", _nsize)) > W - 56 and _nsize > 8:
    _nsize -= 1
_fnum = font("DejaVuSans-Bold.ttf", _nsize)
d.text((28 + (W - 56 - tw(tick, _fnum)) / 2, 161), tick, font=_fnum, fill=(255, 255, 255))

# ---- world clock strip ----
y = 188
d.text((28, y), "THE WORLD CLOCK — SUNDAY IN UTC", font=F_SECT, fill=NAVY)
ty = 232
d.line([(70, ty), (960, ty)], fill=INK, width=2)
marks = [
    (70, 0.0, "00:00", "Day opens", "left"),
    (200, 1.5, "01:30", "Ledger compiled", "center"),
    (380, 5.82, "05:49", "M6.1 quake", "center"),
    (700, 15.0, "15:00", "Chess Game 10", "center"),
    (960, 23.98, "23:59", "50 stories filed", "right"),
]
for mx, hr, mt, ml, al in marks:
    # clock dial: white face, ink rim, two hands
    d.ellipse([mx - 7, ty - 7, mx + 7, ty + 7], fill=(255, 255, 255), outline=INK, width=2)
    ha = math.radians((hr % 12) / 12 * 360 - 90)
    ma = math.radians(((hr % 1) * 60) / 60 * 360 - 90)
    d.line([(mx, ty), (mx + 4 * math.cos(ha), ty + 4 * math.sin(ha))], fill=INK, width=2)
    d.line([(mx, ty), (mx + 6 * math.cos(ma), ty + 6 * math.sin(ma))], fill=RED, width=1)
    if al == "left":
        tx = mx - 7
    elif al == "right":
        tx = 996 - tw(mt, F_FOOT)
    else:
        tx = mx - tw(mt, F_FOOT) / 2
    d.text((tx, ty + 10), mt, font=F_FOOT, fill=INK)
    if al == "left":
        lx = mx - 7
    elif al == "right":
        lx = 996 - tw(ml, F_FOOT)
    else:
        lx = mx - tw(ml, F_FOOT) / 2
    d.text((lx, ty - 22), ml, font=F_FOOT, fill=GREY)
rule(262, color=RULE, width=1)

# ---- leads: ledger entries 01-03 ----
LEADS = [
    ("01", "EXECUTED AFTER 17 YEARS",
     "Firing squad carries out the sentence Sat; dead 1:17 p.m. CT — first US "
     "military execution since 1961.",
     "REPORTED", "AP · REUTERS"),
    ("02", "SIEGE AT THE GOLD MINE",
     "Separatists hit Barrick's Reko Diq mine in Balochistan; 8 hostages killed, "
     "all 7 gunmen dead; dozens held.",
     "REPORTED", "SCMP · AP"),
    ("03", "26 DIE IN TUNNEL BLAZE",
     "Truck fire traps drivers in an expressway tunnel in Fujian; 26 killed. "
     "State media reports the toll Sat.",
     "REPORTED", "CHINA STATE MEDIA"),
]
lead_xs = [28, 356, 684]
lead_w = 312
y0 = 270
d.text((28, y0), "LEDGER ENTRIES 01–03 — THE LEADS", font=F_SECT, fill=NAVY)
for (num, head, body, st, src), x in zip(LEADS, lead_xs):
    by = y0 + 26
    d.rectangle([x, by, x + lead_w, by + 118], outline=NAVY, width=2)
    d.line([(x, by + 28), (x + lead_w, by + 28)], fill=NAVY, width=2)
    d.text((x + 8, by + 6), num + "  " + head, font=F_LEAD_HEAD, fill=NAVY)
    blines = fit_lines(body, F_LEAD_B, lead_w - 16, 4, "lead" + num)
    yy = by + 36
    for ln in blines:
        d.text((x + 8, yy), ln, font=F_LEAD_B, fill=INK)
        yy += 15
    sw = stamp(x + 8, by + 96, st, RED if st == "TODAY" else NAVY)
    d.text((x + 8 + sw + 6, by + 98), src, font=F_FOOT, fill=GREY)
rule(422, color=RULE, width=1)

# ---- medium grid 3x3: entries 04-12 ----
MED = [
    ("04", "COALITION HITS BACK", "Saudi-led coalition launches a 'decisive response' as Houthis threaten Riyadh.", "REPORTED"),
    ("05", "MI6: 600,000+ DEAD", "UK spy chief: 600,000+ Russian troops killed; warns of 'catastrophic' AI risks.", "REPORTED"),
    ("06", "CHINA'S SPACE SHOT", "Reuters: China fired a projectile from a satellite at a missile in late Oct — a first.", "REPORTED"),
    ("07", "IRAN WAR VS SHUTDOWN", "Democrats seek leverage to curb Trump's Iran war in shutdown talks next week.", "REPORTED"),
    ("08", "F-16: FRIENDLY FIRE?", "US probes whether friendly fire downed the F-16; Iran says it has the drone boat.", "REPORTED"),
    ("09", "NVIDIA DELAYS 10-Q", "Filing delayed over control lapses; Huang and ex-exec Puri under investigation.", "REPORTED"),
    ("10", "AI LABS WARN ON CRYPTO", "OpenAI + Anthropic found flaws in internet crypto; NSA urged post-quantum shift.", "REPORTED"),
    ("11", "CHESS: GAME 10 TODAY", "Gukesh, White, must win vs Sindarov (5.5–3.5); Game 10 TODAY 15:00 CET.", "TODAY"),
    ("12", "GUTERRES ON HORMUZ", "UN chief: Hormuz could reopen if US accepts Iran's enrichment right.", "REPORTED"),
]
y = 430
d.text((28, y), "THE WIRE — ENTRIES 04–12", font=F_SECT, fill=NAVY)
gy = y + 26
cw, chh, gap = 312, 52, 8
for i, (num, mh, mb, ms) in enumerate(MED):
    r_, c_ = divmod(i, 3)
    x = 28 + c_ * (cw + gap)
    yy = gy + r_ * (chh + gap)
    d.rectangle([x, yy, x + cw, yy + chh], outline=RULE, width=1)
    d.text((x + 6, yy + 4), num + "  " + mh, font=F_MED_H, fill=INK)
    bl = fit_lines(mb, F_MED_B, cw - 12, 2, "med" + num)
    y2 = yy + 22
    for ln in bl:
        d.text((x + 6, y2), ln, font=F_MED_B, fill=INK)
        y2 += 14
rule(636, color=RULE, width=1)

# ---- ledger digest, 3 columns x 13 rows: entries 13-50 ----
DIG = [
    "TSMC breaks ground on 5th Arizona fab",
    "Trump: 300% tariffs if firms shun US",
    "Trump: Huang \"should return to work\"",
    "Trump renames forest after John Wayne",
    "Waltz named White House press secretary",
    "Mangione asks 25-yr max; \"not a hero\"",
    "Man shot by ICE in San Antonio, stable",
    "Princeton researcher freed from ICE hold",
    "NYC subway attack kills chef; boy, 12, held",
    "Gaza rains flood camps for ~1.4M displaced",
    "Araghchi: Iran targets US bases, not soil",
    "Hezbollah launches political movement",
    "France to halve Russian tourist visas",
    "EU, NATO, Kyiv: set a Russia talks date",
    "Russia summons UK, French envoys",
    "Eisenkot +6 MKs; Yashar level with Likud",
    "González back in Venezuela after 27 months",
    "Tunisia boat sinks; 23 dead, 4 children",
    "PL Sat: Chelsea 3–0 Liverpool; Utd 3–1 Cov",
    "PL Sat: Brentford 1–1 City; Villa 3–3",
    "PL TODAY: Spurs v Arsenal derby, 16:30",
    "Adeleke rejects Tinubu's APC overtures",
    "Hanukkah candle lit at MK Peretz's home",
    "Merz \"deeply ashamed\" over antisemitism",
    "Malaysia SPM re-sits set Jan 11–18, 2027",
    "Johor eateries short of foreign workers",
    "Dingo pup saved from collapsed den",
    "Taiwan premier blocks NT$1T spending",
    "Foreign firms fret over China risks",
    "Wall St Fri: Nasdaq -2.37%, S&P -1.47%",
    "M6.1 quake, East Pacific Rise, no tsunami",
    "Tibet: two quakes 4.0 + 4.1, no damage",
    "CISA: 3 critical flaws under attack",
    "First fully AI-made movie hits theatres",
    "P-wave magnetism found — faster chips",
    "Breast cancer trial: survival past 3 yrs",
    "Cyborg insects start rescue trials",
    "India to build domestic quantum fabs",
]
assert len(DIG) == 38, len(DIG)
y = 644
d.text((28, y), "THE LEDGER — ENTRIES 13–50", font=F_SECT, fill=NAVY)
dy = y + 24
col_w = 312
for i, item in enumerate(DIG):
    c_ = i // 13
    r_ = i % 13
    x = 28 + c_ * (col_w + gap)
    yy = dy + r_ * 15
    n = str(i + 13) + "."
    d.text((x, yy), n, font=F_DIG_B, fill=RED)
    tx = x + tw("50. ", F_DIG_B) + 2
    t = item
    while tw(t, F_DIG) > (x + col_w - tx) and len(t) > 4:
        t = t[:-1]
    if t != item:
        t = t[:-1] + "…"
        TRUNC.append(("digest" + str(i + 13), item))
    d.text((tx, yy), t, font=F_DIG, fill=INK)
    d.line([(x, yy + 13), (x + col_w, yy + 13)], fill=(215, 205, 180), width=1)
rule(872, color=RULE, width=1)

# ---- Friday's markets strip ----
y = 880
d.text((28, y), "FRIDAY'S MARKETS — WALL STREET CLOSES RED", font=F_SECT, fill=NAVY)
mkt = "NASDAQ -2.37%  ·  S&P 500 -1.47%  ·  DOW -0.77%  ·  NVIDIA -7.8%  ·  VIX +17.4%  ·  BITCOIN -15%  ·  GOLD +2.7%  ·  BRENT $90.94"
_msize = 13
while tw(mkt, font("DejaVuSans-Bold.ttf", _msize)) > W - 56 and _msize > 8:
    _msize -= 1
_fm = font("DejaVuSans-Bold.ttf", _msize)
d.text((28, y + 24), mkt, font=_fm, fill=RED)
rule(928, color=RULE, width=1)

# ---- footer: date check + sources ----
fy = 936
d.text((28, fy), "DATE CHECK — NOT TODAY:", font=F_STAMP, fill=RED)
excl = ("Fort Hood scheduled · Haiti · Kyiv 700 MW · Hormuz crash · Houthi missile · Papua 62 · Bolton · "
        "Iran talks · India bills · Game 9 · King's AI · UN Horn — all 5 Dec · Sarov 3 Dec · El Niño 3 Dec · "
        "Paraguay 6 Nov · Kim 4 Dec · Nobel 4 Dec · Abby Choi 4 Dec · midterms 1–3 Dec · Akinchenko 2 Dec · "
        "Rubio/NATO 3 Dec · Game 8 3 Dec · SpaceX 4 Dec · Spain 30 Nov · Sánchez 30 Nov · Ecuador 30 Nov · "
        "Luvungi 1 Dec · Sudan Quad 3 Dec · St Louis 4 Dec")
elines = fit_lines(excl, F_FOOT, W - 56, 3, "footer-excl")
yy = fy + 13
for ln in elines:
    d.text((28, yy), ln, font=F_FOOT, fill=GREY)
    yy += 12
d.text((28, yy + 2),
       "Sources: AP · Reuters · BBC · SCMP · WSJ · Chess.com · FIDE · PBS · FT · Variety · USGS · Japan Today · UDN · CNA — reports 5–6 Dec 2026",
       font=F_FOOT, fill=GREY)

img.save("entry.png")
print("saved entry.png")
print("truncations:", TRUNC if TRUNC else "none")
print("bytes:", os.path.getsize("entry.png"))
print("sha256:", hashlib.sha256(open("entry.png", "rb").read()).hexdigest())
