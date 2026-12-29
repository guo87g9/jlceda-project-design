"""Screen one synchronized power-up and active-low reset release. Python 3.9+."""
import argparse
import csv
import json
import sys
from decimal import Decimal as D, DecimalException
from pathlib import Path


REQUIRED = ("us", "load_v", "reset_n_v")
CONTEXT = ("vbus_v", "vin_v", "out_v", "en_v", "pg_v", "iin_ma")


def number(raw):
    x = D(raw)
    if not x.is_finite() or x.copy_abs() > D("1e12") or x.as_tuple().exponent < -12:
        raise ValueError("invalid number or precision")
    return x


def samples(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f, strict=True)
        fields = next(reader, [])
        names = set(fields)
        if (not set(REQUIRED) <= names or len(names) != len(fields)
                or names.difference(REQUIRED + CONTEXT)):
            raise ValueError("need us,load_v,reset_n_v and only documented optional columns")
        for row in reader:
            try:
                if len(row) != len(fields):
                    raise ValueError("wrong column count")
                yield dict(zip(fields, map(number, row)))
            except (DecimalException, ValueError) as exc:
                raise ValueError("invalid sample at CSV line " + str(reader.line_num)) from exc


def check(path, low, high, vil, vih, error, setup_us, time_error_us, max_gap_us, post_us):
    if not (0 < low < high and 0 <= vil < vih and error >= 0 and low+error < high-error
            and setup_us >= 0 and time_error_us >= 0 and max_gap_us > 0 and post_us > 0):
        raise ValueError("invalid voltage bounds, error or timing requirements")
    flags = set()
    failures = set()
    start = last_low = first_high = previous = None
    first_bad = worst = worst_value = None
    uncertain = False
    largest = D(0)
    count = 0
    for s in samples(path):
        t, v, rst = (s[k] for k in REQUIRED)
        count += 1
        if previous is not None:
            if t <= previous:
                raise ValueError("sample times must strictly increase")
            largest = max(largest, t-previous)
        previous = t
        valid = low+error < v < high-error
        if first_high is None:
            if rst+error <= vil:
                if uncertain:
                    flags.add("excursion_before_release")
                uncertain = False
                last_low = s
                if not valid:
                    start = None
                elif start is None:
                    start = s
                continue
            if rst-error < vih:
                uncertain = True
                if not valid:
                    start = None
                    flags.add("rail_unconfirmed_during_edge")
                continue
            first_high = s
        if rst-error < vih:
            flags.add("reset_not_held_high")
        guard = min(v-error-low, high-v-error)
        if worst_value is None or guard < worst_value:
            worst, worst_value = s, guard
        if not valid:
            if first_bad is None:
                first_bad = s
            if guard < 0:
                failures.add("rail_margin_negative_after_release")
            else:
                flags.add("rail_at_guard_boundary")

    if count < 2:
        raise ValueError("need at least two samples")
    if largest > max_gap_us:
        flags.add("sample_gap")
    if last_low is None:
        flags.add("no_initial_low")
    if first_high is None:
        flags.add("no_confirmed_release")
    if start is None:
        flags.add("no_valid_pre_release_window")
    margin = covered = None
    if first_high is not None:
        covered = previous-first_high["us"]-time_error_us
        if covered < post_us:
            flags.add("short_post_capture")
        if start is not None:
            # Earliest possible release follows the last definitely-low sample.
            margin = last_low["us"]-start["us"]-time_error_us-setup_us
            if margin < 0:
                failures.add("setup_budget_short")
            elif not margin:
                flags.add("zero_setup_margin")
    return dict(status="FAIL" if failures else "REVIEW" if flags else "PASS",
                flags=sorted(flags), failures=sorted(failures), rows=count,
                largest_gap_us=largest, setup_margin_us=margin, post_covered_us=covered,
                stable_start=start, last_low=last_low, first_high=first_high,
                first_rail_issue_after_release=first_bad,
                worst_post_margin_v=worst_value, worst_post_sample=worst,
                limits=dict(low_v=low, high_v=high, vil_v=vil, vih_v=vih, error_v=error,
                            setup_us=setup_us, time_error_us=time_error_us,
                            max_gap_us=max_gap_us, post_us=post_us))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    for name in ("low", "high", "vil", "vih", "error", "setup-us", "time-error-us",
                 "max-gap-us", "post-us"):
        parser.add_argument("--"+name, required=True)
    args = vars(parser.parse_args())
    path = args.pop("csv")
    try:
        report = check(path, **{key: number(value) for key, value in args.items()})
        print(json.dumps(report, default=str, indent=2))
        sys.exit(int(report["status"] != "PASS"))
    except (ValueError, OSError, DecimalException, csv.Error) as exc:
        print(json.dumps({"error": str(exc)}))
        sys.exit(2)
