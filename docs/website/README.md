# Canopus — website design study (not for publication)

A design study for a future product site, made in Phase 9a. Nothing here is published, and the interest form sends nothing.

- **Open it:** double-click `index.html` (landing), `specs.html` or `support.html`. Day/Night switch at the top right of every page; the choice is remembered between pages.
- **Look:** decision D118, "Turned" (replaces D101 "Night observatory"; source `tools/style/turned.py`). Day: bead-blast #E3E4E2 ground, #F3F3F1 and white panels, ink #23262A, one violet accent #5B3F9E (links, buttons, key figures), Instrument Sans for everything with Inter filling in ′ and ″, sentence-case headings. The hero render sits on a light plate inside a gunmetal #2B2E33 plate with lathe rings and a small violet boss; rings never sit behind text. Night mode is #FF3B30 on black only (lines #5A120D), and the CAD renders turn red-on-black too.
- **Works offline:** the fonts are bundled in `fonts/` (Instrument Sans and Inter, WOFF2, SIL OFL 1.1).
- **Design canvas:** the same three pages on the Design canvas "Canopus — Website design study", https://claude.ai/artifact/1HEVoUPqnL5tCx2WZk1vGN (that copy still shows the D101 look until it is republished). Sources in `design-canvas/`; `tools/render_dc.mjs` turns them into the standalone pages here.
- **Images:** prototype P1 CAD renders from `docs/img/03-*.png`, with their title band cut off by `tools/make_img.py` (run it after the "Phase 3 CAD build"). No other brand's logo or photo is used.
- **Numbers:** from the engineering spec and the user guide's specification table; the Polaris column was rechecked on the web on 24 Nov 2026 (sources in the page footnote).
- **Still open:** no price (none given), contact address `[YOUR EMAIL]`, the domain (Bruno chooses), real photos and the maintenance guide after P1.
