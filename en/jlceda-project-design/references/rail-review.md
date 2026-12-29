# Load transients and local bypass paths

Use for low-voltage systems. If waveforms are unavailable, report the location, risk and measurement plan.

1. Cross-check the schematic instance, PCB, order code, pins and thermal tab. A library symbol can stand in for a pin-compatible device. Resolve conflicting values before applying specifications. Distinguish module and bare-chip guidance.
2. Trace connectors, cables, fuses, protection, regulators, beads, vias and returns. Budget simultaneous startup, TX, peripheral activation, load release and hot conditions without double counting shared branches. Distinguish required supply capacity from a peak for one mode.
3. For LDOs check recommended input limits and worst-case headroom using the target output, load, temperature and vendor definition. Use stricter requirements for accuracy or rejection as applicable. An already collapsed output must not lower the required input. Verify thermal loss, inrush, effective capacitance and ESR. For bucks evaluate duty cycle, minimum off-time and UVLO. See [TI dropout](https://www.ti.com/lit/ta/ssztac2/ssztac2.pdf) and [TI transient experiments](https://www.ti.com/lit/ug/ssqu006b/ssqu006b.pdf#page=86).
4. Map each bypass capacitor to the actual power and ground pins. Separate regulator stability, bulk and local bypass functions. Review bias, tolerance, temperature, ESR, ESL and frequency range. Compare straight pad distances to actual supply and return paths. Count necks, layers and transitions. Coincident coordinates require a verified plated connection. Identify omissions such as barrel length, pad spreading and parallel copper. Geometry alone cannot determine impedance. See [ADI MT-101](https://www.analog.com/media/en/training-seminars/tutorials/MT-101.pdf).
5. For two layers check for back-side cuts in returns. For four check the adjacent reference and voids. For six inspect actual plane pairs and via antipads. Check solderability, keepouts and returns after changes. The [ADXL345 example](https://www.bilibili.com/opus/332273887088107835) uses extra filtering. Verify domain-specific VS and VDD I/O requirements against [ADI page 29](https://www.analog.com/media/en/technical-documentation/data-sheets/adxl345.pdf#page=29).

## Synchronized measurements

Capture load assertion and release during operation. Measure the regulator input, output and load pin against their respective local grounds using suitable differential probes or verified common grounding. Avoid bridging ground domains through scope clips. Record trigger, bandwidth, sampling, uncertainty, timing skew, EN, reset reason and load current. Follow [startup](startup.md) and [reset timing](electrical-review.md) for ramps.

Run [check_rail.py](../scripts/check_rail.py) from the skill directory. Provide UTF-8 CSV with increasing time in µs and simultaneous voltage samples. Use project limits in place of the synthetic example.

```csv
us,vin_v,out_v,load_v
0,4.95,3.31,3.30
1,4.83,3.20,2.98
2,4.21,3.12,3.04
```

```text
python -B scripts/check_rail.py trace.csv --low 3.0 --high 3.6 --error 0.01 --vin-required 4.3 --max-gap-us 1
```

Use a common absolute error bound in volts covering all channels. Deduct it from each margin. The worst load floor margin is −30 mV at 1 µs, while the worst input margin is −100 mV at 2 µs. Compare simultaneous readings. Output minus load includes ground shifts and dynamics. Exit 0 covers only sampled limits and gaps. Exit 1 flags negative or zero margins or sampling gaps. Exit 2 indicates bad input. A negative guarded margin can indicate insufficient confidence. Check bandwidth, short pulses, output regulation, maximum input, current, temperature and stability independently.

If VIN moves first, check the source, wiring and shared loads. With stable VIN and output dips, inspect regulator dynamics, current limiting and capacitance. With stable output and load dips, inspect routing, contacts, returns and probes. Repeat with one variable changed.

The [ESP32-S3-WROOM-1 tables 6-2 and 6-4](https://documentation.espressif.com/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) specify 3.0–3.6 V operation and at least 0.5 A external supply capacity. The 355 mA TX peak is specific to 3.3 V, 25 °C, 802.11b at 1 Mbps and 20.5 dBm. Check the actual variant.
