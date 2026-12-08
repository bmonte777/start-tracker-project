# Phase 3 — progress

Branch `phase-3-mechanical-design`. Rev C, 22 Nov 2026. Read this first if you pick the work up in a new chat.


## 8 Dec 2026, twelfth Claude Code session (Phase 8, deliverable 2, D128)
- New `stcad/parts_pack.py`: production pack rev D in world coordinates (split Z 80, foam 1.6 → 1.0, rim 0.8 × 1.0, drafts 0.5°): `build_pack_lower_prod`, `build_pack_upper_prod`, `build_pack_foam`, `build_cell_holder_prod`, `build_light_pipe_prod`, `build_overlay` (ST-613), `build_bezel_foam` (ST-327), `build_door_foam` (ST-325); tool dicts `LOWER_TOOL`, `UPPER_TOOL`, `HOLDER_TOOL`, `PIPE_TOOL`. The P1 pack in `parts_misc.py` is unchanged. ~~Note: the P1 assembly shows the +Y cell holder unturned~~ fixed 8 Dec (sixteenth session): `assembly.py` turns it 180° about Z; no overlaps, checks unchanged.
- `parts_struct.build_base(prod=True)`: ST-301 rev D, six radial ribs 4 wide in the R13–R35 pocket, tab pocket R4, 0.6 lead-in under the 12 H7 bore. `build_hinge_pin_prod()`: ST-304 rev D, turned, 0.5 chamfers, M3 taps.
- `params.MAT`: PC/ABS-FR, PA66-GF30-FR, PC, SI-FOAM, PET-OVL, 303.
- `drawings.py`: die-cut notes (HT-800 thickness), cylindricity symbol, options `gap` and `max_scale`, two decimals for masses under 10 g. `dfm_parts.py` writes a DXF for flat die-cut parts.
- Needs build123d 0.14 (0.10 fails on `OCP.collections`), numba, and brotli for the PDF fonts.

## 8 Dec 2026 (Phase 8, deliverable 2, D122)
- `stcad/drawings.py` draws GD&T: a PartDef can carry `datums` (letter, view, point, normal, text), `gdt` (ISO 1101 frames: flatness, parallelism, perpendicularity, position, profile, circularity, runout), `dfm` and `make`. Datum symbols go on the views; a part with `gdt` gets sheet 2 (frames, how it is made, what changed). The title block is now `_title()`. Parts without GD&T draw as before.
- `parts_struct.build_wedge_upper(prod=True)`: ST-331 production rev D (pocket corners R3.2, dowel holes 4 H7 through, tap depths). Drawn by `tools/production/dfm_parts.py` into `hardware/production/drawings/`; the P1 set keeps rev C.

## 6 Dec 2026, night (Phase 8, D105)

ST-315 production revision D: `build_bezel(prod=True)` in `stcad/parts_misc.py` (constants `USB_PROD_*`): openings 9.14 × 3.36 R1.43 for the sealed GCT USB4725, 0.15 mm seal lands 11.00 × 5.50 on the inner face (gasket squeeze 0.55 mm), 1.0 mm recess 27.0 × 7.5 around both ports for plug overmoulds. Drawing, STEP and pictures from `tools/production/bezel_prod.py` into `hardware/production/drawings/` (moulded PC/ABS or ASA, ISO 20457 TG5). `build_bezel()` with no argument still builds rev C, so the P1 set is unchanged.

## 6 Dec 2026 (Phase 8, D104)

ST-312 rev D: altitude V-ring VA-80 replaced by V-65A on a Ø65 h11 seat ring around the output flange with a 1.0 mm back-face pocket (`params.ALT_SEAL*`); assembly item "V-ring VA-65 (altitude)"; checks rerun clean (head alone 6.227 kg). ST-312 drawing, drawing set and CNC fab files rebuilt; only those were committed. Rebuilt with build123d 0.14: STEP/STL of unchanged parts differ only in timestamps and were not committed.

## Status by stage

| Stage | Status | Where |
| --- | --- | --- |
| 1. Parameters and bought-part envelopes | Done | `stcad/params.py`, `stcad/bought.py` |
| 2. Three cartridges (size 17 ×2, size 14) | Done | `stcad/parts_cart.py` |
| 3. Structure: base, wedge, body, tower, arm, shelf | Done | `stcad/parts_struct.py` |
| 4. Battery pack, covers, gaskets, small parts | Done | `stcad/parts_misc.py` |
| 5. Assembly, explode, interference and motion checks, mass/CoG, five payload envelopes | Done, all pass | `stcad/assembly.py`, `stcad/checks.py`, `out/checks.json` |
| 6. Drawings (34 parts + index, combined set) | Done | `stcad/drawings.py`, `../drawings/` |
| 7. Parts list, cost model, Sheet | Done (131 lines; Sheet updated to match) | `stcad/bom.py`, `../bom/`, `../../docs/calc/bom_data.py` |
| 8. Fabrication package | Done | `stcad/fab.py`, `../fab/` |
| 9. Renders, step pictures, 3D viewer | Done; viewer published | `stcad/render.py`, `stcad/scenes.py`, `viewer_template.html`, `../viewer/` |
| 10. Phase 3 doc | Done | `../../docs/03-mechanical-design.md`, Docs "Phase 3 — Mechanical Design" |

## Decisions taken in Phase 3

- D33 16 V motor rail. D34 roll offset +23 mm (`D31_EXTRA_OFFSET`). D35 weight changes (MJF body/tower with 2.0 mm walls,
  wedge pockets, 6061 encoder tubes, DDC-60i clamp with `SHELF_TOP`, 7075 reducer screws `joints.ALU7075`, base/shelf pockets).
  D36 coin-slot clamp screw. D37 shelf cantilever 30 mm. D38 raised-hinge wedge.
- Rev C: D39 removable wedge (ST-303 head base plate with its own 3/8"-16 bushing; ST-331 wedge top plate, ST-332 coin
  screw, ST-333 dowels; `Item.wedge` flags wedge parts; `HEAD_ON_TRIPOD_DZ`). D40 payload envelopes `params.RIGS` P1–P5
  replace the single reference lens; `assembly.rig_y0/rig_info`, `checks.payloads()`; dovetail bars sit rear-flush with the clamp.
- D40 confirmed by Bruno. D41: no further weight cutting. Nothing open.

## Key results (rev C)

- No interference at home or at wedge tilt 0/30/60/75°.
- Arm running gap to tower 1.0 mm. 48 mm azimuth motor 1.6 mm to the altitude cartridge housing.
- Per payload (camera gap / roll toward, away): P1 29.5 mm / +9, −175; P2 17.0 / +9, −130; P3 13.5 / +8, −150;
  P4 27.5 / +15, −150; P5 18.2 / +8, −155. P5 roll holds unpowered only within ±43° (park roll at 0°).
- Mass: head alone 6.21 kg, with wedge 6.83 kg (wedge 0.62 kg).
- Materials €1,894.81 / 1,320.26 / 976.10; COGS €2,122 / 1,465 / 1,060; landed at 1,000 €1,105.
- CNC USD 587 (14 pieces); MJF USD 101; 6 print plates, 727 g, 44.4 h.

## How the build works

`python build_all.py` runs all steps; `--only drawings,bom` runs a subset. The checks take about 7 minutes (the payload sweeps included), everything else under 2.
`stcad/bom.py` reads the frozen Phase 2 list in `stcad/bom_phase2_baseline.py` (never its own output) and writes the CSV and `docs/calc/bom_data.py`.

## Known limits and next steps

- Bought parts are envelopes from datasheets; replace with maker STEP files when downloaded.
- 60T pulley bolt pattern to confirm on the Laifual drawing before ordering.
- Phase 4 takes the board outlines in the doc as fixed inputs, reruns the power budget for the 16 V rail (D33) and reviews D26.
- Pull request #4: Phase 3 mechanical design (branch phase-3-mechanical-design). All decisions approved; ready to merge.

## Phase 4 changes (branch `phase-4-electronics`, 23 Nov 2026)

- Battery pack for the ST-602 battery board (D58–D60, approved 23 Nov): board 1.6 mm behind the cell holder (`PK_YB` 74.4); two
  grooved ribs per shell half hold its edges (`_board_rib`, ribs 7.0 wide, groove 1.7, wall 1.45) in ST-605 / ST-612; two 6 × 3 mm
  wire notches in each cell holder ST-606; light pipe ST-611 7.0 mm long (`build_light_pipe`) with a flange 0.5 mm behind the wall, a
  0.5 mm TPU lip (printed in two materials or glued on, it is not a separate part) and a 5 × 5 × 0.2 mm boss on the gauge button.
  Board moved 1.0 mm further from the holder than first drawn, so the ribs have a printable wall. STEP, drawings and `out/checks.json`
  (home pose: no hits, 92 parts) are current.
- Fit check of the real boards: `python -m stcad.fit_boards` (needs `hardware/electronics/fab/<board>/<board>.step`), result in
  `out/fit_boards.json`. 23 Nov 18:15: **no overlaps** for ST-520 ×3 (magnet gap 0.81–0.82 mm), ST-501 and ST-602.
  ST-501: board 0.09 mm from the bezel bosses, OLED glass 0.70 mm from the bezel, J11 tails (cut to 0.6 mm) 0.39 mm from the azimuth
  body. J11 and the OLED module are stand-ins in `fit_boards.py` (assumed module board 1.2 mm and glass 1.6 mm thick: measure the
  bought module). ST-602: 0.05 mm to the shell ribs (the groove), 0.91 mm to the light pipe in the model (switch model about 1.1 mm
  tall; datasheet 1.5 mm, so 0.3 mm in reality), 1.6 mm to the cell holder.


## Phase 8 deliverable 2 (8 Dec 2026, eleventh Claude Code session)

These are production revisions only. The P1 builders and files are unchanged: the production changes sit behind `prod=True` or in new builders, and the P1 volumes of ST-302, ST-305 and ST-315 were checked before and after.

- **`stcad/parts_struct.py`:**
  - `build_wedge_lower(prod=True)`: ST-302 rev D, with true arc slots (`arc_slot`) and an `R3.2` pocket border round them, the fine-adjust slot as `SlotOverall`, and new tap depths.
  - `build_arc(prod=True)`: ST-305 rev D, a true-arc sector rounded with `ARC_R` 2.0 and fused into one solid.
- **`stcad/parts_mould.py` (new):** the moulded production parts.
  - ST-319 rev D: cord groove from `cord_region`; 12 screws in `COVER_PROD_SCREWS`; `oring_for` sizes the O-ring.
  - ST-315 rev E: foam rim, D99 chamfer, 6.0 bosses.
  - ST-317 rev D and ST-318 rev D.
  - Each has a `*_TOOL` dict: parting line, gates, ejectors, notes, lifters.
- **`stcad/core.py`:** PartDef gains a `mould` field.
- **`stcad/params.py`:** two new materials in `MAT`, PC/ABS and PA66-GF30.
- **`stcad/drawings.py`:**
  - On sheet 1: the parting line as a chain line marked "PL", gate triangles "G" and ejector circles "E" from `pd.mould`.
  - Sheet 2 is in two columns: datums and frames on the left; how it is made, the tool and DFM on the right. Text flows round the title block and the font shrinks from 5.6 to 4.4 pt; if it still does not fit, the build raises an error.
  - New feature kinds: groove, rib, boss, gate, ejector, lifter, land.
  - The panel drops the isometric picture when the feature table would overlap it.
- **Watch for:**
  - A 2D union can extrude as several touching solids: fuse them with `.fuse(...).clean()`.
  - For a sketch on a YZ plane with its normal along +X, use `x_dir=(0, 1, 0)`, or Z comes out negative.
