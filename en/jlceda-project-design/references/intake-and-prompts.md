# Requirements and design approval

Before selection or revision follow [sourcing and budget controls](bom-budget.md). Prefer inexpensive high-volume parts in stock. Compare each revision with the original budget, approved limit and previous total. Never raise a limit or implement an overrun without explicit user approval.

Apply this workflow to a new design or a new revision brief. Read the material the user already supplied. Retain agreed answers. A continuation within scope, a read-only review or a parts check does not restart intake.

## Ask in rounds and show the prompt

Ask a small number of questions that can change the design. Use each reply to choose the next round. Keep known answers visible instead of asking for them again.

1. **Purpose and range:** application, inputs and outputs, extreme operating conditions, acceptance criteria and expected deliverables.
2. **Design choices:** parts, interfaces, mechanical limits, layers and copper weights, returns, insulation, environment, budget and locked objects. Follow up on models, input sources and acceptance methods as needed. If the brief is complete, confirm the relevant trade-offs.
3. **Write the complete prompt yourself.** Show the user a concrete brief using their answers. Clearly mark unresolved points. A template:

> Work on [project, revision, directory] to deliver [goal and scope]. Design for [voltage, current, power, frequency, startup, transients and temperature]. Use [parts, interfaces, mechanics, stackup and processes]. Preserve [originals, protected items and backups]. Allow changes only to [scope]. For power, reference planes, routing and pairwise spacing use [requirements and evidence]. For [actual special parts or interfaces], follow [selected sources or research pending selection]. Run [models, corners and criteria] and open the local report. Review [netlist, return paths, clearance, poured copper, DRC, unrouted nets and file formats]. Unresolved or excluded: [list]. Stop after [authorized milestone].

4. Ask whether the prompt is approved or needs changes. **Wait for explicit approval before design, simulation, creating a project, PCB edits or producing fabrication files.** Before approval, limit work to understanding requirements and necessary read-only research. Revise and show the prompt again if needed. Silence, elapsed time and permission to run a command are not design approval. Record the approved version and scope. Confirm material changes to scope or safety limits when they arise.

## When to research a component

- **Absent:** determine actual use from the requirements, schematic, BOM and assembly variant. Omit unused features. An internal clock alone does not justify external crystal routing constraints.
- **Planned but unselected:** collect only requirements that affect selection. Mark parameter limits for later review. Do not ask the user to search vendor manuals for you.
- **Selected or under review:** before the first calculation or edit that depends on it, check the exact part, package, operating mode and stackup against vendor manuals, errata and reference layouts. Record version, page, conditions and conclusion in project records. Revisit affected requirements after changes. Label uncertainty; examples are not hard limits.

## Conversation examples

"I’ll first clarify what the board needs to do. I’ll write the design prompt for you to review, then carry out the agreed calculations, schematic and PCB work."

Use concise choices where helpful. Allow custom input without duplicating an existing free-text field. For example:

> Where will the sensor board get power? This determines the input connector, regulator and protection.
>
> 1. A regulated rail from the host
> 2. USB power
> 3. A battery
> 4. Another source

If the host supplies power, follow up only with missing voltage, current budget or connection details. Do not ask for a complete questionnaire or pick a topology on the user's behalf.

## Select relevant constraints

| Confirm | Use it to decide |
| --- | --- |
| Purpose, success criteria and scope | Concept, schematic, layout, assembly or prototype review and acceptance evidence |
| Electrical ranges, transients, durations, protection and faults | Simultaneous full load and worst component stress |
| Interface speeds, sensors, display, touch and firmware roles | Pin assignments, startup states, protocols, power domains and debugging |
| Outline, height, layers, copper weights, connectors and enclosure | Mechanical datums, routing and heat paths |
| Environment, safety category, insulation, allowable rise, cooling and measurement setup | Applicable standards and limits of verification |
| Cost, quantity, assembly process, sourcing and shortages | Procurement and population variants |
| Markings and manual reinforcement | Default to resistor and capacitor outlines without printed references, preserving polarity, functional labels and assembly references. For high current boards, specify bare board requirements and whether solder or insulated wire is allowed, on which face and at what height. |
| Finish, panelization, impedance, promotion terms and output files | Current manufacturer constraints, hard limits versus preferences |

## Milestones and resumption

Summarize agreements, assumptions, evidence, unknowns and impact. Note topology, trade-offs, sourcing date, calculations, model margins, placement priorities, project name and output directory. Identify missing information that blocks the next step. If a stage decision remains, offer choices such as moving to schematic, revising components or simulating a critical corner. Continue through already approved stages without asking again.

Keep checkpoints outside synchronized project directories. Include time, project and document IDs, operation, receipt location, process and business results, warnings, key values, output files and sizes, and next action. Record creation UUID and path, schematic connectivity and DRC, ECO expectations and differences, PCB stackup, pours, traces, vias and unrouted count, then final files and sessions. On failure record the last confirmed state.

## First use in eight steps

1. Install a compatible official desktop client and follow [first connection](first-connect.md).
2. Choose a writable project directory and grant access only to intended locations.
3. Describe the board and give a project name.
4. Answer follow-ups and explicitly approve the assistant's prompt.
5. Review the client's per-operation prompts.
6. The editor may already be open. Identify its session before using native APIs.
7. Retain the project directory name and path. Avoid manual edits to synchronized files.
8. To resume, ask to inspect the last receipt and current state first to avoid duplicate writes.
