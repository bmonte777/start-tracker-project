---
name: Canopus
description: A calm night-sky field instrument: frosted glass over a blue-hour mountain scene, one amber signal, numbers in mono, and a true red night mode.
colors:
  dusk-amber: "#ffb43d"
  amber-ink: "#1d1406"
  night-ink: "#f1f4f9"
  slate-mist: "#a6b1c4"
  slate-haze: "#7b879b"
  sky-deep: "#0f1a2e"
  dusk-slate: "#2b4366"
  horizon-haze: "#6d84a6"
  horizon-glow: "#f2b36b"
  glass-night: "rgba(26,36,54,0.66)"
  glass-night-strong: "rgba(44,56,78,0.94)"
  field-night: "rgba(8,14,26,0.55)"
  well-black: "#05070d"
  signal-green: "#5ee6a0"
  signal-coral: "#ff7a7a"
  red-veil: "#b80000"
  day-sky: "#5f8fc4"
  day-ink: "#14202f"
  day-muted: "#55657d"
  day-amber: "#f29a00"
  day-green: "#14965f"
  day-coral: "#d23c3c"
  site-navy: "#0B1020"
  site-ink: "#EDE6D8"
  site-amber: "#E8A23A"
  site-panel: "#121933"
  site-line: "#2A3560"
  site-red: "#FF3B30"
typography:
  display:
    fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
    fontSize: "34px"
    fontWeight: 700
    lineHeight: 1.08
    letterSpacing: "-0.02em"
  headline:
    fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
    fontSize: "28px"
    fontWeight: 700
    lineHeight: 1.15
    letterSpacing: "-0.02em"
  title:
    fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
    fontSize: "14px"
    fontWeight: 650
    lineHeight: 1.45
  body:
    fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.55
  label:
    fontFamily: "Inter, system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif"
    fontSize: "12px"
    fontWeight: 600
    lineHeight: 1.3
    letterSpacing: "0.14em"
  readout:
    fontFamily: "'JetBrains Mono', ui-monospace, Consolas, monospace"
    fontSize: "26px"
    fontWeight: 500
    lineHeight: 1.1
  readout-small:
    fontFamily: "'JetBrains Mono', ui-monospace, Consolas, monospace"
    fontSize: "13.5px"
    fontWeight: 500
    lineHeight: 1.4
  site-display:
    fontFamily: "'Iowan Old Style', Georgia, serif"
    fontSize: "64px"
    fontWeight: 400
    lineHeight: 1.08
rounded:
  xs: "10px"
  sm: "14px"
  md: "22px"
  pill: "999px"
spacing:
  gap: "18px"
  card-y: "20px"
  card-x: "22px"
  control: "12px"
  tight: "6px"
components:
  button-default:
    backgroundColor: "rgba(255,255,255,0.07)"
    textColor: "{colors.night-ink}"
    typography: "{typography.title}"
    rounded: "{rounded.pill}"
    padding: "12px 18px"
    height: "46px"
  button-primary:
    backgroundColor: "{colors.dusk-amber}"
    textColor: "{colors.amber-ink}"
    rounded: "{rounded.pill}"
    padding: "12px 18px"
    height: "46px"
  card:
    backgroundColor: "{colors.glass-night}"
    textColor: "{colors.night-ink}"
    rounded: "{rounded.md}"
    padding: "20px 22px"
  tile:
    backgroundColor: "rgba(255,255,255,0.07)"
    textColor: "{colors.night-ink}"
    rounded: "{rounded.sm}"
    padding: "12px 14px"
  field:
    backgroundColor: "{colors.field-night}"
    textColor: "{colors.night-ink}"
    rounded: "{rounded.xs}"
    padding: "0 12px"
    height: "44px"
  nav-active:
    backgroundColor: "{colors.dusk-amber}"
    textColor: "{colors.amber-ink}"
    rounded: "{rounded.pill}"
    padding: "10px 18px"
  chip:
    backgroundColor: "rgba(255,255,255,0.07)"
    textColor: "{colors.night-ink}"
    rounded: "{rounded.pill}"
    padding: "6px 11px"
---

# Design System: Canopus

## Overview

**Creative North Star: "The Dusk Instrument"**

Canopus is used outdoors, in the dark, with cold hands, so the interface behaves like a field instrument glowing at blue hour. Behind every screen sits a quiet scene: slate-blue sky, layered mountain ridges, a thin band of horizon glow. On it float frosted-glass panels that carry the work: axis angles, target lists, camera controls. One amber signal says "this is the thing to press" or "this is where you are". Everything else is slate, mist and white.

The system is calm and tactile. Surfaces are soft and rounded, controls are big enough for gloves (44–46 px tall at minimum), and numbers are set in a monospaced face so digits do not jitter as they update. Scenery supports the mood but never competes with live readouts. Night is the default; Day exists for set-up in sunlight; Red is the operating mode for dark-adapted eyes and keeps the night layout exactly.

This DESIGN.md documents the shipped app UI (`app/ui/`). The unpublished website study has its own look and is recorded briefly under *Sibling surface* below.

**Key Characteristics:**
- Frosted glass panels floating on a blue-hour mountain scene (stars and Milky Way at night only).
- One amber accent; green, amber and coral appear only as status signals.
- Pill-shaped controls, 14–22 px rounded containers, no sharp corners.
- Inter for text, JetBrains Mono for every number that updates.
- Three display modes: Night (default), Day, Red (night layout multiplied by dim red).
- Glove-friendly: touch targets of 44 px and up; labels in small uppercase caps with wide tracking.

### Sibling surface: website (D101, "Night observatory")

The website study (`docs/website/`) is a related but separate look: near-black navy (#0B1020), warm white (#EDE6D8), one amber (#E8A23A), Iowan Old Style / Georgia headings, system sans body, cards at 16–20 px radius on a #121933 panel with a #2A3560 line, pill buttons, CAD renders on dark. Its night mode is flat red #FF3B30 on black with a #5A120D line, and the renders become red on black. Keep the two systems visibly related (pill buttons, one amber, Day/Night toggle, red night mode) but do not mix their tokens: the app uses #ffb43d and Inter, the website uses #E8A23A and a serif.

## Colors

A slate-blue dusk with a single warm amber. Neutrals carry nearly everything; amber marks the one action or state that matters.

### Primary
- **Dusk Amber** (#ffb43d night, #f29a00 day): the only accent. Primary button fill, active navigation pill, selected tile outline, progress and meter fills, focus ring, knob of the joystick, links. Its glow (`rgba(255,180,61,0.35)`) sits under primary controls.
- **Amber Ink** (#1d1406): text on amber fills. Never use white on amber.

### Secondary
- **Signal Green** (#5ee6a0 night, #14965f day): "connected / ok" dots and glow only.
- **Signal Coral** (#ff7a7a night, #d23c3c day): fault, limit and stop. The stop button in the jog pad is filled with it.
- **Warning Amber** (the accent itself, #c77a00 on day): warnings reuse amber rather than adding a yellow.

### Neutral
- **Night Ink** (#f1f4f9): text on night glass. Day uses **Day Ink** (#14202f).
- **Slate Mist** (#a6b1c4): secondary text, labels, units. Day uses **Day Muted** (#55657d).
- **Slate Haze** (#7b879b): faint ticks and disabled marks.
- **Sky Deep** (#0f1a2e) → **Dusk Slate** (#2b4366) → **Horizon Haze** (#6d84a6): the sky gradient behind everything; **Horizon Glow** (#f2b36b) is the warm patch low on the right. Day swaps the sky to **Day Sky** (#5f8fc4) fading to near white.
- **Well Black** (#05070d): inset wells for live view, charts, logs and the sky chart; stays dark in Day too.
- **Glass Night** (rgba(26,36,54,0.66)) and **Glass Night Strong** (rgba(44,56,78,0.94)): panel fills; the strong variant is for menus and toasts and for browsers without backdrop blur.
- **Red Veil** (#b80000): Red mode multiplies the whole screen by this on a black base.

### Named Rules
**The One Signal Rule.** Amber is the only accent. If a second colour is needed it must mean status (green ok, coral fault) and be tied to a dot, glow or text colour, never a fill behind a paragraph.

**The Red Is Total Rule.** In Red mode nothing escapes the veil: live view, pictures, charts and status colours are all multiplied. Never add a bright element that bypasses it, and never rely on hue to carry meaning in Red mode; use shape, label and position as well.

**The Dark Stays Dark Rule.** Live view, charts and logs sit on Well Black in every mode. Day mode must not flood them with white.

## Typography

**Display / Text Font:** Inter (with system-ui, Segoe UI, Roboto), bundled locally so the app works offline.
**Numbers Font:** JetBrains Mono (with ui-monospace, Consolas), bundled locally.

**Character:** Plain, tight and legible. Inter carries instructions and names at small sizes; JetBrains Mono carries every value that changes, so coordinates and angles stay aligned while they update.

### Hierarchy
- **Display** (700, 34px, 1.08, −0.02em): page title, one per screen.
- **Headline** (700, 28px, 1.15, −0.02em): the big state line ("Tracking", "Disconnected") with its status dot.
- **Title** (650, 14–14.5px, 1.45): card item titles, tile names, button text (600).
- **Body** (400, 14px, 1.55; base 15px/1.45): instructions and messages. Keep paragraphs short; there is no long-form reading in the app.
- **Label** (600, 11–12px, 0.14em tracking, uppercase): card headings (h2), eyebrow above the page title, table headers, axis names. Form labels use 12px at 0.04em, not uppercase.
- **Readout** (500, 26px, 1.1, JetBrains Mono): the axis angle. Secondary readouts use 13.5–17px mono; encoder and table values 13.5px mono, right-aligned.

### Named Rules
**The Mono Numbers Rule.** Any value that updates live, or that a person compares digit by digit (angles, RA/Dec, exposure, battery), is set in JetBrains Mono. Prose around it stays Inter.

**The Quiet Caps Rule.** Uppercase with wide tracking is for small labels only (11–12px). Never uppercase a sentence or a button.

## Layout

A single scrolling column, `max-width: 1320px`, centred, with an 18 px gap between cards. Cards sit in a grid: one column on phones, two from 760 px, three from 1180 px (`.grid.three`), with `span2` and `span3` for wide cards such as the sky chart or live view. The app bar floats over the content (fixed, translucent pills); body padding clears it (96 px on desktop, 84 px on phones).

Navigation changes with width: at 1250 px the screen names collapse to icons; at 820 px the screen pills move to the bottom of the screen as a floating tab bar with icon above label, and a "more" menu opens upwards. Readout grids go from four columns to two at 700 px; axis cards go from three to one at 760 px. Checked at a phone width of 412 px: RA/Dec digits must not clip, and wide tables scroll sideways.

Spacing rhythm: 18 px between cards, 20×22 px inside a card, 10–12 px between controls, 6 px inside segmented groups. Safe-area insets are honoured on top and bottom.

## Elevation & Depth

Depth comes from glass, not from drop shadows alone. Panels use a translucent fill, a 1 px light line and a backdrop blur of `saturate(150%) blur(20px)`, so the scene shows through softly. A soft ambient shadow lifts the panel off the scene. Browsers without backdrop blur get the opaque strong glass instead.

### Shadow Vocabulary
- **Glass lift** (`box-shadow: 0 18px 50px rgba(5,10,20,0.35)`): every card, notice, app-bar pill and menu. Day uses `0 18px 50px rgba(30,60,100,0.16)`.
- **Accent glow** (`box-shadow: 0 6px 20px rgba(255,180,61,0.35)`): primary buttons; 0 4px 16–14px for the active nav pill and segmented selection. It signals "this is the action", so it appears on one thing at a time.
- **Status glow** (`0 0 8–12px` in the status colour): dots for connected, warning and fault.
- **Inset well** (`inset 0 2px 18px rgba(0,0,0,0.18)`): the joystick pad only.

### Named Rules
**The Glow Means Action Rule.** Amber glow marks the primary action or the active selection. It is never decoration on a label or a card.

## Shapes

Round and soft, in three radii: **10 px** for fields and small buttons, **14 px** for tiles, wells and charts, **22 px** for cards. Controls that act (buttons, nav items, chips, segmented options, the mode toggle) are full pills (999 px). Status marks and the joystick knob are circles; the jog pad and sky chart are round by design. Borders are always 1 px hairlines in a faint white (night) or faint blue (day). A 2 px amber accent line fades in across the top of a "lead" card; that is the one decorative stroke in the system.

## Components

Quiet glass, big targets, one amber moment per view.

### Buttons
- **Shape:** full pill (999 px), minimum height 46 px, 12×18 px padding, weight 600 at 14.5px.
- **Default:** faint white fill (7%), 1 px glass line; hover brightens to 13%; press scales to 0.98; disabled drops to 42% opacity.
- **Primary:** Dusk Amber fill, Amber Ink text, amber glow beneath. One per card.
- **Danger:** coral at 22% fill with a coral line; the jog-pad Stop is solid coral with white text.
- **Focus:** 2 px amber outline, 1 px offset, on every button and field.

### Segmented control / modes
- A pill row in a recessed tile; the selected option fills with amber and glows. Used for screens' modes, units and quick choices.

### Chips
- **Style:** small pill with a faint fill, line and a 7 px status dot (green ok, amber warning, grey off) with glow. Used for connection, tracking and battery status in the app bar.

### Cards / Containers
- **Corner Style:** 22 px.
- **Background:** Glass Night, with backdrop blur.
- **Shadow Strategy:** Glass lift.
- **Border:** 1 px glass line.
- **Internal Padding:** 20×22 px. The "lead" card adds the amber top line.
- **Tiles** (14 px, 7% white) sit inside cards for readouts and choices; a selected tile gets an amber border and soft amber fill.

### Inputs / Fields
- **Style:** 44 px tall, 10 px radius, dark translucent fill (Field Night), 1 px line, 15px text weight 500.
- **Focus:** 2 px amber outline.
- **Error / Disabled:** errors use Signal Coral bold text under the field; disabled controls drop to 42–45% opacity.
- **Stepper rows** (`.set`): label, minus, mono value box, plus; 44 px buttons so they work with gloves.

### Navigation
- Floating pill bar at the top: brand mark and name on the left, screen pills in the middle, Day/Night/Red toggle on the right. The active screen is an amber pill. On phones the screens move to a bottom pill bar with icons over small labels. Four primary screens (Dashboard, Sky, Camera & jobs, Night) sit in the bar; the other nine (Alignment, Rig, Roll, Gallery, PEC, Health, Firmware, Settings, Connect) sit in a "More" menu.

### Axis card and dial (signature)
- Three cards, one per axis (azimuth, altitude, roll): uppercase axis name, a 26px mono angle, a mono encoder readout, current, load and motor-temperature meters, status chips, and a round dial with ticks, an amber commanded needle, a dashed white encoder needle and a coral limit arc.

### Jog pad and roll bar (signature)
- A 3×3 grid of 64 px buttons around a coral Stop, plus a round touch pad with a 58 px amber knob and a pill-shaped roll bar. Built for thumbs; `touch-action: none` so gestures never scroll the page.

### Display-mode toggle
- Three segments: Day, Night, Red. The choice is remembered and passed to the Android shell so the status bar follows. Red keeps the night layout and multiplies everything by the red veil.

## Do's and Don'ts

### Do:
- **Do** use Dusk Amber for the one primary action or active state in a view, and Amber Ink for text on it.
- **Do** set every live number in JetBrains Mono and right-align values in tables.
- **Do** keep touch targets at 44 px or more and give fields and buttons the 2 px amber focus outline.
- **Do** build any new element from the existing variables (`--glass`, `--tile`, `--accent`, `--muted`, `--r*`) so Day, Night and Red all work without extra rules.
- **Do** use tiles (7% white, 14 px) for groups inside a card rather than another glass panel.
- **Do** keep a status colour paired with a shape or label, so Red mode and colour-blind users can still read it.
- **Do** keep the Day/Night/Red toggle on every screen, and a Day/Night toggle on every HTML page.

### Don't:
- **Don't** add a second accent colour; green and coral are status only.
- **Don't** use pure white panels or large bright areas in Night or Red; they ruin dark adaptation.
- **Don't** put text directly on the scene; text lives on glass, tiles or wells.
- **Don't** add decorative glows, gradients or icons beside labels; glow is reserved for action and status.
- **Don't** hard-code colours in a screen's JavaScript or CSS; use variables so the red veil and Day palette apply.
- **Don't** use the website's serif or its #E8A23A inside the app, or Inter and #ffb43d on the website.
