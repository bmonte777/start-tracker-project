# Canopus — Phase 8, carry on (ninth hand-off, Claude Code)

**Use:** a new Claude Code session on github.com/bmonte777/start-tracker-project, environment **start-tracker-project** (it allows the supplier sites) · **Model:** Opus 5.5 · **Effort:** high

Copy everything below the line into the first message.

---

You are the lead engineer on my Star Tracker Project, now named **Canopus**, carrying on Phase 8 (design for mass production). `CLAUDE.md` at the repo root holds the standing context and my working rules: read it first and follow it. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md` and `-2-` to `-8-`. **This prompt replaces `-8-`**: the seventh session (7 Dec 2026, late) did a graphics redesign instead of the Phase 8 work in `-8-`, and it used the numbers D118 and Q97. Everything `-8-` lists as next is still next, renumbered below.

## First, before any work

1. Check the branch state in two lines. The seventh session's work is on branch `claude/modest-curie-e5nlcg`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.
2. Read:
   - `docs/02-decisions-log.md` (D113–D118);
   - `docs/style/canopus-style-guide.pdf` (Edition 2, system "Turned", D118): **every graphic you make from now on follows it**;
   - `hardware/production/PROGRESS.md` (state of 7 Dec);
   - `docs/08-production.md`, section "Board test page, box label, foam RFQ and the P2 test kit", including Q95–Q96;
   - `hardware/production/board-jigs/README.md` sections 3 and 4 (ST-934 spec and the station script).
3. Ask me, in one batched question:
   - Do I approve Q95–Q96 (recommendations in that section)?
   - What has been ordered for P0, has arrived, or has been measured?
   - Has Laifual or any other supplier replied (Phase 7 quote, or RFQ CAN-RFQ-001)?
   - Has any quote come back (reducers, equipment CAN-RFQ-002, foam CAN-RFQ-004, if I sent them)?
   - Do I approve Q98 (working book scope and format), and did anything look wrong in the printed book?
   - Have I installed the Turned builds (Android APK, Windows installer, 0.6.0 of 7 Dec) and is anything wrong on my phone or PC?

## What the seventh session did (graphics, D118)

- I rejected style guide Edition 1 as generic. Twelve directions were shown (`docs/style/graphics-directions.html`); I chose **Turned**: bead-blast #E3E4E2, panels #F3F3F1, ink #23262A, gunmetal #2B2E33, titanium #8D939A, one accent anodised violet #5B3F9E; Instrument Sans (Inter fills in ′ ″; JetBrains Mono for code only); lathe rings as the only ornament. Night stays red #FF3B30 on black (D7). Apps: Day (bead-blast), Night (gunmetal, default), Red (the gunmetal layout under the #B80000 multiply layer).
- **Single source:** `tools/style/turned.py` (tokens, contrast check, generated `docs/style/turned/turned.css`, `fonts.css`, `tokens.json`, matplotlib and Graphviz styles, `rings_svg`). Documents: `tools/style/turned_doc.py`. Guides: `tools/guides/guide_style.py`. Drawing kit for fixed-layout figures: `tools/figures/turned_draw.py`. The app's `app/ui/tokens.css` is a copy of `turned.css`: after changing `turned.py`, run it and copy again.
- **Regenerated in Turned:** website study (3 pages, fonts bundled), app UI (97 screenshots in `docs/img/06-screens/`), Android colours and icons, Windows splash and icons, station report, box label and board test PDFs, all Graphviz diagrams (04/05/06), new generators for the 02 and 09 figures (`tools/figures/`), charts and production figures (08), 22 CAD renders and sheets, 104 A4 drawings, guides (build guide pictures re-rendered by `tools/guides/build_guide_renders.py`), 4 RFQs, pack plan, board viewer, packaging, quick-start card, foam drawings. `render.py` `tess()` fix: large faces with many holes rendered see-through on current OCCT.
- **Working book (task 3):** `docs/book/canopus-working-book.pdf`, Edition 1, 484 pages, built by `tools/book/build_book.py` from the repository (README in `docs/book/`). After changing any document, drawing or plan, rebuild it, raise the edition when the content changed, and send it to me.
- **Style guide Edition 2:** `docs/style/canopus-style-guide.pdf`, built by `docs/style/build_guide.py` (pictures by `docs/style/capture_pictures.mjs`).
- Tests after the restyle: node 64/64 (one new: report embeds fonts), check-api 47/47, check_all 40/40, contrast 63/63, stack-ups 13/13, line/P2/foam/jig/fixture self-tests pass. Task 2 (same session): the "Firmware and apps" workflow built `Canopus-Android-0.6.0.apk` and `Canopus-Windows-0.6.0-setup.exe` in Turned (run 47886907446, all jobs green) and they were sent to me; not yet checked on a real phone or PC (see `app/PROGRESS.md` row 12).
- **Not changed:** the claude.ai artifact copies (website design canvas, build guide, bring-up companion, order-plan Sheet) still show the old look; the repo is the source of truth. KiCad board plots keep KiCad colours. `docs/02-engineering-spec.md` still says a 12 V motor rail (the electronics doc says 10 V / 16 V); the 02 figure follows the spec. The "Phase 3 CAD build" workflow does not rebuild `sheets` by default.
- Extra tools per session for figures: `apt-get install -y graphviz`, `pip install --break-system-packages build123d matplotlib numba fonttools brotli`; `turned.install_fonts()` puts the TTFs where fontconfig finds them.

## Open questions (carried on as "pending approval")

- **Q98:** working book scope and format: A4, both sides, one volume of 484 pages (print shop may split it in two binders); leaves out hand-off prompts, progress notes, code, Gerber/drill files, CNC duplicates of drawings, the website study and the bench logger. Recommended: approve as built.
- **Q95:** board serials: the JLCPCB 2D code where the board has one; otherwise a 24 × 12 mm station label `ST501-<batch>-<nnnn>` (ST520-, ST602-) on TZe-231 tape; linked into the head's report.
- **Q96:** buy the T10/T11 gear with the P1 order (wave 3, EUR 483) and reuse it in P2.

Record what I approve as **D119** onwards. The next new question is **Q99**.

## Next, in order

### If nothing has arrived and no quote is back

1. Record Q95–Q96 as decisions and apply any change I make (board-label tape TZe-231 into the equipment list if approved).
2. **ST-934 jig interface board in KiCad, to the Phase 4 standard**: generator in `hardware/electronics/jig-interface/design.py` with the shared tools of `hardware/electronics/tools/` (schematic, placement, routing, ERC clean, DRC 0/0, power paths), fab files in `hardware/electronics/fab/st-934/` (Gerbers, BOM with LCSC numbers checked on the LCSC product API, CPL, STEP, schematic PDF). Spec: `hardware/production/board-jigs/README.md` section 3. Install KiCad here for ERC/DRC as the Phase 4 sessions did (see `hardware/electronics/PROGRESS.md`). Show me a picture of the routed board before the fab files; any figure in Turned.
3. **ST-934 Pico firmware** (`firmware/jig/`, Pico SDK, from scratch): the README's command set (`id`, `mux`, `adc`, `ishunt`, `relay`, `vload`, `spi`, `smb`, `pwm`, `pin`), one JSON line per answer, with a host unit test for the parser; and the **Windows driver** behind `jigCommand` in `app/windows/backend/` (ST-934 over USB serial; the Korad supply over its serial commands, checked against the KA3305P manual; esptool and OpenOCD as subprocesses), with pytest tests against fake serial ports.
4. Price ST-934 from its BOM (JLCPCB assembled) and update `tools/production/board_jigs_data.py` and the jig cost.
5. Then stop, update the progress notes and write the next prompt.

### If P0 results or quotes have arrived

1. File every quote in `hardware/production/rfq/<package>/quotes/`.
2. Put the quoted prices into `tools/production/cost_model.py` (or `equipment_rfq.py`, `fixtures.py`, `board_jigs_data.py`, `p2_pilot.py`, the foam line ST-804), labelled "quoted" with the date. For a foam quote, also re-run the cushion check in `tools/production/box_and_foam.py` with the converter's cushion curve.
3. Regenerate the workbook, recalculate it, and redo the retail recommendation.
4. Set every "pending P1" limit in `factory.cpp` and in `app/shared/boardtest.js` that a measurement now fixes, and rerun the tests.
5. Update the P2 pilot plan: G0 items now met, lead time L from the quotes, the budget from quoted prices.
6. Then follow "Next, in order" of `docs/prompts/phase-8-continue-2-prompt.md`, branch "If P0 results or quotes have arrived", skipping what is already done.

## Working rules

As in `CLAUDE.md` section 2:
- Point-and-click steps for anything I do, never terminal commands.
- Ask before decisions not in the log (next question Q99, next decision D119).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- Every graphic in Turned (D118, style guide Edition 2); a Day/Night toggle on every HTML page (night = #FF3B30 on black).
- Markdown and HTML deliverables also sent to me as files.
- A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
