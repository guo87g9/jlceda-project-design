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


    save("limits.json", [
        dict(kind="logic", id="P", source="test", voh_min=2.9, vih_min=2.3,
             vil_max=0.8, vol_max=0.4, budget_v=0.1),
        dict(kind="i2c", id="SDA", source="test", vpu_max=3.6, vol_max=0.4,
             iol_ma=3, tr_ns=300, cb_pf=100, rp_min_ohm=2090, rp_max_ohm=2310),
        dict(kind="minimum", id="L1", source="test", fab_mm=0.1, design_mm=0.2,
             rule_mm=0.15, measured_mm=0.24)])
    r = run(work, "check_limits.py", 1, "limits.json")
    expect([x["status"] for x in r] == ["PASS", "PASS", "FAIL"], "logic, I2C and minimum rule")
    save("board.json", [
        dict(kind="route", id="R", source="test", starts={"a":0, "b":1}, end="e",
             via_cost_mm=2, edges=[["a","e",1,0,True,False], ["b","e",2,0,True,True]]),
        dict(kind="copper", id="C", source="test", hot_mohm=2, rms_a=10),
        dict(kind="isolation", id="I", source="test", air_mm=5, air_required_mm=4,
             creep_mm=5, creep_required_mm=6),
        dict(kind="skew", id="S", source="test", p=[[20,6]], n=[[10,6],[9,7]],
             p_extra_ps=5, n_extra_ps=5, limit_ps=10)])
    r = run(work, "board_review.py", 1, "board.json")
    expect(r["R"]["path"] == ["b","e"] and r["C"]["status"] == "UNKNOWN" and
           r["I"]["status"] == "FAIL" and r["S"]["skew_ps"] == "3", "route, thermal, insulation and skew")
    save("gaps.csv", "layer,net_a,net_b,gap_mm,base_mm,target_mm\n1,V,G,0.2,0.1,0.22\n")
    r = run(work, "board_review.py", 0, "gaps.csv")
    expect(r["below_target"] == 1 and r["counts"]["PASS"] == 1, "optional clearance target")
    save("rail.csv", "us,vin_v,out_v,load_v\n0,4.83,3.2,2.98\n1,4.21,3.12,3.04\n")
    r = run(work, "check_rail.py", 1, "rail.csv", "--low","3", "--high","3.6", "--error","0.01",
            "--vin-required","4.3", "--max-gap-us","1")
    expect(r["checks"]["load_floor"]["sample"]["us"] == "0" and
           r["checks"]["vin_floor"]["sample"]["us"] == "1", "separate rail minima")

    def timing(rc, us):
        return run(work, "check_adc.py", rc, "settle", "--bits", "12", "--source-ohm", "9000",
                   "--switch-ohm", "1000", "--hold-pf", "10", "--acquire-us", us, "--budget-lsb", "0.5")
    expect(abs(timing(1, "0.8")["required_us"] - 0.9010913347) < 1e-9, "short acquisition")
    expect(timing(0, "1")["residual_lsb"] < 0.5, "settled in model")
    expect(timing(1, "0.9010913347279288")["status"] == "REVIEW", "timing boundary")
    expect("error" in timing(2, "NaN"), "reject nonfinite input")

    def compare(rc, rows):
        save("adc.csv", "state,status,code\nquiet,OK,2047\nquiet,OK,2049\n" + rows, "utf-8-sig")
        return run(work, "check_adc.py", rc, "compare", "adc.csv", "--bits", "12",
                   "--min-samples", "2", "--expected-code", "2048")
    rows = "load,OK,2043\nload,OK,2045\ntx,OK,2039\ntx,OK,2041\n"
    r = compare(0, rows)
    expect(r["groups"]["tx"]["sigma_codes"] == 1 and r["mean_shift_codes"]["tx_minus_load"] == -4,
           "bias at equal spread")
    r = compare(1, rows + "tx,TIMEOUT,\n")
    expect(r["groups"]["tx"]["timeouts"] == 1 and r["groups"]["tx"]["mean_code"] == 2040,
           "timeout excluded from code statistics")
    r = compare(1, "tx,OK,20\n")
    expect(r["missing_load_control"] and not r["mean_shift_codes"], "insufficient control data")
    expect("error" in compare(2, rows + "tx,OK,4096\n"), "reject out-of-range code")


if __name__ == "__main__":
    if sys.version_info < (3, 9):
        sys.exit("Use Python 3.9 or later.")
    with tempfile.TemporaryDirectory(prefix="eda test ") as folder:
        check(Path(folder))
    print("PASS 20/20 offline checks. Editor connection not tested.")
