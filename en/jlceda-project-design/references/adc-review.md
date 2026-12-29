# ADC accuracy, supply noise and RF interference

Record the part, board revision, signal span, unit and channel, attenuation, resolution, acquisition window, trigger, scan order, reference source, software version, bandwidth and error limits. Distinguish absolute accuracy, repeatability, missing data and response time. Give a measurement plan when no bench data exists.

For switching ripple, PWM phase or channel transitions, check [sampling timing](sampling.md), actual per-channel rates, each acquisition and silicon errata before interpreting group statistics.

## Triage at a fixed input

| Observation | Controlled test | What to inspect |
| --- | --- | --- |
| Zeros or gaps while the radio runs | Log return codes, timeouts and counts | Check shared pins, arbitration, FIFO overruns and mux changes. Leave failed codes empty. |
| First sample follows the previous channel | Reverse a high/low scan. Increase acquisition time, then try a lower source impedance separately. | Preserve first readings. Check the sampling capacitor, buffer recovery and channel switching. |
| Ripple or slow beats during switching | Vary the sampling frequency or PWM phase while holding the signal constant | Check aliasing of switching harmonics, input filtering and bias hidden by synchronous sampling. |
| Mean changes during TX with little change in spread | Emulate the current waveform with the radio off on the same rail | Compare rail, reference, local ground and preamp output. Then check antenna coupling, cables and rectification. |
| Error scales with input | Repeat with independently verified levels across the range | Check offset, gain, reference drift, clipping and ratiometric behavior. A single zero test cannot validate gain. |

Two cases illustrate why firmware matters. On ESP32-S3, [ESP-IDF oneshot](https://github.com/espressif/esp-idf/blob/8b02bb0caf82d78220da9e776d8fba8aa391f375/docs/en/api-reference/peripherals/adc/adc_oneshot.rst#L127-L164) provides coordination for ADC2 and Wi-Fi. ESP_ERR_TIMEOUT invalidates the reading. Check the target and driver release, then match unit, attenuation, bit width and [calibration](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/adc/adc_calibration.html). Verify input bypass values against bandwidth and settling.

On [Pico W](https://www.raspberrypi.com/documentation/microcontrollers/pico-series.html), VSYS monitoring shares a pin with wireless SPI clock. Check idle bus timing, mutual exclusion, divider ratio and first samples in the [official example](https://github.com/raspberrypi/pico-examples/blob/0d62f75bafc2c8120d3276c3343d1a9195e909e9/adc/read_vsys/power_status/power_status.c#L36-L75). Validate discards and actual reference voltage on each design.

### Two-layer example

On the [Adafruit Feather ESP32-S3, 8 MB without PSRAM](https://github.com/adafruit/Adafruit-Feather-ESP32-S3-PCB/tree/2c95ed51a500d929fd6d8f519b895f0c4daeb982), A0 goes from JP1.12 to U1.22 and A5 from JP1.7 to U1.12. The [Espressif pin table](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html) maps them to GPIO18 / ADC2_CH7 and GPIO8 / ADC1_CH7. Check the ADC unit before investigating radio effects. Each route has one transition. Control for different routing and signal sources before attributing changes to the ADC unit.

## Circuit and PCB

1. Trace both inputs to their physical sensing points. Check Kelvin taps, common mode, bias currents, amplifier swing, clamps, overload recovery and reference ground. Refer gain, offset, INL, drift, quantization, reference and front-end errors to the input. Avoid double counting inclusive specs. Combine independent random terms in quadrature only with supporting evidence.
2. For an ideal unipolar linear ADC one LSB is input span divided by 2^N. At fixed input below clipping a small relative reference change produces an opposite relative code change. In ratiometric circuits verify tracking, bandwidth and delay. Inspect the [reference current loop](https://e2e.ti.com/blogs_/archives/b/precisionhub/posts/sar-adc-pcb-layout-the-reference-path), analog supply bypass and driver stability separately. Internal references may lack an external test point.
3. On two layers check continuous returns and separation from antenna keepouts, SW nodes, gate drive and power returns. On four layers inspect the adjacent reference plane, slots, filter-to-pin routing and ground vias. On six also check broadside coupling, plane edges, antipads and return transitions. Use actual stackup and vendor grounding instructions. Net names alone do not justify ground splits.
4. [ADI AN-671](https://www.analog.com/media/en/technical-documentation/application-notes/an-671.pdf) describes RF rectification in instrumentation amplifiers. Review balanced input filtering, matching and common-mode rejection. Recheck settling and stability after changes. Output filtering cannot remove rectified DC. Averaging helps zero-mean uncorrelated noise. Check systematic bias separately per [ADI AN-2003](https://www.analog.com/en/resources/app-notes/an-2003.html).

## Offline checks

Run [check_adc.py](../scripts/check_adc.py) from the skill directory with Python 3.9+. Examples use synthetic data.

### SAR acquisition

```text
python -B scripts/check_adc.py settle --bits 12 --source-ohm 9000 --switch-ohm 1000 --hold-pf 10 --acquire-us 0.8 --budget-lsb 0.5
```

Use only for a linear Thevenin source, one switch and one hold capacitor. For a divider combine the two resistors in parallel and add series impedance. Use worst-case switch resistance, capacitance and the shortest acquisition interval. Exclude conversion time. The time constant is (Rsource + Rswitch) × Chold. Initial error in LSB is step_fs × 2^N. Required time is max(0, τ × ln(initial error / allocated settling error)). The default --step-fs is 1 for a full-span step. This example requires 0.9011 µs and leaves 1.374 LSB after 0.8 µs. Check device minima separately. Use vendor models or measurements for multipole networks, significant input capacitance, slew limits or unknown internals. [ST AN2834 §4.2.6](https://www.st.com/resource/en/application_note/cd00211314-how-to-optimize-the-adc-accuracy-in-the-stm32-mcus-stmicroelectronics.pdf) · [TI SPRACT6A](https://www.ti.com/lit/an/spract6a/spract6a.pdf)

### Three operating states

Keep DC stimulus, temperature, channel order, rate, bandwidth and settings fixed. Interleave repeated runs of quiet (radio off), load (matched electrical load, radio off) and tx (actual transmission). Record current, timing, reference voltage and uncertainty. Check synchronized [rail captures](rail-review.md) separately. Document load mismatch.

```csv
state,status,code,rail_mv
quiet,OK,2047,3300
quiet,OK,2049,3300
load,OK,2043,3270
load,OK,2045,3270
tx,OK,2039,3270
tx,OK,2041,3270
tx,TIMEOUT,,3260
```

```text
python -B scripts/check_adc.py compare samples.csv --bits 12 --min-samples 2 --expected-code 2048
```

Use UTF-8 CSV with one row per attempt. Omit the entire rail_mv column or provide synchronized mV at the same node on all rows. Only OK accepts an unsigned integer raw code. TIMEOUT and INVALID require an empty code. Set a minimum valid count per group based on the experiment. Two samples here illustrate arithmetic only. Derive optional expected code from the known input and calibration. Report population standard deviation, peak-to-peak spread, mean and bias. Rail summaries include failed attempts. Example group means are 2048, 2044 and 2040 with a spread of one code standard deviation each. TX is four codes below the load control with one timeout. The data cannot establish RF causation, ENOB or absolute accuracy.

Exit 0 means sufficient modeled time or descriptive statistics only. Exit 1 covers short or marginal acquisition, missing load control, endpoint codes, failed reads or small groups. Exit 2 indicates bad input. Both quiet and tx are required.
