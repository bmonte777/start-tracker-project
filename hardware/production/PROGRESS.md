# Phase 8 — Design for mass production: progress notes

So a new chat can carry on. Brief: `docs/prompts/phase-8-prompt.md` (Project `claude/phase-8-prompt.md`). Document: `docs/08-production.md` (Project copy `claude/09-production.md`; Docs version "Phase 8 — Design for mass production", https://claude.ai/artifact/SLxdWy4yw5mBx9BivGkV6M).

## State (6 Dec 2026, first Claude Code session)

- **Still on hold.** Bruno, 6 Dec: nothing ordered, nothing arrived or measured, no supplier reply, no quote. Only the two pre-P0 tasks were done.
- **Repo:** PRs 13, 14, 15 merged into `main` on 6 Dec. Work on branch `claude/laughing-volta-0q7kxh` (from `main`).
- **Environment:** personal cloud environment `start-tracker-project` (created 6 Dec) allows the supplier/datasheet hosts; the default one blocked them. RS (rs-online) answers 403 to scripts.
- **Altitude seal (D95) → D104, approved 6 Dec:** V-65A (Trelleborg/Forsheda table XL: shaft 63–68, d 58, c 5.0, A 5.5, B 9.0, d3 min d1 + 15, B1 7.0 ± 1.0; Simply Bearings VA65 listing the same, FKM £3.11 ex VAT, sold out on 6 Dec) on a Ø65 h11 seat ring of the arm (bore Ø62.4) with a 1.0 mm back-face pocket R32.5–R38.5: fitted width 7.0, WC 6.85–7.15. Same seal as ST-219. ST-312 → rev D (`params.ALT_SEAL*`, `PART_REV`); ST-311 unchanged (pad = labyrinth). CAD rebuilt (`--only parts,assembly,checks`, build123d 0.14): no new interference; seal touches only the reducer face, 4.5 mm to the tower opening, 4.2 mm to the cartridge housing; ST-312 −8.4 g, head alone 6.227 kg (was 6.238). Stack-ups rerun, self-test 13/13. Figure `docs/img/08-alt-seal-d95.png/.html` (`tools/production/alt_seal_figure.py`). ST-312 drawing PDF, drawing set and CNC fab files rebuilt after approval. Drawing title blocks now read "Canopus" on every sheet (footer in `stcad/drawings.py`); the iso pictures of unchanged parts were not recommitted (render noise only).
- **Reducer RFQ CAN-RFQ-001 ready to send:** `hardware/production/rfq/reducers/` — PDF (4 pages), Excel quote form, message, send steps; generator `tools/production/reducer_rfq.py`. Asks for the size-17 housing front-face flatness/Ra (D95) and every drawing/STEP (D85). Reply by 8 Jan 2027.
- **Open questions:** none (Q81 → D104). PR 16 merged into `main`.
- **Hand-off prompt:** `docs/prompts/phase-8-continue-3-prompt.md`.

## State (24 Nov 2026)

- **ON HOLD (24 Nov, Bruno):** no Phase 7 orders yet (still comparing suppliers). Phase 8 resumes when P0 is measured or quotes arrive; only D95 (altitude seal) and sending the reducer RFQs are worth doing before then. Meanwhile Phase 9a (name, user guide operating chapters, website design study) runs from `docs/prompts/phase-9a-prompt.md` (Project `claude/phase-9a-prompt.md`).

- **GitHub:** branch `phase-8-production`, made from `phase-7-prototype` (Phase 7 not finished, so its PR 13 is not merged). Draft PR open. The first attach was refused; Bruno fixed access the same day.
- **Phase 7:** order stage, nothing measured. Every number that waits on P0/P1 is in the "Numbers pending P1" table of `docs/08-production.md` (18 rows).
- **Hand-off prompt:** `docs/prompts/phase-8-continue-prompt.md` (rewritten 24 Nov night, after the stack-ups) (Project `claude/phase-8-continue-prompt.md`) carries Phase 8 on in a new chat.
- **Decisions:** Q67–Q72 approved 24 Nov → D87–D92; Q73–Q76 (stack-ups) approved 24 Nov → D93–D99, in `docs/02-decisions-log.md` and Project `claude/02-decisions-log.md`. Open: the altitude seal itself (D95: smaller seal on a smaller arm seat, e.g. VA-65 size on a 65 seat outside the R31 output flange, lip on the reducer's fixed face inside the tower's Ø84 opening at 6.0 mm; show Bruno before changing ST-311/312).
- **Access:** the second session's push attach was refused first, then worked once Bruno authorised it in chat (24 Nov).

| Deliverable (brief) | State |
|---|---|
| 1 Process per part | done (doc section 3, D88) |
| 2 DFM revisions, STEP, drawings, GD&T | not started; build123d 0.13 installs here (`pip install --break-system-packages build123d`) and `build_all.py --only parts,assembly,checks` reproduces Phase 3 (6 min); waits on reducer drawings (D87) and the Laifual drawing (D85) |
| 3 Tolerance stack-ups | done: `tools/production/tolerance_stackups.py` (+ test 12/12) → `hardware/production/tolerances/stackups.md/.json`; doc section "Tolerance stack-ups". Led to ST-303 and ST-313 rev D (D94; `params.PART_REV` puts rev D on their drawings), checks clean (no interference) |
| 4 Production board revisions | sourcing plan done (D90); sealed USB-C (D89) and panel/jig changes not started |
| 5 Reducer and bought-part quotes | list prices found; reducer RFQ CAN-RFQ-001 ready to send (6 Dec); no quotes yet |
| 6 RFQ folders | skeleton in `hardware/production/rfq/` with a README per package; reducer package complete (PDF, Excel form, message, steps) |
| 7 Tooling and fixtures ST-9xx | not started |
| 8 Assembly, end-of-line test, factory-test firmware | not started |
| 9 Pack production | assemblers found; not started |
| 10 Packaging | not started |
| 11 Production parts list (Sheet + CSV), retail price | preliminary figures in the doc; Sheet not built |
| 12 P2 pilot plan | not started |
| 13 Phase 8 report | the doc is its first instalment |

## Key numbers so far (all estimates or list prices, read 24 Nov)

- Landed cost at 1,000 heads: EUR 1,097 (Phase 4); EUR 1,163 with Laifual's published volume tiers; EUR 782 with component sets (D87, spec 9.3 + EUR 7).
- Covers MJF vs moulding break-even: 610 heads (steel tools), 407 (aluminium tools). Body/tower: 443 heads if two tools cost USD 40,000.
- Market: Benro Polaris Astro USD 999 (Adorama/Newegg), ZWO AM3N USD 1,499 (ZWO US), Asterra Z+ USD 699.
- Working retail figure EUR 1,700 before VAT, only if landed ≤ EUR 800.
- Weight with D87: 5.11 kg head alone, 5.73 kg with wedge (D91 target ≤ 5.1 / ≤ 5.75).

## Stack-up results (24 Nov)

- Phase 3 errors found and fixed for P1: V-ring fitted widths (azimuth 6.7 → 9.0 via ST-303 rev D; roll 6.0 kept, recess blocked by the clamp overhang, R36 support added; altitude 2.5 mm, open as D95), wedge dowels H7/m6 → 4 E7 hole + slot.
- Production (D96–D99): encoder board on 3 pads + 2 pins in the CNC housing, gap 1.5 (WC 1.08–1.92); 60T pulley light press; 3.0 cord in 2.15 groove; bezel window chamfer.
- ST-303 for P0 is ordered as drawn (D93). ST-313 rev D +28 g → head estimate 5.14 kg (D91 5.1).
- The CAD rebuild rewrites every STEP/STL/PDF with new timestamps: commit only the files of parts that changed.
