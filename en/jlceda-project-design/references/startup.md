# Hot-plug, soft start and MCU reset

For low-voltage embedded boards confirm the [input power path](usb-c-sink.md) and [probe setup](rail-review.md). When reviewing files alone, identify the nodes, risks and measurements that would resolve the open questions.

## Separate the events

| Event | Check |
| --- | --- |
| Cold USB insertion or connection with battery fitted | Trace the receptacle, protection, forward-conducting paths, switch input and parallel charging. Record residual voltages. Upstream capacitors can charge with the downstream load disabled. Check contact bounce, cable inductance, overshoot and source limiting. |
| Enable with VIN stable | Verify default EN state and supply. Compare switch output slope, branch current and common input current. Account for downstream load, charging and bypass paths. Check UVLO, thermal shutdown, retry and timeout. |
| Attach a load with the switch already on | Turn-on slew control may no longer apply. Check local limiting, response, peak and fault energy per [TI SLVAEZ1](https://www.ti.com/document-viewer/lit/html/SLVAEZ1/GUID-6BC85618-FF42-46EC-9036-4D57AA69ABAD.html). |
| Rapid replug or source change | Trace body diodes, probes, pull-ups, battery and I/O. Check QOD operation and possible contention with another source. Measure remaining charge, reset pulse and restart at the shortest off interval. |

[TI TPS22918 Rev. C Fig. 22](https://www.ti.com/lit/ds/symlink/tps22918.pdf#page=11) defines tR from 10% to 90% of output and tON between the control and output midpoints. CT sets slew and QOD controls discharge. Check output-to-input backfeed and the USB input capacitance allowance. A continuous current rating does not specify current limiting.

[TI TPS2553 Rev. G §8](https://www.ti.com/lit/ds/symlink/tps2553.pdf#page=14) distinguishes constant-current and -1 latch-off behavior. Check deglitch time, reset conditions, resistor tolerance, peak overshoot, energy and repeated thermal stress. Short limiting events may escape FAULT reporting.

## Direct-path inrush

Run `python -B scripts/check_limits.py inrush.json`. All examples are synthetic.

```json
[
  {"kind":"inrush","id":"SW1-rise","source":"Synthetic case, 10% to 90% of 5 V",
   "cap_max_uf":47,"from_mv":500,"to_mv":4500,"rise_min_us":400,
   "load_ma":80,"parallel_ma":60,"upstream_ma":700,"branch_ma":650,
   "ilim_min_ma":520,"ilim_max_ma":680}
]
```

- Use one monotonically charging capacitor group on one side of a direct switch. Bound effective capacitance over bias, tolerance and temperature. Segment a nonlinear ramp or integrate charge. Use a lower capacitance bound for hold-up. [TI SLVA670A](https://www.ti.com/lit/an/slva670a/slva670a.pdf#page=2) relates instantaneous current to local slope.
- Use actual endpoints in mV and the shortest defensible duration of that same segment in µs. For a 10–90% interval use only that voltage change. Count initial charge once. If precharge exceeds the start point, redefine the segment. Check ends of the ramp and slowest startup separately.
- Charge in nC equals µF times the voltage change in mV. Divide by µs for average charging mA. Add simultaneous branch load, then parallel current for the upstream total. Include switch consumption at the correct node. Model converter boundaries, power management and significant input storage separately.
- Use guaranteed upstream and branch budgets. For sustained constant-current limiting, supply both limit bounds. Compare minimum limiting current to startup demand and maximum limiting current to each path's capacity, allowing for parallel loads upstream. Omit both if unknown and report the unchecked limit. Evaluate foldback, retry and latch-off against time curves.
- Here 188000 nC gives 470 mA average charging, 550 mA branch and 610 mA total. Minimum limit margin is −30 mA. At maximum limit, upstream and branch margins are −40 and −30 mA. A 440 mA charging budget gives a break-even time of about 427.27 µs. The tool returns null for a nonpositive budget. Slowing the ramp cannot fix an excessive upper limit.
- `peak_checked=false` always. Measure input current and check the applicable compliance window and charge limits. For USB 2.0 see [USB-IF USBET20](https://www.usb.org/document-library/usbet20) and the appropriate test procedure.

## One active-low reset release

Use [check_startup.py](../scripts/check_startup.py) with a synchronized UTF-8 CSV. Record strictly increasing time in µs, load supply and reset at the receiver in V. Optional context columns are `vbus_v,vin_v,out_v,en_v,pg_v,iin_ma`. Use separate analyses with a common reset edge for multiple required rails. Retain the full record across retries.

```csv
us,load_v,reset_n_v,vbus_v,pg_v
0,0.2,0,4.9,0
20,3.2,0,4.9,0
40,3.3,0,4.9,3.2
60,2.9,0,4.5,0
80,3.2,0,4.9,3.2
100,3.3,0,4.9,3.2
120,3.3,0,4.9,3.2
140,3.3,3.2,4.9,3.2
160,3.3,3.2,4.9,3.2
180,3.3,3.2,4.9,3.2
```

```powershell
python -B scripts/check_startup.py startup.csv --low 3 --high 3.6 --vil 0.4 --vih 2 --error 0.01 --setup-us 50 --time-error-us 2 --max-gap-us 20 --post-us 30
```

Use confirmed operating limits and an error bound covering both probes. Guard both sides of the rail window. Confirm low only when the reading plus error is at most VIL and high only when it minus error reaches VIH. Recheck supply-dependent thresholds. Review manually if fixed conservative values cannot be established.

Find the last confirmed low preceding the first confirmed high. Count continuous stable time up to that low, deduct interval uncertainty and the setup requirement. A dip at 60 µs restarts the example at 80 µs. The margin is 120 − 80 − 2 − 50 = −12 µs. The first confirmed high at 140 µs cannot establish the earliest release time.

Check maximum sample gap and post-release coverage after uncertainty. Missing edges, sparse capture, an ambiguous excursion returning low, a falling reset or inadequate coverage require review. Negative setup or post-release rail margins take priority. Inspect the first issue and worst sample. Check low pulse width, narrow glitches and [boot strap timing](debug-power.md) independently. Both tools use Python 3.9+ standard library code. Exit 0 covers the supplied checks, 1 means FAIL or REVIEW and 2 indicates invalid input.

## Identify the reset source

Follow input → switch → regulator and PG → supervisor SENSE and MR → receiver reset → firmware logs. Verify open-drain pull-ups and powered-off behavior. Compare [MIC24066 §4.5.5](https://ww1.microchip.com/downloads/aemDocuments/documents/APID/ProductDocuments/DataSheets/MIC24066-Family-Data-Sheet-DS20006730.pdf#page=24) with the [PG demonstration at 10:11](https://www.bilibili.com/video/BV1fiKS6pEWf/?t=611). PG alone cannot prove the voltage at the MCU.

For the [supervisor example at 04:10](https://www.bilibili.com/video/BV15DMn6MEKd/?t=250), [TI TPS386596 Rev. A pp. 6 and 11](https://www.ti.com/lit/ds/symlink/tps386596.pdf#page=6) gives 30/50/70 ms minimum/typical/maximum under stated conditions. Check VDD, all rising thresholds, hysteresis and MR. Use the minimum for early release and maximum for late startup. Deduct any lead over actual rail stability. Measure the receiver crossing separately.

On the [Feather RP2040 rev B](usb-c-sink.md), D4 can charge 10 µF C1 on VHI. C20 is on VBAT. C4, C5 and C9–C16 total a nominal 21.7 µF downstream of U2. Keep these groups separate. R3 pulls U2.3 EN to VHI and R1 pulls IC1.26 RUN to +3V3. Check both 10 kΩ paths, headers, buttons and debugger.

[RP2040 §2.12](https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf#page=163) monitors DVDD for brownout. Inspect pins 45, 23 and 50 on the 1.2V net, VREG_VIN pin 44 restart conditions, BOD settings and response. HAD_POR can represent power-on or brownout. Compare HAD_RUN, watchdog and boot logs.

On two layers trace charging and ground constrictions shared with reset. On four verify reference continuity, return vias and remote sensing at the load. On six overlay antipads, islands and switching nodes against EN, PG and RESET. Include local ground test points.
