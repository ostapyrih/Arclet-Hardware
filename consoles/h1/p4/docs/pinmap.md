# H1 P4 r1: GPIO assignment (ESP32-P4NRW32X + ESP32-C6-MINI-1 radio)

Source of truth for the firmware profile `h1_p4_r1`. Taken from the schematic, not tested on hardware.

| Function | P4 GPIO (pin) | Notes |
| --- | --- | --- |
| POWER | 2 (2) | button to GND; LP pin, can wake the P4 from deep sleep; held for 6-9 s it resets the board through U13 (TPS3422) |
| STICK_EN | 0 (104) | P-MOSFET on the stick supply, low = on |
| AMP_SD | 5 (5) | both amplifiers' SD_MODE |
| I2C SDA / SCL / INT | 7 / 8 / 4 (7, 8, 4) | TCA9555 (16 digital inputs), MAX17048 |
| I2S BCLK / LRCLK / DIN | 11 / 12 / 13 (12, 13, 14) | two MAX98357A (left on 3.3 V SD_MODE, right on a divider) |
| C6 SDIO D0..D3 / CLK / CMD | 14..17 / 18 / 19 (15..18, 19, 20) | ESP-Hosted, 51 kΩ pull-ups; C6 side: CMD 24, CLK 25, D0..D3 26..29 |
| Stick axes LX LY RX RY | 20, 21, 22, 23 (22..25) | ADC1 |
| USB D- / D+ (Serial/JTAG) | 24 / 25 (52, 53) | through 22 Ω and the USB switch U12, selected while USB_SEL is low |
| USB D- / D+ (High-Speed OTG, 480 Mbit/s) | dedicated pins (49, 50) | through U12, selected while USB_SEL is high |
| USB_SEL | 27 (56) | U12 select: low or floating = Serial/JTAG (flashing, logs), high = High-Speed device |
| LCD MOSI / SCK / CS / DC / RST / BL | 28 / 29 / 30 / 31 / 32 / 33 (57, 58, 60, 61, 63, 64) | placeholder SPI header, display not chosen |
| HOME (net BOOT) | 35 (66) | strapping: high = SPI boot; HOME held during a reset starts the download mode. Not an LP pin, so HOME cannot wake the board from deep sleep |
| download strap | 36 (68) | 10 kΩ to 3.3 V; download boot needs GPIO35 = 0 and GPIO36 = 1 |
| UART0 TX / RX | 37 / 38 (69, 70) | test pads TP3 / TP4 |
| microSD D0..D3 / CLK / CMD | 39..42 / 43 / 44 (80..83, 84, 86) | SDMMC slot 0 (fixed pins) |
| VBAT_SENSE / HW_ID | 49 / 50 (92, 93) | ADC2; the radio is a separate chip, so Wi-Fi does not block it |
| C6 EN | 9 (10) | 10 kΩ to GND: the C6 is off until the P4 drives this high |
| Unused | 1 3 6 10 26 34 45..48 51..54 | left as no-connect; DSI and CSI unused |

Buttons on the TCA9555: P04 = B (right), P05 = A (bottom), P06 = Y (top), P07 = X (left).
Sticks: Joy-Con 2 Hall modules on 5-pin flex connectors J3 and J4 (1 = X, 2 = supply, 3 = GND, 4 = switch, 5 = Y). Each stick
is mounted turned, so its X output feeds LY or RY; axis directions must be set in firmware.

C6 flashing: UART0 on pads TP7 (TX) / TP8 (RX), BOOT TP9, EN TP10.
Strapping pins GPIO34..38 carry no other parts. The microSD card-detect line from the S3 board is dropped.
