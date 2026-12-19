# Offline netlist, BOM and placement checks

[check_exports.py](../scripts/check_exports.py) uses the Python 3.9+ standard library. It reads exported files and prints UTF-8 JSON, without network access or project changes. Paths below are relative to the skill directory. Use resolved paths for real input, keep the originals and record source, revision and any transformations. Choose `python`, `python3` or `py -3` as appropriate.

```sh
python -B scripts/check_exports.py nets expected.csv schematic.enet
```

Capture `$LASTEXITCODE` in PowerShell or `$?` in Bash/zsh immediately. Exit 0 means compared fields match, 1 means differences, 2 means invalid inputs or arguments. Investigate other failures or missing JSON. Save evidence separately. Tables may use UTF-8 with or without BOM, or BOM-marked UTF-16. Commas and tabs are supported. Match headers exactly and quote fields containing commas.

## Compare pins

Compare intent, an approved baseline or schematic with an independent readback. Align board, sheets, revision, variant and identifiers. Two copies of one export are not independent evidence. Each side accepts:

- JLCEDA `.enet` or `.json` with `components`, `props.Designator` and `pinInfoMap`. Pin numbers come from `number` or the map key. All listed components participate, including those omitted from PCB or BOM. See [netlist structure](https://github.com/easyeda/easyeda-schematic-review-skill/blob/e025efc9dae1bd7018b4184426a0ee234ba2f811/references/netlist-format.md).
- One record per pin with `ref,pin,net` or `位号,引脚,网络`. Keep pin identifiers as strings, including leading zeros and letters. Leave nets empty only when confirmed blank.
- Grouped tables with `网络,焊盘数,焊盘`. The last field can contain `"C1.1,U1.3"`. Counts must match. If an identifier contains a period, use individual rows.

```csv
ref,pin,net
J1,1,VCC
J1,2,GND
C1,1,VCC
C1,2,GND
```

```sh
python -B scripts/check_exports.py nets schematic.enet pcb.enet
python -B scripts/check_exports.py nets design-pads.csv probe-pads.csv --physical
```

- `differences` reports reference, pin and nets. `null` means missing, `""` means present with no net. Compare `blank_actual_pins` with NC intent and vendor requirements. `split_candidates` and `merge_candidates` show one-to-many and many-to-one name relations on shared pins. Renaming, automatic names and case changes can also trigger differences.
- In logical mode each reference and pin must be unique. For multiple units, split pads, pin remaps or non-PCB parts, verify grouping, IDs and transformation tables first. Create comparable files while preserving raw counts, mapping details and unknowns. Use an appropriate parser for other formats such as Protel2; changing extensions is insufficient.
- `--physical` requires two CSV/TSV tables with one record per physical pad, or equivalent groups. It preserves multiplicity by reference and pin and rejects conflicting nets for identical pad numbers. Deduplicate opposite faces of the same plated hole using physical IDs or verified side, hole, coordinates, reference and pin. Keep different locations separate. Count unassigned objects and explain exclusions. Counts do not prove geometry or continuity.

Verify the actual `getNetlistFile` enum in installed `doc api`. `JLCEDA_PRO` may map to `JLCEDA`. Inspect the returned file. Wait for the canvas after Source edits, then persistence for delivery. Rule counts do not establish connectivity.

### Example: converting a probe comparison

Use only for the matching Chinese headers shown below after checking the raw data. This format represents each through-hole pad twice and other pads once. Confirm by location, hole type and both side projections; both rows might be labeled top in raw data. Use a new mapping for other formats. Run beside `probe-rows.csv` before physical comparison. Use the design network only to identify unassigned pads and compare actual probe-side nets.

```python
import csv
from collections import defaultdict
from pathlib import Path

pads = defaultdict(list)
with Path("probe-rows.csv").open(encoding="utf-8-sig", newline="") as src:
    for row in csv.DictReader(src):
        key = tuple(row[k] for k in ("焊盘", "焊盘面", "距左边mm", "距下边mm"))
        pads[key].append((row["工程网络"], row["飞针网络"]))
assigned, unused = [], {}
for (pad, side, x, y), values in pads.items():
    expected = {"双面": 2, "正面": 1, "背面": 1}.get(side)
    if len(values) != expected or len(set(values)) != 1 or pad.count(".") != 1:
        raise ValueError((pad, side, x, y, values))
    design, actual = values[0]
    if not design or not actual or not x or not y:
        raise ValueError((pad, side, x, y, values))
    if design == "未分配":
        if actual in unused:
            raise ValueError(("Shared ID on unassigned pads", actual))
        unused[actual] = (pad, side, x, y)
    else:
        assigned.append([*pad.split("."), actual])
if not assigned or set(unused).intersection(line[2] for line in assigned):
    raise ValueError("Missing assignments or overlapping probe IDs")
print("Assigned pads:", len(assigned), "Unassigned pads:", len(unused), unused)
with Path("probe-pads.csv").open("x", encoding="utf-8-sig", newline="") as dst:
    csv.writer(dst).writerows([["ref", "pin", "net"], *assigned])
```

The example checks only the required fields and multiplicities. A report already filled from design-side net names is not independent evidence unless the original probe data can be recovered.

## Compare assembly data

```sh
python -B scripts/check_exports.py assembly BOM.csv placement.csv --unit mm
python -B scripts/check_exports.py assembly BOM.csv locations.csv --placement-only "TP1=verified bare test pad"
```

| Field | Accepted headers (choose one) |
| --- | --- |
| Both tables, required | `Designator / 位号 / ref` and `Footprint / 封装 / footprint` |
| Both, optional | `Supplier Part / 立创编号 / 商城编号 / LCSC`. Both sides must have values to compare. Review `supplier_parts_compared`. |
| BOM | `Quantity / 数量 / 装用数 / qty`. Count expanded references for one board and assembly variant. |
| Placement | `Mid X / 原点X_mm / X_mm / x` and corresponding Y, `Layer / 正反面 / 面别 / side`, `Rotation / EDA角度 / 角度 / rotation` |

Reference matching ignores letter case. BOM groups support whitespace, commas, semicolons and Chinese separators. Verify and expand ranges first. Use one row per placement. Sides accept T/B, Top/Bottom, 顶面/底面 or 正面/背面. Unit suffixes mm or mil and headers ending in `_mm` are recognized. For bare coordinates pass the documented `--unit mm` or `--unit mil`. Do not mix units. The script checks numeric coordinates, angles, side and units, not origin, sign convention, package rotation or board outline.

Review all differences before adding an explicit `--bom-only "REF=reason"` or `--placement-only "REF=reason"` per exception. Exceptions can repeat for different parts. Stale, reversed, duplicate or unexplained exceptions are rejected. Resolve DNP, hand-soldered, purchased and test parts against the actual assembly list. Parts missing on both sides, identical but wrong ordering codes, stock and upload compatibility still require separate evidence. [Assembly review method](https://github.com/jackwang988/jlceda-pcb-ai-workflow/blob/4d7068f242749087e3c1ace6b6d3469946756026/references/bom-cpl.md).
