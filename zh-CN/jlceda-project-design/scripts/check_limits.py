"""Offline checks on documented worst-case inputs. Python 3.9+."""
import json
import sys
from decimal import Decimal as D, DecimalException
from pathlib import Path

FIELDS = {
    "logic": "voh_min vih_min vil_max vol_max budget_v",
    "i2c": "vpu_max vol_max iol_ma tr_ns cb_pf rp_min_ohm rp_max_ohm",
    "minimum": "fab_mm design_mm rule_mm measured_mm",
}

def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj

def check(row):
    if not isinstance(row, dict):
        raise ValueError("expected object")
    for key in ("id", "source", "kind"):
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError("missing " + key)
    kind = row["kind"]
    keys = FIELDS[kind].split()
    if set(row) != set(keys + ["id", "kind", "source"]):
        raise ValueError(row["id"] + ": expected " + FIELDS[kind])
    values = [row[k] for k in keys]
    if any(type(x) is not D or not x.is_finite() or abs(x) > D("1e12")
           or (x and abs(x) < D("1e-12")) for x in values):
        raise ValueError(row["id"] + ": invalid numeric input")
    if kind == "logic":
        oh, ih, il, ol, budget = values
        if ih <= il or oh <= ol or budget < 0:
            raise ValueError("check logic levels and budget")
        margins = dict(high_v=oh-ih-budget, low_v=il-ol-budget)
    elif kind == "i2c":
        v, low, i, t, c, r1, r2 = values
        if min(values) <= 0 or v <= low or r1 > r2:
            raise ValueError("invalid I2C limits")
        margins = dict(sink_ohm=r1-(v-low)*1000/i,
                       rise_ohm=t*1000/(D("0.8473")*c)-r2)
    else:
        fab, design, rule, actual = values
        if min(fab, design, rule) <= 0 or actual < 0:
            raise ValueError("invalid minimum dimension")
        margins = dict(rule_mm=rule-max(fab, design),
                       geometry_mm=actual-max(fab, design, rule))
    worst = min(margins.values())
    status = "FAIL" if worst < 0 else "REVIEW" if worst == 0 else "PASS"
    return dict(id=row["id"], source=row["source"], kind=kind,
                status=status, margins=margins)

def main(path):
    rows = json.loads(Path(path).read_text(encoding="utf-8-sig"),
                      parse_float=D, parse_int=D, object_pairs_hook=unique)
    if not isinstance(rows, list) or not rows:
        raise ValueError("expected non-empty array")
    results = [check(row) for row in rows]
    if len({r["id"].strip() for r in results}) != len(rows):
        raise ValueError("duplicate id")
    print(json.dumps(results, default=str, indent=2, ensure_ascii=False))
    return int(any(r["status"] != "PASS" for r in results))

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        if len(sys.argv) != 2:
            raise ValueError("usage: check_limits.py limits.json")
        sys.exit(main(sys.argv[1]))
    except (ValueError, KeyError, OSError, DecimalException) as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(2)
