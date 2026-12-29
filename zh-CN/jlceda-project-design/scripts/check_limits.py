"""Offline checks on documented worst-case inputs. Python 3.9+."""
import json
import sys
from decimal import Decimal as D, DecimalException, localcontext
from pathlib import Path

FIELDS = {
    "logic": "voh_min vih_min vil_max vol_max budget_v",
    "i2c": "vpu_max vol_max iol_ma tr_ns cb_pf rp_min_ohm rp_max_ohm",
    "minimum": "fab_mm design_mm rule_mm measured_mm",
    "inrush": ("cap_max_uf from_mv to_mv rise_min_us load_ma parallel_ma "
               "upstream_ma branch_ma"),
    "vbus": ("allowed_ma path_ma system_ma charger_ma other_ma reserve_ma "
             "source_min_mv loop_mohm system_drop_mv system_min_mv "
             "charger_drop_mv charger_min_mv"),
}

def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj

def inrush(values):
    """One direct charging path. Screen interval averages, never infer peak or USB compliance."""
    cap, start, end, rise, load, parallel, upstream, branch = values[:8]
    if min(values) < 0 or min(cap, rise, upstream, branch) <= 0 or end <= start:
        raise ValueError("invalid charging interval or current budget")
    if any(x and x.as_tuple().exponent < -12 for x in values):
        raise ValueError("inrush inputs support up to 12 decimal places")
    # µF × mV = nC. Compare charges before division to preserve boundary signs.
    with localcontext() as ctx:
        ctx.prec = 64
        q = cap * (end - start)
        available = dict(upstream_ma=upstream-parallel-load, branch_ma=branch-load)
        if len(values) == 10:
            lo, hi = values[-2:]
            if not 0 < lo <= hi:
                raise ValueError("invalid current-limit bounds")
            available["ilim_min_ma"] = lo-load
        headroom = min(available.values())
        margins = {k: (v*rise-q)/rise for k, v in available.items()}
        if len(values) == 10:
            # Separate protection check once the switch is actually limiting.
            margins["limited_upstream_ma"] = upstream-parallel-hi
            margins["limited_branch_ma"] = branch-hi
        details = dict(charge_nc=q, cap_avg_ma=q/rise, branch_avg_ma=q/rise+load,
                       upstream_avg_ma=q/rise+load+parallel,
                       charging_budget_ma=headroom,
                       break_even_us=q/headroom if headroom > 0 else None,
                       peak_checked=False, limit_bounds_checked=len(values)==10)
        return margins, details


def check(row):
    if not isinstance(row, dict):
        raise ValueError("expected object")
    for key in ("id", "source", "kind"):
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError("missing " + key)
    kind = row["kind"]
    keys = FIELDS[kind].split()
    if kind == "inrush" and ("ilim_min_ma" in row or "ilim_max_ma" in row):
        keys.extend(("ilim_min_ma", "ilim_max_ma"))
    if set(row) != set(keys + ["id", "kind", "source"]):
        raise ValueError(row["id"] + ": expected " + " ".join(keys))
    values = [row[k] for k in keys]
    if any(type(x) is not D or not x.is_finite() or abs(x) > D("1e12")
           or (x and abs(x) < D("1e-12")) for x in values):
        raise ValueError(row["id"] + ": invalid numeric input")
    details = {}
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
    elif kind == "inrush":
        margins, details = inrush(values)
    elif kind == "vbus":
        # Steady, parallel branches referred to one upstream VBUS plane.
        (allowed, path, system, charger, other, reserve, voltage, loop,
         system_drop, system_min, charger_drop, charger_min) = values
        if min(values) < 0 or min(allowed, path, voltage, system_min) <= 0:
            raise ValueError("invalid VBUS current or voltage limits")
        if system + charger + other <= 0:
            raise ValueError("provide a nonzero steady load")
        if (charger > 0 and charger_min <= 0) or (charger == 0 and (charger_drop or charger_min)):
            raise ValueError("check charger load, drop and minimum voltage together")
        design_ma = system + charger + other + reserve
        split_mv = voltage - design_ma * loop / 1000
        margins = dict(allowed_ma=allowed-design_ma, path_ma=path-design_ma,
                       system_mv=split_mv-system_drop-system_min)
        if charger > 0:
            margins["charger_mv"] = split_mv-charger_drop-charger_min
        details = dict(design_ma=design_ma, split_mv=split_mv)
    else:
        fab, design, rule, actual = values
        if min(fab, design, rule) <= 0 or actual < 0:
            raise ValueError("invalid minimum dimension")
        margins = dict(rule_mm=rule-max(fab, design),
                       geometry_mm=actual-max(fab, design, rule))
    worst = min(margins.values())
    status = "FAIL" if worst < 0 else "REVIEW" if worst == 0 else "PASS"
    return dict(id=row["id"], source=row["source"], kind=kind,
                status=status, margins=margins, **details)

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
