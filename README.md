# CoreXY 3D Printer

An enclosed **220 × 220 × 250 mm** CoreXY 3D printer built on a `380 × 400 × 480 mm` 2020 aluminum extrusion frame with `MGN12H` linear rails, 3-point independent Z leveling (`G34`), and a `BTT SKR Pro V1.2` running Marlin 2.1.2.10.

![CoreXY 3D Printer](images/v2_overview.jpg)
![CoreXY 3D Printer with enclosure](images/v2_with_enclosure.png)

## Why I made this

I wanted to learn how 3D printers work, while maintaining the efficiency of an industrial printer for both PLA/PETG (with the door and lid open) and ABS/ASA (enclosed). Since I live in Egypt, I designed it around standard 1.75 mm filament and parts I can buy locally in Egypt and upgrade myself.

## Specs

- **Print area:** 220 × 220 × 250 mm
- **Frame:** 380 × 400 × 480 mm (`2020` V-slot extrusion + 3 mm acrylic bracing panels)
- **Motion:** CoreXY with six 300 mm `MGN12` rails + `MGN12H` blocks, 6 mm GT2 belts, `695ZZ` idler rollers, and rear belt tension screws
- **Z-Axis:** 3 independent `T8×8` leadscrews + NEMA17 motors
- **Bed:** 235 × 235 × 3 mm `MK3` 24 V aluminum heated plate (~220 W) on silicone columns above a 3 mm carrier plate
- **Toolhead:** Direct-drive `BMG` dual-gear extruder (`17HS4023` pancake), `V6` all-metal 24 V 40 W hotend, dual `4010` blowers, `3D Touch` probe
- **Electronics & Firmware:** `BTT SKR Pro V1.2` (`6× MKS TMC2209 V2.0`), `BTT Mini 12864 V1.0` display, `Mean Well LRS-350-24` (24 V, 350 W), Marlin 2.1.2.10

## Files

- [BOM.csv](BOM.csv) — Bill of Materials sourced in Egypt (`26,568.57 EGP` / `$490.19` grant request including shipping; `31,096.51 EGP` / `$573.75` total including `already own` parts)
- [Onshape CAD](https://cad.onshape.com/documents/52f575b631b93015033eb0eb/w/2a40aaefa962604f95d34fc1/e/f303e8c96cba89910268d1e5) — Public Onshape document
- `CAD/printer_assembly_v3.step` — Full 3D CAD assembly
- `CAD_source/` — CAD source scripts
- `STL_print/` — 17 parts to 3D print in ABS
- `Firmware/` — Marlin 2.1.2.10 `Configuration.h`, `Configuration_adv.h`, and `FIRMWARE_CHANGES.md`

## Wiring Diagram

![Wiring Diagram](WIRING_DIAGRAM.png)

## AI Disclosure

I designed the printer concept, built the initial Onshape model, chose the specs and dimensions, sourced all parts from local Egyptian stores, and wrote the journal entries myself. AI was used as an assistant to place and align every object into its right position in the CAD assembly, adapt the open-source Marlin config to match my design, and format the wiring diagram based on my hardware setup.
