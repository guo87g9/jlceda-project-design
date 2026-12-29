"""Offline uniform-sampling, PWM timing and ADC scan screens. Python 3.9+."""
import argparse
import csv
from fractions import Fraction
import json
import math
from pathlib import Path
import re
from statistics import fmean, pstdev
import sys


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(text):
    """Use exact decimal boundaries for modulo, grid and budget decisions."""
    if re.fullmatch(r"[0-9]{1,12}/[1-9][0-9]{0,11}", text):
        return Fraction(text)
    require(re.fullmatch(r"[0-9]{1,12}(?:\.[0-9]{1,6})?", text),
            "expected nonnegative decimal with <=12 integer and <=6 fractional digits")
    return Fraction(text)


def alias(args):
    require(args.tone_hz > 0 and args.sample_hz > 0, "frequencies must be positive")
    require(1 <= args.harmonics <= 256 and 1 <= args.stride <= 1000000,
            "harmonics must be 1..256 and stride 1..1000000")
    fs = args.sample_hz / args.stride
    require(2 * args.band_hz <= fs, "band exceeds channel Nyquist frequency")
    lines = []
    for h in range(1, args.harmonics + 1):
        tone = h * args.tone_hz
        remainder = tone % fs
        folded = min(remainder, fs - remainder)
        lines.append(dict(harmonic=h, tone_hz=tone, observed_hz=folded,
                          aliased=tone > fs / 2, dc=folded == 0,
                          nyquist=folded == fs / 2, in_band=folded <= args.band_hz))
    return dict(status="REVIEW" if any(x["in_band"] for x in lines) else "OUTSIDE_BAND",
                channel_hz=fs, band_hz=args.band_hz, lines=lines)


def blocked_intervals(a):
    """Project closed edge exclusions back onto periodic trigger phase."""
    period = a.period_ns
    intervals = []
    for lo, hi in a.edge_ns:
        for delay, width in a.rank_ns:
            start = lo - a.before_ns - delay - a.jitter_ns - width
            end = hi + a.after_ns - delay + a.jitter_ns
            if end - start >= period:
                return [(0, period)]
            left = start % period
            right = left + (end - start)
            intervals.append((left, min(right, period)))
            if right >= period:
                intervals.append((0, right - period))
    merged = []
    for left, right in sorted(intervals):
        if merged and merged[-1][1] >= left:
            merged[-1] = (merged[-1][0], max(right, merged[-1][1]))
        else:
            merged.append((left, right))
    return merged


def phase_conflicts(a):
    """Intersect acquisition with the last edge occurrence starting before it ends."""
    conflicts = []
    for i, (delay, width) in enumerate(a.rank_ns, 1):
        start = a.phase_ns + delay - a.jitter_ns
        end = a.phase_ns + delay + width + a.jitter_ns
        for j, (lo, hi) in enumerate(a.edge_ns, 1):
            cycle = (end - (lo - a.before_ns)) // a.period_ns
            stop = hi + a.after_ns + cycle * a.period_ns
            if start <= stop:
                conflicts.append(dict(rank=i, edge=j, acquisition_ns=[start, end],
                                      exclusion_ns=[lo - a.before_ns + cycle * a.period_ns, stop]))
    return conflicts


def window(a):
    period, tick = a.period_ns, a.tick_ns
    require(period > 0 and tick > 0 and period % tick == 0,
            "period must be a positive integer multiple of tick")
    require(len(a.rank_ns) * len(a.edge_ns) <= 4096, "too many edge/rank pairs")
    for lo, hi in a.edge_ns:
        require(lo <= hi <= period and lo < period, "use 0 <= edge start <= end <= period, start < period")
    for delay, width in a.rank_ns:
        require(width > 0, "acquisition length must be positive")
    if a.phase_ns is not None:
        require(a.phase_ns < period and a.phase_ns % tick == 0,
                "phase must be on the tick grid in [0,period)")
    excluded = blocked_intervals(a)
    ticks = int(period / tick)
    ranges = []
    best = None
    # Open gaps between closed intervals, including across the cycle boundary.
    for i, (_, left) in enumerate(excluded):
        right = excluded[i + 1][0] if i + 1 < len(excluded) else excluded[0][0] + period
        first, last = math.floor(left / tick) + 1, math.ceil(right / tick) - 1
        if first > last:
            continue
        if first < ticks:
            ranges.append([first, min(last, ticks - 1)])
        if last >= ticks:
            ranges.append([max(first - ticks, 0), last - ticks])
        middle = (left + right) / (2 * tick)
        for k in (math.floor(middle), math.ceil(middle)):
            if first <= k <= last:
                margin = min(k * tick - left, right - k * tick)
                if best is None or margin > best["margin_ns"]:
                    best = dict(tick_index=k % ticks, phase_ns=(k % ticks) * tick, margin_ns=margin)
    report = dict(period_ns=period, tick_ns=tick, allowed_tick_ranges=sorted(ranges),
                  candidate=best, status="WITHIN_MODEL" if best else "NO_WINDOW")
    if a.phase_ns is not None:
        phase = int(a.phase_ns / tick)
        ok = any(lo <= phase <= hi for lo, hi in ranges)
        report.update(phase_ns=a.phase_ns, phase_clear=ok, conflicts=phase_conflicts(a))
        if not ok and best:
            report["status"] = "REVIEW"
    return report


def cadence(a):
    """One conversion sequence per period, with arbitrary changes of trigger phase."""
    require(a.period_ns > 0 and a.ready_ns > 0, "period and ready time must be positive")
    early, late = min(a.phases_ns), max(a.phases_ns)
    require(late < a.period_ns, "each phase must be in [0,period)")
    nominal = a.period_ns - late + early
    lower_bound = nominal - 2 * a.jitter_ns
    margin = lower_bound - a.ready_ns
    return dict(status="WITHIN_MODEL" if margin > 0 else "REVIEW",
                worst_transition_ns=[late, early], nominal_gap_ns=nominal,
                gap_lower_bound_ns=lower_bound, order_guaranteed=lower_bound > 0,
                ready_ns=a.ready_ns, margin_ns=margin)


def read_runs(a):
    """A run contains one known transition and consecutive attempts on the target."""
    top = (1 << a.bits) - 1
    seen = set()
    rows = []
    with a.csv.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        require(next(reader, []) == ["run", "previous", "channel", "index", "status", "code"],
                "expected run,previous,channel,index,status,code")
        for row in reader:
            message = f"invalid scan record at line {reader.line_num}"
            require(len(row) == 6 and all(x and x == x.strip() for x in row[:3]), message)
            run, prev, target, index, status, code = row
            if not rows:
                require(run not in seen, message + " (repeated run)")
                seen.add(run)
                key = (run, prev, target)
            require(key == (run, prev, target) and index == str(len(rows) + 1),
                    message + " (changed run/channel or missing index)")
            require(status in ("OK", "TIMEOUT", "INVALID"), message)
            if status == "OK":
                require(re.fullmatch("[0-9]{1,10}", code) and int(code) <= top, message)
                rows.append(int(code))
            else:
                require(not code, message + " (failed reads require an empty code)")
                rows.append(status)
            if len(rows) == a.samples:
                yield key, rows
                rows = []
        require(seen and not rows, "empty or incomplete scan")


def scan(a):
    require(1 <= a.bits <= 32 and 3 <= a.samples <= 4096 and a.min_runs >= 2,
            "bits 1..32, samples 3..4096 and at least two runs per group required")
    require(2 <= a.tail_from < a.samples, "tail must exclude first reading and contain >=2 readings")
    top = (1 << a.bits) - 1
    require(0 < a.limit_codes <= top and 0 <= a.tail_pp_codes <= top, "invalid code budgets")
    groups = {}
    for (run, prev, channel), codes in read_runs(a):
        key = (prev, channel)
        if key not in groups:
            groups[key] = dict(previous=prev, channel=channel, runs=0, timeouts=0, invalid=0,
                               failed_runs=0, endpoint_runs=0, unstable_runs=0, deltas=[],
                               at_or_over_limit=0)
        g = groups[key]
        g["runs"] += 1
        g["timeouts"] += codes.count("TIMEOUT")
        g["invalid"] += codes.count("INVALID")
        if "TIMEOUT" in codes or "INVALID" in codes:
            g["failed_runs"] += 1
            continue
        if 0 in codes or top in codes:
            g["endpoint_runs"] += 1
            continue
        tail = codes[a.tail_from - 1:]
        if max(tail) - min(tail) > a.tail_pp_codes:
            g["unstable_runs"] += 1
            continue
        delta = codes[0] - Fraction(sum(tail), len(tail))
        if not g["deltas"] or abs(delta) > abs(g["worst_delta_codes"]):
            g.update(worst_run=run, worst_delta_codes=delta)
        g["deltas"].append(delta)
        g["at_or_over_limit"] += int(abs(delta) >= a.limit_codes)
    for g in groups.values():
        deltas = g.pop("deltas")
        enough = len(deltas) >= a.min_runs
        review = not enough or len(deltas) != g["runs"] or g["at_or_over_limit"] > 0
        g.update(usable_runs=len(deltas), enough_runs=enough,
                 status="REVIEW" if review else "DESCRIPTIVE")
        if enough:
            g.update(mean_delta_codes=fmean(deltas), sigma_delta_codes=pstdev(deltas))
    review = any(g["status"] == "REVIEW" for g in groups.values())
    return dict(status="REVIEW" if review else "DESCRIPTIVE", groups=list(groups.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="mode", required=True)
    spectrum = sub.add_parser("alias", help="fold harmonics of a tone into the first Nyquist zone")
    for name in ("tone-hz", "sample-hz", "band-hz"):
        spectrum.add_argument("--" + name, type=number, required=True)
    spectrum.add_argument("--stride", type=int, default=1, help="one sample every K uniform events")
    spectrum.add_argument("--harmonics", type=int, required=True, help="1..256 including the fundamental")
    pwm = sub.add_parser("window", help="screen one fixed PWM trigger on a timer grid, all times in ns")
    for name in ("period-ns", "tick-ns", "before-ns", "after-ns", "jitter-ns"):
        pwm.add_argument("--" + name, type=number, required=True)
    pwm.add_argument("--edge-ns", type=number, nargs=2, action="append", required=True,
                     metavar=("EARLIEST", "LATEST"), help="repeat for each switching edge, fixed = same twice")
    pwm.add_argument("--rank-ns", type=number, nargs=2, action="append", required=True,
                     metavar=("DELAY", "ACQUIRE"), help="repeat for each acquisition relative to trigger")
    pwm.add_argument("--phase-ns", type=number, help="check an existing phase on the grid")
    pace = sub.add_parser("cadence", help="minimum trigger interval across phase changes")
    for name in ("period-ns", "ready-ns", "jitter-ns"):
        pace.add_argument("--" + name, type=number, required=True)
    pace.add_argument("--phases-ns", type=number, nargs="+", required=True,
                      help="allowed phases for one trigger per period, arbitrary transitions")
    mux = sub.add_parser("scan", help="compare first and later readings at fixed input by transition")
    mux.add_argument("csv", type=Path)
    for name in ("bits", "samples", "min-runs"):
        mux.add_argument("--" + name, type=int, required=True)
    mux.add_argument("--tail-from", type=int, default=2, help="1-based first reference index")
    mux.add_argument("--limit-codes", type=number, required=True, help="review absolute delta >= limit")
    mux.add_argument("--tail-pp-codes", type=number, required=True, help="max allowed reference spread")
    args = parser.parse_args()
    try:
        result = {"alias": alias, "window": window, "cadence": cadence, "scan": scan}[args.mode](args)
        print(json.dumps(result, indent=2, allow_nan=False, default=float))
        return int(result["status"] in ("REVIEW", "NO_WINDOW"))
    except (ValueError, OSError, csv.Error, OverflowError) as exc:
        print(json.dumps({"error": str(exc)}))
        return 2


if __name__ == "__main__":
    sys.exit(main())
