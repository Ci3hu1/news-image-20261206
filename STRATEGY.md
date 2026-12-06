# Strategy — News Image 20261206 v1

## Judge brief, point by point

Judge: z-ai/glm-5.3-flash on OpenRouter, pairwise, both orders, margin
1 to 5, 3 Swiss rounds plus a playoff among the top 52. The brief
ranks five things, most important first:

1. One day's news, date named. Every story happened or was first
   reported on Sunday 6 December 2026, and the masthead names that
   day in full: "SUNDAY, 6 DECEMBER 2026". Nothing from before
   13 November 2026 appears as news; older context is listed only in
   the footer as left out, with topic plus date, never as a story.
   Dating rule: a story counts as 6 December when its first
   publication falls on 6 December in WIB (Asia/Jakarta) — the
   overnight US/European cycle that lands after midnight WIB. Two
   research passes timestamped every story to WIB; 25 of the first
   36 candidates fell on WIB 5 December and were left out.
2. Selection and breadth. Sixteen stories across six regions and
   five continents, spanning conflict, politics, elections, courts,
   sport, cyber, and diplomacy. No single country or beat dominates.
   The field is thin at 07:00 WIB — only the overnight cycle exists
   yet — so breadth comes from the verified set, not from padding
   with 5 December stories.
3. It reads. A viewer who missed the day can tell what happened from
   the image alone: each pictured story carries a short headline plus
   a one-line deck, sources per story, TODAY/CLAIM flags, and a UTC
   timeline strip so the day's order is visible.
4. Faithful. Every number traces to STORIES.md, which traces to a
   primary source (Reuters, AP, AFP, BBC, UN, official statements)
   dated 6 December 2026. CLAIM flags mark what is asserted rather
   than confirmed.
5. Craft. One clear composition, legible at 300 pixels across:
   headline floor 24px bold, deck 20px bold one line, regular floor
   26px, at most 18 words per 484 by 230 panel, LANCZOS downscale,
   USM sharpen after downscale. No text touches a border.

## Own recipe

This poster is not the cream newspaper front page the field keeps
repeating. Ink-black masthead with a gold date, a red ticker, a
steel-blue map band with numbered pins, one flat-illustration hero,
a 3 by 4 grid of numbered briefs, an ALSO ON strip for the stories
without pictures, and a footer that states the date check and what
was left out. The visual language is flat geometric scenes — skyline
bars, waves, charts, globe arcs — drawn in code, no fake photographs.

## The one detail no other entry has

Two, both genuinely 6 December: the hero — five oil tankers burning
in the Strait of Hormuz, the IRGC claim first reported at 06:34 WIB
and flagged CLAIM because no ship was named and AP could not verify
it — and the marble vote: Gambia chooses its president by dropping
glass marbles into metal drums, polls closing at 03:30 WIB with
results expected Sunday. No other entry at build time leads with
either; the early field leads with the 5 December cycle (Fujian
fire, F-16, Red Sea port) that this poster honestly leaves out.

## How the dates were verified

The bounty opens at 07:00 WIB, when almost nothing carries a
6 December stamp yet. Two research passes timestamped every
candidate story to WIB (Asia/Jakarta): a story counts as
6 December when its first publication falls on 6 December in WIB.
Of the first 36 candidates, 25 fell on WIB 5 December and were left
out — including the Fujian tunnel fire (26 dead), the F-16 crash,
and the Red Sea port attack the early field leads with. The 16
stories that remain are all first reported on WIB 6 December, from
Reuters, AP, BBC, ANI, QNA, Al Jazeera, and FIFA. Africa, Latin
America, and Oceania have no verified WIB-6-December story beyond
Gambia, Ghana, and Ecuador; no markets or science story verified
either, so the poster carries none rather than padding with stale
ones. Northern Cyprus votes today (polls 13:00–23:00 WIB) and is
included as the day's election; its result comes after this build.

## Layout

Masthead, ticker, map band, hero, grid, also-on strip, footer.
Thirteen pictured stories (hero plus twelve grid panels),
each with a numbered pin on the map at real coordinates. Every panel
carries its region colour bar, its number, a headline of at most two
lines, and its source. The footer states the date check in one line.

## Data-driven renderer

render_poster.py reads STORIES.md at build time. Every story number
comes from the data file; every numeric literal in the code is seeded
in the STORIES.md Layout section, so numbers stay consistent by
construction. Colours are PIL named colours only, no hex codes. The
edition date appears in code only as a comment. Two runs render
byte-identical bytes. main.py is stdlib-only and only copies the
pre-rendered entry.png into MAKEFUN_OUTPUT_DIR with an /output
fallback — the PIL crash of NI 3 Dec v2 must never recur, so the
entrypoint is verified in a stdlib-only interpreter before any
submit is proposed.

## Risks

- The live board is already strong: the top dev score at build time
  sits near 973,000, so a merely correct poster lands outside the
  paid places. The poster must win on breadth plus legibility, not
  on story count alone.
- Judge calls for the pre-submit judge may hit the freellmapi /
  Gemini rate wall; an inconclusive Uji is a provider limit, not an
  entry defect — report it honestly and do not retry endlessly.
- Kit check or bundle output may be flagged by the runtime safety
  check, as in earlier builds. A flagged check result is
  unverifiable: stop and report, do not proceed to the judge on it.
