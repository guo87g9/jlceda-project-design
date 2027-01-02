# Component sourcing and revision budgets

## Keep the original cap

Recover the user's original price limit and the first design estimate from the conversation, quotes and BOM history. Keep estimates distinct from approvals. Honor the initial working budget even when proposed by the designer. If it conflicts with a user limit, stay within both pending clarification. If unknown, keep comparing candidates and mark affordability unresolved. Never derive the limit from a later, more expensive BOM.

Archive the first baseline with date, source, project, currency, scope, batch quantity, per-set and module limits, and checksum outside the live design. Verify it before each revision. Preserve the original forever. Record any explicit user approval separately with exact wording, date, prior and new limits, scope and applicable versions. Apply reductions immediately. A feature change, silence, permission to proceed or approval of a technical solution does not authorize extra spending. Do not extend one-time exceptions, transfer allowances or change quantities and exclusions to fit.

## Source before committing parts

- At initial selection, every substitution or ECO, final export and procurement, verify actual channel availability, delivery, manufacturer part number, reference designators, package, source URL, date and quote validity. For JLC assembly check the C number, assembly inventory and extra charges separately from retail stock.
- Prefer high-volume, inexpensive standard parts shared across boards. Compare at least two available options when possible. Rank qualified parts by actual batch cost, using documented volume, ample stock, lead time and alternate sources to break ties. Inventory alone cannot establish sales volume. Explain any premium and why cheaper parts fail.
- Combine identical SKUs across boards and repeated channels. Include control and power boards, connectors, harnesses and all agreed costs. Apply spares, MOQ, packaging multiples and the price tier for actual purchases. Include applicable setup, assembly, shipping, tax and sunk costs once. Never treat missing prices as free.
- For shortages, price spikes, single sources or long lead times, seek drop-in replacements first. Verify pinout, polarity, footprint, ratings, temperature, DC bias, saturation, gate drive, safe operating area, compensation, precision and firmware as relevant. Recheck affected circuits and redesign costs. Keep safety margins, protection and locked parts intact.

## Check each revision

Reconcile quantities against designators and DNP choices. Report original cap, currently approved limit, previous and proposed totals, revision and cumulative deltas, headroom, main increases, shortages and savings. Repeat for each sublimit. If over, first find compliant savings. Otherwise preserve the last compliant version, show the minimum feasible cost, overage, cause and tradeoffs, and request explicit approval for the exact new limit. Keep unapproved overruns out of official schematics, ECOs, final BOMs and orders. For existing overruns trace the first breach and offer rollback or substitutions without overwriting the project. Incomplete quotes remain provisional.

## Offline calculation

From the skill root run `python scripts/check_bom_budget.py initial.csv current.csv`. Use one fixed batch cap per initial.csv. Synthetic example below.

```csv
project,currency,scope,units,cap,origin
demo,CNY,assembled,10,100,initial example
```

Aggregate each SKU into one row. Use quantities per set, batch spares, minimum order, pack multiple, available stock and actual unit price. Use ? for unknown stock or price. Fees are batch amounts.

```csv
project,currency,scope,units,kind,sku,per_set,spare,moq,pack,stock,price,source
demo,CNY,assembled,10,part,A,3,1,10,5,40,2.50,sample quote
demo,CNY,assembled,10,fee,assembly,-,-,-,-,-,15,sample quote
```

Buying 35 units costs 102.50 including assembly, exceeding the initial cap by 2.50. Exit 0 means the entered figures fit, 1 indicates excess or review, 2 invalid input. Inspect issues. Incomplete costs give only a lower bound. The tool cannot verify completeness, live quotes or authorization. Recheck any separately documented approved cap and retain both reports. Never edit the original baseline.
