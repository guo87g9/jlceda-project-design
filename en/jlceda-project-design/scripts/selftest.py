"""Offline smoke test. Uses only synthetic fixtures in a temporary directory."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent


def run(directory, tool, expected, *args):
    result = subprocess.run(
        [sys.executable, "-I", "-B", str(HERE / tool), *args],
        cwd=directory, capture_output=True, timeout=30,
    )
    if result.returncode != expected:
        raise RuntimeError(f"{tool} returned {result.returncode}, expected {expected}: "
                           f"{(result.stderr or result.stdout)[:350]!r}")
    return json.loads(result.stdout.decode("utf-8"))


def expect(condition, what):
    if not condition:
        raise ValueError("unexpected result in " + what)
    print("PASS " + what)


def check(work):
    def save(name, content, encoding="utf-8"):
        if not isinstance(content, str):
            content = json.dumps(content)
        (work / name).write_text(content, encoding=encoding)

    def wires(plan):
        save("plan.json", plan)

    def exports(code, *args):
        return run(work, "check_exports.py", code, *args)

    plan = {
        "terminals": [
            {"id": "J1.1", "net": "VCC", "at": [0, 0]},
            {"id": "R1.1", "net": "VCC", "at": [10, 0]},
            {"id": "C1.1", "net": "VCC", "at": [5, 5]},
        ],
        "wires": [
            {"id": "w", "net": "VCC", "points": [[0, 0], [5, 0], [10, 0]]},
            {"id": "tap", "net": "VCC", "points": [[5, 5], [5, 0]]},
        ],
    }
    wires(plan)
    r = run(work, "check_wires.py", 0, "plan.json")
    expect(r["geometry_ok"] and r["orthogonal_segments"] == 3, "connected junction")
    plan["wires"][0]["points"].pop(1)
    wires(plan)
    r = run(work, "check_wires.py", 1, "plan.json")
    expect(any(e["code"] == "UNSPLIT_T" for e in r["errors"]), "unsplit junction detected")

    save("expected.csv", "ref,pin,net\nJ1,1,VCC\nJ1,2,GND\n", "utf-8-sig")
    nets = {"1": {"number": "1", "net": "VCC"}, "2": {"number": "2", "net": "GND"}}
    board = {"components": {"a": {"props": {"Designator": "J1"}, "pinInfoMap": nets}}}
    save("test.enet", board)
    r = exports(0, "nets", "expected.csv", "test.enet")
    expect(r["match"] and r["actual_pins"] == 2, "CSV vs ENET")
    nets["2"]["net"] = "VCC"
    save("test.enet", board)
    r = exports(1, "nets", "expected.csv", "test.enet")
    expect(r["merge_candidates"] == {"VCC": ["GND", "VCC"]}, "merged nets detected")

    save("pads.csv", "ref,pin,net\nJ1,1,VCC\nJ1,1,VCC\nJ1,2,GND\n")
    r = exports(1, "nets", "pads.csv", "expected.csv", "--physical")
    expect(r["differences"][0]["expected_pads"] == 2, "missing physical pad detected")

    save("bom.csv", "Designator,Footprint,Quantity\nR1,0603,1\n")
    cpl = "Designator\tFootprint\tMid X\tMid Y\tLayer\tRotation\nR1\t0603\t1mm\t2mm\tT\t0\n"
    save("placement.tsv", cpl, "utf-16")
    r = exports(0, "assembly", "bom.csv", "placement.tsv")
    expect(r["shared_refs"] == 1, "BOM vs UTF-16 placement")
    save("placement.tsv", cpl.replace("0603", "0402"), "utf-16")
    r = exports(1, "assembly", "bom.csv", "placement.tsv")
    expect(r["differences"][0]["type"] == "footprint", "footprint change detected")
    save("placement.tsv", cpl.replace("2mm", "2mil"), "utf-16")
    r = exports(2, "assembly", "bom.csv", "placement.tsv")
    expect("inconsistent units" in r["error"], "mixed units rejected")


if __name__ == "__main__":
    if sys.version_info < (3, 9):
        sys.exit("Use Python 3.9 or later.")
    with tempfile.TemporaryDirectory(prefix="eda test ") as folder:
        check(Path(folder))
    print("PASS 8/8 offline checks. Editor connection not tested.")
