# Buck ripple, PWM trigger timing and multiplexed ADC scans

For a beat note, phase-dependent offset, channel memory or a shift during transmission, draw a timeline. Record the part and silicon revision, PWM mode and measured edges, ADC clock, trigger source and polarity, rank order, acquisition and conversion times, DMA mapping, missed events and control updates. Preserve the raw data and identify unknowns. Also see [ADC settling and RF controls](adc-review.md) and [supply waveforms](rail-review.md).

## Reconstruct timing from firmware

| Source | What to verify |
| --- | --- |
| [TI C2000Ware ePWM bursts](https://github.com/TexasInstruments/c2000ware-core-sdk/blob/699b8c6aa190cf7430a36bdcf7f5b1ea2e928063/driverlib/f280015x/examples/adc/adc_ex11_burst_mode_epwm.c#L10-L16) and [configuration](https://github.com/TexasInstruments/c2000ware-core-sdk/blob/699b8c6aa190cf7430a36bdcf7f5b1ea2e928063/driverlib/f280015x/examples/adc/adc_ex11_burst_mode_epwm.syscfg#L20-L42) | A0 and A1 occur in every burst. The third position rotates among A2, A3 and A4. Check the result registers and round-robin pointer. Each rotating channel sees one third of the trigger rate if all events are accepted. |
| [STM32G4 synchronous buck setup](https://github.com/STMicroelectronics/STM32CubeG4/blob/2a7a2117dfa11a6ba4baceadceb085e6a1c8752e/Projects/B-G474E-DPOW1/Examples_MIX/HRTIM/HRTIM_Buck_Sync_Rect/Src/main.c#L280-L302) and [runtime updates](https://github.com/STMicroelectronics/STM32CubeG4/blob/2a7a2117dfa11a6ba4baceadceb085e6a1c8752e/Projects/B-G474E-DPOW1/Examples_MIX/HRTIM/HRTIM_Buck_Sync_Rect/Src/stm32g4xx_it.c#L214-L229) | HRTIM Timer C CMP2 triggers injected CH2 then CH4 on ADC1. The ISR updates CMP2 to half of CMP1. Inspect initialization, first load and preload transfer separately. Add the preceding conversion time before locating the second acquisition. |
| [STM32F103 buck by Yuri Matsumoto Santos et al.](https://github.com/YuriMatsumotoSantos/conversor-buck-controle-digital/blob/bbab3a1bbe6ac5d0987d71caec8133c7f9cf76b4/Core/Src/main.c#L295-L308) and [callback](https://github.com/YuriMatsumotoSantos/conversor-buck-controle-digital/blob/bbab3a1bbe6ac5d0987d71caec8133c7f9cf76b4/Core/Src/main.c#L369-L380) | Center-aligned TIM3 emits update TRGO. The DMA callback filters by counter direction. Count up/down events, completed conversions and control updates separately. Check ISR latency before reading direction. Software filtering leaves earlier hardware conversions intact. |

These projects inform the review method. The independent [check_sampling.py](../scripts/check_sampling.py) uses Python 3.9+ and includes no third-party firmware. All examples are synthetic. Frequencies, times and code budgets accept nonnegative decimals or fractions, e.g. `100/17` ns for a 170 MHz tick. Comparisons use exact fractions, JSON displays approximations. Exit 0 means no review flag in this screen, 1 requests review and 2 signals invalid input. No result certifies hardware.

## 1. Find where ripple appears

```text
python -B scripts/check_sampling.py alias --tone-hz 500000 --sample-hz 49900 --band-hz 1500 --harmonics 3
```

Use the actual **uniform** rate fs of one channel. If sampled once every K uniform events, pass the event rate with `--stride K`. Divide only once. If hardware converts at every event and software reads every Kth value, examine the full-rate stream first, then filtering and downsampling. Check each stage before and after decimation, including filter rejection. For missing samples, nonuniform timing, spread spectrum or pulse skipping, inspect timestamps and measured spectra.

For harmonic h, set r = (h × tone) mod fs. The observed frequency is min(r, fs − r). The example gives 1, 2 and 3 kHz with one component in the 0 to 1.5 kHz band. At 50 kS/s all three map to DC and may cause phase-dependent bias. Measure actual amplitudes. The tool distinguishes baseband, aliases, DC and Nyquist. Any tone in the inclusive band triggers review. [ADI on foldback and antialiasing](https://www.analog.com/en/resources/analog-dialogue/articles/ac-and-dc-data-acquisition-signal-chains-made-easy.html)

At fixed DC input and load, vary monitoring rate and phase separately. Inspect spectral lines, mean and spread. Prefer a separate monitor for closed-loop supplies. Recheck stability and protection timing before changing control rate. Verify analog filtering and drive settling. Averaging alone cannot separate an in-band alias from a real signal.

## 2. Check every acquisition against switching edges

```text
python -B scripts/check_sampling.py window --period-ns 10000 --tick-ns 50 --edge-ns 0 0 --edge-ns 4000 6000 --rank-ns 100 500 --rank-ns 900 500 --before-ns 100 --after-ns 300 --jitter-ns 50 --phase-ns 2800
```

- Use the full switching period T and a realizable time grid tick dividing T. Use one time origin. Repeat `--edge-ns` for each earliest/latest edge pair, repeating a fixed instant twice. This example covers edge-aligned PWM at 40% through 60% duty. Split spans crossing zero. Include both moving edges in center-aligned mode.
- From measured gate, SW and amplifier waveforms, budget worst-case time before and after edges including dead time, propagation variation, ringing and recovery. Avoid double counting. Apply conservative common bounds across edges. For low-side sensing, also exclude times when shunt current is unobservable, for example by treating the entire interval as another edge span. [TI on sensing time](https://www.ti.com/document-viewer/lit/html/SBOA587/GUID-915C0393-540E-4DBA-B00B-2A6B52D87277)
- Give each `--rank-ns` its cumulative trigger-to-acquisition delay d and acquisition length a. Include synchronization, prior acquisitions, conversions and gaps in d. Use a two-sided worst-case jitter bound J. RMS jitter alone is insufficient. For phase p the entire interval [p+d−J, p+d+a+J] must clear every repeated exclusion, including endpoints. A GPIO toggled in an ISR measures response latency. [Microchip timing demo](https://github.com/microchip-pic-avr-examples/dspic33ck-power-pwm-adc-trigger/tree/f7ff118e067451ed3dda74bbddfd66b41a3bd65f)
- The tool reports inclusive tick ranges and one candidate maximizing worst-case clearance. Here ticks 6–48 and 126–168 work in the model. A candidate is 1.35 µs with 1.10 µs margin. At the supplied 2.80 µs phase, rank 2 spans 3.65–4.25 µs and intersects the 3.90–6.30 µs exclusion. `conflicts` uses one-based input order. Translate elapsed ticks to the actual timer and count direction.
- `NO_WINDOW` means no fixed phase on this grid under the constraints. Consider tracking duty and recalculating per operating point. Check synchronous shadow loads, minimum pulse widths, fault recovery and transient cycles. Independently check minimum settling, sequencer throughput, reference integrity throughout conversion, controller execution and PWM deadlines. The model only covers periodic exclusions and the given acquisition intervals.

## 3. Check the shortest interval during a phase change

```text
python -B scripts/check_sampling.py cadence --period-ns 5000 --phases-ns 880 3380 --ready-ns 2600 --jitter-ns 40
```

Assume one trigger per period and any transition between listed phases. Supply one phase for fixed timing. The minimum interval bound is T − latest phase + earliest phase − twice the per-trigger jitter bound. Set `--ready-ns` to the worst time from trigger to acceptance of another trigger, including synchronization, the sequence and rearming. Avoid counting jitter twice. Moving from 3380 to 880 ns leaves a nominal 2500 ns gap, a worst-case bound of 2420 ns and a −180 ns margin. Zero margin requires review. A nonpositive gap bound cannot guarantee order. For restricted transitions calculate each allowed directed pair separately. For multiple events per cycle, queues or preemption build a schedule. Check for a shared monitoring and control ADC and count triggers, completions, losses and software reads separately.

**Vendor example.** With a 170 MHz clock, the G4 [Timer C settings](https://github.com/STMicroelectronics/STM32CubeG4/blob/2a7a2117dfa11a6ba4baceadceb085e6a1c8752e/Projects/B-G474E-DPOW1/Examples_MIX/HRTIM/HRTIM_Buck_Sync_Rect/Src/main.c#L389-L403), [period constant](https://github.com/STMicroelectronics/STM32CubeG4/blob/2a7a2117dfa11a6ba4baceadceb085e6a1c8752e/Projects/B-G474E-DPOW1/Examples_MIX/HRTIM/HRTIM_Buck_Sync_Rect/Inc/main.h#L67) and [RM0440 table 231](https://www.st.com/resource/en/reference_manual/dm00355726.pdf#page=889) give 21760 ÷ (170 MHz × 32) = 4 µs. At a synchronous ADC clock of 42.5 MHz after division by four, the [first acquisition](https://github.com/STMicroelectronics/STM32CubeG4/blob/2a7a2117dfa11a6ba4baceadceb085e6a1c8752e/Projects/B-G474E-DPOW1/Examples_MIX/HRTIM/HRTIM_Buck_Sync_Rect/Src/main.c#L249-L302) alone takes 247.5 clocks, about 5.82 µs. Even before conversion and rank 2, a fresh sequence every PWM cycle is infeasible under these assumptions. Check actual clocks, busy-trigger behavior and completion timestamps before estimating missing sequences.

**Choose both phases together.** For T = 5000 ns and a 10 ns tick, fix one edge at zero and split the other into 1200–2500 and 2500–3800 ns spans. Avoid 100 ns before and 250 ns after each edge. Use delays of 50 and 520 ns, 320 ns acquisitions and a 40 ns jitter bound. Separate `window` calls give tick ranges 275–401 and 25–151. Their individual optima of 3380 and 880 ns produce the negative margin above. For each of the 127 × 127 pairs, take the minimum of both edge clearances and the `cadence` margin. Maximize that minimum. One solution is 3100 and 1160 ns, with 360 ns clearance in each range and 380 ns ready-time margin. Verify observable shunt current, update timing and closed-loop stability separately.

## 4. Detect cancellation of first-reading errors

Hold target M at fixed DC. Alternate high and low predecessors H and L. Sample the predecessor on the same ADC before each run of consecutive M readings. Save every M attempt in order to UTF-8 `scan.csv`. Use separate files if the following channel, timing, phase or source impedance changes. Each run ID is unique and indices start at 1.

```csv
run,previous,channel,index,status,code
1,H,M,1,OK,2054
1,H,M,2,OK,2047
1,H,M,3,OK,2049
2,L,M,1,OK,2042
2,L,M,2,OK,2048
2,L,M,3,OK,2048
3,H,M,1,OK,2052
3,H,M,2,OK,2048
3,H,M,3,OK,2048
4,L,M,1,OK,2044
4,L,M,2,OK,2047
4,L,M,3,OK,2049
```

```text
python -B scripts/check_sampling.py scan scan.csv --bits 12 --samples 3 --min-runs 2 --limit-codes 3 --tail-pp-codes 2
```

Subtract the later mean from the first code per run. The reference starts at index 2 by default. Set `--tail-from` to start later and retain at least two reference readings. Group by predecessor and target. Report usable counts, mean, population standard deviation and the run with greatest absolute difference. Group means are +5 and −5 codes here. Pooling would hide the discrepancy. Any individual absolute delta reaching the limit triggers review. Choose budgets and sample counts for the application. Two runs only illustrate the math.

OK requires an unsigned raw code. Leave codes empty for TIMEOUT and INVALID. Exclude and count entire runs with failures, endpoint codes or excessive reference peak-to-peak spread, in that order. Missing, duplicate, out-of-order indices and out-of-range codes are input errors. Preserve the CSV and never promote a retry to first reading. A stable reference can still be biased. Repeat against a precision input, reducing impedance and extending acquisition separately. [ADI on multiplexed settling](https://www.analog.com/en/resources/analog-dialogue/articles/demystifying-data-acquisition-systems.html)

**Check silicon errata before choosing a reading.** For STM32G474, [ES0430 Rev 9, tables 2–3 and §§2.7.8–9](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=17) lists the channel-switch disturbance for revision Z only. Its scan workaround retains the first of each same-channel pair. A separate issue on Z, Y and X after more than 1 ms since calibration or the prior conversion calls for keeping the second of two consecutive conversions. Check the applicable revision and investigate overlapping conditions separately. Keep two-reading erratum trials separate from the three-or-more-reading statistical screen.

## 5. Trace findings back to the board

Follow Kelvin taps or divider through RC and buffer to ADC. List references, pins, rank order and timing budgets. Locate SW, gates, RF feed, antenna keepout, reference and test pads. On two layers trace return detours. On four inspect adjacent planes and layer changes. On six also check broadside overlap, antipads and island edges. Inspect the VREF-to-VSSA bypass loop, filter damping and recovery after current pulses. Check resonance before adding series inductance. [ST AN5346](https://www.st.com/resource/en/application_note/dm00625282.pdf)

At each fixed phase compare quiet, matched load and actual TX. Sweep phase within each state and record valid fraction, mean, spread, VREF and local rail waveforms. Separate real current ripple from measurement error. For residual TX-only shifts, investigate resource contention, rectification and coupling. Report layers, nets, conditions, evidence and remaining measurements.
