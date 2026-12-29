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


    def sample(rc, mode, *params):
        return run(work, "check_sampling.py", rc, mode, *params)

    def fold(rc, tone, band, stride="1"):
        return sample(rc, "alias", "--tone-hz", tone, "--sample-hz", "60000", "--stride", stride,
                      "--band-hz", band, "--harmonics", "2")["lines"]
    r = fold(1, "100000", "0", "3")
    expect(all(x["dc"] for x in r), "rotating channel aliases to DC")
    r = fold(1, "29500", "1000")
    expect(not r[0]["in_band"] and r[1]["observed_hz"] == 1000 and r[1]["in_band"], "harmonic on band edge")
    r = fold(1, "30000", "0")
    expect(r[0]["nyquist"] and not r[0]["aliased"] and r[1]["dc"], "distinguish Nyquist from DC")
    r = sample(2, "alias", "--tone-hz", "3", "--sample-hz", "10", "--band-hz", "6", "--harmonics", "1")
    expect("error" in r, "reject excessive bandwidth")

    def windows(rc, phase, *extra):
        return sample(rc, "window", "--period-ns", "10000", "--tick-ns", "50", "--edge-ns", "0", "0",
                      "--rank-ns", "100", "500", "--before-ns", "100", "--after-ns", "300",
                      "--jitter-ns", "50", "--phase-ns", phase, *extra)
    sweep = ["--edge-ns", "4000", "6000", "--rank-ns", "900", "500"]
    r = windows(1, "2800", *sweep)
    expect(r["allowed_tick_ranges"] == [[6,48],[126,168]] and r["conflicts"][0]["rank"] == 2 and
           r["conflicts"][0]["acquisition_ns"] == [3650,4250], "second rank collides as duty changes")
    r = windows(0, "1350", *sweep)
    expect(r["phase_clear"] and r["candidate"]["margin_ns"] == 1100, "maximize minimum timing margin")
    r = windows(1, "9250")
    expect(not r["phase_clear"] and r["conflicts"][0]["exclusion_ns"] == [9900,10300], "exclude a boundary in the next cycle")
    r = windows(1, "0", "--edge-ns", "0", "9050")
    expect(r["status"] == "NO_WINDOW" and not r["allowed_tick_ranges"], "detect no available trigger window")
    r = sample(0, "window", "--period-ns", "1000/17", "--tick-ns", "100/17", "--edge-ns", "25", "25",
               "--rank-ns", "0", "2", "--before-ns", "0", "--after-ns", "0", "--jitter-ns", "0")
    expect(r["allowed_tick_ranges"] == [[0,3],[5,9]], "fractional clock and wrap-around range")
    expect("error" in windows(2, "301"), "reject off-grid phase")

    def scan(rc, blocks):
        data = "run,previous,channel,index,status,code\n"
        for run_id, (prev, values) in enumerate(blocks, 1):
            for index, val in enumerate(values, 1):
                result = f"OK,{val}" if isinstance(val, int) else val + ","
                data += f"{run_id},{prev},M,{index},{result}\n"
        save("scan.csv", data, "utf-8-sig")
        return sample(rc, "scan", "scan.csv", "--bits", "12", "--samples", "3",
                      "--min-runs", "2", "--limit-codes", "3", "--tail-pp-codes", "2")
    normal = [("H", [101,99,101]), ("H", [99,100,100])]
    r = scan(0, normal)["groups"][0]
    expect(r["mean_delta_codes"] == 0 and r["sigma_delta_codes"] == 1, "paired first-reading differences and spread")
    r = scan(1, [("H",[103,100,100]), ("L",[97,100,100])]*2)
    expect([x["mean_delta_codes"] for x in r["groups"]] == [3,-3] and
           all(x["at_or_over_limit"] == 2 for x in r["groups"]), "separate opposite predecessor effects")
    r = scan(1, normal + [("H",["TIMEOUT",104,105]), ("H",[101,"INVALID",100])])["groups"][0]
    expect(r["timeouts"] == r["invalid"] == 1 and r["usable_runs"] == r["failed_runs"] == 2, "never promote retries after failures")
    r = scan(1, [("H",[0,100,100]), ("H",[105,98,101])])["groups"][0]
    expect(r["endpoint_runs"] == r["unstable_runs"] == 1 and "mean_delta_codes" not in r, "separate endpoint and unstable runs")
    expect("error" in scan(2, normal + [("H",[100,101])]), "reject incomplete runs")
    expect("error" in scan(2, [("H",[4096,100,100])]), "reject out-of-range scan codes")

    def cadence(rc, ready, *phases):
        return sample(rc, "cadence", "--period-ns", "5000", "--jitter-ns", "40",
                      "--ready-ns", ready, "--phases-ns", *phases)
    r = cadence(1, "2600", "880", "3380")
    expect(r["margin_ns"] == -180 and r["worst_transition_ns"] == [3380,880], "phase transition shortens trigger spacing")
    expect(cadence(1, "2420", "3380", "880")["margin_ns"] == 0, "ready-time boundary")
    expect(cadence(0, "2600", "3380")["margin_ns"] == 2320, "fixed-phase trigger interval")
    expect("error" in cadence(2, "100", "5000"), "reject phase outside period")


    supply = {"source":"Synthetic, common input after losses","vin_min_v":20,"start_max_v":19,"stop_max_v":17,
     "common_a":1.4,"overhead_a":0.08,
     "rails":[
       {"id":"ADJ","out_v":12,"load_a":1.5,"efficiency":0.9,"input_a":1.2,"output_a":2},
       {"id":"B","out_v":5,"load_a":1,"efficiency":0.9,"input_a":0.5,"output_a":1.5},
       {"id":"C","out_v":3.3,"load_a":0.6,"efficiency":0.9,"input_a":0.3,"output_a":1}
     ]}
    harness = {"source":"Synthetic mating-face map","connectors":[
      {"a":"J1","b":"P1","contacts":[["1","3","AUX"],["2","2","GND"],["3","1","GND"]],
       "mounts_a":{"4":"GND"},"mounts_b":{"4":"GND"}}
    ]}

    def budget(rc, **change):
        save("rails.json", dict(supply, **change))
        return run(work, "check_supply.py", rc, "budget", "rails.json")
    r = budget(1)
    expect(len(r["cases"]) == 8 and r["cases"][-1]["status"] == "FAIL" and
           sum(x["status"] == "PASS" for x in r["cases"]) == 7, "Three loads share one input")
    expect(budget(0, common_a=2)["status"] == "PASS", "All combinations within budget")
    expect(budget(1, common_a=2, start_max_v=20)["status"] == "REVIEW", "Startup boundary")
    expect(budget(1, start_max_v=21)["start_margin_v"] == "-1", "Cold start blocked")
    expect("error" in budget(2, rails=supply["rails"][:2]), "Reject missing rail")
    save("a.csv", "ref,pin,net\nJ1,1,AUX\nJ1,2,GND\nJ1,3,GND\nJ1,4,GND\n")
    save("map.json", harness)
    def cable(rc, line):
        save("b.csv", "ref,pin,net\nP1,1,GND\nP1,2,GND\nP1,4,GND\n" + line)
        return run(work, "check_supply.py", rc, "harness", "map.json", "a.csv", "b.csv")
    r = cable(0, "P1,3,AUX\n")
    expect((r["contacts"], r["mounting_pads"], r["distinct_planned_nets"]) == (3,2,2), "Separate mounts")
    expect(cable(1, "P1,3,GND\n")["differences"][0]["pin"] == "3", "Wrong cable net")
    expect(cable(1, "")["differences"][0]["actual"] is None, "Missing cable pin")
    expect("error" in cable(2, "P1,3,AUX\nP1,3,GND\n"), "Duplicate contact")

    save("sources.json", [{
        "kind": "vbus",
        "id": "VBUS",
        "source": "Synthetic test",
        "allowed_ma": 500,
        "path_ma": 650,
        "system_ma": 300,
        "charger_ma": 210,
        "other_ma": 10,
        "reserve_ma": 20,
        "source_min_mv": 4750,
        "loop_mohm": 400,
        "system_drop_mv": 280,
        "system_min_mv": 4300,
        "charger_drop_mv": 0,
        "charger_min_mv": 4400
    }, {
        "kind": "inrush",
        "id": "INRUSH",
        "source": "Synthetic test",
        "cap_max_uf": 47,
        "from_mv": 500,
        "to_mv": 4500,
        "rise_min_us": 400,
        "load_ma": 80,
        "parallel_ma": 60,
        "upstream_ma": 700,
        "branch_ma": 650,
        "ilim_min_ma": 520,
        "ilim_max_ma": 680
    }])
    v, i = run(work, "check_limits.py", 1, "sources.json")
    expect(v["margins"]["allowed_ma"] == "-40" and v["split_mv"] == "4534", "VBUS load and drop")
    expect(i["cap_avg_ma"] == "470" and i["margins"]["limited_upstream_ma"] == "-40", "Inrush and limiting")
    save("startup.csv", 'us,load_v,reset_n_v,vbus_v,pg_v\n0,0.2,0,4.9,0\n20,3.2,0,4.9,0\n40,3.3,0,4.9,3.2\n60,2.9,0,4.5,0\n80,3.2,0,4.9,3.2\n100,3.3,0,4.9,3.2\n120,3.3,0,4.9,3.2\n140,3.3,3.2,4.9,3.2\n160,3.3,3.2,4.9,3.2\n180,3.3,3.2,4.9,3.2\n')
    r = run(work, "check_startup.py", 1, *['startup.csv', '--low', '3', '--high', '3.6', '--vil', '0.4', '--vih', '2', '--error', '0.01', '--setup-us', '50', '--time-error-us', '2', '--max-gap-us', '20', '--post-us', '30'])
    expect(r["stable_start"]["us"] == "80" and r["setup_margin_us"] == "-12", "Restart timing after dip")
    save("off.csv", 'us,vio_v,pin_v\n0,0.10,0.05\n10,0.05,3.30\n20,0.02,0.01\n')
    r = run(work, "check_debug.py", 1, *['off', 'off.csv', '--rail-max-v', '0.2', '--delta-max-v', '2.5', '--pin-min-v', '-0.3', '--error-v', '0.01', '--max-gap-us', '10'])
    expect(r["worst"]["pin_relative"]["margin_v"] == "-0.77", "Unpowered receiver")
    save("boot.csv", 'us,vio_v,pin_v\n0,3.30,0.10\n10,3.30,0.12\n20,3.30,0.88\n30,3.30,0.12\n40,3.30,2.90\n')
    r = run(work, "check_debug.py", 1, *['strap', 'boot.csv', '--early-us', '10', '--late-us', '15', '--setup-us', '0', '--hold-us', '15', '--skew-us', '0', '--level', 'low', '--threshold-v', '0.8', '--rail-min-v', '3.0', '--rail-max-v', '3.6', '--error-v', '0.01', '--max-gap-us', '10'])
    expect(r["worst"]["strap"]["us"] == "20" and r["checked"] == 3, "Strap window")


if __name__ == "__main__":
    if sys.version_info < (3, 9):
        sys.exit("Use Python 3.9 or later.")
    with tempfile.TemporaryDirectory(prefix="eda test ") as folder:
        check(Path(folder))
    print("PASS 54/54 offline checks. Editor connection not tested.")
