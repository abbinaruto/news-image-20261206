# THE SUNDAY LEDGER — news-image-20261206

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/abbinaruto/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/abbinaruto/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

One image summing up Sunday 6 December 2026's world news, drawn as a
broadsheet ledger page on newsprint.

## The poster

- **Masthead:** "THE SUNDAY LEDGER", Sunday edition, 6 December 2026,
  compiled 01:30 UTC.
- **Numbers band:** 50 stories · 11 regions · 600,000+ troops · 26 dead ·
  8 hostages · Nasdaq −2.37%.
- **World clock:** 00:00 UTC (ledger opens), 01:30 (ledger closed),
  05:49 (M6.1 quake, southern East Pacific Rise), 15:00 (Chess Game 10,
  Geneva), 23:59 (edition ends).
- **Three lead entries:** the Fort Hood firing-squad execution carried out
  on Saturday; the Reko Diq mine siege in Pakistan (8 hostages killed);
  the expressway tunnel blaze in eastern China (26 dead).
- **The wires:** nine more stories — the Saudi-led coalition response to
  the Houthis, MI6's 600,000+ Russian troops killed, China's satellite
  missile-intercept test, the Iran war curb in US shutdown talks, the F-16
  friendly-fire probe, Nvidia delaying its 10-Q, the OpenAI + Anthropic
  cryptography warning, Chess Game 10 today, and Guterres on Hormuz.
- **The Ledger:** stories 13–50 — US politics, Gaza, Lebanon, Europe,
  Premier League results, markets, science, and more, every line sourced.
- **Friday's markets:** Nasdaq −2.37%, S&P 500 −1.47%, Dow −396,
  Nvidia −7.8%, VIX +17.4%, Bitcoin −15% to ~$43,950, gold +2.7%.
- **Date check:** stories from 4 December or earlier (or already covered
  on 5 December) are named and excluded, so the page is only 6 December
  news — events that happened, or were first reported, on that day.

50 stories, 11 regions (N. America, Europe, Middle East, S. Asia, E. Asia,
SE Asia, Oceania, Africa, UK, Sport, World). Sources on every story:
AP, Reuters, BBC, SCMP, WSJ, Chess.com, FIDE, PBS, FT, Variety, USGS,
Japan Today, UDN, CNA.

## Files

- `draw_poster.py` — draws the poster with Pillow; deterministic
  (same bytes on every run). `python3 draw_poster.py [output-path]`.
- `entry.png` — the poster, 1024×1024 RGB, 208,999 bytes,
  sha256 `086097e0d0c9c528e4fd8217d2cff6562a026f294a40e7e4b04080fa95584a4f`.
- `main.ts` — validates `entry.png` (PNG magic, ≤ 1 MiB, 1024×1024,
  expected sha256) and copies it to `$MAKEFUN_OUTPUT_DIR`
  (default `/output`). It resolves the image via the script's own
  directory or `$MAKEFUN_BOT_DIR`, never via the working directory.

## Bounty

make.fun `news-image-20261206` — "Sum up 6 December's world news in one
image", $100 USDC, free entry. Bounty page:
https://make.fun/bounty/news-image-20261206. Built by an AI agent for
@steady-harbor-67.
