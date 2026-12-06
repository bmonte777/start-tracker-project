# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Astrophotographers, hobby to serious, working outdoors at night with the head on a tripod: cold, dark, often gloved, one hand on the camera. They use the Android or Windows app (or the head's own web page) to align, go to targets, track, shoot panoramas and time-lapses, and control the camera. The head is meant for many kinds of gear, not one person's: designs are checked against five payload envelopes P1–P5, from a mirrorless with a standard zoom (1.55 kg) to a 90 mm refractor at the full 7 kg (D40).

The website audience is people comparing motorised astro heads in the Benro Polaris / Asterra class before buying.

A second group, owners who repair or maintain their own head, is implied by the "user-repairable" claim. It has not been confirmed as a design audience.

## Product Purpose

Canopus is an open-source, user-repairable 3-axis motorised astro head (azimuth, altitude, roll), rated 7 kg, with a removable latitude wedge for equatorial tracking. It does star tracking, go-to, panoramas, time-lapse and camera control. Success: an owner can set up in the dark, trust it through the night, and fix it themselves when something wears out.

## Positioning

Open source and built to be repaired by its owner. The head serves ASCOM Alpaca, LX200 and WebSocket itself, so the Android and Windows apps and third-party astronomy software connect to it directly. A neighbouring head could not truthfully claim both.

## Operating Context

- **Night use.** Night mode is a core operating mode, not a theme (D7, D101). The head's OLED and status LED have a red night mode. The apps and every HTML page have a Day/Night toggle.
- **Shared app UI.** One plain HTML/CSS/JS UI with no build step, in `app/ui/`. Android loads it in a native Java WebView shell, Windows in a Tauri 2 window with a Python backend (D72). The head also serves a small web page (`firmware/common/web/`).
- **Other HTML surfaces.** Website design study (`docs/website/`, not published), build guides and bench logger (`docs/guides/`), viewers, the web flasher, RFQ pages.
- **Units and language.** Metric; angles in °, ′, ″; plain, short English.
- **Stage.** Prototypes first (P0 one-axis bench, P1 full head), then mass production. Nothing has run on real hardware yet.

## Capabilities and Constraints

- Three axes, strain-wave reducers with a 3:1 GT2 belt on every axis (about 300:1), MT6835 output encoders, ESP32-S3 plus RP2354A, swappable 2S2P 21700 pack.
- Interfaces: Alpaca, LX200, WebSocket served by the head; apps for Android and Windows. API paths `/startracker/v1/…`.
- Visible name is "Canopus" (D102, D103). The app id `pt.brunomonte.startracker`, API paths, mDNS service `_startracker._tcp`, code comments and package names stay as they are.
- Retail price is not set. It is calculated from the cost model (working figure EUR 1,700 before VAT, only if landed cost is EUR 800 or less). No price appears on any surface until Bruno sets one.
- Claims on any surface must come from the spec or the decisions log (`docs/02-decisions-log.md`). Nothing is described as "working" until it has run on a real head.

## Brand Commitments

- Name: Canopus. Product name chosen from space and astronomy names (D102).
- Website look "Night observatory" is approved (D101): near-black navy #0B1020, warm white #EDE6D8, one amber accent #E8A23A, serif headings, system sans body, CAD renders on dark.
- Night mode is red #FF3B30 on black and nothing else. The CAD renders turn red-on-black too.
- Every HTML page carries a Day/Night toggle.
- No other brand's logo or photo is used.

## Evidence on Hand

- CAD renders of prototype P1 in `docs/img/`.
- Specifications from the engineering spec and the user guide table; the Polaris comparison column was rechecked on the web on 24 Nov 2026.
- Absent, and not to be invented: real photos of the head, customers, testimonials, reviews, benchmarks from a real head, a price, a contact address (placeholder `[YOUR EMAIL]`), a domain.

## Product Principles

1. **Night first.** Every control must work in the dark, in red, with cold hands.
2. **Repairable and open.** Show how the head is built, serviced and extended, and never hide it behind a service model.
3. **Honest about status.** Prototype stage is stated plainly; no capability is claimed beyond what the spec and decisions support.
4. **Built for any gear.** Speak to the whole range of payloads, not one reference lens.
5. **Calm precision.** Tools for a task done at night favour clarity and scanability over decoration.

## Accessibility & Inclusion

Night mode legibility is the main requirement: red #FF3B30 on black preserves dark adaptation, so contrast and size must hold up there as well as in Day mode. Controls need touch targets usable with gloves.
