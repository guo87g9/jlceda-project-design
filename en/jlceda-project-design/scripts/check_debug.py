"""Screen synchronized voltage traces for power-off stress or boot strap timing."""
import argparse
import csv
from decimal import Decimal, DecimalException
import json
from pathlib import Path
import sys


def number(raw):
    x = Decimal(raw)
    if not x.is_finite() or x.copy_abs() > Decimal("1e12") or x.as_tuple().exponent < -12:
        raise ValueError("invalid voltage/time or precision")
    return x


def samples(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != ["us", "vio_v", "pin_v"]:
            raise ValueError("expected us,vio_v,pin_v")
        for row in reader:
            try:
                t, rail, pin = map(number, row)
            except (ValueError, DecimalException) as exc:
                raise ValueError("bad sample at line " + str(reader.line_num)) from exc
            yield t, rail, pin


def check(path, mode, error_v, max_gap_us, **kw):
    if error_v < 0 or max_gap_us <= 0:
        raise ValueError("check error and sample spacing")
    window = None
    if mode == "off":
        if kw["rail_max_v"] < 0 or kw["delta_max_v"] < 0 or kw["pin_min_v"] > 0:
            raise ValueError("invalid power-off limits")
    elif mode == "strap":
        early, late = kw["early_us"], kw["late_us"]
        setup, hold, skew = kw["setup_us"], kw["hold_us"], kw["skew_us"]
        low, high, threshold = kw["rail_min_v"], kw["rail_max_v"], kw["threshold_v"]
        if not (early <= late and min(setup, hold, skew) >= 0 and setup+hold > 0
                and 0 < low < high-2*error_v and 0 < threshold < high
                and kw["level"] in ("low", "high")):
            raise ValueError("invalid strap timing, rail or level")
        window = (early-setup-skew, late+hold+skew)
    else:
        raise ValueError("unknown mode")

    worst, flags = {}, set()
    first = prev = before = after = None
    count = checked = 0
    gap = Decimal(0)
    err = error_v

    def margins(rail, pin):
        if mode == "off":
            return dict(rail_max=kw["rail_max_v"]-rail-err,
                        pin_min=pin-err-kw["pin_min_v"],
                        pin_relative=kw["delta_max_v"]-(pin-rail)-2*err)
        return dict(rail_min=rail-err-low, rail_max=high-rail-err,
                    strap=(threshold-pin-err if kw["level"] == "low"
                           else pin-err-threshold))

    for t, rail, pin in samples(path):
        if prev is None:
            first = t
        elif t <= prev:
            raise ValueError("time must increase at row " + str(count+2))
        elif window is None or (prev < window[1] and t > window[0]):
            gap = max(gap, t-prev)
        prev = t
        count += 1
        if window:
            if t < window[0]:
                before = (t, rail, pin)
                continue
            if t > window[1]:
                if after is None:
                    after = (t, rail, pin)
                continue
            if t == window[0]:
                before = None
            if t == window[1]:
                after = (t, rail, pin)
        if mode == "off" and rail+err < 0:
            flags.add("negative_rail")
        checked += 1
        for name, value in margins(rail, pin).items():
            if name not in worst or value < worst[name]["margin_v"]:
                worst[name] = dict(margin_v=value, us=t, vio_v=rail, pin_v=pin)

    if count < 2:
        raise ValueError("need at least two samples")
    if window:
        if first > window[0] or prev < window[1]:
            flags.add("incomplete_capture")
        if checked < 2:
            flags.add("sparse_window")
        # Do not interpolate through a possible transition just outside the window.
        for item in (before, after):
            if item and not window[0] <= item[0] <= window[1]:
                if min(margins(*item[1:]).values()) <= 0:
                    flags.add("uncertain_boundary")
    if gap > max_gap_us:
        flags.add("sample_gap")
    failed = [k for k, row in worst.items() if row["margin_v"] < 0]
    if any(row["margin_v"] == 0 for row in worst.values()):
        flags.add("zero_margin")
    return dict(status="FAIL" if failed else "REVIEW" if flags else "PASS",
                mode=mode, rows=count, checked=checked, window_us=window,
                largest_relevant_gap_us=gap, worst=worst, negative=failed,
                flags=sorted(flags), limits=dict(error_v=err, max_gap_us=max_gap_us, **kw))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="mode", required=True)
    for mode, names in [
        ("off", "delta-max-v pin-min-v"),
        ("strap", "rail-min-v threshold-v early-us late-us setup-us hold-us skew-us")
    ]:
        p = sub.add_parser(mode, allow_abbrev=False)
        p.add_argument("path", type=Path)
        for key in ("error-v max-gap-us rail-max-v " + names).split():
            p.add_argument("--"+key, required=True)
        if mode == "strap":
            p.add_argument("--level", choices=["low", "high"], required=True)
    args = vars(parser.parse_args())
    try:
        values = {k: v if k in ("mode", "path", "level") else number(v)
                  for k, v in args.items()}
        result = check(**values)
    except (ValueError, DecimalException, OSError, csv.Error) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2
    print(json.dumps(result, indent=2, default=str))
    return int(result["status"] != "PASS")


if __name__ == "__main__":
    sys.exit(main())
