# Firmware changes, line by line

Made automatically by comparing the version 1 files with the new ones, so it is complete. The seven display backlight lines (3342 to 3349 and 1463 to 1473) were added by hand on 2026-12-25. The reasons and sources are explained further in `research_notes/DIY CoreXY printer upgrades 2026/05_electronics_firmware.md`.

**Not compiled and not run on hardware.** Written for Marlin 2.1.2.10 on a BTT SKR Pro V1.2 (Marlin build environment `BIGTREE_SKR_PRO`). Every changed line carries a `V2:` comment.

A `//` in front of a line means the setting is off.

## Configuration.h

| Line | Before | After | Why |
|---|---|---|---|
| 38 | `#define CONFIGURATION_H_VERSION 02010205` | `#define CONFIGURATION_H_VERSION 02010206` | Marlin 2.1.2.10 format; 2.1.2.5 no longer builds |
| 91 | `#define MOTHERBOARD BOARD_BTT_SKR_V3_0` | `#define MOTHERBOARD BOARD_BTT_SKR_PRO_V1_2` | 6 driver sockets, so three Z motors fit |
| 170 | `//#define Z3_DRIVER_TYPE A4988` | `#define Z3_DRIVER_TYPE TMC2209` | third Z motor (rear), on driver socket E2 |
| 554 | `#define TEMP_SENSOR_0 1` | `#define TEMP_SENSOR_0 13` | assumed: V6 hotend kit with a beta 3950 sensor; depends on the part fitted |
| 562 | `#define TEMP_SENSOR_BED 1` | `#define TEMP_SENSOR_BED 11` | assumed: separate 100k beta 3950 sensor on the heated plate; depends on the part fitted |
| 645 | `#define BED_MAXTEMP 150` | `#define BED_MAXTEMP 120` | highest setting becomes 110 C, the limit for magnet and adhesive |
| 685 | `#define DEFAULT_Kp_LIST { 22.20, 22.20 }` | `#define DEFAULT_KP_LIST { 22.20, 22.20 }` | renamed in 2.1.2.10 |
| 686 | `#define DEFAULT_Ki_LIST { 1.08, 1.08 }` | `#define DEFAULT_KI_LIST { 1.08, 1.08 }` | renamed in 2.1.2.10 |
| 687 | `#define DEFAULT_Kd_LIST { 114.00, 114.00 }` | `#define DEFAULT_KD_LIST { 114.00, 114.00 }` | renamed in 2.1.2.10 |
| 689 | `#define DEFAULT_Kp 22.20` | `#define DEFAULT_KP 22.20` | renamed; replace by autotune M303 E0 S210 C8 |
| 690 | `#define DEFAULT_Ki 1.08` | `#define DEFAULT_KI 1.08` | renamed in 2.1.2.10 |
| 691 | `#define DEFAULT_Kd 114.00` | `#define DEFAULT_KD 114.00` | renamed in 2.1.2.10 |
| 770 | `//#define PIDTEMPBED` | `#define PIDTEMPBED` | steadier bed; tune with M303 E-1 S60 C8 |
| 778 | `#define DEFAULT_bedKp 10.00` | `#define DEFAULT_BED_KP 10.00` | renamed in 2.1.2.10 |
| 779 | `#define DEFAULT_bedKi .023` | `#define DEFAULT_BED_KI .023` | renamed in 2.1.2.10 |
| 780 | `#define DEFAULT_bedKd 305.4` | `#define DEFAULT_BED_KD 305.4` | renamed in 2.1.2.10 |
| 824 | `#define DEFAULT_chamberKp 37.04` | `#define DEFAULT_CHAMBER_KP 37.04` | renamed in 2.1.2.10 |
| 825 | `#define DEFAULT_chamberKi 1.40` | `#define DEFAULT_CHAMBER_KI 1.40` | renamed in 2.1.2.10 |
| 826 | `#define DEFAULT_chamberKd 655.17` | `#define DEFAULT_CHAMBER_KD 655.17` | renamed in 2.1.2.10 |
| 1266 | `#define DEFAULT_EJERK 5.0` | `#define DEFAULT_EJERK 10.0` | recommended with linear advance |
| 1305 | `#define Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN` | `//#define Z_MIN_PROBE_USES_Z_MIN_ENDSTOP_PIN` | probe signal has its own pin on the BLTouch socket (PA2) |
| 1343 | `#define FIX_MOUNTED_PROBE` | `//#define FIX_MOUNTED_PROBE` | replaced by BLTOUCH |
| 1362 | `//#define BLTOUCH` | `#define BLTOUCH` | touch probe chosen in the parts list |
| 1514 | `#define NOZZLE_TO_PROBE_OFFSET { 47, 0, 0 }` | `#define NOZZLE_TO_PROBE_OFFSET { 34.8, 0, 0 }` | X from the v2 CAD; Z is found by measurement on the machine |
| 1574 | `//#define MULTIPLE_PROBING 2` | `#define MULTIPLE_PROBING 2` | fast touch, then slow accurate touch |
| 1707 | `//#define Z_HOMING_HEIGHT 4` | `#define Z_HOMING_HEIGHT 10` | lower the bed before moving sideways to home |
| 1727 | `#define X_BED_SIZE 176` | `#define X_BED_SIZE 220` | v2 travel, proven in CAD |
| 1728 | `#define Y_BED_SIZE 185` | `#define Y_BED_SIZE 220` | v2 travel, proven in CAD |
| 1731 | `#define X_MIN_POS 0` | `#define X_MIN_POS -1.5` | endstop sits 1.5 mm outside the print area |
| 1735 | `#define Y_MAX_POS Y_BED_SIZE` | `#define Y_MAX_POS (Y_BED_SIZE + 1.5)` | endstop sits 1.5 mm outside the print area |
| 1736 | `#define Z_MAX_POS 256` | `#define Z_MAX_POS 250` | v2 Z travel |
| 1923 | `//#define RESTORE_LEVELING_AFTER_G28` | `#define RESTORE_LEVELING_AFTER_G28` | keep the bed mesh after homing |
| 1994 | `#define GRID_MAX_POINTS_X 3` | `#define GRID_MAX_POINTS_X 5` | finer bed map: 25 points instead of 9 |
| 2211 | `//#define EEPROM_SETTINGS` | `#define EEPROM_SETTINGS` | v1 forgot every setting at power-off |
| 2216 | `//#define EEPROM_AUTO_INIT` | `#define EEPROM_AUTO_INIT` | repairs the settings memory after a firmware update |
| 2250 | `#define PREHEAT_1_TEMP_HOTEND 180` | `#define PREHEAT_1_TEMP_HOTEND 200` | usual PLA temperature |
| 2251 | `#define PREHEAT_1_TEMP_BED 70` | `#define PREHEAT_1_TEMP_BED 60` | usual PLA temperature |
| 2274 | `//#define NOZZLE_PARK_FEATURE` | `#define NOZZLE_PARK_FEATURE` | needed for pause and filament change |
| 2497 | `//#define SDSUPPORT` | `#define SDSUPPORT` | v1 could not print without a computer |
| 3342 | `//#define NEOPIXEL_LED` | `#define NEOPIXEL_LED` | drives the display's backlight (EXP1 pin 6) |
| 3344 | `#define NEOPIXEL_TYPE NEO_GRBW` | `#define NEOPIXEL_TYPE NEO_RGB` | Marlin requires NEO_RGB for this display |
| 3349 | `#define NEOPIXEL_PIXELS 30` | `#define NEOPIXEL_PIXELS 3` | the display has three LEDs |

## Configuration_adv.h

| Line | Before | After | Why |
|---|---|---|---|
| 33 | `#define CONFIGURATION_ADV_H_VERSION 02010205` | `#define CONFIGURATION_ADV_H_VERSION 02010206` | Marlin 2.1.2.10 format |
| 536 | `//#define USE_CONTROLLER_FAN` | `#define USE_CONTROLLER_FAN` | cools the drivers in the electronics bay |
| 538 | `//#define CONTROLLER_FAN_PIN -1` | `#define CONTROLLER_FAN_PIN PE6` | SKR Pro FAN2: 80 mm bay fan |
| 638 | `#define E0_AUTO_FAN_PIN -1` | `#define E0_AUTO_FAN_PIN PE5` | SKR Pro FAN1: hotend fan. v1 never switched it on |
| 970 | `//#define Z_STEPPER_AUTO_ALIGN` | `#define Z_STEPPER_AUTO_ALIGN` | G34 levels the bed with the three Z motors |
| 978 | `//#define Z_STEPPER_ALIGN_XY { { 10, 190 }, { 100, 10 }, { 190, 190 } }` | `#define Z_STEPPER_ALIGN_XY { { 46, 56 }, { 205, 56 }, { 110, 205 } }` | probe points near the three supports: left, right, rear |
| 1011 | `//#define Z_STEPPER_ALIGN_STEPPER_XY { { 210.7, 102.5 }, { 152.6, 220.0 }, { 94.5, 102.5 } }` | `#define Z_STEPPER_ALIGN_STEPPER_XY { { 2, 56 }, { 218, 56 }, { 110, 218 } }` | bed support joints from the CAD, in print coordinates |
| 1084 | `//#define INPUT_SHAPING_X` | `#define INPUT_SHAPING_X` | reduces ringing |
| 1085 | `//#define INPUT_SHAPING_Y` | `#define INPUT_SHAPING_Y` | on a CoreXY both axes must use the same values in Marlin |
| 1097 | `//#define SHAPING_MENU` | `#define SHAPING_MENU` | tune from the display |
| 1127 | `#define DISABLE_IDLE_Z` | `//#define DISABLE_IDLE_Z` | Z motors stay on so the bed cannot sink |
| 1463 | `//#define LED_CONTROL_MENU` | `#define LED_CONTROL_MENU` | needed for the startup colour below; adds a light menu |
| 1469 | `#define LED_USER_PRESET_GREEN 128` | `#define LED_USER_PRESET_GREEN 255` | white backlight (was orange) |
| 1470 | `#define LED_USER_PRESET_BLUE 0` | `#define LED_USER_PRESET_BLUE 255` | white backlight (was orange) |
| 1473 | `//#define LED_USER_PRESET_STARTUP` | `#define LED_USER_PRESET_STARTUP` | without this the backlight starts switched off |
| 1545 | `#define SD_FINISHED_RELEASECOMMAND "M84"` | `#define SD_FINISHED_RELEASECOMMAND "M84 X Y E"` | keep Z powered after a print |
| 1744 | `//#define SDCARD_CONNECTION LCD` | `#define SDCARD_CONNECTION LCD` | use the card slot on the display |
| 2067 | `//#define BABYSTEPPING` | `#define BABYSTEPPING` | fine-tune the first layer while printing |
| 2078 | `//#define DOUBLECLICK_FOR_Z_BABYSTEPPING` | `#define DOUBLECLICK_FOR_Z_BABYSTEPPING` | double-click the knob |
| 2090 | `//#define BABYSTEP_ZPROBE_OFFSET` | `#define BABYSTEP_ZPROBE_OFFSET` | saves the adjustment as the probe offset |
| 2114 | `//#define LIN_ADVANCE` | `#define LIN_ADVANCE` | cleaner corners |
| 2119 | `#define ADVANCE_K 0.22` | `#define ADVANCE_K 0.04` | starting point for a direct extruder; tune per filament |
| 2651 | `//#define ADVANCED_PAUSE_FEATURE` | `#define ADVANCED_PAUSE_FEATURE` | M600 filament change |
| 3040 | `#define STEALTHCHOP_XY` | `//#define STEALTHCHOP_XY` | quiet mode loses torque at speed |
| 3048 | `#define STEALTHCHOP_E` | `//#define STEALTHCHOP_E` | full torque for the extruder, works better with linear advance |
| 3103 | `//#define MONITOR_DRIVER_STATUS` | `#define MONITOR_DRIVER_STATUS` | reports hot or shorted drivers |
| 3216 | `//#define TMC_DEBUG` | `#define TMC_DEBUG` | enables the M122 driver test |

## Values that depend on the real machine

- `TEMP_SENSOR_0` (13) and `TEMP_SENSOR_BED` (11) are set for the sensor types assumed in the bill of materials. They depend on the parts actually fitted.
- The third number of `NOZZLE_TO_PROBE_OFFSET` is 0. Its value is found by measurement on the machine.
- Motor directions (`INVERT_..._DIR`) are still the example values.
- `SHAPING_FREQ_X` and `_Y` are 40 Hz, a starting value. They are equal because Marlin uses one setting for both axes of a CoreXY.
