# Canopus — Phase 8, carry on (fourth hand-off, Claude Code)

**Use:** a new Claude Code session on github.com/bmonte777/start-tracker-project, environment **start-tracker-project** (it allows the supplier sites) · **Model:** Opus 5.5 · **Effort:** high

Copy everything below the line into the first message.

---

You are the lead engineer on my Star Tracker Project, now named **Canopus**, carrying on Phase 8 (design for mass production). `CLAUDE.md` at the repo root holds the standing context and my working rules: read it first and follow it. The Phase 8 brief is `docs/prompts/phase-8-prompt.md`; earlier hand-offs are `docs/prompts/phase-8-continue-prompt.md`, `-2-` and `-3-`. This prompt says what changed in the second session of 6 Dec 2026 and what comes next.

## First, before any work

1. Check the branch state in two lines: the 6 Dec evening work is on branch `claude/focused-mayer-fibvkf` (PR into `main`). If that PR is merged, work on a new branch from `main`; if not, merge it first when its checks are clean.
2. Read `docs/02-decisions-log.md`, `hardware/production/PROGRESS.md` (state of 6 Dec, second session) and `docs/08-production.md` sections "Production cost model" and "Sealed USB-C sockets".
3. Ask me, in one batched question: my answers to Q82–Q84 if I have not given them; what has been ordered for P0, arrived or measured; whether Laifual or any other supplier has replied (Phase 7 quote, or the reducer RFQ CAN-RFQ-001); whether any production quote has come back.

## Where it stands (6 Dec 2026, evening)

- Phase 7: nothing ordered, nothing measured, no supplier reply. Phase 8 is on hold except for work worth doing before P0.
- **Deliverable 11 done on list prices:** `hardware/production/cost/canopus-cost-model.xlsx` (live formulas; Summary, Inputs, Parts, Tooling, Market, Notes), `hardware/bom/production-parts-list.csv` (122 lines), generator `tools/production/cost_model.py`. Landed per head with component sets (case 1): EUR 1,410 / 1,178 / 1,051 at 100 / 500 / 1,000 heads; housed units (case 2): EUR 1,703 / 1,429 / 1,260. The EUR 1,700 working retail figure needs landed ≤ EUR 800: three sets + three crossed-roller bearings ≤ EUR 185 per head (≤ EUR 236 with moulded body and tower). No maker publishes component-set prices; CAN-RFQ-001 decides it. After regenerating the workbook, recalculate it (the xlsx skill's `recalc.py`) before sending it.
- **Sealed USB-C (D89): proposal Q82, nothing changed yet.** GCT USB4725-03-C + gasket USBTJ-04 (IP67, 6.55 mm, 24 pads at 0.50 pitch, same shell slots and pegs as the GT-USB-7051A; Amphenol LTW, Stewart, Kycon build the same footprint). Board: footprint swap at J3/J4, D4 ~0.6 mm east, R21 ~0.2 mm north, redraw the hand tracks at both sockets, re-route, ERC/DRC/power paths to the Phase 4 standard. Bezel ST-315 (production): openings 9.14 × 3.36 R1.43, seal land around each opening (height from P2 parts), 1.0 mm recess about 27 × 7.5 around both ports. Figure `docs/img/08-usbc-fit.png` from `tools/production/usbc_fit.py`.
- **Supply findings:** TPS25751DREFR 0 at TI, DigiKey and LCSC (DigiKey's next 3,000 on 7 Oct 2027) — start the TPS25750 charger-list check of D90; TMC2209-LA-T on reel, LCSC C2150710, 11,466 in stock (Q83); MAX-M10S and MAX-M10M 0 at DigiKey; Sunwayfoto DDC-60i gone from Sunwayfoto's own store (ask in the clamp RFQ).
- Sites that block scripts from the container: NKON, Alibaba, Mouser, Farnell, RS, Newegg, B&H, Agena, Astroshop.eu. The LCSC product API, jlcsearch.tscircuit.com, DigiKey through a browser fetch, TI and Made-in-China work.
- Tools per session (not saved): `pip install --break-system-packages build123d openpyxl matplotlib`. KiCad is not installed: install it in the container (KiCad 9, for `tools/check.py`, `layout.py`, `dumpcu.py`) or use the "Phase 4 electronics build" workflow, started by hand.

## Open questions

Q82 (sealed USB-C socket and bezel change), Q83 (TMC2209 LCSC number C465949 → C2150710 in the P0 and production BOMs), Q84 (moulded covers at 500 heads). Record what I approve as D105 onwards. Next new question Q85.

## Next, in order

**If nothing has arrived and no quote is back:**
1. Apply what I approved of Q82–Q84. For Q82: ST-501 production revision (footprint, the two part moves, hand tracks, routing, checks, fab files) and ST-315 production revision in the CAD (openings, seal land, recess; drawing). Show me the routed board picture before committing the fab files. Q83 also changes the P0 order files and the order plan.
2. Deliverable 8, first part, which needs no hardware: assembly line and end-of-line test plan for one person + one helper in Portugal (D92), station list, test limits marked *pending P1* where they wait on measurements, and the factory-test firmware mode in the simulator (with tests). Timings feed the labour inputs of the cost model.
3. Then stop, update the progress notes and write the next prompt.

**If P0 results or quotes have arrived:** file every quote in `hardware/production/rfq/<package>/quotes/`, put the quoted prices into `tools/production/cost_model.py` (label "quoted", date), regenerate and recalculate the workbook, redo the retail recommendation, then follow "Next, in order" of `docs/prompts/phase-8-continue-2-prompt.md`, branch "If P0 results or quotes have arrived", skipping the altitude seal (D104) and the cost model build (done).

## Working rules

As in `CLAUDE.md` section 2: point-and-click steps for anything I do, never terminal commands; ask before decisions not in the log (next question Q85, next decision D105); no legal or regulatory caveats; web research with sources for parts and prices; you commit, push and merge; Day/Night toggle on every HTML page (night = #FF3B30 on black); Markdown and HTML deliverables also sent to me as files; a guide or manual is a formatted PDF; at the end of each task, write the next prompt with the recommended model and effort, commit it to `docs/prompts/` and send it to me as a file.

Start now.
