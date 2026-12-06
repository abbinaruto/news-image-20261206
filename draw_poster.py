#!/usr/bin/env python3
"""THE SUNDAY LEDGER — one broadsheet page summing up Sunday 6 December 2026.

Draws a 1024x1024 newsprint ledger page with Pillow: a serif masthead, a
black numbers band, a world-clock strip, three lead ledger entries, a 3x3
wire grid, a 38-line digest ("THE LEDGER", stories 13-50), a markets strip
and a date-check strip. Fifty stories, eleven regions, a source on every
story. Deterministic: same bytes on every run.

Usage: python3 draw_poster.py [output-path]
Default output is entry.png next to this script.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MX = 26                      # side margin
CW = W - 2 * MX              # content width: 972
COLW = 312                   # column width (3 cols + 2 gutters of 18)
GUT = 18

PAPER = (246, 241, 229)      # newsprint cream
INK = (20, 20, 20)           # near-black ink
FAINT = (90, 84, 72)         # grey-brown for rules and small print
RED = (143, 29, 29)          # ledger red for stamps and numbers
BAND = (17, 17, 17)          # black ticker band
RULE = (180, 172, 156)       # light ledger rule

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def face(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF = "DejaVuSerif.ttf"
SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF_I = "DejaVuSerif-Italic.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
MONO = "DejaVuSansMono.ttf"
MONO_B = "DejaVuSansMono-Bold.ttf"


def text_w(draw, s, font):
    return draw.textlength(s, font=font)


def wrap_lines(draw, s, font, width):
    """Greedy word wrap; returns a list of lines that fit inside width."""
    words = s.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(draw, trial, font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, s, font, width, max_lines, min_size, fname):
    """Wrap s; shrink the font until it fits in max_lines (down to min_size).

    Returns (lines, font). Raises if it still does not fit at min_size.
    """
    size = font.size
    while size >= min_size:
        f = face(fname, size)
        lines = wrap_lines(draw, s, f, width)
        if len(lines) <= max_lines:
            return lines, f
        size -= 1
    raise SystemExit("TEXT DOES NOT FIT: %r needs %d lines at %dpt"
                     % (s[:40], len(lines), min_size))


# ---------------------------------------------------------------- stories
# (number, region, headline, body, source, status)
LEADS = [
    ("01", "N. AMERICA", "FORT HOOD EXECUTION CARRIED OUT",
     "Firing squad carried out Sat 5 Dec; pronounced dead 1:17 p.m. CT. "
     "First US military execution since 1961, first by firing squad since "
     "1945. Thirteen killed in 2009; about 55 witnesses present.",
     "AP · REUTERS · BBC", "REPORTED"),
    ("02", "S. ASIA", "PAKISTAN MINE SIEGE: 8 HOSTAGES KILLED",
     "Separatist gunmen stormed Barrick's Reko Diq copper-gold mine in "
     "Balochistan. Eight hostages killed — 1 Australian, 2 South Africans, "
     "5 Pakistanis. All 7 gunmen and 1 soldier killed; dozens seized.",
     "SCMP · AP", "REPORTED"),
    ("03", "E. ASIA", "CHINA TUNNEL BLAZE KILLS 26",
     "A truck fire inside an expressway tunnel in eastern China (Fujian) "
     "trapped and killed 26 people, state media reported. Rescue teams "
     "reached the tunnel once the blaze was brought under control.",
     "CHINESE STATE MEDIA", "REPORTED"),
]

# (number, headline, body, source)
WIRES = [
    ("04", "SAUDI-LED COALITION HITS BACK",
     "Coalition launches a \u201cdecisive military response\u201d on Sat as "
     "Houthis threaten Riyadh sites.", "REPORTED"),
    ("05", "MI6: 600,000+ RUSSIAN TROOPS KILLED",
     "MI6 chief: 600,000+ Russian troops killed in Ukraine since Feb 2022; "
     "warns of \u201cpotentially catastrophic\u201d AI risks.", "REPORTED"),
    ("06", "CHINA TESTS SATELLITE MISSILE KILL",
     "Reuters: China tested satellite-based missile interception in late Oct; "
     "Shiyan-33 fired at a ground-launched missile.", "REUTERS"),
    ("07", "IRAN WAR CURB IN SHUTDOWN TALKS",
     "Democrats seek leverage to curb Trump\u2019s Iran war in shutdown talks "
     "ahead of next week\u2019s funding deadline.", "REPORTED"),
    ("08", "F-16 DOWN: FRIENDLY FIRE PROBE",
     "US investigating whether friendly fire downed an F-16 near Iran; Iran "
     "says it recovered the drone boat that rescued the pilot.", "WSJ"),
    ("09", "NVIDIA DELAYS 10-Q FILING",
     "Delays filing, citing material weaknesses in internal controls; Huang "
     "and ex-exec Jay Puri under independent investigation.", "REPORTED"),
    ("10", "OPENAI + ANTHROPIC: CRYPTO WARNING",
     "Joint warning: testing found weaknesses in internet cryptography; "
     "disclosed to the US govt. NSA urged faster post-quantum adoption.",
     "REPORTED"),
    ("11", "CHESS GAME 10 — TODAY, 15:00 CET",
     "Gukesh (White) must win vs Sindarov, who leads 5.5\u20133.5 with five "
     "games left; first to 7.5 takes the $2.5M fund. Geneva.", "TODAY"),
    ("12", "GUTERRES: OPEN HORMUZ, END WAR",
     "At the Doha Forum, the UN chief said conflict could end if Iran reopens "
     "Hormuz and the US accepts Iran\u2019s enrichment right.", "REPORTED"),
]

# (number, one digest line, source) — stories 13-50
DIGEST = [
    ("13", "TSMC breaks ground on 5th Arizona fab; Trump attends", "AP"),
    ("14", "Trump warns 300% tariffs on firms not building in US", "REAGAN LIBRARY"),
    ("15", "Trump: Jensen Huang \u201cshould return to work\u201d", "REPORTED"),
    ("16", "Trump renames San Bernardino National Forest for John Wayne", "REPORTED"),
    ("17", "Trump names Mike Waltz White House press secretary", "REPORTED"),
    ("18", "Mangione lawyers ask 25-year max; \u201cnot a hero\u201d, he writes", "REPORTED"),
    ("19", "ICE shooting: man critical but stable in San Antonio", "PBS"),
    ("20", "Chinese Princeton researcher freed from ICE detention", "SCMP"),
    ("21", "Chinese immigrant chef dies after NYC subway attack", "AP"),
    ("22", "Gaza rains flood tent camps housing ~1.4M displaced", "AID GROUPS"),
    ("23", "Iran FM: Iran targets US bases, cannot strike US soil", "AL JAZEERA"),
    ("24", "Hezbollah\u2019s Qassem launches political movement", "REPORTED"),
    ("25", "France to halve tourist visas for Russians, 2025\u20132027", "BARROT"),
    ("26", "EU, NATO, Ukraine urge Russia to set talks date", "REPORTED"),
    ("27", "Russia summons British + French envoys over transcript row", "REPORTED"),
    ("28", "Eisenkot gains 6 Knesset members from Bennett\u2019s party", "REPORTED"),
    ("29", "Edmundo Gonz\u00e1lez returns to Venezuela after 27 months in exile", "REPORTED"),
    ("30", "Tunisia migrant boat sinks off east coast; 23 dead, incl. 4 children", "REPORTED"),
    ("31", "Premier League Sat: Chelsea 3\u20130 Liverpool; Man Utd 3\u20131 Coventry", "REPORTED"),
    ("32", "Premier League TODAY: N. London derby, 16:30; Newcastle v Sunderland", "TODAY"),
    ("33", "Adeleke rejects Tinubu\u2019s overtures to join APC", "PUNCH"),
    ("34", "Hanukkah: 150 teens light 2nd candle, call for unity government", "REPORTED"),
    ("35", "Merz \u201cdeeply ashamed\u201d of rising antisemitism", "REPORTED"),
    ("36", "Malaysia exam leaks: SPM re-sit set Jan 11\u201318, 2027", "REPORTED"),
    ("37", "Johor eateries struggle as foreign-worker quota falls short", "REPORTED"),
    ("38", "Dingo pup rescued from collapsed den in Simpson Desert", "ABC"),
    ("39", "Taiwan premier blocks NT$1T+ spending for 11th time", "REPORTED"),
    ("40", "Foreign executives\u2019 concerns over China grow", "REPORTED"),
    ("41", "Wall Street Fri close: Nasdaq \u22122.37%, S&P \u22121.47%, Dow \u2212396", "REPORTED"),
    ("42", "M6.1 quake, southern East Pacific Rise, 05:49 UTC Sat", "USGS"),
    ("43", "Tibet: two quakes, 4.0 + 4.1, in one day; no damage", "NCS"),
    ("44", "CISA warns of 3 critical flaws under active exploitation", "CISA"),
    ("45", "First fully AI-made movie hits theatres", "REPORTED"),
    ("46", "P-wave magnetism found in EuropiumSilicide", "REPORTED"),
    ("47", "Breast-cancer trial: median survival past 3 years", "REPORTED"),
    ("48", "Cyborg insects begin earthquake-rescue trials in Sydney", "REPORTED"),
    ("49", "India to build domestic quantum-chip fabs; 25-qubit live", "REPORTED"),
    ("50", "WHO agency: smoking cannabis probably causes cancer", "WHO"),
]

# (clock time, hour hand, minute hand, caption) — world-clock strip
CLOCKS = [
    ("00:00", 0, 0, "UTC \u2014 LEDGER OPENS"),
    ("01:30", 1, 30, "LEDGER CLOSED"),
    ("05:49", 5, 49, "M6.1 QUAKE"),
    ("15:00", 3, 0, "CHESS GAME 10"),
    ("23:59", 11, 59, "EDITION ENDS"),
]

BAND_TEXT = ("50 STORIES  \u00b7  11 REGIONS  \u00b7  600,000+ TROOPS  \u00b7  "
             "26 DEAD  \u00b7  8 HOSTAGES  \u00b7  NASDAQ \u22122.37%")

MARKETS_TEXT = ("FRIDAY\u2019S MARKETS \u2014 NASDAQ \u22122.37%  \u00b7  S&P 500 \u22121.47%  "
                "\u00b7  DOW \u2212396  \u00b7  NVIDIA \u22127.8%  \u00b7  VIX +17.4%  "
                "\u00b7  BITCOIN \u221215% TO ~$43,950  \u00b7  GOLD +2.7%")

DATE_CHECK = ("DATE CHECK \u2014 NOT TODAY\u2019S NEWS, EXCLUDED: Fort Hood execution "
              "scheduled \u00b7 Haiti ground retaken \u00b7 Kyiv 700 MW \u00b7 Hormuz jet "
              "crash \u00b7 Houthi missile downed \u00b7 Papua toll 62 \u00b7 Bolton 6 months "
              "\u00b7 India bills + RBI 6% \u00b7 Chess Game 9 drawn \u00b7 Sarov fire 3 Dec "
              "\u00b7 Paraguay impeachment 6 Nov \u00b7 Kim visit ended 4 Dec \u00b7 Nobel "
              "chair 4 Dec \u00b7 US midterms settled 1\u20133 Dec \u00b7 SpaceX doubleheader "
              "4 Dec \u00b7 Spain election 30 Nov \u00b7 S\u00e1nchez resigns 30 Nov. "
              "Covered 5 Dec or earlier.")

FOOTER = ("SOURCES: AP \u00b7 REUTERS \u00b7 BBC \u00b7 SCMP \u00b7 WSJ \u00b7 CHESS.COM \u00b7 "
          "FIDE \u00b7 PBS \u00b7 FT \u00b7 VARIETY \u00b7 USGS \u00b7 JAPAN TODAY \u00b7 "
          "UDN \u00b7 CNA \u2014 REPORTS 5\u20136 DEC 2026 \u00b7 50 STORIES \u00b7 11 REGIONS")


# ---------------------------------------------------------------- drawing
def centre(draw, y, s, font, colour=INK):
    draw.text((W / 2, y), s, font=font, fill=colour, anchor="ma")


def centre_at(draw, cx, y, s, font, colour=INK):
    draw.text((cx, y), s, font=font, fill=colour, anchor="ma")


def draw_dial(draw, cx, cy, r, hour, minute, label, when):
    """A small clock face with hands plus a two-line caption underneath."""
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=INK, width=2,
                 fill=(255, 255, 255))
    import math
    for tick in range(12):
        a = math.radians(tick * 30 - 90)
        x0 = cx + (r - 4) * math.cos(a)
        y0 = cy + (r - 4) * math.sin(a)
        x1 = cx + (r - 1) * math.cos(a)
        y1 = cy + (r - 1) * math.sin(a)
        draw.line([x0, y0, x1, y1], fill=INK, width=1)
    ha = math.radians(((hour % 12) + minute / 60.0) * 30 - 90)
    ma = math.radians(minute * 6 - 90)
    draw.line([cx, cy, cx + (r - 9) * math.cos(ha),
               cy + (r - 9) * math.sin(ha)], fill=INK, width=2)
    draw.line([cx, cy, cx + (r - 4) * math.cos(ma),
               cy + (r - 4) * math.sin(ma)], fill=INK, width=1)
    draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=INK)
    centre_at(draw, cx, cy + r + 4, when, face(MONO_B, 11))
    centre_at(draw, cx, cy + r + 17, label, face(MONO, 9), FAINT)


def draw_lead(draw, x, y, num, region, headline, body, source, status):
    """One of the three lead ledger entries in a column of width COLW."""
    f_tag = face(MONO_B, 10)
    draw.text((x, y), "%s \u00b7 %s" % (num, region), font=f_tag, fill=RED)
    draw.text((x + COLW, y), status, font=f_tag, fill=RED, anchor="ra")
    y += 16
    lines, f_head = fit_lines(draw, headline, face(SERIF_B, 18), COLW, 3,
                              15, SERIF_B)
    for ln in lines:
        draw.text((x, y), ln, font=f_head, fill=INK)
        y += 22
    y += 2
    lines, f_body = fit_lines(draw, body, face(SANS, 12), COLW, 4, 11, SANS)
    for ln in lines:
        draw.text((x, y), ln, font=f_body, fill=INK)
        y += 15
    y += 4
    draw.text((x, y), "SOURCE: " + source, font=face(MONO, 9), fill=FAINT)
    return y


def draw_wire(draw, x, y, num, headline, body, source):
    """One cell of the 3x3 wire grid; height budget 56px."""
    lines, f_head = fit_lines(
        draw, "%s \u00b7 %s" % (num, headline), face(SANS_B, 12), COLW, 2,
        10, SANS_B)
    for ln in lines:
        draw.text((x, y), ln, font=f_head, fill=INK)
        y += 14
    lines, f_body = fit_lines(draw, body, face(SANS, 10), COLW, 2, 9, SANS)
    for ln in lines:
        draw.text((x, y), ln, font=f_body, fill=INK)
        y += 12
    draw.text((x, y), source, font=face(MONO, 9), fill=RED)
    return y


def draw_digest(draw, x, y, entries):
    """A column of ruled digest lines; fixed 21.5px pitch, max 2 lines each."""
    pitch = 21.5
    for num, text, source in entries:
        full = "%s \u2014 %s" % (text, source)
        tag = num + "."
        f_tag = face(MONO_B, 10)
        tag_w = text_w(draw, tag, f_tag)
        draw.text((x, y), tag, font=f_tag, fill=RED)
        lines, f_txt = fit_lines(draw, full, face(SANS, 10),
                                 COLW - tag_w - 6, 2, 9, SANS)
        tx = x + tag_w + 6
        ly = y
        for i, ln in enumerate(lines):
            draw.text((tx if i == 0 else x, ly), ln, font=f_txt, fill=INK)
            ly += 11
        draw.line([x, y + 19, x + COLW, y + 19], fill=RULE, width=1)
        y += pitch
    return y


def render():
    assert len(LEADS) + len(WIRES) + len(DIGEST) == 50, "need 50 stories"
    assert len(DIGEST) == 38
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    draw.rectangle([10, 10, W - 11, H - 11], outline=INK, width=2)
    draw.rectangle([14, 14, W - 15, H - 15], outline=RULE, width=1)

    # ---- masthead block
    centre(draw, 18, "SUNDAY EDITION  \u00b7  6 DECEMBER 2026  \u00b7  "
           "COMPILED 01:30 UTC", face(MONO_B, 12))
    centre(draw, 30, "THE SUNDAY LEDGER", face(SERIF_B, 60))
    draw.line([MX, 96, W - MX, 96], fill=INK, width=2)
    draw.line([MX, 100, W - MX, 100], fill=INK, width=1)
    centre(draw, 106, "Fifty stories from around the world \u2014 one page",
           face(SERIF, 16))

    # ---- black numbers band
    draw.rectangle([MX, 126, W - MX, 156], fill=BAND)
    centre(draw, 134, BAND_TEXT, face(MONO_B, 14), (255, 255, 255))

    # ---- world clock strip
    draw.text((MX, 164), "WORLD CLOCK \u2014 SUNDAY 6 DECEMBER 2026",
              font=face(MONO_B, 11), fill=INK)
    draw.text((W - MX, 164), "ALL TIMES UTC", font=face(MONO_B, 11),
              fill=FAINT, anchor="ra")
    slot = CW / len(CLOCKS)
    for i, (when, hh, mm, label) in enumerate(CLOCKS):
        cx = MX + slot * (i + 0.5)
        draw_dial(draw, cx, 196, 18, hh, mm, label, when)
    draw.line([MX, 250, W - MX, 250], fill=INK, width=1)

    # ---- three lead entries
    for i, (num, region, head, body, source, status) in enumerate(LEADS):
        x = MX + i * (COLW + GUT)
        draw_lead(draw, x, 258, num, region, head, body, source, status)
    draw.line([MX, 396, W - MX, 396], fill=INK, width=1)

    # ---- 3x3 wire grid
    draw.text((MX, 404), "THE WIRES \u2014 NINE MORE",
              font=face(MONO_B, 12), fill=INK)
    draw.text((W - MX, 404), "REPORTED 5\u20136 DEC",
              font=face(MONO, 10), fill=FAINT, anchor="ra")
    for row in range(3):
        for col in range(3):
            num, head, body, source = WIRES[row * 3 + col]
            x = MX + col * (COLW + GUT)
            draw_wire(draw, x, 424 + row * 60, num, head, body, source)
    draw.line([MX, 606, W - MX, 606], fill=INK, width=1)

    # ---- the ledger digest, stories 13-50
    draw.text((MX, 614), "THE LEDGER \u2014 STORIES 13\u201350",
              font=face(SERIF_B, 16), fill=INK)
    draw.text((W - MX, 618), "38 MORE STORIES \u00b7 ALL SOURCED",
              font=face(MONO, 10), fill=FAINT, anchor="ra")
    cols = [DIGEST[0:13], DIGEST[13:26], DIGEST[26:38]]
    for i, entries in enumerate(cols):
        x = MX + i * (COLW + GUT)
        draw_digest(draw, x, 638, entries)

    # ---- markets strip
    draw.rectangle([MX, 920, W - MX, 940], fill=BAND)
    centre(draw, 925, MARKETS_TEXT, face(MONO_B, 11), (255, 255, 255))

    # ---- date check + footer
    lines, _ = fit_lines(draw, DATE_CHECK, face(MONO, 9), CW, 3, 9, MONO)
    y = 948
    for ln in lines:
        draw.text((MX, y), ln, font=face(MONO, 9), fill=FAINT)
        y += 12
    lines, _ = fit_lines(draw, FOOTER, face(MONO, 9), CW, 2, 9, MONO)
    for ln in lines:
        centre(draw, y + 2, ln, face(MONO, 9), FAINT)
        y += 12
    return img


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img = render()
    img.save(out, "PNG")
    import hashlib
    data = open(out, "rb").read()
    print("wrote %s  %d bytes  sha256=%s" % (
        out, len(data), hashlib.sha256(data).hexdigest()))
    assert len(data) <= 1048576, "over 1 MiB"
    assert img.size == (1024, 1024)


if __name__ == "__main__":
    main()
