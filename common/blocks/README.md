# Circuit blocks

Notes on the blocks that are (or will be) reused between boards. They are **documentation, not shared sheets**:
H1's schematic is flat. When a second board needs a block, it is extracted into a KiCad sheet here
(see the architecture note on why). All values below are from H1 rev 1 and **not yet proven on hardware**.

| Block | Parts on H1 | Notes |
| --- | --- | --- |
| USB-C power, data and flashing | TYPE-C-31-M-12, 2× 5.1 kΩ on CC, USBLC6 ESD | D+/D- go straight to the ESP32-S3 native USB (GPIO19/20), no USB-UART chip; flashing works with no battery |
| Charger and power path | BQ24074 | about 1 A charge, up to 1.5 A input, system runs from USB while charging; one red charge LED. Resistor values not yet checked against the datasheet |
| Fuel gauge | MAX17048 on I²C | battery percentage from a model, not from voltage; no power switch on the board, sleep is firmware deep sleep |
| 3V3 rail | TPS63001 buck-boost, 1.5 µH | input VSYS (battery or USB); local capacitance at the ESP32 and at the audio |
| Button input | TCA9555 (I²C, INT) | 16 inputs for the face, shoulder, d-pad, service and stick-press buttons; HOME is a direct GPIO (deep-sleep wake) |
| Hall stick input | PS5 Hall stick footprint, 100 Ω + 100 nF RC per axis | axes on ADC1 only; supply **switched** by a P-MOSFET (AO3401A), see below |
| Switched stick supply | AO3401A + 100 kΩ pull-up + 100 nF | gate low = on; the pull-up keeps the sticks off at boot and in deep sleep, so their current does not eat the sleep budget (a Hall or TMR stick can take mA) |
| Stereo audio | 2× MAX98357A, 2× SMD speaker | right/left chosen by the SD_MODE level: left = SD_MODE from the 3.3 V GPIO through 2.2 kΩ; right = through 220 kΩ (datasheet: R = 94·VDDIO − 100 kΩ, 210 kΩ ideal at 3.3 V). One GPIO low shuts both down |
| Display | 2.8" 320×240 ST7789 module on a 1×14 2.54 mm header; backlight by a P-MOSFET (AO3401A) with PWM | the header and the module height decide the case thickness |
| microSD | push-push holder on its own SPI host, 10 kΩ pull-ups, 100 nF + 10 µF at the slot | card-detect not used |

Each block's pin usage is in the board's pin map (`consoles/<model>/<platform>/docs/`), not here.
