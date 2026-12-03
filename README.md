# Jason RP2354B Development Board

A complete **schematic** for a USB-powered RP2354B development board, prepared for Isaac's review. Created and checked with KiCad 10.0.8 on 2026-12-03. PCB placement/routing and physical-board testing have not been performed.

## Open the project

1. Extract the entire ZIP to a normal folder; preserve the subfolders.
2. In KiCad 10, open `Jason_RP2354B_DevBoard.kicad_pro`.
3. Double-click `Jason_RP2354B_DevBoard.kicad_sch` in the Project Manager.
4. `Schematic.pdf` provides the same drawing for review without KiCad.

Project-local symbol and footprint libraries are included. Their `sym-lib-table` and `fp-lib-table` use relative project paths so the project can move between computers. This package contains no PCB layout or fabrication files.

## Circuit contents

- RP2354B: QFN80, 48 GPIOs, 2 MB in-package flash. The A-package pinout is different; do not substitute it.
- Micro-USB input with USBLC6-2SC6 data-line protection and 27-ohm USB series resistors.
- AP2112K-3.3 regulator supplying the 3.3 V circuitry.
- Internal core regulator support: specified 3.3 uH Abracon inductor, input/output capacitors, and filtered analogue supply.
- Per-pin decoupling, including additional bulk capacitance at the far-side DVDD connection.
- Specified Abracon 12 MHz crystal, load capacitors and damping resistor.
- RESET and BOOTSEL buttons, SWD header, and 3.3 V power LED.
- Four headers exposing all 48 GPIOs. No external flash is fitted.

The two PWR_FLAG symbols declare supplies that reach the MCU through passive components. They do not add physical components or create voltage sources.

## Header pinout

| Header | Pins 1-12 | Pin 13 | Pin 14 |
|---|---|---|---|
| J2 | GPIO0 through GPIO11, ascending | 3.3 V output | GND |
| J3 | GPIO12 through GPIO23, ascending | 3.3 V output | GND |
| J4 | GPIO24 through GPIO35, ascending | 3.3 V output | GND |
| J5 | GPIO36 through GPIO47, ascending | 3.3 V output | GND |

J6 is a **custom 1x5, 2.54 mm SWD header**, not an ARM 10-pin or Tag-Connect pinout:

| J6 pin | Signal |
|---|---|
| 1 | 3.3 V reference |
| 2 | SWDIO |
| 3 | SWCLK |
| 4 | RUN / reset |
| 5 | GND |

GPIO0 and GPIO1 can retain the existing firmware's SDA and SCL assignment. I2C pull-ups are not fitted on this general-purpose development board; the existing Adafruit sensor breakouts supply them. A future design with bare sensors must provide suitable pull-ups. GPIO40-47 are also ADC0-7.

## Validation performed

- KiCad 10.0.8 ERC: **0 errors, 0 warnings, no exclusions** using the default project checks and all report severities.
- 284 checks against KiCad's actual exported netlist: power domains, regulator/filter connections, USB polarity, reset/boot, crystal, SWD, all 48 GPIO header mappings, and footprint pad availability.
- Every one of the 81 MCU pads is accounted for, including stacked supply pins and the exposed ground pad.
- Independent reviews of the exported power and interface connections, plus visual inspection of the rendered schematic PDF.

Reports and the checked netlist are in `validation/`. To repeat the checks from this project directory after editing, with `kicad-cli` and Python on your PATH:

```text
kicad-cli sch erc Jason_RP2354B_DevBoard.kicad_sch --severity-all --exit-code-violations --output validation/ERC.rpt
kicad-cli sch export netlist Jason_RP2354B_DevBoard.kicad_sch --output validation/exported.net
python validation/check_connections.py
```

The connection check uses only Python's standard library. ERC and connection checks do not establish that a fabricated board will operate correctly.

## Items for Isaac's review / next stage

- Confirm this development-board scope meets the assignment. Sensors, storage and flight-system integration are separate work.
- Follow Raspberry Pi's core-regulator PCB placement, current-return paths and specified inductor orientation. Connecting the right nets alone is insufficient for this regulator.
- Select final passive-component orderable part numbers. BOM notes specify the relevant capacitor dielectric, voltage, effective-capacitance and ESR/ESL requirements; check DC-bias effects before ordering.
- Confirm connector/switch mechanical fit and board constraints during PCB layout. Assigned footprints and their pad numbers have been checked; mechanical integration has not.
- Check LDO heating and total USB current with the intended peripherals. Its 600 mA component rating is not a guaranteed system current budget.
- The 3.3 V headers are outputs. Do not apply an external supply to them while USB powers the board without adding an appropriate power-sharing circuit.

For USB boot mode, hold BOOTSEL, press and release RESET, then release BOOTSEL. Hardware verification comes after assembly.

## References and attribution

Primary electrical references actually consulted:

- Raspberry Pi, *Hardware design with RP2350*, release 3: https://pip-assets.raspberrypi.com/categories/1214-rp2350/documents/RP-008280-DS-2-hardware-design-with-rp2350.pdf
- Raspberry Pi, *RP2350 Datasheet*: https://datasheets.raspberrypi.com/rp2350/rp2350-datasheet.pdf (manufacturer-authored copy also consulted: https://cdn-learn.adafruit.com/assets/assets/000/132/246/original/rp2350-datasheet.pdf).
- Diodes Incorporated, *AP2112*: https://www.diodes.com/assets/Datasheets/AP2112.pdf
- STMicroelectronics, *USBLC6-2*: https://www.st.com/resource/en/datasheet/usblc6-2.pdf

Isaac's supplied RP2354B schematic image was used as a visual reference. This project's drawing was generated independently. His referenced repositories were not retrievable in this session; their contents and the linked videos have not been verified:

- https://github.com/Birb-jpg/rp2354b-fast
- https://github.com/Birb-jpg/stm32logger
- https://github.com/arianna960-droid/RP2354A-DevBoard
- https://www.youtube.com/watch?v=XMoKVHOHa-c
- https://www.youtube.com/@PhilsLab

Symbols and footprint snapshots come from the installed KiCad 10 libraries. See `LICENSES/` for their licence and attribution. Isaac's required review is still pending; this package does not imply his approval.
