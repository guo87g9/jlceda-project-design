"""Read-only three-rail budgets and explicit two-board connector checks, Python 3.9+."""
import argparse
import csv
from decimal import Decimal, DecimalException
from fractions import Fraction
from itertools import product
import importlib.util
import json
from pathlib import Path
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def fields(obj, keys):
    require(isinstance(obj, dict) and set(obj) == set(keys.split()), "expected " + keys)


def name(value):
    require(isinstance(value, str) and value.strip(), "expected nonempty name")
    return value.strip()


def number(value):
    require(isinstance(value, Decimal) and value.is_finite() and
            0 <= value <= Decimal("1e12") and value.as_tuple().exponent >= -12,
            "expected nonnegative finite number with at most 12 decimal places")
    return Fraction(value)


def display(x):
    return str(Decimal(x.numerator) / Decimal(x.denominator))


def budget(plan):
    fields(plan, "source vin_min_v start_max_v stop_max_v common_a overhead_a rails")
    source = name(plan["source"])
    vin, start, stop, common, overhead = (number(plan[k]) for k in
        ("vin_min_v", "start_max_v", "stop_max_v", "common_a", "overhead_a"))
    require(min(vin, common) > 0 and stop <= start, "check source and UVLO bounds")
    require(isinstance(plan["rails"], list) and len(plan["rails"]) == 3, "need three rails")
    rails = {}
    for row in plan["rails"]:
        fields(row, "id out_v load_a efficiency input_a output_a")
        key = name(row["id"])
        v, load, eta, cap, out = (number(row[k]) for k in
            ("out_v", "load_a", "efficiency", "input_a", "output_a"))
        require(key not in rails and min(v, eta, cap, out) > 0 and eta <= 1,
                "duplicate rail or invalid voltage, efficiency or current bound")
        rails[key] = (v*load/(vin*eta), cap, out-load)
    cases = []
    for mask in product((False, True), repeat=3):
        active = [k for k, on in zip(rails, mask) if on]
        demand = overhead + sum(rails[k][0] for k in active)
        margins = [vin-start, vin-stop, common-demand]
        branches = []
        for k in active:
            current, cap, out_margin = rails[k]
            left = min(cap, common-(demand-current))
            margins.extend([cap-current, out_margin])
            branches.append(dict(id=k, input_a=display(current),
                                 input_margin_a=display(cap-current),
                                 output_margin_a=display(out_margin),
                                 available_input_a=display(left)))
        status = "FAIL" if min(margins) < 0 else "REVIEW" if min(margins) == 0 else "PASS"
        cases.append(dict(active=active, required_a=display(demand),
                          common_margin_a=display(common-demand), branches=branches, status=status))
    return dict(source=source, start_margin_v=display(vin-start), run_margin_v=display(vin-stop),
                cases=cases, status=next((s for s in ("FAIL", "REVIEW")
                    if any(c["status"] == s for c in cases)), "PASS"))


def harness(plan, a, b):
    fields(plan, "source connectors")
    source = name(plan["source"])
    items = plan["connectors"]
    require(isinstance(items, list) and items, "empty connector plan")
    spec = importlib.util.spec_from_file_location("export_reader", Path(__file__).with_name("check_exports.py"))
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    require(not a.samefile(b), "provide distinct board exports")
    sides = [reader.pins(path, False)[0] for path in (a, b)]
    seen = [set(), set()]
    errors, nets = [], set()
    count = excluded = 0
    for link in items:
        fields(link, "a b contacts mounts_a mounts_b")
        contacts = link["contacts"]
        require(isinstance(contacts, list) and contacts, "empty contact list")
        for item in contacts:
            require(isinstance(item, list) and len(item) == 3, "expected [pin_a, pin_b, net]")
            nets.add(name(item[2]))
            count += 1
        for i, side in enumerate(("a", "b")):
            ref = name(link[side])
            require(ref not in seen[i], "duplicate connector on side "+side)
            seen[i].add(ref)
            mounts = link["mounts_"+side]
            require(isinstance(mounts, dict), "expected mounting pad map")
            expected = {}
            for pin, net in [(c[i], c[2]) for c in contacts] + list(mounts.items()):
                pin, net = name(pin), name(net)
                require(pin not in expected, "duplicate pin on "+ref)
                expected[pin] = net
            excluded += len(mounts)
            actual = {p: n for (r, p), n in sides[i].items() if r == ref}
            for pin in sorted(set(actual) | set(expected)):
                if actual.get(pin) != expected.get(pin):
                    errors.append(dict(side=side, ref=ref, pin=pin, expected=expected.get(pin),
                                       actual=actual.get(pin)))
    return dict(source=source, status="FAIL" if errors else "PASS", contacts=count,
                distinct_planned_nets=len(nets), mounting_pads=excluded, differences=errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    sub.add_parser("budget").add_argument("plan", type=Path)
    cables = sub.add_parser("harness")
    for key in ("plan", "a", "b"):
        cables.add_argument(key, type=Path)
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8-sig"), parse_float=Decimal,
                          parse_int=Decimal, object_pairs_hook=unique)
        report = budget(plan) if args.mode == "budget" else harness(plan, args.a, args.b)
        print(json.dumps(report, indent=2))
        return int(report["status"] != "PASS")
    except (OSError, ValueError, csv.Error, DecimalException, ImportError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
