# Three-output supplies with separate power and control boards

Map energy flow and control dependencies for a low-voltage DC system. Mark always-on, switched and externally driven nodes. Specify voltage range, loaded operating points, current regulation, voltage drop and thermal constraints separately. Run [check_supply.py](../scripts/check_supply.py) from the skill folder with Python 3.9+. Examples use synthetic data.

## Startup and simultaneous loads

Trace input protection, reverse-polarity devices, connectors and return to each converter. Include threshold and divider tolerances, temperature and leakage. Use rising UVLO for cold start and falling UVLO for running. An input inside the hysteresis band can sustain operation yet prevent restart. Identify bias rails that remain energized when switched off.

Separate source and harness capacity, common protection, branch average input limit, cycle-by-cycle inductor current, output constant current and thermal derating. Check shunt location and units. Divide differential threshold by shunt resistance only when the device model supports it. Check earliest limiting and maximum stress separately. See [TPS2663](https://www.ti.com/lit/ds/symlink/tps2663.pdf) and [LM5176-Q1](https://www.ti.com/lit/ds/symlink/lm5176-q1.pdf). Never bypass a shunt to raise output.

Repeat the budget at both adjustment endpoints, buck/boost crossover and low-voltage heavy load. Recheck both endpoints after trimming. Review constant current, regulation range, dropout, loop stability, magnetics and heating separately.

Run `python -B scripts/check_supply.py budget rails.json`.

```json
{"source":"Synthetic, common input after losses","vin_min_v":20,"start_max_v":19,"stop_max_v":17,
 "common_a":1.4,"overhead_a":0.08,
 "rails":[
   {"id":"ADJ","out_v":12,"load_a":1.5,"efficiency":0.9,"input_a":1.2,"output_a":2},
   {"id":"B","out_v":5,"load_a":1,"efficiency":0.9,"input_a":0.5,"output_a":1.5},
   {"id":"C","out_v":3.3,"load_a":0.6,"efficiency":0.9,"input_a":0.3,"output_a":1}
 ]}
```

Use a common lower input bound after hot losses. Only model parallel branches sharing that input. Account for cascaded stages separately without double counting intermediate power. Refer the worst rising and falling thresholds to this same node. Zero is valid only for an absent threshold. Keep unknowns pending. Use guaranteed common capacity and include always-on electronics, display, standby and reserve in overhead exactly once. Each branch specifies output voltage, load current, minimum efficiency greater than zero and at most one, usable input current and allowable output current.

Check all eight combinations including all-off. Branch current demand is output power divided by the product of minimum input voltage and efficiency. Available branch input is the smaller of branch capacity and the remaining common budget after other loads. Here the adjustable branch alone requires 1.08 A including overhead. All three require about 1.468 A, a shortfall of about 68 mA. Revisit voltage assumptions under overload. Verify [startup](startup.md), sequencing and simultaneous load changes separately. With insufficient startup voltage the adjustment range remains unproven.

## Connector map

Run `python -B scripts/check_supply.py harness cable.json power.enet panel.enet`. Supply separate logical pin exports or two `ref,pin,net` CSV files. Derive the expected map independently from connector drawings, mating views and cable continuity.

```json
{"source":"Synthetic mating-face map","connectors":[
  {"a":"J1","b":"P1","contacts":[["1","3","AUX"],["2","2","GND"],["3","1","GND"]],
   "mounts_a":{"4":"GND"},"mounts_b":{"4":"GND"}}
]}
```

Each entry gives pin A, pin B and expected common net. Use string identifiers and map crossed cables explicitly. Count repeated power and ground contacts separately. The example has three conductors, two nets and two mounting pads across both ends. Verify mounting pads without counting them as wires. The tool reports extra, missing or mismatched pins on listed connectors. Verify connector inventory separately. Document any approved alias mapping before comparing. Review NCs, shields and branched cables separately. With power removed test every conductor and check adjacent shorts.

Both modes return 0 for checked items passing, 1 for failures or zero worst budget margin and 2 for invalid input. Calculations use exact fractions with decimal output. Physical orientation, current capacity and hardware safety require independent evidence.

## Routing and reopening

1. Trace positive and return [copper paths](board-review.md), switching loops, pad escapes, parallel layers and vias. Route Kelvin leads from both shunt terminals. Check polarity, common mode, copper drop and thermal drift per [INA226 layout guidance](https://www.ti.com/lit/ds/symlink/ina226.pdf#page=31). Treat added solder as supplementary. Inspect mask openings against same-net and foreign copper. Separate hole overlap from annular-ring proximity. Preserve both pad associations when one via meets two surfaces, then count once per board and via ID for fabrication. Verify [fill and cap process](https://www.jlc.com/portal/factoryVisitDetails/38630), mask and stencil.
2. On a two-layer controller inspect local bypass and reverse-side return per supply pin. For a specified feed-through trace, verify connectivity first, then exclude the capacitor supply-pad footprint in an in-memory copper model and retest reachability from every source. Include arcs, pours, vias and geometric tolerance. Verify capacitor ground separately. On planes evaluate loop geometry, adjacent references and ground vias independently. On four layers keep sense and inter-board clocks off splits. On six trace internal ground, power islands and antipads before declaring an open.
3. Back up both boards. Check parent project, board, pages, timestamps and export hashes. Reopen an isolated copy. Verify electrical wires, logical pins and cross-page ports separately from graphic lines. Reconcile [netlists, BOM and placement](exports.md) per board. Distinguish logical pins, physical pads and purchased units. Retain separate native DRC, ratline, fabrication copper and static parser results. Resolve suspected pad/via classification by object identity and net while preserving original diagnostics. Recheck any discrepancy despite older passing reports.
4. Verify display suffix, FPC contact face, pin one, rail domains, straps and backlight branches. Dry-fit with power removed, checking bends, latch travel, insulation, stack height, knobs and screwdriver access. Verify [debug reference pins](debug-power.md).

## First article and firmware

Start with output requests cleared after reset or fault recovery. Distinguish the software request, hardware permission, measured output and display. Exercise all combinations and transitions. Simulate stale readings, bus loss, reverse current, interlock timeout, residual voltage and held controls. Verify independent hardware protection. Separate host tests, register simulation and actual programmed hardware results.

Check polarity and shorts unpowered. With a suitable current-limited source verify standby and auxiliary rails before individual unloaded channels, controlled loads, simultaneous operation and discharge. Stop for abnormal heating or persistent current limiting. Measure zero, gain, sign and remote drop at the terminals with independent instruments. Record before/after values, range, load, temperature and uncertainty. Display resolution alone cannot establish accuracy.
