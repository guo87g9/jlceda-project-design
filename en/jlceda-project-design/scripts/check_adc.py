"""Offline SAR timing screen and raw ADC group comparison. Python 3.9+."""
import argparse
import csv
import json
import math
from pathlib import Path
import re
from statistics import fmean, pstdev
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def settle(args):
    # Single-pole S/H model only, without a separate external reservoir capacitor.
    for name in ("source_ohm", "switch_ohm", "hold_pf", "acquire_us", "budget_lsb", "step_fs"):
        value = getattr(args, name)
        require(math.isfinite(value) and 0 <= value <= 1e12, "invalid " + name)
        if name not in ("source_ohm", "switch_ohm"):
            require(value >= 1e-12, "invalid " + name)
    require(args.step_fs <= 1, "step_fs must be in (0,1]")
    scale = 2 ** args.bits
    require(args.budget_lsb < scale, "budget must be below full scale")
    tau = (args.source_ohm + args.switch_ohm) * args.hold_pf * 1e-6
    require(tau >= 1e-12, "positive, representable time constant required")
    initial = args.step_fs * scale
    minimum = max(0.0, tau * math.log(initial / args.budget_lsb))
    margin = args.acquire_us - minimum
    boundary = math.isclose(args.acquire_us, minimum, rel_tol=1e-10)
    return {
        "status": "REVIEW" if boundary else "SHORT" if margin < 0 else "WITHIN_MODEL",
        "tau_us": tau, "required_us": minimum, "margin_us": margin,
        "residual_lsb": initial * math.exp(-args.acquire_us / tau),
        "budget_lsb": args.budget_lsb,
    }


def compare(args):
    top = 2 ** args.bits - 1
    if args.expected_code is not None:
        require(0 <= args.expected_code <= top, "invalid expected code")
    require(args.min_samples >= 2, "min-samples must be at least 2")
    groups = {}
    with args.csv.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        header = next(rows, [])
        require(header in (["state", "status", "code"], ["state", "status", "code", "rail_mv"]),
                "expected state,status,code[,rail_mv]")
        for row in rows:
            msg = f"invalid CSV record at line {rows.line_num}"
            require(len(row) == len(header), msg)
            state, status, code = row[:3]
            require(state in ("quiet", "load", "tx"), msg)
            require(status in ("OK", "TIMEOUT", "INVALID"), msg)
            g = groups.setdefault(state, {"codes": [], "rail": [], "TIMEOUT": 0, "INVALID": 0})
            if len(row) == 4:
                rail = float(row[3])
                require(math.isfinite(rail) and abs(rail) <= 1e6, msg)
                g["rail"].append(rail)
            if status != "OK":
                require(code == "", msg + " (failed reads require an empty code)")
                g[status] += 1
                continue
            require(re.fullmatch("[0-9]+", code) and 0 <= int(code) <= top, msg)
            g["codes"].append(int(code))

    require("quiet" in groups and "tx" in groups, "quiet and tx groups are required")
    review = "load" not in groups
    report = {}
    for name, group in groups.items():
        codes, rail = group["codes"], group["rail"]
        ends = sum(c in (0, top) for c in codes)
        enough = len(codes) >= args.min_samples
        failed = group["INVALID"] + group["TIMEOUT"]
        review |= bool(ends or failed or not enough)
        row = dict(valid=len(codes), attempted=len(codes) + failed, invalid=group["INVALID"],
                   timeouts=group["TIMEOUT"], endpoint_codes=ends, enough_samples=enough)
        if rail:
            row.update(rail_min_mv=min(rail), rail_max_mv=max(rail), rail_mean_mv=fmean(rail))
        if enough:
            row.update(mean_code=fmean(codes), sigma_codes=pstdev(codes),
                       p2p_codes=max(codes)-min(codes), min_code=min(codes), max_code=max(codes))
            if args.expected_code is not None:
                row["bias_codes"] = row["mean_code"] - args.expected_code
        report[name] = row
    differences = {}
    for a, b in (("tx", "quiet"), ("load", "quiet"), ("tx", "load")):
        if all("mean_code" in report.get(x, {}) for x in (a, b)):
            differences[a + "_minus_" + b] = report[a]["mean_code"] - report[b]["mean_code"]
    return {"status": "REVIEW" if review else "DESCRIPTIVE", "groups": report,
            "missing_load_control": "load" not in groups, "mean_shift_codes": differences}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    timing = sub.add_parser("settle", help="single-pole acquisition screen")
    for arg in ("source-ohm", "switch-ohm", "hold-pf", "acquire-us", "budget-lsb"):
        timing.add_argument("--" + arg, required=True, type=float)
    timing.add_argument("--step-fs", type=float, default=1.0)
    samples = sub.add_parser("compare", help="compare unipolar ADC readings at fixed input")
    samples.add_argument("csv", type=Path)
    samples.add_argument("--min-samples", type=int, required=True)
    samples.add_argument("--expected-code", type=float)
    for command in (timing, samples):
        command.add_argument("--bits", type=int, required=True)
    args = parser.parse_args()
    try:
        require(1 <= args.bits <= 32, "bits must be 1..32")
        result = settle(args) if args.mode == "settle" else compare(args)
        print(json.dumps(result, indent=2, allow_nan=False))
        return int(result["status"] in ("SHORT", "REVIEW"))
    except (ValueError, OSError, csv.Error, OverflowError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
