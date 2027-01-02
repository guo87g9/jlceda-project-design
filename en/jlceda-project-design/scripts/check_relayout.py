"""Compare full schematic exports before and after a drawing-only edit."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
from check_exports import pins, table, require


def snapshot(netfile, bomfile):
    nets, _ = pins(netfile, False)
    parts = {}
    for row in table(bomfile):
        require(set(row) == set("ref value footprint mpn lcsc dnp".split()), "invalid BOM columns")
        ref = row.pop("ref")
        require(ref and ref not in parts and all(row.values()) and row["dnp"] in ("0", "1"),
                f"duplicate, incomplete or invalid BOM entry: {ref}")
        parts[ref] = row
    mismatch = set(parts) ^ {ref for ref, pin in nets}
    require(not mismatch, f"BOM/net coverage mismatch: {sorted(mismatch)}")
    groups = defaultdict(list)
    for key, name in sorted(nets.items()):
        if name:
            groups[name].append(key)
    return nets, parts, groups


def compare(old, new, aliases):
    a, b, g = old
    x, y, h = new
    changes = {}
    for left, right in aliases:
        require(left in g and right in h and left != right and left not in changes
                and right not in changes.values(), "invalid auto-net mapping")
        changes[left] = right
    issues = []
    for ref in sorted(b.keys() | y.keys()):
        if b.get(ref) != y.get(ref):
            issues.append(dict(ref=ref, before=b.get(ref), after=y.get(ref)))
    for key in sorted(a.keys() | x.keys()):
        l, r = a.get(key), x.get(key)
        if changes.get(l, l) != r:
            issues.append(dict(pin=key, before=l, after=r))
    for name, members in g.items():
        target = changes.get(name, name)
        if members != h.get(target):
            issues.append(dict(net=name, target=target, before=members, after=h.get(target)))
    return dict(matches=not issues, auto=changes, differences=issues)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ("old_net", "old_bom", "new_net", "new_bom"):
        p.add_argument(arg, type=Path)
    p.add_argument("--auto", nargs=2, action="append", default=[])
    args = p.parse_args()
    try:
        report = compare(snapshot(args.old_net, args.old_bom),
                         snapshot(args.new_net, args.new_bom), args.auto)
    except (ValueError, OSError, csv.Error) as exc:
        p.error(str(exc))
    print(json.dumps(report, indent=2))
    raise SystemExit(0 if report["matches"] else 1)
