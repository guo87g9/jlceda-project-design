# Electrical limits and layout evidence

For separate control boards or parallel loads follow the [supply and cable checks](multi-output.md).

Define the revision, assembly variant, operating states and scope. Record the physical pin or net pair, required limit with source and page, worst case, observed value, margin and disposition. Report coverage, exceptions and the worst location. Unknown inputs stay open.

## Schematic and interface review

1. Trace drivers, receivers, pull-ups, power domains and returns through startup, reset, operation, power loss and external supply. Evaluate each direction and load. Check contention, backfeed, injection currents, per-port current and unpowered input tolerance. Separate recommended operation from absolute maxima.
2. For push-pull logic use guaranteed levels at the applicable supply, temperature and load. Subtract the allocated noise and ground-shift budget from VOHmin − VIHmin and VILmax − VOLmax. Inspect timing and transients separately.
3. For passive I²C pull-ups on a single supply segment, check SDA and SCL separately. Combine parallel resistors with tolerance and include board, cable, device and probe capacitance. Use the weakest guaranteed sink and available current for the minimum resistance. Use the maximum bus capacitance and permitted 30–70% rise time for the upper limit. Check leakage, thresholds and edges separately. Handle buffers, accelerators and translators with their own models.
4. Inspect overview and detailed views. Trace cross-sheet labels and repeated channels to physical pins. Check scope, junctions and readability. Run [pin comparisons](exports.md) before and after cosmetic work. Match intended functional edits against observed changes, then read the PCB independently after ECO.
5. For resets or transmit bursts follow the [rail guide](rail-review.md). For analog drift consult [ADC diagnostics](adc-review.md).

Check [USB-C sinks](usb-c-sink.md), [inrush and reset](startup.md) and [debug backfeed](debug-power.md) for the relevant supply states.

### ESP32-S3 reset

Trace EN or CHIP_PU pull-up, capacitor, button, programming transistors and USB serial states. Observe the supply at the module and EN against the same local ground through slow startup, rapid cycling and radio load steps. Restart the stability interval after each new dip. Record residual voltage, thresholds, probe uncertainty and traces.

Check the [Espressif timing table](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html) for the target. Allow at least 50 µs of stable supply before release and at least 50 µs below the specified low threshold for an intentional reset. Subtract timing uncertainty before comparing. A 10 kΩ and 1 µF network has a 10 ms time constant. Actual threshold timing still requires verification. Consider a supervisor with hysteresis and delay if the ramp or residual charge compromises reset. Keep EN short and clear of switching nodes. Inspect ground cuts and return paths on the actual stackup.

## PCB rules and layout

Check which global, class, pair, regional and local rules actually apply at fanouts, pads, via clearances and edges. Record unknown priority. Match fabrication minima to the order. For lower bounds compare the effective rule with the stricter fabrication and design limits, then measure the post-pour geometry against all three. Evaluate impedance, delay, two-sided tolerances and insulation separately.

Overlay reference copper, parts and routes. Inspect bypass loops, return transitions, plane gaps and stubs. Compare both switch states on synchronous bucks to find the high di/dt loop. Inspect capacitor-to-switch paths, necks and vias. Mark parallel runs and overlaps of SW with feedback or sensing. Follow the specific regulator guide for compensation, grounding and heat paths. Refill and retest adjacent nets after edits. Keep native checks and geometry, logical nets, physical continuity and outstanding bench checks distinct.

## Offline example

Run `python -B scripts/check_limits.py limits.json` from the skill directory. Use one unique ID per object and condition, with actual evidence in source. Logic thresholds use volts. Sample values below are synthetic.

```json
[
  {"kind":"logic","id":"U1.3 to U2.5","source":"A","voh_min":2.9,"vih_min":2.3,"vil_max":0.8,"vol_max":0.4,"budget_v":0.1},
  {"kind":"i2c","id":"SDA","source":"B","vpu_max":3.6,"vol_max":0.4,"iol_ma":3,"tr_ns":300,"cb_pf":100,"rp_min_ohm":2090,"rp_max_ohm":2310},
  {"kind":"minimum","id":"L1 A/B","source":"C","fab_mm":0.1,"design_mm":0.2,"rule_mm":0.15,"measured_mm":0.24}
]
```

Expect PASS, PASS and FAIL. The geometry clears the design minimum, but the active rule falls short by 0.05 mm. Exit 0 indicates positive margins, 1 flags negative or zero margins, 2 indicates invalid inputs. The tool does not inspect editor settings or verify coverage.

Sources include TI [logic](https://www.ti.com/lit/an/szza036c/szza036c.pdf), [I²C](https://www.ti.com/lit/an/slva689a/slva689a.pdf) and [buck layout](https://www.ti.com/lit/ds/snvsa03e/snvsa03e.pdf). The [CLI guide](https://github.com/easyeda/easyeda-cli-skill), [PCBA reviews](https://github.com/Keitark/pcba-design-skills) and [JLCEDA workflow](https://github.com/jackwang988/jlceda-pcb-ai-workflow) inform process only.
