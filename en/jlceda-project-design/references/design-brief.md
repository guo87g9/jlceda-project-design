# Ask in rounds, then show the full design brief and cost table

Start from supplied answers. Ask one to three decisions per round, with three concrete options, a recommendation and space for a custom response. Wait for the answer and adapt the next questions. Skip decisions already settled.

1. Establish use, supply limits, simultaneous loads, environment, hazards and success criteria.
2. Agree on quantities, boards per set, batch ceiling, currency, assembly, tax, freight, harnesses and available tools.
3. Resolve interfaces, precision, timing, mechanical constraints, locked parts, soldering and board process.
4. Confirm deliverables, test points, instruments, acceptance limits and the stopping point.

Write the entire prompt using actual answers. Expand each block separately. Include sources, assumptions, corners, rationale, risks, unresolved items, how to resolve them and which actions must wait. Specify allowed changes, backup, revision and evidence. For power include load combinations, transients, protection, losses and feedback. For mixed signal include error allocation, acquisition, trigger windows, filtering and return paths. For MCU and radio include programming, boot, power domains and TX peaks. For high speed include stackup, impedance basis, skew and references. Omit irrelevant topics. After changes show the full revised brief, differences and cost table again. Approval of scope never raises the budget.

## Worked example for five two-channel acquisition boards

Teaching assumptions only. Design a common-ground 0–2.5 V dual-input bench board operating at 10–35 °C. Deliver a schematic proposal, pin map, BOM and error budget. Stop before layout or ordering. No mains or unknown ground potentials.

Supply is 5 V ±5%, up to 150 mA. For a 3.3 V linear stage check approximately 0.293 W at 5.25 V and full current plus quiescent loss. Verify dropout at 4.75 V and junction temperature using the actual thermal path. Provide input, rail and ground test points.

AIN1 and AIN2 see sources up to 1 kΩ. Sample each at 1 kS/s over 0–100 Hz. A 12-bit converter with a 3.3 V reference has an ideal step near 0.806 mV. Allocate reference, gain, offset, noise, drift, settling and quantization against ±10 mV calibrated DC error. Check hold capacitance before choosing RC components and buffering.

Reserve SWD, reset and a 3.3 V UART at 115200 8N1. At 1000 six-byte frames per second allow 60 kbit/s. Check clock tolerance, buffering, boot straps and unpowered injection. List actual pin assignments once the MCU is verified.

Assess 50 × 35 mm, two layers, 0603 passives and hand assembly. Keep analog inputs away from clock and serial lines. Check connector overhang before locking placement. Select available parts with dated quotes and qualified substitutes. Verify the first channel against the datasheet before duplicating it. Compare the saved export with the intended pin map and report unresolved checks.

After prototype approval use current limiting, test 0, 1.25 and 2.5 V on each channel, log the source accuracy and 1000 samples per point. Toggle the other channel to identify first-sample effects. Compare calibrated means against ±10 mV and separately report ripple, temperature and dropped frames. Confirm connector direction and programmer availability. Defer final pinout and BOM pending component verification.

## Separate cost table

Illustrative CNY estimates for five boards. No live quotes.

| Item | Batch quantity | Unit | Batch |
|---|---:|---:|---:|
| MCU | 5 | 8 | 40 |
| Supply and protection | 5 | 3 | 15 |
| Input channels | 10 | 2 | 20 |
| Connectors and passives | 5 | 4 | 20 |
| Bare boards | 5 | 4 | 20 |
| Freight | 1 | 10 | 10 |
| Total | | | 125 |

Original and current cap 150, first revision, 25 per set, 25 remaining. User assembly, instruments and programmer excluded. Real estimates require itemized references, multipliers, minimum buys, tier prices, stock, dated sources, separate unknowns, previous total and delta. Never count missing prices as zero. Keep the original cap and record explicit approvals separately. Ask for approval of the exact prompt, budget scope and milestone before design.
