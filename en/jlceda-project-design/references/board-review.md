# Board review and candidate routing

Run `python -B scripts/board_review.py review.json` from the skill directory. Keep original units, revision and evidence. Exit 0 covers positive margins or a candidate, 1 flags failures, zero margins, unknowns or no path, 2 indicates invalid inputs. Samples are synthetic.

```json
[
 {"kind":"route","id":"C1","source":"A","starts":{"left":0,"right":1},"end":"U1.1","via_cost_mm":2,"edges":[["left","U1.1",1,0,true,false],["left","via",1,1,true,true],["via","U1.1",2,0,true,true],["right","U1.1",2,0,true,true]]},
 {"kind":"copper","id":"P1","source":"calibrated example","hot_mohm":2,"rms_a":10,"theta_k_w":30,"rise_limit_k":10},
 {"kind":"isolation","id":"A/B","source":"hypothetical","air_mm":5,"air_required_mm":4,"creep_mm":5,"creep_required_mm":6},
 {"kind":"skew","id":"D","source":"stackup example","p":[[20,6]],"n":[[10,6],[9,7]],"p_extra_ps":5,"n_extra_ps":5,"limit_ps":10}
]
```

## Placement, routing and EMC

Lock mechanical and approved areas. Compare legal placements and rotations including the original position. Check complete packages, pads, insertion and routing space, adjacent parts and returns. Each start is one alternative for the same pin. Express other connection costs in equivalent mm. Disclose assumptions if set to zero.

Use an undirected graph with layer-specific nodes and verified transitions. Each edge lists endpoints, length in mm, via count, a clearance and mechanical check, and a return path check. Only share a graph across placements when all available channels remain valid. Otherwise run separately. Include width, annular rings and tolerance in swept clearance. Split nodes to restrict turns if needed. Other candidate starts are excluded as intermediate nodes.

Overlay plane gaps, antipads, clocks, switch nodes and drivers with sensing and feedback. Record parallel runs, clearance and return continuity. Reject unverified edges. Respect isolation barriers. Dijkstra minimizes starting penalty plus length and via cost. The example chooses right at 3 equivalent mm. This is a single connection proposal. Recheck other nets, loop areas, pours, native DRC and EMC.

## Thermal, insulation and timing

- Compute segment resistive drop and loss from RMS current and hot resistance after estimating current sharing. Include barrel, pad and neck effects. Use a calibrated steady-state thermal resistance only for equivalent stackup, copper, cooling and nearby heat sources. The example gives 0.2 W and 6 K. Omit both thermal inputs when unknown. Chip junction-to-ambient data cannot substitute for board calibration. Review transients separately. [IPC thermal guidance](https://www.ipc.org/system/files/technical_resource/E7%26S22_03.pdf)
- Obtain clearance and creepage requirements separately under the applicable standard, insulation category, working and impulse voltage, altitude, pollution and material group. Measure the assembled air and surface paths with slots, metalwork, transformers and both sides. Missing criteria remain unresolved. Example creepage falls short by 1 mm. [TI background](https://www.ti.com/kr/lit/pdf/slyt652)
- Each differential arm sums [length in mm, delay in ps/mm] products plus package and via delays. Compare the worst case using protocol endpoints. Example skew is 3 ps. Review impedance, loss, crosstalk, mode conversion and eye opening separately. [TI high-speed layout](https://www.ti.com/lit/an/spraar7h/spraar7h.pdf)

## Clearance tables

The same command accepts UTF-8 CSV with columns layer,net_a,net_b,gap_mm,base_mm,target_mm. Provide object_a or object_b for an unnamed side. Such entries are flagged for review and grouped by object. The legacy Chinese schema is also accepted. Counts cover rows, which may repeat. Results preserve the smallest margin by layer and unordered pair. The target count is separate. The tool cannot verify geometry or rule applicability.
