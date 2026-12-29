# JLCEDA / EasyEDA Pro Circuit Design Skill

[简体中文](README.md) · **English** · [Releases](https://github.com/guo87g9/jlceda-project-design/releases) · [MIT](LICENSE)

Use Codex, Claude Code or another local AI assistant to plan a circuit, check a schematic pin by pin, inspect actual copper and return paths on a multilayer PCB, and reconcile manufacturing files. Review exports offline or work with a connected Pro desktop editor.

| Language | Download | Setup | Skill entry |
| --- | --- | --- | --- |
| English | [English ZIP](https://github.com/guo87g9/jlceda-project-design/releases/latest/download/jlceda-project-design-en.zip) | [Getting started](en/jlceda-project-design/START-HERE.md) | [SKILL.md](en/jlceda-project-design/SKILL.md) |
| 简体中文 | [中文版 ZIP](https://github.com/guo87g9/jlceda-project-design/releases/latest/download/jlceda-project-design-zh-CN.zip) | [中文教程](zh-CN/jlceda-project-design/START-HERE.md) | [SKILL.md](zh-CN/jlceda-project-design/SKILL.md) |

## Install

For the [latest main snapshot](https://github.com/guo87g9/jlceda-project-design/archive/refs/heads/main.zip), unzip and select a language folder. The individual ZIPs above track the latest tagged release.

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
