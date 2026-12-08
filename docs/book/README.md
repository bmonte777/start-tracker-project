# Canopus working book

`canopus-working-book.pdf` holds every technical design and document of the project in one A4 book, for printing and working on at the bench. Edition 17 is dated 8 Dec 2026 (Editions 1–3 on 7 Dec; Edition 4 on 8 Dec added the ST-930 frame and ST-331 rev D; Edition 5 added ST-302, ST-305, ST-319, ST-315 rev E, ST-317 and ST-318 with the drawings index, D123–D127 and the twelfth instalment of Phase 8; Edition 6 adds the battery pack rev D drawings ST-605, ST-612, ST-610, ST-606, ST-611 and ST-613, the gaskets ST-325 and ST-327, ST-301 and ST-304, the gasket RFQ CAN-RFQ-005, D128 and the thirteenth instalment; Edition 7 added the moulding RFQ CAN-RFQ-006, the drive-parts RFQ CAN-RFQ-007, D129–D131 and the fourteenth instalment; Edition 8 added the CNC-parts RFQ CAN-RFQ-008, the boards RFQ CAN-RFQ-009, D132–D133 and the fifteenth instalment; Edition 9 adds the scarce-chip sourcing search for P0/P1, D134, the bring-up companion's broker-chip check, ST-930 rev C after the Destaco data sheet and the sixteenth instalment; Edition 10 adds the scarce-chip re-check with its 22 Dec broker date, ST-934 without DRC warnings, the LM4040C30 alternative in the P2 order guides and the seventeenth instalment; Edition 11 adds the weight study for the wedge set (Q112), the second scarce-chip re-check and the eighteenth instalment; Edition 12 adds D135 (GN 421 wedge knobs) with the corrected mass check, the P1 check P1-W1, the ST-309 source (Q113), the third re-check and the nineteenth instalment; Edition 13 records D136, ST-309 as a stainless DIN 464 M3 × 20; Edition 14 adds the P1 print-plate correction for ST-611, the fourth scarce-chip re-check and the twentieth instalment; Edition 15 adds the fifth re-check and the twenty-first instalment; Edition 16 adds the sixth re-check and the twenty-second instalment; Edition 17 adds the seventh re-check and the twenty-third instalment). It is 616 pages in the "Turned" style (D118); D121 keeps its scope and format.

## What is in it

| Part | Contents |
|---|---|
| Front | Cover; about this book (status, how to read part numbers, D/Q numbers and the payloads); contents with every section and its page |
| 1 Project | Research report, decisions log (D1–D122), name shortlist |
| 2 Engineering specification | Phase 2 specification |
| 3 Mechanical design | Phase 3 document; P1 drawing set (index and 34 A4 sheets) |
| 4 Electronics | Phase 4 document, wiring harness, ST-501 open connections; schematics ST-501 rev A and rev B, ST-520, ST-602, ST-934 (an A2 sheet, printed as two overlapping halves) |
| 5 Firmware | Phase 5 document; ST-934 jig interface firmware |
| 6 Apps | Phase 6 document |
| 7 Prototype and bench | Phase 7 document, measurement procedures M1–M9, P0 build guide, P0 bring-up companion |
| 8 Production | Phase 8 document; tolerance stack-ups, assembly line plan, sample end-of-line report, pack build plan; fixtures ST-901–921 and jigs ST-930–934 with drawings (ST-930 press frame rev B); ST-315 rev D; ST-331 rev D (deliverable 2, two sheets with GD&T); packaging, foam layers, packaging prints; P2 pilot plan with its order plan and order guides; RFQs CAN-RFQ-001 to 007 |
| 9 User guide | The operating chapters |
| Appendices | Master parts list, production parts list, P0/P1 order plan, style guide Edition 2, index of part numbers |

Each part opens on a right-hand page with a divider listing what is in it, and ends with dot-grid notes pages. Drawings, schematics and RFQs come from their own PDFs, reduced to 61–89 % so the running head and page number fit. Landscape sheets are turned a quarter turn: turn the book clockwise to read them. The PDF has bookmarks for every part, document and section.

**Left out on purpose:**
- the session hand-off prompts and the progress notes (working files);
- source code and test reports;
- Gerber and drill files, and the CNC copies of drawings already in the drawing set;
- the website design study, and the bench logger (an interactive page).

## Printing

- A4, both sides, flip on the long edge, at actual size (100 %).
- Colour is best (violet marks and the coloured schematics); black and white still reads.
- 586 pages = 293 sheets. A print shop can coil-bind it or split it into two ring binders: Parts 1–6, then Part 7 to the appendices.

## Rebuilding

`tools/book/build_book.py` builds the book from the repository. The list of what goes in is the `BOOK` table at the top of that file, so a new document is one line. It needs Chromium (Playwright), pypdf, markdown, mdx_truly_sane_lists and pdftoppm. Rebuild after any document changes, and raise the edition number when the content changes.

## Editions

| Edition | Date | Changes |
|---|---|---|
| 1 | 7 Dec 2026 | First edition, 484 pages |
| 2 | 7 Dec 2026 | 490 pages. ST-934 jig interface board schematic and firmware; decisions D119–D121; jig, pilot and cost figures with ST-934 priced from its BOM; Phase 8 document at its ninth instalment |
| 3 | 7 Dec 2026 | 518 pages. P2 order plan and order guides; Phase 8 document at its tenth instalment; firmware changes for the board-test station |
| 4 | 8 Dec 2026 | 532 pages. Decision D122; ST-930 press frame rev B (base, platen, bridge, pillars, sleeves, coupling, upright) in the jig drawings; ST-331 wedge top plate rev D, the first deliverable 2 drawing, with its GD&T sheet; jig, pilot and cost figures with the frame priced; Phase 8 document at its eleventh instalment |
| 5 | 8 Dec 2026 | 552 pages. Decisions D123–D127 and the D98 depth note; the rest of deliverable 2: drawings index, ST-302 and ST-305 rev D, ST-319 rev D, ST-315 rev E (replaces rev D), ST-317 and ST-318 rev D, each with its GD&T and tool sheet; cost model with the 12 cover screws and foam seals; Phase 8 document at its twelfth instalment |
| 6 | 8 Dec 2026 | 576 pages. Decision D128; battery pack rev D drawings ST-605, ST-612, ST-610, ST-606, ST-611, ST-613; gaskets ST-325 and ST-327; ST-301 and ST-304 rev D; gasket RFQ CAN-RFQ-005; Phase 8 document at its thirteenth instalment |
| 7 | 8 Dec 2026 | 586 pages. Decisions D129–D131 (pack drawings rebuilt with them); moulding RFQ CAN-RFQ-006 and drive-parts RFQ CAN-RFQ-007; line model with the pack RTV bead; cost model with seven moulds; Phase 8 document at its fourteenth instalment |
| 8 | 8 Dec 2026 | 598 pages. Decisions D132–D133 (belt 200 or 202 mm; tension text in the mechanical design and spec); CNC-parts RFQ CAN-RFQ-008 and boards RFQ CAN-RFQ-009; scarce-chip stock finding; Phase 8 document at its fifteenth instalment |
