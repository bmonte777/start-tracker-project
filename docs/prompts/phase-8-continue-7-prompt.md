# Canopus — Phase 8, carry on (seventh hand-off, Claude Code)

**Use:** a new Claude Code session on github.com/bmonte777/start-tracker-project, environment **start-tracker-project** (it allows the supplier sites) · **Model:** Opus 5.5 · **Effort:** high

Copy everything below the line into the first message.

---

You are the lead engineer on my Star Tracker Project, now named **Canopus**, carrying on Phase 8 (design for mass production). `CLAUDE.md` at the repo root holds the standing context and my working rules: read it first and follow it. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md` and `-2-` to `-6-`. This prompt says what changed in the fifth Claude Code session (7 Dec 2026) and what comes next.

## First, before any work

1. Check the branch state in two lines. The fifth session's work is on branch `claude/zen-cerf-7k1n1f`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.
2. Read:
   - `docs/02-decisions-log.md` (D111–D112);
   - `hardware/production/PROGRESS.md` (state of 7 Dec, fifth session);
   - `docs/08-production.md`, section "Loaded sample check, board jigs, packaging and the P2 pilot", including Q90–Q94;
   - `hardware/production/pilot/README.md` (P2 pilot plan, draft).
3. Ask me, in one batched question:
   - Do I approve Q90–Q94 (recommendations in that section)?
   - What has been ordered for P0, has arrived, or has been measured?
   - Has Laifual or any other supplier replied (Phase 7 quote, or RFQ CAN-RFQ-001)?
   - Has any production quote come back (reducers, or equipment CAN-RFQ-002 if I sent it)?

## Where it stands (7 Dec 2026)

- **Phase 7:** nothing ordered, nothing measured, no supplier reply. Phase 8 goes on only with work worth doing before P0.
- **D111 loaded sample check** is built: `factory.start {"loaded":true}` (six steps) in the firmware and the "Loaded sample check" preset in the station app. Limits pending P1 (row 20).
- **D112 serials:** `CAN-<batch>-<nnnn>`, packs `CANPK-<batch>-<nnnn>`.
- **Board test and programming jigs (deliverable 4, rest):** `hardware/production/board-jigs/`, made by `tools/production/board_jigs.py` from the KiCad files.
  - ST-930 press frame; ST-931 mainboard (33 probes); ST-932 encoder board (9 probes + magnet spindle); ST-933 battery board (11 probes); ST-934 interface board (Pico 2, muxes, relays) **specified, not drawn in KiCad yet**.
  - EUR 1,169 (replaced USD 3,000). Station script specification and limits in the README (2 limits pending P1).
  - Board tests at S1: +130 s per head (Q90).
- **Packaging (deliverable 10):** `hardware/production/packaging/`, made by `tools/production/box_and_foam.py` and `box_print.py`.
  - RAJA CAD4535AES box, eight-layer PE foam insert (DXF per layer, STEP), cushion 38–50 g at 1 m, gross 9.2 kg; pack inside the head (Q91).
  - Box artwork, front-panel label, quick-start card PDF, 100 × 150 mm box label template.
  - Box + foam + labels EUR 58.53 / 36.30 / 35.32 per head; **the foam is an upper estimate** (Scatole instant rate). A foam RFQ to converters is the next step.
- **P2 pilot plan (deliverable 12, draft):** `hardware/production/pilot/`, made by `tools/production/p2_pilot.py`.
  - Six heads (Q92), gates G0 (needs the P1 report) / G1 first article / G2 sign-off, test matrix, the 20 "Numbers pending P1" mapped, loaded check on every P2 head (Q93), field use (Q94).
  - Budget: parts EUR 7,875 (100-head prices) to EUR 10,701 (estimate) + EUR 5,873 one-off ≈ EUR 16,600 before VAT. IPX4 nozzle, field shipping and import duty not priced.
  - Still to do for the full deliverable: the order plan per supplier (Sheets + CSV) and the order guides, once the P1 report and the quotes are in.
- **Cost model:** tooling EUR 5,873 at every volume; labour 3.27 / 2.52 / 2.27 h.
  - Landed per head, case 1 (sets): **EUR 1,471 / 1,229 / 1,105** at 100 / 500 / 1,000 heads.
  - Landed per head, case 2 (housed): EUR 1,764 / 1,480 / 1,314.
  - Reducer sets + bearings must come in at ≤ EUR 136–186 per head for the EUR 800 landed target.
- **Tests:** firmware unit 37/37, protocol 18/18, check_all 40/40, node 49/49, check-api 47/47; measure, stack-up, line, board-jig and P2 self-tests pass. The Windows backend was not rerun (39 + 3 skipped last time). The ESP-IDF build and the CI workflows were not run.
- **Tools per session (not saved):**
  - Python packages: `pip install --break-system-packages build123d openpyxl matplotlib numba ezdxf shapely reportlab pypdfium2`.
  - App tests: build the simulator (`firmware/sim`) and point `ST_SIM` at it. Protocol tests need the simulator running (`--speed 10`).
  - Run `npm test` on its own; it runs out of memory next to pytest.

## Open questions (carried on as "pending approval")

- **Q90:** board tests at S1, in-house on our own jigs, for P2 and the first 500 heads.
- **Q91:** the pack ships fitted inside the head, at storage charge.
- **Q92:** P2 batch of six heads (reference, water and transit, climate and endurance, three in the field).
- **Q93:** the loaded check on every P2 head, then D111's 1 in 25.
- **Q94:** three P2 heads lent to outside users for 6 weeks.

Record what I approve as D113 onwards. The next new question is Q95.

## Next, in order

**If nothing has arrived and no quote is back:**
1. Record Q90–Q94 as decisions and apply any change I make to them (line model, packaging, P2 plan).
2. **Foam RFQ CAN-RFQ-004:** a short RFQ for the eight-layer PE insert (DXF per layer, STEP, foam grade, quantities 100 / 500 / 1,000, CNC-cut at 100 and die-cut from 500, lamination), with message and point-and-click sending steps, to Epoli (Trofa), Polyformes and GWP. Find each converter's contact page with sources. Same layout as CAN-RFQ-002/003.
3. **Station app, two pages:** a board-test page that runs the station script of `hardware/production/board-jigs/README.md` (simulated jig in the simulator, report per board serial), and box-label printing at S6 (the 100 × 150 mm template, head and pack serials). Node tests for both.
4. **P2 test kit:** price the IPX4 hand-held spray nozzle and a simple spray stand, the 0.01 kg scale and anything else the P2 test matrix needs that the P1 kit lacks, with sources. Put them in `tools/production/p2_pilot.py` and the P2 budget.
5. If time is left: **ST-934 jig interface board** in KiCad to the Phase 4 standard (schematic, routed, ERC and DRC clean, fab files).
6. Then stop, update the progress notes and write the next prompt.

**If P0 results or quotes have arrived:**
1. File every quote in `hardware/production/rfq/<package>/quotes/`.
2. Put the quoted prices into `tools/production/cost_model.py` (or `equipment_rfq.py`, `fixtures.py`, `board_jigs_data.py`), labelled "quoted" with the date.
3. Regenerate the workbook, recalculate it, and redo the retail recommendation.
4. Set every "pending P1" limit in `factory.cpp` that a measurement now fixes (rows 1–20), and rerun the tests.
5. Update the P2 pilot plan: G0 items now met, lead time L from the quotes, the budget from quoted prices.
6. Then follow "Next, in order" of `docs/prompts/phase-8-continue-2-prompt.md`, branch "If P0 results or quotes have arrived", skipping what is already done.

## Working rules

As in `CLAUDE.md` section 2:
- Point-and-click steps for anything I do, never terminal commands.
- Ask before decisions not in the log (next question Q95, next decision D113).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- A Day/Night toggle on every HTML page (night = #FF3B30 on black).
- Markdown and HTML deliverables also sent to me as files.
- A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
