# H1 P4 r1: GPIO assignment (ESP32-P4NRW32X + ESP32-C6-MINI-1 radio)

Source of truth for the firmware profile `h1_p4_r1`. Taken from the schematic, not tested on hardware.

| Function | P4 GPIO (pin) | Notes |
| --- | --- | --- |
| HOME | 2 (2) | direct GPIO |
| STICK_EN | 5 (5) | P-MOSFET on the stick supply, low = on |
| AMP_SD | 6 (6) | both amplifiers' SD_MODE |
| I2C SDA / SCL / INT | 7 / 8 / 10 (7, 8, 11) | TCA9555 (16 digital inputs), MAX17048 |
| I2S BCLK / LRCLK / DIN | 11 / 12 / 13 (12, 13, 14) | two MAX98357A (left on 3.3 V SD_MODE, right on a divider) |
| C6 SDIO D0..D3 / CLK / CMD | 14..17 / 18 / 19 (15..18, 19, 20) | ESP-Hosted, 51 kΩ pull-ups; C6 side: CMD 24, CLK 25, D0..D3 26..29 |
| Stick axes LX LY RX RY | 20, 21, 22, 23 (22..25) | ADC1 |
| USB D- / D+ | 24 / 25 (52, 53) | USB Serial/JTAG |
| LCD MOSI / SCK / CS / DC / RST / BL | 28 / 29 / 30 / 31 / 32 / 33 (57, 58, 60, 61, 63, 64) | placeholder SPI header, display not chosen |
| BOOT | 35 (66) | strapping: high = SPI boot; button pulls low for download |
| UART0 TX / RX | 37 / 38 (69, 70) | test pads TP3 / TP4 |
| microSD D0..D3 / CLK / CMD | 39..42 / 43 / 44 (80..83, 84, 86) | SDMMC slot 0 (fixed pins) |
| VBAT_SENSE / HW_ID | 49 / 50 (92, 93) | ADC2; confirm in the P4 TRM that ADC2 works with Wi-Fi on the C6 |
| C6 EN reset | 54 (98) | |
| Unused | 0 1 3 4 9 26 27 34 36 45..48 51..53 | left as no-connect; DSI, CSI and HS USB unused |

C6 flashing: UART0 on pads TP7 (TX) / TP8 (RX), BOOT TP9, EN TP10.
Strapping pins GPIO34..38 carry no other parts. The microSD card-detect line from the S3 board is dropped.
