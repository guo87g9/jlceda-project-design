"""Run a project model or render completed results as one offline HTML file."""
import argparse
import datetime as dt
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import webbrowser


def spacing(work_v, peak_v, bands, floors_mm, *, reserve=1, uncertainty_v=0):
    """Return a provisional same-layer target. Never extrapolate missing bands."""
    check = [reserve, uncertainty_v, *floors_mm]
    check.extend(v for v in (work_v, peak_v) if v is not None)
    if reserve < 1 or not all(math.isfinite(v) and v >= 0 for v in check):
        raise ValueError("Invalid voltage, margin or distance")
    if work_v is None or not bands:
        return None, None
    design = max(work_v * reserve, peak_v or 0) + uncertainty_v
    previous = -1
    for upper, distance in bands:
        if not (math.isfinite(upper) and math.isfinite(distance)
                and upper > previous and distance >= 0):
            raise ValueError("Invalid spacing band")
        previous = upper
    for upper, distance in bands:
        if design <= upper:
            return design, max([distance, *floors_mm])
    return design, None


def edge(t_ns, current_a, inductance_nh, cap_nf, resistance_ohm, edge_ns):
    """Unclamped series RLC: LC*v''+RC*v'+v=L*dI/dt for a linear ramp."""
    L, C, R = inductance_nh, cap_nf, resistance_ohm
    if min(L, C, edge_ns) <= 0 or R < 0:
        raise ValueError("Invalid edge model")
    alpha, w2 = R / (2 * L), 1 / (L * C)
    delta = w2 - alpha * alpha

    def step(t):
        if t <= 0:
            return 0.0
        if abs(delta) < 1e-12 * w2:
            return 1 - (1 + alpha * t) * math.exp(-alpha * t)
        w = math.sqrt(abs(delta))
        if delta > 0:
            return 1 - math.exp(-alpha * t) * (
                math.cos(w * t) + alpha / w * math.sin(w * t))
        p, q = -w2 / (alpha + w), -alpha - w
        return 1 - (q * math.exp(p * t) - p * math.exp(q * t)) / (q - p)

    return L * current_a / edge_ns * (step(t_ns) - step(t_ns - edge_ns))


def validate(data):
    if not isinstance(data, dict) or data.get("status") != "completed":
        raise ValueError("Missing completed result; no report opened")
    for name in ("title", "model", "revision", "summary"):
        if not isinstance(data.get(name), str) or not data[name].strip():
            raise ValueError("Missing " + name)
    if not (data.get("charts") or data.get("tables")):
        raise ValueError("No data")
    for chart in data.get("charts", []):
        x = chart["x"]
        if not chart["title"] or not chart["series"] or len(x) < 2:
            raise ValueError("Empty chart")
        if any(a >= b for a, b in zip(x, x[1:])) or (chart.get("log") and x[0] <= 0):
            raise ValueError("Invalid x axis")
        for seq in [x, *chart["series"].values()]:
            if len(seq) != len(x) or not all(math.isfinite(v) for v in seq):
                raise ValueError("Invalid samples")
    for tab in data.get("tables", []):
        if not (tab["title"] and tab["cols"] and tab["rows"]) or any(
            len(row) != len(tab["cols"]) for row in tab["rows"]
        ):
            raise ValueError("Table missing data or wrong column count")
    for m in data.get("metrics", []):
        if len(m) != 3:
            raise ValueError("Expected metric: name, value, note")


def render(data, target, launch=True):
    validate(data)
    target = Path(target).resolve()
    if target.suffix.lower() != ".html":
        raise ValueError("Output must be .html")
    template = (Path(__file__).resolve().parents[1] / "assets" /
                "simulation.html").read_text(encoding="utf-8")
    if template.count("__SIMULATION_DATA__") != 1:
        raise ValueError("Template marker missing")
    report = dict(data, generated=dt.datetime.now().astimezone().isoformat(timespec="seconds"))
    raw = json.dumps(report, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    html = template.replace("__SIMULATION_DATA__", raw.replace("<", "\\u003c"))
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as folder:
        tmp = Path(folder) / "report.html"
        tmp.write_text(html, encoding="utf-8")
        tmp.replace(target)
    if target.stat().st_size < len(raw):
        raise OSError("Incomplete report")
    print(target, flush=True)
    if launch:
        try:
            if os.name == "nt":
                os.startfile(str(target))
            elif not webbrowser.open_new_tab(target.as_uri()):
                raise OSError("No browser")
        except (OSError, webbrowser.Error) as exc:
            print("Open manually:", target, exc, file=sys.stderr)
            return 3
        print("Browser launch requested")
    return 0


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    inputs = cli.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--model", type=Path, help="Trusted local Python adapter")
    inputs.add_argument("--input", type=Path, help="Completed simulation JSON")
    cli.add_argument("--out", required=True, type=Path)
    cli.add_argument("--no-open", action="store_true")
    cli.add_argument("args", nargs=argparse.REMAINDER)
    opt = cli.parse_args()
    if opt.model:
        args = opt.args[1:] if opt.args[:1] == ["--"] else opt.args
        with tempfile.TemporaryDirectory() as folder:
            result = Path(folder) / "results.json"
            subprocess.run([sys.executable, str(opt.model.resolve()), str(result),
                            *args], check=True, env=dict(os.environ,
                            PCB_SIM_LIB=str(Path(__file__).resolve().parent)))
            data = json.loads(result.read_text(encoding="utf-8-sig"))
    else:
        data = json.loads(opt.input.read_text(encoding="utf-8-sig"))
    return render(data, opt.out, not opt.no_open)


if __name__ == "__main__":
    sys.exit(main())
