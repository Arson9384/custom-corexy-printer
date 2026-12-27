---
title: "Custom coreXY 3D printer"
github: "https://github.com/Arson9384/custom-corexy-printer/"
description: "A custom enclosed CoreXY 3D printer with auto bed leveling and dual cooling fans for clean prints, which I want to build to learn the essentials of 3D printing."
created_at: "2026-12-26"
total_time: "26h"
---

# December 28, 2026: Research about 3D printers, CAD model
<!-- fabricate:entry 8371 -->

Note: I worked on this design between Dec 23 and Dec 27 before realizing I could keep the project as a draft and log entries each day, so this covers what I built and changed during that time.
 
## December 23, 2026:-

I searched for the best 3D printer design. I found out that the CoreXY 3D printer is more smooth than other designs and can work with mostly all kinds of filament, which is really good as I wanted to learn how to build a printer from scratch. I also worked on the CAD design in Onshape. It was my first time modeling a project, and yeah, the process was really time-consuming yet was fun to work on. But I faced some difficulties throughout the modeling process. I made simple shapes—boxes for the motors and hollow squares for the main skeleton of the printer and some parts were hard to maneuver, like screws, fans, and the belt, because they were very small. I wanted the CAD to be as accurate as possible to the real prototype that I will build, so I got some models online, like the power supply and the aluminium extrusion; then I assembled the model. I made the frame, then I added the rest of the parts.

![](https://fabricate.hackclub-assets.com/f839807e2b6157ee93ff4b8a52d47cf04ce80734cebad90a7a81ce54fe00a907/image-png/Screenshot%202026-12-29%20031131.png)
![](https://fabricate.hackclub-assets.com/b998408075aaa585b0934b91661915bdcf978f4490da6a0a4d4fabc98d081d77/image-png/Screenshot%202026-12-29%20033039.png)

**Total time spent: 7h**

# December 29, 2026: Modeling CoreXY belts, hotend, 3-point Z bed, and enclosure
<!-- fabricate:entry 8470 -->

## December 24, 2026:-
I continued modeling the 3D printer on Onshape; I made the hotend with its fans and the other two fans on its sides that will cool the filament as it prints. Then I made the axis that the hotend will move on and the two stepper motors that will move the hotend on the X and Y axes. The hardest part was making the belts that will move the nozzle; it was a bit complicated to make. I put the two belts at separate heights (upper and lower) so they never cross or rub in the same plane. I also added rear belt tension screws, so I no longer have to tension the belts by hand. I put the extruder motor behind the plate for a straight filament path. I added dual cooling blowers and ducts. I added an electronics bay cover with an 80 mm fan. The last thing to make was the acrylic panels that will cover the printer with its door.

![](https://fabricate.hackclub-assets.com/9562ca286a95486c46fac52b826410529eb287e0fea1650cc9ea0285b2d7e2c3/image-png/Screenshot%202026-12-30%20003425.png)
![](https://fabricate.hackclub-assets.com/237e686373e8ddc172d9814203bd468c97e594c059632037f6c4621250fbadb9/image-png/Screenshot%202026-12-30%20003550.png)
![](https://fabricate.hackclub-assets.com/9cec5af8bdde6abdd8a77b39919f296fc336841686c974e157066a1e60ac49f1/image-png/Screenshot%202026-12-30%20004126.png)

**Total time spent: 8h**

# December 29, 2026 (entry 2): Sourced all parts in Egypt and updated BOM
<!-- fabricate:entry 8472 -->

## December 26, 2026:-
I made the bill of materials that I will use to build the 3D printer. I moved the whole BOM to Egyptian stores (Ampere Electronics, Most Electronic, Makers Electronics, 3D Smart, RAM Electronics, Lancer3D, and UGE) because I realized there wouldn't be enough time for international shipping to arrive in Egypt before the deadline, and to avoid high shipping costs.

While checking what was actually in stock locally, I had to swap a few parts:
- The BTT Octopus was out of stock everywhere, so I switched to a BTT SKR Pro V1.2 with 6 separate TMC2209 drivers.
- No 300 mm MGN12 rails were in stock, so I picked two 1000 mm rails to cut into six 300 mm pieces along with separate MGN12H blocks.
- The local 20x20 silicone heaters were 220V AC instead of 24V DC, so I redesigned the bed around a 24V MK3 heated plate (~220W) with a 25A MOSFET module and two 125 °C thermal fuses.

Marking the screws, plates, and panels I already own ($83.56) brought the grant request to $488.01 ($571.57 total).

![](https://fabricate.hackclub-assets.com/9ba0be64e8be649233d31c47e668524ffa556a8aafaa612a02a3e183ac32495a/image-png/Screenshot%202026-12-30%20005857.png)

**Total time spent: 4h**

# December 29, 2026 (entry 3): Wiring diagram, Marlin config, and final repo
<!-- fabricate:entry 8474 -->

## December 27, 2026:-
I made the wiring diagram (WIRING_DIAGRAM.png) for 230 V mains → fused and switched C14 inlet → Mean Well LRS-350-24 → BTT SKR Pro V1.2. I added a 15 A fuse and 3 mm² wire for the bed, two 125 °C thermal fuses on the bed plate, and earth ground wires to the frame, bed plate, deck, and panels.
Firmware (Marlin 2.1.2.10)
I set up Configuration.h and Configuration_adv.h for:
• the SKR Pro V1.2, CoreXY movement and a 220 × 220 × 250 mm build size
• 6 TMC2209 drivers (800 mA for XY and Z, 550 mA for the extruder)
• 3-motor Z leveling (G34) and a 3D Touch probe
• the hotend fan turning on automatically above 50 °C
• the Mini 12864 screen

And finally, I exported the detailed 3D assembly (printer_assembly_v3.step), 17 ABS STL files, and the README, and used Git LFS so GitHub could store the 76.8 MB STEP file.

![](https://fabricate.hackclub-assets.com/dd589338924934e04d1d7ffb8d1745b4ec5637e8aae4222b6d0c5b223578e944/image-png/WIRING_DIAGRAM.png)

**Total time spent: 7h**
