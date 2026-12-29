# Debug cable backfeed and boot straps

For a board that stays partly powered, starts only with a probe, resets on opening a serial port or fails to run after programming, record the assembly variant, jumpers, supplies and intended boot mode.

## Work through both power directions

- With the probe on and target off, separate target power, reference input, VBUS and signals. Check UART TX, handshake pins, reset pulls, SWCLK and bidirectional SWDIO. On the [standard SEGGER 20-pin connector](https://kb.segger.com/20-pin_J-Link_Connector), pin 1 is VTref input and pin 19 can supply 5 V. Verify the actual adapter and probe configuration. Keep that output away from 3.3 V rails. Check isolation across USB ground, shields and instruments.
- With target power on and bridge USB removed, trace TX and pull-ups to receiver pins and VIO. Capture before shutdown, discharge and residual levels. Check each valid datasheet region separately.
- With both powered, open and close the port. Compare DTR, RTS, flow control, target enable, straps and ROM logs. Compare full discharge, shortest off time and signals disconnected. Check LED, sensor and level-shifter supplies.
- Trace each driver, series element, receiver, local rail and return. Review voltage, injection per pin and in aggregate, OE defaults and bidirectional turnaround. [TI SZZA036C §4.6.20](https://www.ti.com/lit/an/szza036c/szza036c.pdf#page=42) defines Ioff under specified conditions at VCC = 0 V. Verify floating or partly powered operation separately. A series resistor alone cannot establish compliance.
- Check which regulator terminal falls first. Look up reverse blocking, discharge, EN state and permitted reverse stress per part. See [TI SSZT658](https://www.ti.com/lit/ta/sszt658/sszt658.pdf). Rule out unsafe connections before testing. Change jumpers with power removed, preserve a safe reference and compare VIO and signed path current at equal delays. Avoid deliberately exceeding ratings.

## Two-layer example

Adafruit ESP32 Feather V2 [schematic](https://github.com/adafruit/Adafruit-ESP32-Feather-V2-PCB/blob/cbde2c6658acb3c788616ceb13423b5d36305ef0/Adafruit%20ESP32%20Feather%20V2.sch) and [layout](https://github.com/adafruit/Adafruit-ESP32-Feather-V2-PCB/blob/cbde2c6658acb3c788616ceb13423b5d36305ef0/Adafruit%20ESP32%20Feather%20V2.brd) identify paths for review. Actual backfeed remains unverified.

1. VBUS feeds IC3.7. IC3.5 and 6 share the 3.45V net, separate from U2.5 → X3.3 on 3.3V. Measure both. With battery only check X3.31 TXD0 → IC3.20 RXD. With USB present and U2 off check IC3.21 TXD → X3.30 RXD0. JP1.3 and JP1.2 reach IO7 and IO8 on a separate UART.
2. [CP2102N Rev. 1.5 Tables 3.10 and 5.2](https://www.silabs.com/documents/public/data-sheets/cp2102n-datasheet.pdf#page=15) identify QFN24 pin 5 as VIO. For VIO below 3.3 V the UART stress limits are GND − 0.3 V and VIO + 2.5 V. A hypothetical 3.3 V RXD with zero VIO exceeds the upper limit by 0.8 V. These absolute maxima cannot establish reliable operation. Recheck ESP32 limits independently.
3. JP3.2 EN controls U2.3. JP1.16 !RESET goes to X3.8 EN. R13 is a four-element 10 kΩ array. Pads 1–8 pull up !RESET alongside C4. Pads 2–7 and 3–6 couple RTS and DTR to Q5. Pads 4–5 pull GPIO2 down. Q5 has a MOSFET-N_DUAL library symbol and a DUAL NPN value. Resolve the installed part and pinout before inferring transistor behavior.
4. X3.23 GPIO0 also drives LED1 data. X3.22 GPIO2 enables U1.3 for LED1 and the peripheral connector. Check the unpowered LED input, external pulls and firmware takeover. Check IO12 at JP3.5 against flash voltage selection and eFuses.

[Espressif esptool](https://docs.espressif.com/projects/esptool/en/latest/esp32/advanced-topics/boot-mode-selection.html) uses active-low DTR and RTS. Record physical levels. For a verified cross-coupled dual NPN circuit, low DTR with high RTS pulls GPIO0 low. High DTR with low RTS pulls EN low. Equal levels release both. Check actual RC and pull-up behavior through intermediate states.

[ESP32-PICO-MINI-02 v1.8 Tables 5 and 6](https://documentation.espressif.com/esp32-pico-mini-02_datasheet_en.pdf#page=14) specify GPIO0 high for SPI boot and GPIO0 and GPIO2 low for joint download. Minimum strap setup is 0 ms and hold is 1 ms. [Table 9](https://documentation.espressif.com/esp32-pico-mini-02_datasheet_en.pdf#page=17) separately requires 50 µs supply stabilization and 50 µs reset low time. Verify EN and GPIO thresholds per Table 15 and operating conditions. Recheck other series.

For two layers inspect ground cuts under TX, RX, EN and straps. The example has two vias each on TXD0, RXD0, !RESET and GPIO0. For four check adjacent planes and return paths at transitions. For six overlay switching nodes, gates and island edges against reset and straps. Probe the receiver and both rails. Check high-impedance node loading.

## Synchronized voltage checks

Run [check_debug.py](../scripts/check_debug.py) from the skill directory with Python 3.9+. Supply one signal per UTF-8 CSV, exactly three columns in order, strictly increasing µs and voltages relative to receiver ground. Keep clocks aligned. All examples are synthetic.

### Powered-off receiver

```csv
us,vio_v,pin_v
0,0.10,0.05
10,0.05,3.30
20,0.02,0.01
```

```powershell
python -B scripts/check_debug.py off off.csv --rail-max-v 0.2 --delta-max-v 2.5 --pin-min-v -0.3 --error-v 0.01 --max-gap-us 10
```

Select a post-shutdown interval covered by one set of limits. Check residual rail ceiling, pin floor and the upper pin-to-rail difference separately. Relative margin = allowed difference − (pin_v − vio_v) − twice the single-channel error. The minimum is −0.77 V at 10 µs. Use this model only for a documented VIO plus constant limit. Account for uncertainty when selecting a region. Negative VIO beyond error prompts review. Check fixed limits, other regions, injection current and backfeed sources separately.

### Boot strap window

```csv
us,vio_v,pin_v
0,3.30,0.10
10,3.30,0.12
20,3.30,0.88
30,3.30,0.12
40,3.30,2.90
```

```powershell
python -B scripts/check_debug.py strap boot.csv --early-us 10 --late-us 15 --setup-us 0 --hold-us 15 --skew-us 0 --level low --threshold-v 0.8 --rail-min-v 3.0 --rail-max-v 3.6 --error-v 0.01 --max-gap-us 10
```

Use the last confirmed low and first confirmed high of one clean [reset release](startup.md) on the same timebase. Start at the early bound minus setup and residual skew. End at the late bound plus hold and skew. Include both endpoints. For low use guaranteed VIL maximum, for high use VIH minimum. Bound variable thresholds conservatively. Check every required strap over the same interval. The example covers 10–30 µs and has −0.09 V low margin at 20 µs. Replace this example timing for real hardware.

Exit 0 covers only the measured positive margins. Exit 1 reports FAIL for negative margins or REVIEW for zero margin, inadequate coverage, excessive spacing or uncertain strap boundaries. Without an exact boundary sample, an adjacent outside sample lacking positive margin prompts review. Negative margins take priority. Exit 2 indicates invalid input. Inspect the worst simultaneous samples and verify bandwidth, glitches, actual reset and boot logs independently.
