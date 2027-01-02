---
name: jlceda-project-design
description: BGA fanout, differential routing and automatic module drafting. Low-cost sourcing, stock checks and BOM budget control. Review three-output supplies, board-to-board cables, USB-C sinks, inrush, reset, debug backfeed and boot straps. Diagnose ADC acquisition, PWM sampling, aliasing, first readings after switching channels, supply noise, LDO headroom and RF interference. Design and review schematics, PCBs and manufacturing exports in JLCEDA or EasyEDA Pro using lceda-pro or easyeda-pro. Use for first connection, project revisions, ECOs, footprint changes, power routing, ground planes, clearance, solder reinforcement, silkscreen, circuit simulation, or offline netlist, BOM, placement and Gerber review.
metadata:
  short-description: EasyEDA Pro and JLCEDA schematic design, PCB layout and review
---

# JLCEDA and EasyEDA Pro circuit design

**Ask in rounds before new designs.** Wait for each answer. Write a [full project-specific prompt and separate budget](references/design-brief.md) with module constraints, sources, tests, original cap, previous cost, new total, delta and unknowns. Obtain explicit approval before design. Preserve existing decisions for read-only work and in-scope continuations.

For automatic schematic generation and arrangement, PCB placement and routing, BGA escape or differential pairs, follow [module drafts](references/draft.md). Use [case studies](references/cases.md) for review and [revision checks](references/relayout.md) after drawing edits. Treat all generated geometry as proposals.

Before selection or revision follow [sourcing and budget controls](references/bom-budget.md). Prefer inexpensive high-volume parts in stock. Compare each revision with the original budget, approved limit and previous total. Never raise a limit or implement an overrun without explicit user approval.

For installation, migration or setup, read [Start here](START-HERE.md). Resolve all references and tools relative to this file. Keep design files and reports in the project workspace. Use English for discussions, tables, chart labels and reports unless the user requests another language. Preserve exact part numbers, reference designators, net names, command names and units.

Identify the deliverable before selecting a workflow. File review does not require opening the editor. A review is read-only. For requested design work, after scope confirmation, carry out the design, save and read it back.

| Task | Read when relevant |
| --- | --- |
| New board or first revision request | [Requirements and approval](references/intake-and-prompts.md). Ask in rounds, show the complete design prompt, wait for confirmation. |
| Installation, first connection, interrupted work or resuming a project | [Connection and recovery](references/first-connect.md). Preserve existing sessions. |
| [Three-output supplies and harnesses](references/multi-output.md) | Check all eight load combinations and verify cable contacts separately from mounting pads. [check_supply.py](scripts/check_supply.py) |
| [Debug backfeed and boot straps](references/debug-power.md) | Check receiver pin stress when unpowered and strap margins across reset release. [check_debug.py](scripts/check_debug.py) |
| [Hot-plug and reset](references/startup.md) | Check inrush, limiting and supply stability before reset release. [check_startup.py](scripts/check_startup.py) |
| [USB-C sinks and charging](references/usb-c-sink.md) | Trace reversible contacts, charger branches and shared current and voltage budgets. [check_limits.py](scripts/check_limits.py) |
| Buck ripple, PWM triggers, aliasing or first readings after channel changes | Use [sampling timing](references/sampling.md) and [check_sampling.py](scripts/check_sampling.py) to check per-channel foldback, acquisition windows, phase changes and predecessor-dependent shifts. |
| ADC acquisition, supply noise or RF interference | Use the [ADC guide](references/adc-review.md) and [check_adc.py](scripts/check_adc.py) to separate timing, invalid reads, DC shifts and noise. |
| Supply droop, decoupling and LDO headroom | [Supply review](references/rail-review.md) and [check_rail.py](scripts/check_rail.py) for simultaneous waveforms. |
| Placement alternatives, EMC, heat, insulation or skew | [Board review](references/board-review.md) and [board_review.py](scripts/board_review.py) for supplied measurements and paths. |
| Logic, pull-ups and minimum rules | [Electrical review](references/electrical-review.md) and [check_limits.py](scripts/check_limits.py) for worst-case margins. |
| Schematic, part change, symbol or pin review | [Schematic design](references/schematic.md). Preflight a batch of Source wires with [check_wires.py](scripts/check_wires.py) when Python is available. |
| ECO, routing, copper, spacing or fabrication review | [PCB design](references/pcb.md). Plan power and return paths first. |
| Outlines, markings or finished board preview | [Silkscreen](references/pcb.md#silkscreen-and-assembly). Keep outlines and polarity. Hide printed designators by default; retain them in assembly records. |
| Copper necks, current sharing or manual reinforcement | [High current paths](references/pcb.md#high-current-paths-and-manual-reinforcement). Improve the bare PCB before considering solder or wire. |
| Actual crystal, oscillator or clock review | [Crystal layout](references/crystal.md). Look up the selected devices and stackup only when needed. |
| Transients, stability, sweeps or dynamic spacing | [Simulation and reports](references/simulation.md). Generate and open the offline report after solving. |
| Netlist, BOM, placement or physical pad reconciliation | [Offline checks](references/exports.md) and [check_exports.py](scripts/check_exports.py). |
| Existing project conventions | Use the current brief, supplied rules and actual project. Resolve conflicts before making affected changes. |

## Starting point

**New design.** Gather requirements in stages. Show the assistant-written prompt and obtain explicit approval before design, simulation or edits. Reuse decisions for confirmed continuations. Defer part-specific research until a real part or interface is involved. Record assumptions, limits and missing inputs. Use current vendor references, standards and calculations. Record links, versions, licenses and rationale for any open-source design consulted. Verify critical parameters with the vendor. Use a writable directory chosen for this project.

**Revision.** Read the last receipt and inspect the actual project. Identify the baseline, allowed changes, protected objects and expected differences. Make a recoverable backup. Change only what is needed. For footprint changes preserve logical part identity, value, population flags, designator and pin nets unless explicitly changing one. Do not replace entire pages, clear unrelated routing or create a second project of the same name to repair a local defect.

**Read-only review.** Identify input versions and coverage. Prioritize by impact. For each finding include page or layer, reference and pin, net or coordinates, observation, criterion and source, consequence, and smallest correction. Distinguish confirmed defects, uncertainties and suggestions. For a board-wide review state the total scope and any omissions.

## Working in the editor

1. Follow [connection and recovery](references/first-connect.md) to locate the correct executable. Check `doctor`, the [official AI guide](https://prodocs.lceda.cn/public/docs/cli-for-ai.html), and the installed `--help` and `doc api`. Check the version, endpoint and result channel. Confirm global mode changes separately. Follow the client's per-action permission prompts.
2. Confirm session, project path and UUID, board and page IDs. Only for a new project, verify support for the sequence empty editor → `dmt_Project.createProject` → `dmt_Project.openProject`. Reuse an existing board such as Board1. Use supported interfaces and avoid editing synchronized `.eprj3` internals directly.
3. Write in small functional batches. Check exit code, complete JSON, nested results, warnings and object changes. Distinguish project tree, tab, canvas and persisted files. Inspect partial effects before retrying a timeout. Continue independent work when one stage is blocked.
4. Confirm schematic, footprints and nets before previewing the ECO. Apply and reconcile differences, then lay out and route. Record schematic and PCB DRC, unrouted connections, copper connectivity, visual review and electrical calculations separately. Do not hide errors, relax rules, delete nets or assign NC in bulk to obtain zero violations.
5. Use a separate revision directory for requested deliverables. Inspect file sizes, contents, layers, units, footprints, designators and archive membership. Clearly label review-only work and unverified limits. Verify live supplier, stock, pricing, fabrication or discount claims with the selected provider when needed. Design work does not authorize orders or uploads.
6. Record project, revision, changes, evidence, coverage and outstanding work. For interruptions record the original goal, last confirmed write and what to read before resuming. Confirm save results and release only unneeded sessions created for this task. Recheck the session list.
