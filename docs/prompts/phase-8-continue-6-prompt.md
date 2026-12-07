# Canopus — Phase 8, carry on (sixth hand-off, Claude Code)

**Use:** a new Claude Code session on github.com/bmonte777/start-tracker-project, environment **start-tracker-project** (it allows the supplier sites) · **Model:** Opus 5.5 · **Effort:** high

Copy everything below the line into the first message.

---

You are the lead engineer on my Star Tracker Project, now named **Canopus**, carrying on Phase 8 (design for mass production). `CLAUDE.md` at the repo root holds the standing context and my working rules: read it first and follow it. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md` and `-2-` to `-5-`. This prompt says what changed in the fourth Claude Code session (7 Dec 2026) and what comes next.

## First, before any work

1. Check the branch state in two lines. The 7 Dec work is on branch `claude/trusting-brown-s7ahr0`, with a PR into `main`. If that PR is merged, work on a new branch from `main`. If not, merge it first when its checks are clean.
2. Read:
   - `docs/02-decisions-log.md` (D108–D110);
   - `hardware/production/PROGRESS.md` (state of 7 Dec);
   - `docs/08-production.md`, section "Station app, equipment, packs and fixtures", including Q88 and Q89.
3. Ask me, in one batched question:
   - Do I approve Q88 and Q89 (recommendations in that section)?
   - What has been ordered for P0, has arrived, or has been measured?
   - Has Laifual or any other supplier replied (Phase 7 quote, or RFQ CAN-RFQ-001)?
   - Has any production quote come back (reducers, or equipment CAN-RFQ-002 if I sent it)?

## Where it stands (7 Dec 2026)

- **Phase 7:** nothing ordered, nothing measured, no supplier reply. Phase 8 goes on only with work worth doing before P0.
- **PEC run-in (D110)** is done in the firmware.
  - Step 15 `pec` in `firmware/esp32s3/components/st_proto/factory.cpp`: three axes at sidereal, 2 × 862 s recorded, 12 harmonics fitted, tables `pec0`–`pec2` saved.
  - Limits `pec.pp` ≤ 60″ and `pec.noise_rms` ≤ 8″ are pending P1 (row 19).
  - A motion-core fix stops the encoder correction from undoing PEC.
  - The end-of-line test now takes 42.5 min of head time.
- **Station app** is done (Factory test page of the Windows app).
  - Code: `app/ui/screens/factory.js`; shared `app/shared/factory.js`, `qr.js`, `pdfmini.js`; backend `factorySave`.
  - Simulator flag: `--station`.
  - Serial label: 62 × 36 mm on Brother TZe-261 tape.
- **Equipment RFQ CAN-RFQ-002** (D108): `hardware/production/rfq/equipment/`, made by `tools/production/equipment_rfq.py`. One set costs EUR 3,985.80 excl. VAT at list prices. Ready for me to send.
- **Packs (D109):** `hardware/production/packs/` holds the build plan, cost and record template, made by `tools/production/pack_plan.py`.
  - Own pack: EUR 35.68 at 500 heads.
  - RFQ CAN-RFQ-003 to Jauch and AceOn is in `hardware/production/rfq/battery-pack/`. It waits for the 500-head order.
- **Fixtures ST-9xx (deliverable 7):** `hardware/production/fixtures/`, made by `tools/production/fixtures.py`.
  - Nests are cut from the product CAD and fit-checked; drawings, STEP and STL are made. Total EUR 648.
  - The pockets of ST-901/902 come from the P1 housing: re-cut them when the CNC housing is drawn (deliverable 2).
- **Cost model:** the tooling lines are now real: equipment, fixtures, board jigs (USD 3,000, still an estimate), and an electric driver at 1,000 heads.
  - Labour: 3.22 / 2.48 / 2.23 h per head.
  - Landed per head, case 1 (sets): EUR 1,424 / 1,191 / 1,068 at 100 / 500 / 1,000 heads.
  - Landed per head, case 2 (housed): EUR 1,717 / 1,443 / 1,278.
- **Tests:** firmware unit 35/35, check_all 40/40, node 47/47, Windows backend 39 passed + 3 skipped, check-api 47/47. Fixture fit check 6/6. Line, pack and stack-up self-tests pass. The ESP-IDF build and the CI workflows were not run.
- **Tools per session (not saved):**
  - Python packages: `pip install --break-system-packages build123d openpyxl matplotlib numba`. The drawings need numba.
  - App tests: build the simulator (`firmware/sim`) and point `ST_SIM` at it.
  - Memory: run `npm test` on its own; it runs out of memory next to pytest.

## Open questions (carried on as "pending approval")

- **Q88:** a loaded sample check with the payload dummy ST-904/905: 1 head in 25 at P2 and the first 100.
- **Q89:** serial and label format.
  - Heads: `CAN-<batch>-<nnnn>`.
  - Packs: `CANPK-<batch>-<nnnn>`.
  - Labels: 62 × 36 mm, TZe-261.

Record what I approve as D111 onwards. The next new question is Q90.

## Next, in order

**If nothing has arrived and no quote is back:**
1. Record Q88–Q89 as decisions. If Q88 is approved, add the loaded sample check to the line plan and to the station app as a preset (a short loaded run with `cal.balance` and 10 min of tracking), with a simulator test.
2. **Deliverable 4, the rest: board test and programming jigs.** Make pogo-pin jigs for ST-501 rev B, ST-520 and ST-602: test points from the KiCad files, jig plates in build123d, pogo pins researched with sources, and a station script spec. They replace the USD 3,000 estimate in the cost model.
3. **Deliverable 10, packaging:** box and foam insert for head, wedge, pack and lead (CNC-cut foam at 100, die-cut from 500), box print artwork under the Canopus name, a quick-start card (formatted PDF, Day/Night not needed for print), a shipping label, and prices with sources.
4. **Deliverable 12, P2 pilot plan (draft):** batch size, the build and test order using the line plan, the gates, and what P2 must measure ("Numbers pending P1" rows that P2 fills). Mark everything that depends on the P1 report.
5. Then stop, update the progress notes and write the next prompt.

**If P0 results or quotes have arrived:**
1. File every quote in `hardware/production/rfq/<package>/quotes/`.
2. Put the quoted prices into `tools/production/cost_model.py` (or `equipment_rfq.py` / `fixtures.py`), labelled "quoted" with the date.
3. Regenerate the workbook, recalculate it, and redo the retail recommendation.
4. Set every "pending P1" limit in `factory.cpp` that a measurement now fixes (rows 1–19), and rerun the tests.
5. Then follow "Next, in order" of `docs/prompts/phase-8-continue-2-prompt.md`, branch "If P0 results or quotes have arrived", skipping what is already done.

## Working rules

As in `CLAUDE.md` section 2:
- Point-and-click steps for anything I do, never terminal commands.
- Ask before decisions not in the log (next question Q90, next decision D111).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- A Day/Night toggle on every HTML page (night = #FF3B30 on black).
- Markdown and HTML deliverables also sent to me as files.
- A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
