# JLCEDA / EasyEDA Pro Circuit Design Skill

[简体中文](README.md) · **English** · [Releases](https://github.com/Namouhu/jlceda-project-design/releases) · [MIT](LICENSE)

**Start with an LED or audit an existing board.**

[Get current source and examples](https://github.com/Namouhu/jlceda-project-design/archive/refs/heads/main.zip) · [First circuit](en/jlceda-project-design/references/draft.md) · [Five case studies](en/jlceda-project-design/references/cases.md) · [Install](en/jlceda-project-design/START-HERE.md)

## Ask first, then design

**Requirements in rounds → full prompt written by the assistant → itemized budget → explicit approval → design**

Start with your use case. The assistant asks about worst-case loads, quantity, cost ceiling, interfaces, construction, verification and scope in small rounds. Review the [full worked prompt and budget](en/jlceda-project-design/references/design-brief.md) before edits. The example estimates 125 CNY for five sets under a 150 CNY cap, with 25 CNY remaining. Estimates are illustrative. Unknown prices stay open and scope approval never increases the cap.

## Capability guide

| Area | Supported work |
|---|---|
| [Schematics](en/jlceda-project-design/references/schematic.md) | Architecture, pin mapping, module drafts, wiring checks, net and assembly differences, ECO |
| [PCB](en/jlceda-project-design/references/board-review.md) | Stack selection, placement, path costs, BGA escape, differential drafts, clearance, copper losses and thermal estimates |
| [Power](en/jlceda-project-design/references/multi-output.md) | Eight three-output combinations, harnesses, startup, inrush, rail margins, high-current paths and Kelvin sensing |
| [ADC](en/jlceda-project-design/references/sampling.md) | Settling, channel switching, PWM windows, aliasing, reference noise and RF comparisons |
| [Embedded](en/jlceda-project-design/references/debug-power.md) | Reset, straps, GPIO, I²C pull-ups, clocks, USB-C, programming and reverse power |
| [Cost](en/jlceda-project-design/references/bom-budget.md) | Inventory evidence, sourcing, pin-compatible alternatives, quantity tiers and revision budget checks |
| [Delivery](en/jlceda-project-design/references/exports.md) | Simulation reports, placement and BOM checks, Gerber review, backup, recovery and measured retests |

Operators perform assembly and bench measurements. Use the results for fault isolation, controlled revisions and repeatable regression checks.

![BB90 power and signal boards](docs/power-1.png)

## First run

Open en/jlceda-project-design in a terminal with Python 3.9+. No editor needed.

~~~sh
python -B scripts/test_draft.py
python -B scripts/draft.py examples/schematic.json
~~~

Expect OK and then six terminals and three wires. Review J1 supply, R1 current limit and D1 polarity. Use [these examples](en/jlceda-project-design/references/draft.md) to generate and arrange a schematic, place parts, route around obstacles, escape BGA pads and draft differential tracks. These are module candidates only.

## Design sequence

1. Agree on input, load, size, quantity and budget.
2. Map power, control, protection and sensing.
3. Confirm datasheets, stock, substitutes and total batch cost.
4. Check the editor connection, project identity and backup.
5. Generate one module, check pin nets and electrical limits.
6. Preview ECO and reconcile the footprints.
7. Choose the stack, fix connectors and place power loops and decoupling.
8. Route sensitive paths and repour copper.
9. Verify DRC, unrouted nets and actual connectivity.
10. Reconcile Gerber, BOM and placement exports.
11. Record safe bring-up, thermal and waveform measurements before revising.

## Board gallery

All 20 layer images are native JLCEDA Pro 4.1.148 canvas captures in physical stack order, viewed from above. Click to enlarge. Colors follow editor settings. Verify manufacturing exports independently.

### 3D assembly previews

WS63 | Buck200W RevD
:---:|:---:
<a href="docs/ws63-3d.png"><img src="docs/ws63-3d.png" width="215" alt="WS63 3D"></a> | <a href="docs/buck-3d.png"><img src="docs/buck-3d.png" width="425" alt="Buck200W RevD 3D"></a>

Existing 3D previews, with the Buck editor capture cropped to the board area. Verify clearances and performance independently.

### BB90 three-output supply · six-layer power board

253 component records. Trace shared input paths and all eight output combinations.

L1 TOP | L2 IN1 | L3 IN2
:---: | :---: | :---:
<a href="docs/power-1.png"><img src="docs/power-1.png" width="300" alt="power L1 TOP"></a> | <a href="docs/power-2.png"><img src="docs/power-2.png" width="300" alt="power L2 IN1"></a> | <a href="docs/power-3.png"><img src="docs/power-3.png" width="300" alt="power L3 IN2"></a>

L4 IN3 | L5 IN4 | L6 BOTTOM
:---: | :---: | :---:
<a href="docs/power-4.png"><img src="docs/power-4.png" width="300" alt="power L4 IN3"></a> | <a href="docs/power-5.png"><img src="docs/power-5.png" width="300" alt="power L5 IN4"></a> | <a href="docs/power-6.png"><img src="docs/power-6.png" width="300" alt="power L6 BOTTOM"></a>

### BB90 · two-layer signal board

80 component records. Check connectors, decoupling and ADC return.

L1 TOP | L2 BOTTOM
:---: | :---:
<a href="docs/signal-1.png"><img src="docs/signal-1.png" width="400" alt="signal L1 TOP"></a> | <a href="docs/signal-2.png"><img src="docs/signal-2.png" width="400" alt="signal L2 BOTTOM"></a>

### WS63 · two layers

48 component records. Review antenna keepouts, USB and supply paths.

L1 TOP | L2 BOTTOM
:---: | :---:
<a href="docs/ws63-1.png"><img src="docs/ws63-1.png" width="180" alt="ws63 L1 TOP"></a> | <a href="docs/ws63-2.png"><img src="docs/ws63-2.png" width="180" alt="ws63 L2 BOTTOM"></a>

### BLDC drive · four layers

34 component records. Inspect the DC bus, switching loops and sensing.

L1 TOP | L2 IN1
:---: | :---:
<a href="docs/bldc-1.png"><img src="docs/bldc-1.png" width="360" alt="bldc L1 TOP"></a> | <a href="docs/bldc-2.png"><img src="docs/bldc-2.png" width="360" alt="bldc L2 IN1"></a>

L3 IN2 | L4 BOTTOM
:---: | :---:
<a href="docs/bldc-3.png"><img src="docs/bldc-3.png" width="360" alt="bldc L3 IN2"></a> | <a href="docs/bldc-4.png"><img src="docs/bldc-4.png" width="360" alt="bldc L4 BOTTOM"></a>

### Buck200W · revision history

[Review notes](en/jlceda-project-design/references/cases.md) from RevD path and drill checks to K20 current limiting and cost review.

<img src="docs/buck-1.png" width="260" alt="Buck200W RevD">

<details><summary>Show all six layers</summary>

L1 TOP | L2 IN1 | L3 IN2
:---: | :---: | :---:
<a href="docs/buck-1.png"><img src="docs/buck-1.png" width="250" alt="buck L1 TOP"></a> | <a href="docs/buck-2.png"><img src="docs/buck-2.png" width="250" alt="buck L2 IN1"></a> | <a href="docs/buck-3.png"><img src="docs/buck-3.png" width="250" alt="buck L3 IN2"></a>

L4 IN3 | L5 IN4 | L6 BOTTOM
:---: | :---: | :---:
<a href="docs/buck-4.png"><img src="docs/buck-4.png" width="250" alt="buck L4 IN3"></a> | <a href="docs/buck-5.png"><img src="docs/buck-5.png" width="250" alt="buck L5 IN4"></a> | <a href="docs/buck-6.png"><img src="docs/buck-6.png" width="250" alt="buck L6 BOTTOM"></a>


</details>

## Installation and tools

Download one language package below or use main for the full gallery and development files.

| Language | Download | Setup | Skill entry |
| --- | --- | --- | --- |
| English | [English ZIP](https://github.com/Namouhu/jlceda-project-design/releases/latest/download/jlceda-project-design-en.zip) | [Getting started](en/jlceda-project-design/START-HERE.md) | [SKILL.md](en/jlceda-project-design/SKILL.md) |
| 简体中文 | [中文版 ZIP](https://github.com/Namouhu/jlceda-project-design/releases/latest/download/jlceda-project-design-zh-CN.zip) | [中文教程](zh-CN/jlceda-project-design/START-HERE.md) | [SKILL.md](zh-CN/jlceda-project-design/SKILL.md) |

## Install

For the [latest main snapshot](https://github.com/Namouhu/jlceda-project-design/archive/refs/heads/main.zip), unzip and select a language folder. The individual ZIPs above track the latest tagged release.

Choose one edition. Unzip the package and open the `jlceda-project-design` directory containing `SKILL.md`. If you cloned this repository, use `en/jlceda-project-design` or `zh-CN/jlceda-project-design`. Both editions share the same skill ID.

| Client | Install with Python 3.9+ | Invoke in a new conversation |
| --- | --- | --- |
| Codex | `python scripts/install.py codex` | `$jlceda-project-design` |
| Claude Code | `python scripts/install.py claude` | `/jlceda-project-design` |

Use `py -3` on Windows or `python3` on macOS/Linux if needed. Add `--dry-run` to inspect the destination. The installer stops if the skill already exists. See [manual installation and offline self-checks](en/jlceda-project-design/START-HERE.md).

## Try a read-only review

> Use $jlceda-project-design to inspect my six-layer buck converter. Follow the input protection, switch, inductor, output and return paths. Distinguish capacitor branches from the main load path. Report each bottleneck by layer, net, coordinates and measured clearance.

| Task | Workflow |
| --- | --- |
| [New design or revision](en/jlceda-project-design/references/intake-and-prompts.md) | Clarify requirements in rounds and present the design brief for approval. |
| [Schematics](en/jlceda-project-design/references/schematic.md) | Map design intent and vendor pin tables to symbols, footprints and nets. |
| [PCB and fabrication](en/jlceda-project-design/references/pcb.md) | Plan reference planes and short loops. Inspect parallel copper, vias, Kelvin sensing, solder windows and markings. |
| [Three-output supplies and harnesses](en/jlceda-project-design/references/multi-output.md) | Check all eight load combinations and verify cable contacts separately from mounting pads. |
| [Debug backfeed and boot straps](en/jlceda-project-design/references/debug-power.md) | Check receiver pin stress when unpowered and strap margins across reset release. |
| [Hot-plug and reset](en/jlceda-project-design/references/startup.md) | Check inrush, limiting and supply stability before reset release. |
| [USB-C sinks and charging](en/jlceda-project-design/references/usb-c-sink.md) | Trace reversible contacts, charger branches and shared current and voltage budgets. |
| [PWM sampling](en/jlceda-project-design/references/sampling.md) | Screen ripple aliases, trigger windows, phase changes and first readings by preceding channel. |
| [ADC and RF interference](en/jlceda-project-design/references/adc-review.md) | Screen acquisition time and compare quiet, matched-load and TX readings with separate timeout counts. |
| [Supply waveforms](en/jlceda-project-design/references/rail-review.md) | Locate the worst input and load margins in simultaneous rail captures. |
| [Electrical limits](en/jlceda-project-design/references/electrical-review.md) and [board review](en/jlceda-project-design/references/board-review.md) | Check logic, I²C pull-ups, minimum dimensions, candidate paths, resistive loss and differential skew. |
| [Crystals](en/jlceda-project-design/references/crystal.md) | Check guard grounds, stitching, keepouts and length for the selected devices and layer count. |
| [Circuit simulation](en/jlceda-project-design/references/simulation.md) | Connect a project solver or load completed results, screen spacing by net-pair voltage and open an offline HTML report. |
| [Export reconciliation](en/jlceda-project-design/references/exports.md) | Compare netlists, physical pad counts, BOMs and pick-and-place data. |

## Requirements and scope

The bundled tools use the Python standard library. Native editing requires [a Pro desktop client and working CLI](en/jlceda-project-design/references/first-connect.md). Supply the project's design files, models and solver. The report generator needs real results. Offline checks and DRC do not establish thermal performance, insulation or loop stability.

This community skill is released under the [MIT License](LICENSE). References are linked in the guides. When reporting an issue, include the client version, sanitized input, expected outcome and observed behavior.
