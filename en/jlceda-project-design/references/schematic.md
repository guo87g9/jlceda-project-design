# Schematic design and review

Before selection or revision follow [sourcing and budget controls](bom-budget.md). Prefer inexpensive high-volume parts in stock. Compare each revision with the original budget, approved limit and previous total. Never raise a limit or implement an overrun without explicit user approval.

For separate control boards or parallel loads follow the [supply and cable checks](multi-output.md).

## Establish intent

For a new design start with a block diagram and power tree. Record direction, levels, power source, return path, protection and behavior when unpowered for every interface. Consult the exact vendor part number, suffix, package and evaluation board. Record the revision, page, figure and applicable conditions. Distinguish typical values, absolute limits, simulator defaults and guaranteed operation.

Build a pin table for critical parts. Check each instance even when it shares a datasheet.

| Reference and unit | Physical pin and name | Expected net or justified NC | Local parts and basis | Symbol to footprint | Readback and status |
| --- | --- | --- | --- | --- | --- |
| U1 | Use package pin table | Intended net | Page, diagram and conditions | Compare numbers or letters | Connected, justified NC or pending |

- Check top versus bottom view, mating orientation, pin 1, polarity, exposed pad, duplicate supplies, hidden pins and pins shared by multiple units. Verify pad count, dimensions, pitch, slots and body drawing. Revisit suffix changes. Create and independently check a missing library part only with sufficient evidence. A package name or 3D model alone cannot establish the pinout.
- Distinguish forbidden connections, reserved pins, optional opens, required pulls and mandatory connections. Never infer NC from unknowns, missing nets or DNP. Record jumpers, zero-ohm options, backfeed paths and startup defaults per variant. Distinguish power flags, mechanical parts, test points, external sourcing and unpopulated items.
- Track manufacturer part number, package, rating, quantity, population method, BOM and PCB inclusion. For JLC assembly verify current C-number, package, stock, required count, source and date. Identify shortages. Recheck pinout, ratings, performance and placement for substitutes.

## Check the relevant blocks

| Block | Before drawing |
| --- | --- |
| Conversion, charging and protection | Input extremes, transients, rail budgets, assumed efficiency, dropout or duty range, startup, shutdown and fault paths. Distinguish peak and continuous loads. Check inductor saturation and heating, losses, DC bias and effective capacitance, ripple, feedback tolerance, limiting and compensation. |
| MCU, SoC and radio | Every supply and ground pin, reset and boot straps, programming, clock and load, multiplexing conflicts, debug and antenna keepouts. Check [straps and backfeed](debug-power.md). |
| Connectors, USB and buses | Verify every contact, direction and return against the actual protocol and role. Trace both reversible orientations per the [USB-C sink guide](usb-c-sink.md). Check parallel pulls, domains, enables, termination and current through protection devices. |
| Sensing and analog | Signal and common-mode range, gain and offset, reference, filter, acquisition time and protection. Trace both inputs to the physical measurement points; identify shared load current. |
| Isolation and multiple domains | Draw boundaries and every crossing. Look for unintended debugger, shield, ground symbol and mounting connections. Identify applicable conditions for insulation, creepage and clearance and flag missing data. |

Record formulas, substitutions, units, tolerance combinations and limitations. Follow [simulation](simulation.md) and open a report after a successful solve. Preserve model sources and pin mapping, operating points, raw waveforms or numerical results, and omitted thermal, parasitic, protection and startup effects. If a model is missing, document calculations and pending evidence. Offer a scoped correction when a critical circuit cannot meet requirements.

## Draw and read back

1. Group by power and signal dependencies. Keep tight loops on one page. Start with power running down and signals left to right. Place principal parts and I/O, then their decoupling, feedback, protection, test points and notes. Label function and direction. Record source, destination, scope and net of cross-sheet ports. Reuse channel layouts and check numbering individually.
2. Confirm origin, units, axes and grid. Read the actual rotated or mirrored body, pin endpoint, exit side and text bounds of each part. Leave space for wiring, long values and title blocks. Move blocks or split pages rather than obscuring references or shrinking the text. Measure again after changes.

3. For supported Source operations, start with one block. Read `eda.sch_SourcePin.getGeometry`, use real endpoints and `side`, and route short orthogonal segments. If empty, inspect page identity, symbol binding and component IDs. Look up `SCH_SourcePrimitiveWire.add` locally. Match endpoints exactly and split a trunk at a T. A line crossing or passing over a pin does not make a joint. Check for duplicate segments, overlap, incorrect nets and merged pins. Do not clear a page to retry.
4. Keep critical supply, reset, bias, feedback and protection routes visually traceable. Use labels for cross-sheet links, block boundaries and crowded buses. Check direction, spelling, case conversion and polarity. Make crossings, branches and true connections distinguishable.
5. Read back the first block's counts, netlist and close-up before expanding in batches. Follow [connection and recovery](first-connect.md) for canvas readiness; run available page and project checks. Compare with independently established intent or an approved earlier revision.

## Preflight one module

[check_wires.py](../scripts/check_wires.py) inspects a small collection of orthogonal segments in one page coordinate system. Populate terminals from measured pin and port coordinates. Include existing related segments along with proposed wires. Use unique IDs and explicit nets. Include adjacent endpoints when joining existing wiring. Do not create fake ports to close dangling lines. Review NC, unknown and unrelated pins separately. Do not combine canvas and Source coordinates.

This example splits a trunk at `[40,20]`. Replace coordinates with actual readbacks.

```json
{
  "terminals": [
    {"id":"J1.1","net":"VCC","at":[10,20]},
    {"id":"U1.3","net":"VCC","at":[70,20]},
    {"id":"C1.1","net":"VCC","at":[40,50]}
  ],
  "wires": [
    {"id":"main","net":"VCC","points":[[10,20],[40,20],[70,20]]},
    {"id":"tap","net":"VCC","points":[[40,20],[40,50]]}
  ]
}
```

From the skill folder, using the actual plan path:

```sh
python -B scripts/check_wires.py plan.json
```

Exit 0 means no listed geometry error, 1 indicates a conflict, and 2 means invalid input. `#1` is the first segment. Check coverage and endpoints for `MISSING_ENDPOINT` and `DANGLING_END`. Split lines for `UNSPLIT_T` and `TERMINAL_ON_SPAN`. Investigate net conflicts, overlap or duplicate writes for `NET_CONFLICT` and `OVERLAP`.

Review `crossings_without_junction` and `separate_groups_by_net` even on exit 0. Interior crossings do not join. Separated groups may be linked by a valid label or port. Pairwise comparisons are best run by block. This helper does not check bodies, text, NC intent, label scope or objects outside the input. It cannot establish editor success. For actual crystal circuits read [crystal layout](crystal.md).

## Three independent reviews

- **Intent:** [compare exports](exports.md) against the pin table. Investigate missing, extra, reassigned, split, merged, single-pin and blank nets. Compare anonymous nets by full membership before interpreting names. Check global labels, sheet ports, shields and single-point joins.
- **Hardware:** trace each critical load pin back through source, protection, switches and returns. Compare connectors on both mating and PCB faces. Verify polarity and physical pins of diodes, LEDs, capacitors, batteries and transistors. Separate measured evidence from inference.
- **Readability:** inspect current full sheets and magnified details or PDF. Look for obscured pins, labels, ports, junctions and clipped borders even after clean DRC. Flag missing visual review. Confirm the saved revision before ECO.

Methods: [schematic review](https://github.com/easyeda/easyeda-schematic-review-skill/blob/e025efc9dae1bd7018b4184426a0ee234ba2f811/SKILL.md), [footprint evidence](https://github.com/easyeda/easyeda-eprj3-skill/blob/93c2598e19ca433f833a32ad727aaaf3543c37ac/docs/footprint-evidence.md), [layout](https://github.com/jackwang988/jlceda-pcb-ai-workflow/blob/4d7068f242749087e3c1ace6b6d3469946756026/references/schematic-layout.md) and [datasheets](https://github.com/aklofas/kicad-happy/blob/6b9767e19979cdef91631573753b1547efdbeab9/skills/datasheets/SKILL.md). Set parameters from actual project sources.
