# Circuit simulation, transient spacing and offline reports

Use English report titles, conditions, axes, column names, conclusions and open items by default. Retain original nets, pins, part numbers, units and schema fields. Define terms at first use, e.g. switch node (SW), phase margin (PM).

## When to run

Within the approved design scope, run an actual model when requested or needed to decide between designs. On success **generate and open an offline HTML report**. Verify the part, package, netlist revision and operating conditions before choosing applicable vendor models and standards. Record model revision and pin mapping. A file review or skill edit alone is not a request to simulate unrelated work.

1. Choose a suitable vendor SPICE model, behavioral model, state space, small signal or justified equivalent circuit. Document solver, netlist, initial state, time step, stop time, tolerances and exclusions. Check units, reference, bias point, range and convergence. If a model is missing, use a supported approximation only within its stated scope. Never present static calculations, illustrative plots or old results as a fresh SPICE run.
2. Pick relevant steady state, startup, shutdown, load steps, light and full loads, line extremes, tolerances, temperature, faults and protection cases. For converters include ripple, current peaks and valleys, source-referenced positive and negative drive peaks and durations, crossover and stability margins. Compare each case to both operating recommendations and absolute limits. Show violations. Do not open a stale report when solving fails or results are empty.
3. Store model, inputs, raw data, reproduction commands, traces, worst cases, net pairs and positions, recommendations and open items in a separate revision directory. Label comparisons by source. Report the generated path, whether launch was requested and the main conclusions. Use `--no-open` on request or when no desktop is available.

## Transient-aware spacing

- For each pair and operating state use the same reference for ΔV(t) = Va(t) − Vb(t). Record sustained maximum, RMS, positive and negative peaks, repetition, duration and maximum absolute difference. Use aligned samples when possible. Without correlation, label combinations of extrema as conservative. Evaluate floating BST and HO relative to SW and ground separately. Low-current sensing still requires spacing for its potential.
- Estimate commutation loop inductance, nonlinear Coss(V) or Qoss, package, current transition and damping. Use ΔV ≈ L·ΔI/Δt only as a first screen. Sweep edge rates, temperature, clamping, reverse recovery and parasitics when supported, then calibrate against measurements. Do not count a spike twice. `simulate.edge` models incremental series RLC response to a linear current ramp; argument units are ns, A, nH, nF, Ω, ns. It omits body diodes and nonlinear clamps.
- If the project selects a **130% working voltage reserve**, screen with max(1.30 × maximum working difference, known transient envelope, comparable specified impulse peak) + uncovered uncertainty. Revisit the factor when reliable envelopes exist. Evaluate impulses, recurring peaks and RMS against their own criteria. Do not multiply every spacing by 1.3 or infer PCB spacing directly from the breakdown field of air.
- Select current guidance for the application, altitude, pollution degree, material group, coating, frequency, insulation class and fabrication process. Record revision, table, units and applicability. Treat external air clearance, creepage, internal same-layer separation, interlayer dielectric, terminals and exposed assembly openings independently. Combine applicable constraints only for comparable geometry, and include manufacturing tolerance. Evaluate current capacity, heating and noise separately. Do not import voltage bands from another project.
- `simulate.spacing(work_v, peak_v, bands, floors_mm, reserve=1, uncertainty_v=0)` takes nonnegative absolute differences, a list of increasing (voltage ceiling, minimum mm) pairs and applicable minimum gaps. It returns screening voltage and target in mm. Use only for the chosen same-layer conditions. Uncovered voltages and missing criteria remain pending. A provisional target without a peak cannot be marked as passing. Apply expressible rules or local copper setbacks. Repour and measure actual copper; report worst A/B coordinates, measured gap, margin and exceptions. Recompute after layout or parameter changes.

## Solve or render

Resolve [simulate.py](../scripts/simulate.py) and its [template](../assets/simulation.html) relative to the actual skill. The reporter needs only the Python 3.9+ standard library. The solver may have its own dependencies. Run from the project directory, replacing placeholders with actual paths. Choose one command:

```sh
python "<skill>/scripts/simulate.py" --model "model.py" --out "results/rev/report.html" -- conditions.json
python "<skill>/scripts/simulate.py" --input "results/rev/results.json" --out "results/rev/report.html"
```

The first command executes a reviewed, trusted local Python adapter. Its first argument (`sys.argv[1]`) is a fresh output path. Remaining arguments follow it. The adapter solves directly or invokes an installed simulator, checks return status, convergence and completeness, preserves raw output and writes UTF-8 JSON to that path on success. Locate helper functions with `PCB_SIM_LIB`. The second command renders already completed results. Never execute shell commands embedded in JSON.

### Result schema

- Set `status` to `completed` and provide nonempty strings for `title`, `revision`, `model` and `summary`. Completion describes the solve, not design approval.
- `metrics`: arrays of [name, formatted value with units, conditions].
- `charts`: each needs `title`, `xname`, `yname`, strictly increasing numeric `x` and `series` mapping names to equal-length numeric arrays. Optional fields: `log` for a positive logarithmic x axis, `index` for initial cursor position, and `note`. Separate units and identify conditions, estimates and measurements.
- `tables`: each needs `title`, string list `cols`, matching `rows` and optional `note`. Provide at least one nonempty chart or table. `notes` groups have a title and `lines` of text or [source label, vendor URL]. The report supports curve toggles, a cursor, table sorting and filtering, CSV/JSON downloads and printing.
- The reporter requests the system browser after completing the file. Launch failure returns exit code 3; provide the path for manual opening. A launch request is not proof the user saw the report. Do not open on solve failure.
