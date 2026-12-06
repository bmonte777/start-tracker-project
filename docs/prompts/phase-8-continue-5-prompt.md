# Canopus — Phase 8, carry on (fifth hand-off, Claude Code)

**Use:** a new Claude Code session on github.com/bmonte777/start-tracker-project, environment **start-tracker-project** (it allows the supplier sites) · **Model:** Opus 5.5 · **Effort:** high

Copy everything below the line into the first message.

---

You are the lead engineer on my Star Tracker Project, now named **Canopus**, carrying on Phase 8 (design for mass production). `CLAUDE.md` at the repo root holds the standing context and my working rules: read it first and follow it. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md` and `-2-` to `-4-`. This prompt says what changed in the third session of 6 Dec 2026 (night) and what comes next.

## First, before any work

1. Check the branch state in two lines: the 6 Dec night work is on branch `claude/eloquent-mendel-9iphde` (PR into `main`). If that PR is merged, work on a new branch from `main`; if not, merge it first when its checks are clean.
2. Read `docs/02-decisions-log.md` (D105–D107), `hardware/production/PROGRESS.md` (state of 6 Dec, night), `hardware/production/assembly/assembly-line-plan.md` and `docs/08-production.md` section "Assembly line and end-of-line test".
3. Ask me, in one batched question: whether I approve the routed ST-501 rev B board (pictures `docs/img/08-st501-prod-usbc.png` and `docs/img/08-st501-prod-board.png`) if I have not said so; my answers to Q85–Q87 if I have not given them; what has been ordered for P0, arrived or measured; whether Laifual or any other supplier has replied (Phase 7 quote, or the reducer RFQ CAN-RFQ-001); whether any production quote has come back.

## Where it stands (6 Dec 2026, night)

- Phase 7: nothing ordered, nothing measured, no supplier reply. Phase 8 goes on only with work worth doing before P0.
- **D105 sealed USB-C, done in design.** ST-501 rev B in `hardware/electronics/mainboard-prod/`: its `design.py` runs the rev A `mainboard/design.py` with text replacements (rev A stays the P0 board). GCT USB4725-03-C at J3/J4; D4, R21, TP12, TP15, TP20, TP21 moved; hand tracks redrawn; routed; ERC clean, DRC 0 errors and 0 unconnected, all 17 power paths at width. **Fab files not made yet:** once I approve the picture, make them with `hardware/electronics/tools/fab.py` on `mainboard-prod` (output `hardware/electronics/fab/st-501-prod/`), check the BOM and CPL (USB4725-03-C has no LCSC number: global sourcing or consigned) and commit. ST-315 rev D, the production bezel, in `hardware/production/drawings/ST-315-rev-D.*` (generator `tools/production/bezel_prod.py`); P1 keeps rev C.
- **D106:** TMC2209 C2150710 in the P0 order files, order plan and parts list. The claude.ai order-plan Sheet artifact still shows C465949: republish it from `hardware/bom/` if a Sheets tool is available.
- **D107:** covers moulded from 500 heads, in the cost model.
- **Deliverable 8 part 1 done.**
  - Factory-test mode: `firmware/esp32s3/components/st_proto/include/st_factory.h` and `factory.cpp`, API 1.2 ops `factory.start / status / confirm / abort / limits`. 14 steps, 24 limits (11 pending P1); the customer settings are saved and put back.
  - Tests: 4 simulator tests in `firmware/tests/unit/test_factory.cpp`. Counts: firmware unit 33/33, protocol 18/18, app 40/40, check-api 47/47, check_all 40/40. The Windows backend tests and the ESP-IDF build were not run.
  - Line plan: `hardware/production/assembly/` (plan, operations, stations, line.json, EOL limits), made by `tools/production/assembly_line.py`. 127.2 operator min per head; Bruno 74.4 min, helper 71.9 min; 2.44 labour h per head at 500; EOL machine time 12.8 min.
  - Cost model: reads its labour from `line.json`. Landed per head, case 1 sets: EUR 1,414 / 1,189 / 1,066 at 100 / 500 / 1,000 heads; case 2 housed: EUR 1,707 / 1,440 / 1,275.
- Tools per session (not saved): `pip install --break-system-packages build123d openpyxl matplotlib`; KiCad 9 from the KiCad PPA for the board tools. To run the app tests, build the simulator (`firmware/sim`) and point `ST_SIM` at it.
- Sites that block scripts from the container: NKON, Alibaba, Mouser, Farnell, RS, Newegg, B&H, Agena, Astroshop.eu. The LCSC product API, jlcsearch.tscircuit.com, DigiKey through a browser fetch, TI and Made-in-China work.

## Open questions

- **Q85:** the station equipment list.
- **Q86:** battery packs — built by us, or bought from a pack assembler.
- **Q87:** PEC trained at the factory run-in, or by the customer.

The recommendations are in `docs/08-production.md`. Record what I approve as D108 onwards. The next new question is Q88.

## Next, in order

**If nothing has arrived and no quote is back:**
1. The ST-501 rev B fab files, if I have approved the board and they are not yet committed.
2. Deliverable 8, part 2:
   - **Station app.** A "Factory test" page in the Windows app (`app/windows/`, shared UI in `app/ui/`) that drives the `factory.*` ops. It takes the serial number, shows the operator prompts with Pass/Fail buttons, shows live progress, saves the report as JSON and PDF per serial, and prints the serial label. Day/Night toggle. Add node tests against the simulator.
   - **Equipment RFQ** (if Q85 is approved), as `hardware/production/rfq/equipment/`: list, message and quote form, with prices researched on the web and their sources.
   - **PEC run-in** (if Q87 is approved): firmware that records PEC on all three axes at once during a 30 min run-in, as a new factory step after Park, with simulator tests.
   - **Pack build plan** (if Q86 is approved): our own pack line for P2 and the first 100, plus an RFQ to two EU pack assemblers.
3. Deliverable 7, tooling and fixtures ST-9xx, for the fixtures the line plan names: cartridge assembly fixture, insert-press nests, test stand with payload dummy. Make them in build123d, with drawings and JLC3DP/JLCCNC fab files.
4. Then stop, update the progress notes and write the next prompt.

**If P0 results or quotes have arrived:**
1. File every quote in `hardware/production/rfq/<package>/quotes/`.
2. Put the quoted prices into `tools/production/cost_model.py`, labelled "quoted" with the date.
3. Regenerate the workbook, recalculate it, and redo the retail recommendation.
4. Set every "pending P1" limit in `factory.cpp` that a measurement now fixes, and rerun the tests.
5. Then follow "Next, in order" of `docs/prompts/phase-8-continue-2-prompt.md`, branch "If P0 results or quotes have arrived", skipping what is already done.

## Working rules

As in `CLAUDE.md` section 2:
- Point-and-click steps for anything I do, never terminal commands.
- Ask before decisions not in the log (next question Q88, next decision D108).
- No legal or regulatory caveats.
- Web research with sources for parts and prices.
- You commit, push and merge.
- A Day/Night toggle on every HTML page (night = #FF3B30 on black).
- Markdown and HTML deliverables also sent to me as files.
- A guide or manual is a formatted PDF.
- At the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
