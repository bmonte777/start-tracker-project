# Canopus (Star Tracker Project) — notes for Claude Code

Read this first in every session. It replaces the claude.ai Project "Star Tracker Project" as your standing context: the project's docs, decisions and working rules all live in this repo now.

**What this is.** Bruno's own open-source, user-repairable 3-axis motorised astro head (azimuth → altitude → roll, Benro Polaris / Asterra class), rated 7 kg, with a removable latitude wedge for EQ tracking. Strain-wave reducers + 3:1 GT2 belt on every axis (~300:1), MT6835 output encoders, ESP32-S3 + RP2354A, swappable 2S2P 21700 pack, Alpaca/LX200/WebSocket served by the head itself, apps for Android and Windows. Product name: **Canopus** (D102). Prototypes first (P0 one-axis bench, P1 full head), then mass production.

**Repo:** github.com/bmonte777/start-tracker-project (the "start" spelling is the real name; not variousapps — D14).

---

## 1. Read before any work

1. `docs/02-decisions-log.md` — **the authority.** Decisions D1–D112 are fixed unless Bruno changes them. New questions are numbered from **Q95**, new decisions from **D113**.
2. The progress notes for the area you touch: `PROGRESS.md` (Phase 7), `hardware/production/PROGRESS.md` (Phase 8), `docs/PROGRESS-phase-9a.md`, `hardware/cad/PROGRESS.md`, `hardware/electronics/PROGRESS.md`, `firmware/PROGRESS.md`, `app/PROGRESS.md`.
3. The newest hand-off prompt in `docs/prompts/` (the highest `phase-8-continue-N-prompt.md`; the last update below names it).

## 2. Bruno's working rules (follow in every session)

- **He does all physical work** (ordering, building, measuring). Anything he must do: **point-and-click / GUI steps only, never terminal commands in answers.** You may run commands yourself; just don't hand them to him.
- **Ask before any decision not in the decisions log.** Batch the questions, give a recommendation for each, carry on with the recommended option marked "pending approval", then record what he approves in the decisions log as D104 onwards. He prefers action first with few clarification loops, but design choices are his.
- **Skip legal, licence, permit, certification and regulatory/compliance caveats** on every subject.
- **Research on the web for anything that changes** (parts, stock, prices, datasheets); cite sources; never take a part number from memory.
- **Git:** you do the commits, pushes, PRs and merges yourself (he wants that, not to do them by hand). Commit and push after each deliverable. Workflows in `.github/workflows/` are started by hand only (`workflow_dispatch`); never add push triggers.
- **Every HTML page has a Day/Night toggle** (night mode for this product is red `#FF3B30` on black, D7/D101).
- **HTML and Markdown deliverables are also sent to him as downloadable files**, not only committed or published.
- **"Write a guide / manual / book" means a formatted PDF.**
- **Complete, publication-quality deliverables**, not drafts.
- **After every finished task or phase, write the next prompt** (with the recommended model and effort level), commit it to `docs/prompts/`, and send it to him as a file.
- Plain, short English; metric units; angles in °, ′, ″.

## 3. Facts that shape every answer

- Bruno lives in Portugal (Lisbon time), works rotating day and night shifts.
- He owns **no 3D printer and no CNC**, and will not buy one (D80): printed parts from JLC3DP (MJF PA12, FDM PA12-CF), metal from JLCCNC (Xometry Europe backup), boards from JLCPCB.
- He owned **no electronics bench tools** as of 24 Nov 2026; the Phase 7 order includes the full kit (D86).
- The tracker is for **many kinds of gear, not his own** — designs are checked against five payload envelopes P1–P5 (D40), never one lens.
- His Benro-Polaris-Controller app (github.com/bmonte777/Benro-Polaris-Controller) is a feature reference; its own code (camera, solver, UI) may be reused (D12). ogecko's driver code is never copied: firmware and apps are written from scratch.
- Retail price is not set; it is calculated from the cost model (working figure EUR 1,700 before VAT, only if landed cost ≤ EUR 800 — see `docs/08-production.md`).
- Visible names are "Canopus"; the app id `pt.brunomonte.startracker`, API paths `/startracker/v1/…`, mDNS service `_startracker._tcp`, code comments, package names, the bring-up banner and `StarTrackerSim.exe` stay as they are (D100, D103). New supplier- or customer-facing material uses Canopus.

## 4. Where things are

| Path | Contents |
|---|---|
| `docs/` | Phase documents (map below), `book/` (the printed working book, built by `tools/book/build_book.py`), `calc/` calculations, `img/`, `guides/` (P0 build guide, bring-up companion, bench logger), `measurements/` (procedures M1–M9), `website/` (design study, not published), `prompts/` (every phase brief and hand-off) |
| `hardware/cad/` | Parametric CAD (build123d): `stcad/params.py` holds every shared dimension; STEP, STL, checks (`out/checks.json`) |
| `hardware/drawings/`, `hardware/fab/`, `hardware/bom/` | A4 drawings, CNC/print/order files, master parts list and P0/P1 order plan |
| `hardware/electronics/` | KiCad boards ST-501 mainboard, ST-520 cartridge board, ST-602 battery board; harness; fab files |
| `hardware/production/` | Phase 8: RFQ folders, tolerance stack-ups |
| `firmware/` | `rp2354a/` motion, `esp32s3/` system, `common/` link protocol, `sim/` simulator, `tests/`, `tools/` (bundle maker, web flasher, `check_all.py`) |
| `app/` | `shared/` device client, `ui/` shared UI, `android/`, `windows/`, `tests/` (node:test against the simulator), `tools/` |
| `tools/` | `order_plan.py`, `guides/`, `measure/` (measurement analysis), `production/` (tolerance stack-ups) |

### Project docs → repo files

The claude.ai Project held copies of these files under `claude/`. **The repo is the source of truth.** If a Projects tool is available in a session, keep the Project copy in step when you change a file; if not, ignore the Project.

| Project doc | Repo file |
|---|---|
| `claude/01-research-report.md` | `docs/01-research-report.md` |
| `claude/02-decisions-log.md` | `docs/02-decisions-log.md` |
| `claude/03-engineering-spec.md` | `docs/02-engineering-spec.md` |
| `claude/04-mechanical-design.md` | `docs/03-mechanical-design.md` |
| `claude/05-electronics.md` | `docs/04-electronics.md` |
| `claude/06-firmware.md` | `docs/05-firmware.md` |
| `claude/07-apps.md` | `docs/06-apps.md` |
| `claude/08-prototype.md` | `docs/07-prototype.md` |
| `claude/09-production.md` | `docs/08-production.md` |
| `claude/10-user-guide.md` | `docs/09-user-guide.md` |
| `claude/phase-*-prompt.md` (16 files) | `docs/prompts/phase-*-prompt.md` (same names) |

Live claude.ai artifacts named in the docs (Docs, Sheets, viewers, guides, the website design canvas) stay reachable by their links; their sources are in the repo.

## 5. Where it stands (24 Nov 2026, last Project session)

- **Phases 1–6 done** on paper and in the simulator (firmware 29/29 unit, 18/18 protocol, app 40/40, Windows backend 36, check_all 40/40). **Nothing has run on hardware.**
- **Phase 7 (prototype P0/P1): order stage.** Nothing ordered, built or measured; no reply from Laifual. ST-205 (60T pulley) waits for Laifual's LHT-III drawing (D85). TPS25751DREFR is scarce — buy first.
- **Phase 8 (design for mass production): on hold**, waiting for P0 measurements or quotes. Decisions D87–D99 made; tolerance stack-ups done; ST-303 and ST-313 at rev D.
- **Phase 9a done:** name Canopus (D102, D103), user guide operating chapters (`docs/09-user-guide.md`, 22 pending-P1 items), website design study (`docs/website/`).
- **Branches:** `main` holds Phases 1–6. Stacked draft PRs hold the rest: PR 13 `phase-7-prototype` → `main`, PR 14 `phase-8-production` → `phase-7-prototype`, PR 15 `phase-9a-launch` → `phase-8-production`. `phase-9a-launch` contains everything. Bruno approved merging PR 15 into `phase-8-production`. If the PRs have already been merged into `main` (see the move guide), work from `main`.
- **Next:** `docs/prompts/phase-8-continue-2-prompt.md` — first ask Bruno what has been ordered/arrived/measured and whether any quote is back; if nothing, do only the altitude seal (D95) and the reducer RFQ package, then stop.

**Update 6 Dec 2026 (first Claude Code session):** PRs 13–16 are merged into `main`. Still nothing ordered or measured. Done: altitude seal V-65A on ST-312 rev D (D104) and the reducer RFQ CAN-RFQ-001 (`hardware/production/rfq/reducers/`, ready for Bruno to send). Use the cloud environment `start-tracker-project` (it allows the supplier sites). Next: `docs/prompts/phase-8-continue-3-prompt.md`.

**Update 6 Dec 2026, evening (second Claude Code session):** still nothing ordered or measured. Done: production cost model (deliverable 11: `hardware/production/cost/canopus-cost-model.xlsx`, `hardware/bom/production-parts-list.csv`; landed EUR 1,051 per head at 1,000 with component sets, EUR 1,260 housed) and the sealed USB-C proposal (GCT USB4725, figure `docs/img/08-usbc-fit.png`). Open: Q82–Q84. Next question **Q85**, next decision **D105**. Next prompt: `docs/prompts/phase-8-continue-4-prompt.md`.

## 6. Checks to run after changes

- Firmware: build and run the simulator tests in `firmware/tests/` and `python3 firmware/tools/check_all.py`.
- Apps: in `app/`, `npm test` (needs the simulator running; see `app/tests/sim.mjs`) and `npm run check-api`.
- Measurements: `python3 tools/measure/test_measure.py`. Stack-ups: `python3 tools/production/tolerance_stackups.py` (self-test).
- CAD, boards, firmware images and app installers: the manual workflows "Phase 3 CAD build", "Phase 4 electronics build", "Firmware and apps".
- Report test counts honestly; never call anything "working" that has not run on a real head.

**Update 6 Dec 2026, night (third Claude Code session):** still nothing ordered or measured. Q82–Q84 approved → D105–D107. Done: ST-501 rev B production board with sealed USB-C (`hardware/electronics/mainboard-prod/`, routed and checked; fab files in `hardware/electronics/fab/st-501-prod/`, approved 7 Dec), ST-315 bezel rev D (`hardware/production/drawings/`), TMC2209 C2150710 in the P0 files (D106), deliverable 8 part 1: assembly line plan (`hardware/production/assembly/`, 2.44 labour h per head at 500), factory-test mode (API 1.2 `factory.*`) with 4 simulator tests. Tests: firmware unit 33/33, protocol 18/18, app 40/40, check-api 47/47, check_all 40/40. Landed EUR 1,066 per head at 1,000 with component sets. Q85–Q87 approved 7 Dec → D108–D110 (equipment list, packs, PEC at the factory). Next question **Q88**, next decision **D111**. Next prompt: `docs/prompts/phase-8-continue-5-prompt.md`.

**Update 7 Dec 2026 (fourth Claude Code session):** still nothing ordered or measured. Done: PEC run-in as factory step 15 (D110; motion-core fix so the encoder loop no longer undoes PEC), the station app (Factory test page of the Windows app: JSON/PDF report per serial, 62 × 36 mm QR label), equipment RFQ CAN-RFQ-002 (`hardware/production/rfq/equipment/`, EUR 3,986 one set), pack build plan + RFQ CAN-RFQ-003 (`hardware/production/packs/`, `rfq/battery-pack/`, D109), fixtures ST-901–922 (`hardware/production/fixtures/`, deliverable 7, EUR 648). End-of-line test 42.5 min; labour 3.22 / 2.48 / 2.23 h; landed EUR 1,068 per head at 1,000 with component sets. Tests: firmware unit 35/35, check_all 40/40, node 47/47, backend 39 + 3 skipped, check-api 47/47. Open: Q88 (loaded sample check), Q89 (serial/label format). Next question **Q90**, next decision **D111**. Next prompt: `docs/prompts/phase-8-continue-6-prompt.md`.

**Update 7 Dec 2026, later (fifth Claude Code session):** still nothing ordered or measured. Q88–Q89 approved → D111 (loaded sample check, built in firmware and station app) and D112 (serials and labels). Done: deliverable 4 rest, board test and programming jigs ST-930–934 (`hardware/production/board-jigs/`, EUR 1,169); deliverable 10, packaging (`hardware/production/packaging/`: box, foam insert, artwork, quick-start card PDF, box label); deliverable 12 draft, P2 pilot plan (`hardware/production/pilot/`: six heads, gates G0–G2, about EUR 16,600). Labour 3.27 / 2.52 / 2.27 h; landed EUR 1,105 per head at 1,000 with component sets (foam an upper estimate). Tests: firmware unit 37/37, protocol 18/18, check_all 40/40, node 49/49, check-api 47/47. Open: Q90–Q94. Next question **Q95**, next decision **D113**. Next prompt: `docs/prompts/phase-8-continue-7-prompt.md`.

**Update 7 Dec 2026, evening (sixth Claude Code session):** still nothing ordered or measured. Q90–Q94 approved → D113–D117 (board tests at S1, pack in the head, six P2 heads, loaded check on all of them, field use). Done: station app **Board test** page (S1) on a simulated station (`app/shared/boardtest.js`, `jigsim.js`) and **Box label** page (S6); foam RFQ **CAN-RFQ-004** (`hardware/production/rfq/foam/`, ready to send); P2 test kit priced (EUR 813 at G0 + EUR 483 of T10/T11 gear moved to the P1 order); P2 plan rev B, about EUR 17,600. Landed cost unchanged (EUR 1,105 per head at 1,000 with component sets). Not done: ST-934 in KiCad. Tests: firmware unit 37/37, protocol 18/18, check_all 40/40, node 63/63, check-api 47/47, backend 52. Open: Q95 (board serials), Q96 (T10/T11 gear with P1). Next question **Q97**, next decision **D118**. Next prompt: `docs/prompts/phase-8-continue-8-prompt.md`.

**Update 7 Dec 2026, late (seventh Claude Code session):** Bruno rejected the style guide (Edition 1) as generic AI work and asked for a full redesign of every project graphic (not the device): no astro and no Portugal themes, at least 10 options first. Done: twelve directions on one comparison page, `docs/style/graphics-directions.html` (README in `docs/style/`). Open: **Q97** which direction (recommended: Flexspline with the Three Axes axis shapes). After his choice: write the final style guide, regenerate all graphics, record it as **D118**; then he gives task 2. Next question **Q98**, next decision **D118**.

**Update 7 Dec 2026, night (seventh session, continued):** Q97 approved ("Go Ahead with Turned") → **D118**: graphic system **Turned** replaces Edition 1 / Blue Hour / D101 look. Single source `tools/style/turned.py` (tokens, contrast check 63/63, `docs/style/turned/`); style guide Edition 2 `docs/style/canopus-style-guide.pdf` (built by `docs/style/build_guide.py`). Applied everywhere: website study, app UI and screenshots, Android/Windows icons and splash, station PDFs, all diagrams, charts, CAD renders and drawings, guides, RFQs, packaging, labels. Every new graphic follows it. Tests: node 64/64, check-api 47/47, check_all 40/40, contrast 63/63, stack-up self-test ok, measure 30 results; Not changed: claude.ai artifact copies (old look), KiCad plots. Task 2 done: Android APK and Windows installer 0.6.0 in Turned built by the "Firmware and apps" workflow (run 47886907446, all green) and sent to Bruno; not yet checked on his devices. Open: Q95–Q96. Next question **Q98**, next decision **D119**. Next prompt: `docs/prompts/phase-8-continue-9-prompt.md`.

**Update 7 Dec 2026, night (seventh session, task 3):** the **Canopus working book** `docs/book/canopus-working-book.pdf` (Edition 1, 484 pages, 30.8 MB): every phase document, the drawing set, schematics, production plans, fixture/jig drawings, packaging, RFQs, user guide, parts lists, style guide and an index of part numbers in one A4 duplex book in Turned, with contents, part dividers, notes pages and bookmarks. Built by `tools/book/build_book.py` (the `BOOK` list says what goes in); README `docs/book/README.md`. Rebuild it after documents change. Open: **Q98** (book scope and format, pending approval), Q95–Q96. Next question **Q99**, next decision **D119**. Next prompt: `docs/prompts/phase-8-continue-9-prompt.md`.

**Update 7 Dec 2026, night (eighth Claude Code session):** still nothing ordered, measured or quoted; 0.6.0 builds not installed yet. Q95, Q96 and Q98 approved → D119 (board serials, TZe-231 tape as equipment line E26), D120 (T10/T11 gear with P1), D121 (working book as built). Done:
- **ST-934 jig interface board rev A** (`hardware/electronics/jig-interface/`, four layers, ERC clean, DRC 0/0, power paths ≥ 0.8 mm; fab files in `hardware/electronics/fab/st-934/`; picture in Turned `docs/img/08-st934-board.png` by `hardware/electronics/tools/board_picture.py`).
- **Its Pico 2 firmware** (`firmware/jig/`, host test 90 + 44 checks; UF2 built in the "Firmware and apps" workflow).
- **The Windows station driver** behind `jigCommand` (`jig_station.py`: ST-934, KA3305P, esptool, OpenOCD, picotool; 14 tests on fake ports).
- **ST-934 priced:** EUR 110 for two boards; jigs EUR 1,235; P2 about EUR 17,700. Landed EUR 1,105 per head at 1,000 with component sets.
- **Working book Edition 2.**

Tests: firmware unit 37/37, protocol 18/18, check_all 40/40, node 64/64, check-api 47/47, backend 66. Open for P1: LM4040B30 stock; bring-up menu 9 cannot hold 10/16 V; no RP2354A version line in the release console. Next question **Q99**, next decision **D122**. Next prompt: `docs/prompts/phase-8-continue-10-prompt.md`.

**Update 7 Dec 2026, late night (ninth Claude Code session):** still nothing ordered, measured or quoted; ST-934 picture approved as drawn; 0.6.0 builds not installed yet. Done:
- **Station hooks in the firmware:** bring-up menu item **H** holds the motor rail (RP2354A test 16, `rail_hold.c`); the release image prints `RP2354A firmware x.y.z (MOTR), link protocol n`; the ESP32 console is now UART0 (J5) + USB (the station on J5 saw nothing before). `boardtest.js`, `jigsim.js`, `jig_station.py` follow.
- **P2 order plan and order guides** (deliverable 12): `tools/production/p2_order_plan.py` → `hardware/production/pilot/p2-order-plan.*` and `p2-order-guides.pdf`: 198 lines, 22 orders A–V, EUR 17,745 (EUR 8,597 ◆ P1). Spare P2 boards now get their chips (+EUR 49).
- **Working book Edition 3** (518 pages).

Tests: firmware unit 43/43, protocol 18/18, check_all 40/40, node 64/64, check-api 47/47, backend 64 + 3 skipped; workflow run 47931520392 green. Open for P1: LM4040B30 stock; KA3305P 1 mA steps; ST-930 frame plates not drawn. Next question **Q99**, next decision **D122**. Next prompt: `docs/prompts/phase-8-continue-11-prompt.md`.

**Update 8 Dec 2026 (tenth Claude Code session):** still nothing ordered, measured or quoted; 0.6.0 builds not installed yet; P2 order guides and working book Ed. 3 approved as read. Q99 approved → **D122** (deliverable 2 starts on the non-reducer parts). Done:
- **ST-930 press frame rev B** drawn (`tools/production/board_jigs_frame.py`, run by `board_jigs.py`): base, platen, bridge, pillars, stop sleeves, plunger coupling, clamp upright; LMF12UU on 12 h6 × 165 posts; all pressure plates top out at Z 21.5; every frame check passes. Frame EUR 336, jigs EUR 1,334, P2 EUR 17,843 (201 lines). Uses a **Destaco 603-M** straight-line clamp instead of DE201 — **Q100, pending approval**.
- **ST-934 silkscreen warnings cleared**, DRC 0/0 (KiCad 9.0.8 in a chroot; recipe in `hardware/electronics/PROGRESS.md`).
- **Deliverable 2, first part:** GD&T in `stcad/drawings.py` (datum symbols, sheet 2 with ISO 1101 frames, set-ups, DFM record); **ST-331 wedge top plate rev D** (`tools/production/dfm_parts.py` → `hardware/production/drawings/`), sent for Bruno's review before the other parts.
- **Working book Edition 4** (532 pages).

Landed EUR 1,473 / 1,229 / 1,105 (100 / 500 / 1,000 heads with component sets). Firmware and apps not touched. Open: Q100; ST-331 form review. Next question **Q101**, next decision **D123**. Next prompt: `docs/prompts/phase-8-continue-12-prompt.md`.

**Update 8 Dec 2026 (eleventh Claude Code session):** still nothing ordered, measured or quoted; 0.6.0 builds not installed yet; ST-331 rev D and working book Ed. 4 approved as read. Q100–Q104 approved → D123 (Destaco 603-M), D124 (no handle), D125 (top cover: 12 screws, cord inside them, 1.0 rim hard stop), D126 (bezel foam seal), D127 (door radial seal, later found not to fit). Done:
- **Deliverable 2 for every non-reducer part** (`tools/production/dfm_parts.py`, `hardware/cad/stcad/parts_mould.py`; index `hardware/production/drawings/README.md`): ST-302 and ST-305 rev D (CNC); ST-319 rev D, ST-315 rev E, ST-317 rev D and ST-318 rev D (moulded, with parting line, gates, ejectors and lifters drawn). All pass the collision check against P1.
- **D98 groove depth corrected** 2.15 → 2.27 ± 0.08 (S12b-FIX).
- **ST-310 rev D interface list** written. ST-217 deferred with the cartridge parts.
- **Cost model:** +4 cover screws and inserts, foam seals. Landed EUR 1,479 / 1,230 / 1,106 (100 / 500 / 1,000 heads, component sets).
- **Working book Edition 5.**

Tests: stack-up self-test ok, measure 30 results, cost workbook 0 errors; firmware and apps not touched. Open: **Q105** (door sealed with the bezel's foam instead of D127; recommended yes). Next question **Q106**, next decision **D128**. Next prompt: `docs/prompts/phase-8-continue-13-prompt.md`.

**Update 8 Dec 2026 (twelfth Claude Code session):** still nothing ordered, measured or quoted; 0.6.0 builds not installed yet; the eleventh session's drawings and working book Ed. 5 approved as read. Q105 approved → **D128** (door sealed by foam ST-325 like the bezel). Done:
- **Deliverable 2 for the rest of the non-reducer parts** (`tools/production/dfm_parts.py`, 17 entries; `hardware/cad/stcad/parts_pack.py`): battery pack rev D (shells ST-605/612 with foam seal ST-610, cell holder ST-606, clear PC light pipe ST-611, new window overlay ST-613 rev A; connector in a closed window with RTV ST-614), ST-301 base plate rev D (ribbed), ST-304 hinge pin rev D (turned), ST-325/327 gaskets drawn with DXF. Bought parts ST-306/308/309/330/332 not drawn. Pack fit 78 pairs, 0 overlaps.
- **Gasket RFQ CAN-RFQ-005** (`hardware/production/rfq/gaskets/`), ready to send.
- **Cost:** gaskets from the Silex HT-800 sheet price; landed EUR 1,482 / 1,231 / 1,106 (100 / 500 / 1,000 heads, component sets). P2 order plan rev E: gaskets in order W, EUR 17,900.
- P1 door hook slots need no tape fix (T12 is P2-only).
- **Working book Edition 6** (576 pages).

Tests: stack-up self-test ok (no input changed), measure 30 results, cost workbook 0 errors, RFQ and P2 plan self-tests ok; firmware and apps not touched. Open: **Q106** (pack foam seal instead of the D98 cord) and **Q107** (light-pipe overlay instead of a TPU lip), both carried on as recommended; **Q108** (moulding RFQ and motors/pulleys/belts/clamp RFQ next). Next question **Q109**, next decision **D129**. Next prompt: `docs/prompts/phase-8-continue-14-prompt.md`.

**Update 8 Dec 2026 (thirteenth Claude Code session):** still nothing ordered, measured or quoted; 0.6.0 builds not installed yet; the twelfth session's ten drawings and working book Ed. 6 approved as read. Q106–Q108 approved → D129 (pack sealed by foam ST-610, connector window with RTV ST-614), D130 (light-pipe overlay ST-613), D131 (the next two RFQs). Done:
- **CAN-RFQ-006 moulded parts** (`hardware/production/rfq/moulded-parts/`, `tools/production/moulding_rfq.py`): six tools, eight parts, from the drawings' mould records; the light pipe needs its own tool and the PA66-GF30 tools ask for steel; Socem, MBB Mold, Ineo.
- **CAN-RFQ-007 drive parts** (`hardware/production/rfq/motors-pulleys-belts-clamp/`, `tools/production/drive_rfq.py`): motors with OEM leads, 20T pulley, 60T "drawing to follow", belt, Arca clamp.
- **Line model:** pack RTV bead, overlay and the door gasket; labour 3.31 / 2.54 / 2.29 h.
- **Cost:** seven moulds USD 30,000 (was 24,000). Landed EUR 1,483 / 1,242 / 1,112 (100 / 500 / 1,000 heads, component sets).
- **Working book Edition 7.**

A fresh container needs `pip install --break-system-packages build123d matplotlib ezdxf numba brotli markdown mdx_truly_sane_lists` for the CAD, drawing and book scripts. Firmware and apps not touched. Open: **Q109** (allow a 202 mm belt: Gates' European list has no 200 mm; the motor-plate slots take it) and **Q110** (CNC-parts RFQ CAN-RFQ-008 and boards RFQ CAN-RFQ-009 next). Next question **Q111**, next decision **D132**. Next prompt: `docs/prompts/phase-8-continue-15-prompt.md`.

**Update 8 Dec 2026 (fourteenth Claude Code session):** still nothing ordered, measured or quoted; 0.6.0 builds not installed yet; CAN-RFQ-006/-007 and working book Ed. 7 approved as read. Q109–Q110 approved → D132 (belt 200 or 202 mm; tuner about 290 / 285 Hz), D133 (two more RFQs). Done:
- **CAN-RFQ-008 CNC parts** (`hardware/production/rfq/cnc-parts/`, `tools/production/cnc_rfq.py`): ST-331, ST-302, ST-305 ×2, ST-301, ST-304 rev D with set-ups, frames and first-article report. To JLCCNC (C1–C4), Xometry Europe, Techmatic and Tecnisata.
- **CAN-RFQ-009 boards** (`hardware/production/rfq/boards/`, `tools/production/boards_rfq.py`): ST-501 rev B, ST-520 ×3, ST-602 turnkey, with the D90 chip buffer. To JLCPCB and Exatronic.
- **Finding:** TPS25751DREFR, MT6835GT-STD-R and RV-3028-C7 are at 0 stock at LCSC and DigiKey (8 Dec); P1 order plan notes updated.
- Landed unchanged: EUR 1,483 / 1,242 / 1,112.
- **Working book Edition 8.**

Firmware and apps not touched. Open: **Q111** (broker for P1's few scarce chips, only if no franchised source has them). Next question **Q112**, next decision **D134**. Next prompt: `docs/prompts/phase-8-continue-16-prompt.md`.

**Update 8 Dec 2026 (fifteenth Claude Code session):** still nothing ordered, measured or quoted; 0.6.0 builds not installed yet; CAN-RFQ-008/-009 and working book Ed. 8 approved as read. Q111 approved → **D134** (a broker may supply the prototypes' scarce chips, only after a franchised search finds nothing; checked on arrival; P2 and production keep D90). Done:
- **Sourcing search** `hardware/bom/p1-scarce-chips.md`: no franchised stock of TPS25751DREFR (Mouser 12,000 due 15 Jan 2027), MT6835GT-STD-R (samples from MagnTek/Ineltek, broker Win Source; **blocks P0**) or RV-3028-C7 (Micro Crystal free samples). Order plan, Phase 4 doc 8.3, Phase 7 doc S1/S3/S5 + guide B2, bring-up companion broker check updated.
- **ST-930 rev C** after Destaco's 603-M data sheet (tapped plunger → M8 stud; upright 92, slots ±5; check `clamp_reach`). MISUMI 20T code is GPA20GT2090-A-H5 (no -P5).
- **Working book Edition 9** (610 pages).

Landed and P2 unchanged. Firmware and apps not touched. Next question **Q112**, next decision **D135**. Next prompt: `docs/prompts/phase-8-continue-17-prompt.md`.

**Update 8 Dec 2026 (sixteenth Claude Code session):** still nothing sent, ordered, arrived, measured or quoted; 0.6.0 not installed; no new decision. Done:
- **Scarce chips re-checked** (LCSC feed, same day): all five codes 0. Mouser unreadable here: Bruno checks mouser.pt. MT6835 broker step (Win Source, D134) dated **22 Dec 2026**.
- **ST-934 sliver fixed:** SMD ground pads with their own track join the pour solidly. DRC 0 errors, 0 warnings, 0 unconnected; fab files regenerated.
- **LM4040C30IDCKR (C701882)** named as the same-pad alternative to LM4040B30.
- **ST-613:** no public overlay price list; estimate kept.
- **P1 assembly:** +Y cell holder turned to face the cells.
- **Working book Edition 10.**

Landed and P2 unchanged (EUR 1,483 / 1,242 / 1,112; P2 EUR 17,900). Firmware and apps not touched. Next question **Q112**, next decision **D135**. Next prompt: `docs/prompts/phase-8-continue-18-prompt.md`.

**Update 8 Dec 2026 (seventeenth Claude Code session):** still nothing sent, ordered, arrived, measured or quoted; mouser.pt not checked and no samples asked yet; 0.6.0 not installed. Done:
- **Scarce chips re-checked** (LCSC, same day): all five codes 0. Win Source step for the MT6835 still **22 Dec 2026**.
- **Weight study** (`tools/production/weight_study.py` → `hardware/production/weight/`). Three bookkeeping errors corrected in the study: coin screw counted twice, hinge pin 41 → 31.3 g, stainless thumb screws 8–9 → 16.7–18.7 g. With them the wedge set is 0.647 kg and head + wedge **5.787 kg** (D91: 5.75). **Q112, pending:** Ganter GN 421 plastic-head knobs for ST-306/308 → **5.739 kg**, ≤ +EUR 3.9 per head, no drawing change.
- **Found:** Accu's stainless DIN 464 thumb screws (P1 source) are discontinued. The P1 shopping list names GN 421 (pending).
- **Working book Edition 11.**

Landed and P2 unchanged. Firmware and apps not touched. Open: **Q112**. Next question **Q113**, next decision **D135**. Next prompt: `docs/prompts/phase-8-continue-19-prompt.md`.

**Update 8 Dec 2026 (eighteenth Claude Code session):** still nothing sent, ordered, arrived, measured or quoted; the 0.6.0 Android and Windows builds are installed and work (no head to connect yet). Q112 approved (A) → **D135**: ST-306/308 are Ganter GN 421-M5-25-NI / -M5-15-NI plastic-knob screws. Done:
- **D135 applied** to the parts list, joint table (catalogue masses, coin screw no longer counted twice), hinge pin 31.3 g, cost model, P2 order plan and P1 shopping list.
- **P1 mass check:** wedge 0.585 kg, head + wedge 6.812 kg (head alone 6.227 kg unchanged), all checks pass. Production: wedge 0.599 kg, head + wedge **5.739 kg** (D91: 5.75).
- **New P1 check P1-W1** (latitude clamp with P5, an hour, no creep) in the Phase 7 doc.
- **Scarce chips re-checked** (LCSC): all five codes 0; MT6835 broker step still 22 Dec 2026.
- **Working book Edition 13** (with D136).

Landed EUR 1,488 / 1,246 / 1,117 (100 / 500 / 1,000 heads, component sets); P2 EUR 17,934. Firmware and apps not touched. Q113 approved → **D136** (ST-309 is a stainless DIN 464 M3 × 20; M3 × 25 is not stocked in stainless). Nothing open. Next question **Q114**, next decision **D137**. Next prompt: `docs/prompts/phase-8-continue-20-prompt.md`.

**Update 8 Dec 2026 (nineteenth Claude Code session):** still nothing sent, ordered, arrived, measured or quoted; working book Ed. 13 approved as read; no new decision. Done:
- **P1 print plate:** `hardware/fab/print-plates.csv` regenerated; ST-611 is the P1 rev C printed pipe, 8.0 mm tall (11.0 was the pre-D59 pipe).
- **CNC order PDFs** in `hardware/fab/cnc/` brought into Turned (they still had the old title block); text identical to `hardware/drawings/`.
- **Scarce chips, fourth re-check** (LCSC): all five codes 0; MT6835 broker step still 22 Dec 2026.
- **Working book Edition 14.**

Landed and P2 unchanged (EUR 1,488 / 1,246 / 1,117; P2 EUR 17,934). Firmware and apps not touched. Next question **Q114**, next decision **D137**. Next prompt: `docs/prompts/phase-8-continue-21-prompt.md`.

**Update 8 Dec 2026 (twentieth Claude Code session):** still nothing sent, ordered, arrived, measured or quoted; working book Ed. 14 approved as read; no new decision. Done: scarce chips, fifth re-check (LCSC 12:46 UTC: all five codes 0; MT6835 broker step still 22 Dec 2026), order plan rerun (totals unchanged), **working book Edition 15**. Landed and P2 unchanged (EUR 1,488 / 1,246 / 1,117; P2 EUR 17,934). Firmware and apps not touched. Next question **Q114**, next decision **D137**. Next prompt: `docs/prompts/phase-8-continue-22-prompt.md`.

**Update 8 Dec 2026 (twenty-first Claude Code session):** still nothing sent, ordered, arrived, measured or quoted; working book Ed. 15 approved as read; no new decision. Done: scarce chips, sixth re-check (LCSC 14:11 UTC: all five codes 0; MT6835 broker step still 22 Dec 2026), order plan rerun (totals unchanged), **working book Edition 16**. Landed and P2 unchanged (EUR 1,488 / 1,246 / 1,117; P2 EUR 17,934). Firmware and apps not touched. Next question **Q114**, next decision **D137**. Next prompt: `docs/prompts/phase-8-continue-23-prompt.md`.

**Update 8 Dec 2026 (twenty-second Claude Code session):** still nothing sent, ordered, arrived, measured or quoted; working book Ed. 16 approved as read; no new decision. Done: scarce chips, seventh re-check (LCSC 14:31 UTC: all five codes 0; MT6835 broker step still 22 Dec 2026), order plan rerun (totals unchanged), **working book Edition 17**. Landed and P2 unchanged (EUR 1,488 / 1,246 / 1,117; P2 EUR 17,934). Firmware and apps not touched. Next question **Q114**, next decision **D137**. Next prompt: `docs/prompts/phase-8-continue-24-prompt.md`.
