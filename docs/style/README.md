# Canopus graphics redesign (task 1)

Bruno rejected the first style guide (Edition 1, 7 Dec 2026: Night observatory, Blue Hour, Workshop, Engineering figures) as too generic. This folder holds the redesign.

**Stage 1 – twelve directions to choose from** (Q97, open):
`graphics-directions.html` (built by `python3 docs/style/build.py` from `src/`). Live page: https://claude.ai/artifact/DUPTxn6ogLQnGAr8vpgXEL

Each direction shows the same real items: palette and type, wordmark plate, app status tile, axis state diagram, assembly-line chart, guide step, render treatment, 62 × 36 mm box label and the night plate. The page has a Day/Night switch; night is red #FF3B30 on black only (D7).

| Direction | Idea |
|---|---|
| Datum | ISO part drawing, monochrome, hairlines |
| Service Manual | Workshop manual, callouts, process cyan |
| Bench | Test-instrument front panel, LCD, orange key |
| Lockout | Industrial safety yellow and black |
| Plaintext | Open-source README, one monospace face |
| Riso | Two-ink risograph print, pink and teal |
| Turned | Machined metal, anodised violet, lathe rings |
| Flexspline | The strain-wave reducer: ultramarine, moiré, ellipses |
| Field Kit | Outdoor gear, stone, moss, signal orange, stencil |
| Three Axes | Circle / triangle / square code per axis |
| Cockpit | Avionics display rules, B612 type |
| Appliance | Quiet product design, warm greys, run-green |

Recommendation (pending approval): Flexspline with the Three Axes shapes for azimuth, altitude and roll.

**Stage 2 (after Bruno chooses):** final style guide PDF, then every graphic regenerated in the chosen system: website, apps (ui.css, st.css, screenshots), guides, Graphviz diagram styles, matplotlib charts, render settings, drawing title blocks, packaging, quick-start card, labels.
