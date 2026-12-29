"""离线自检，仅使用临时目录中的示例数据。"""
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
        raise RuntimeError(f"{tool} 返回 {result.returncode}，预期 {expected}： "
                           f"{(result.stderr or result.stdout)[:350]!r}")
    return json.loads(result.stdout.decode("utf-8"))


def expect(condition, what):
    if not condition:
        raise ValueError("未通过：" + what)
    print("通过：" + what)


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
    expect(r["geometry_ok"] and r["orthogonal_segments"] == 3, "接线点已正确连接")
    plan["wires"][0]["points"].pop(1)
    wires(plan)
    r = run(work, "check_wires.py", 1, "plan.json")
    expect(any(e["code"] == "UNSPLIT_T" for e in r["errors"]), "识别出未分段的接线点")

    save("预期连接.csv", "ref,pin,net\nJ1,1,VCC\nJ1,2,GND\n", "utf-8-sig")
    nets = {"1": {"number": "1", "net": "VCC"}, "2": {"number": "2", "net": "GND"}}
    board = {"components": {"a": {"props": {"Designator": "J1"}, "pinInfoMap": nets}}}
    save("test.enet", board)
    r = exports(0, "nets", "预期连接.csv", "test.enet")
    expect(r["match"] and r["actual_pins"] == 2, "CSV 与 ENET 网表一致")
    nets["2"]["net"] = "VCC"
    save("test.enet", board)
    r = exports(1, "nets", "预期连接.csv", "test.enet")
    expect(r["merge_candidates"] == {"VCC": ["GND", "VCC"]}, "识别出误合并网络")

    save("pads.csv", "ref,pin,net\nJ1,1,VCC\nJ1,1,VCC\nJ1,2,GND\n")
    r = exports(1, "nets", "pads.csv", "预期连接.csv", "--physical")
    expect(r["differences"][0]["expected_pads"] == 2, "识别出缺失实体焊盘")

    save("bom.csv", "Designator,Footprint,Quantity\nR1,0603,1\n")
    cpl = "Designator\tFootprint\tMid X\tMid Y\tLayer\tRotation\nR1\t0603\t1mm\t2mm\tT\t0\n"
    save("placement.tsv", cpl, "utf-16")
    r = exports(0, "assembly", "bom.csv", "placement.tsv")
    expect(r["shared_refs"] == 1, "物料清单与 UTF-16 坐标表一致")
    save("placement.tsv", cpl.replace("0603", "0402"), "utf-16")
    r = exports(1, "assembly", "bom.csv", "placement.tsv")
    expect(r["differences"][0]["type"] == "footprint", "识别出封装变化")
    save("placement.tsv", cpl.replace("2mm", "2mil"), "utf-16")
    r = exports(2, "assembly", "bom.csv", "placement.tsv")
    expect("坐标单位不一致" in r["error"], "拒绝混用坐标单位")


    save("limits.json", [
        dict(kind="logic", id="P", source="test", voh_min=2.9, vih_min=2.3,
             vil_max=0.8, vol_max=0.4, budget_v=0.1),
        dict(kind="i2c", id="SDA", source="test", vpu_max=3.6, vol_max=0.4,
             iol_ma=3, tr_ns=300, cb_pf=100, rp_min_ohm=2090, rp_max_ohm=2310),
        dict(kind="minimum", id="L1", source="test", fab_mm=0.1, design_mm=0.2,
             rule_mm=0.15, measured_mm=0.24)])
    r = run(work, "check_limits.py", 1, "limits.json")
    expect([x["status"] for x in r] == ["PASS", "PASS", "FAIL"], "逻辑电平、上拉及间距规则")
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
           r["I"]["status"] == "FAIL" and r["S"]["skew_ps"] == "3", "路径、温升、绝缘与偏斜")
    save("gaps.csv", "layer,net_a,net_b,gap_mm,base_mm,target_mm\n1,V,G,0.2,0.1,0.22\n")
    r = run(work, "board_review.py", 0, "gaps.csv")
    expect(r["below_target"] == 1 and r["counts"]["PASS"] == 1, "区分间距目标和下限")
    save("rail.csv", "us,vin_v,out_v,load_v\n0,4.83,3.2,2.98\n1,4.21,3.12,3.04\n")
    r = run(work, "check_rail.py", 1, "rail.csv", "--low","3", "--high","3.6", "--error","0.01",
            "--vin-required","4.3", "--max-gap-us","1")
    expect(r["checks"]["load_floor"]["sample"]["us"] == "0" and
           r["checks"]["vin_floor"]["sample"]["us"] == "1", "区分不同时间的供电最低值")

    def timing(rc, us):
        return run(work, "check_adc.py", rc, "settle", "--bits", "12", "--source-ohm", "9000",
                   "--switch-ohm", "1000", "--hold-pf", "10", "--acquire-us", us, "--budget-lsb", "0.5")
    expect(abs(timing(1, "0.8")["required_us"] - 0.9010913347) < 1e-9, "采样窗口过短")
    expect(timing(0, "1")["residual_lsb"] < 0.5, "模型内建立完成")
    expect(timing(1, "0.9010913347279288")["status"] == "REVIEW", "采样时间临界")
    expect("error" in timing(2, "NaN"), "拒绝非有限数")

    def compare(rc, rows):
        save("adc.csv", "state,status,code\nquiet,OK,2047\nquiet,OK,2049\n" + rows, "utf-8-sig")
        return run(work, "check_adc.py", rc, "compare", "adc.csv", "--bits", "12",
                   "--min-samples", "2", "--expected-code", "2048")
    rows = "load,OK,2043\nload,OK,2045\ntx,OK,2039\ntx,OK,2041\n"
    r = compare(0, rows)
    expect(r["groups"]["tx"]["sigma_codes"] == 1 and r["mean_shift_codes"]["tx_minus_load"] == -4,
           "相同波动下识别偏移")
    r = compare(1, rows + "tx,TIMEOUT,\n")
    expect(r["groups"]["tx"]["timeouts"] == 1 and r["groups"]["tx"]["mean_code"] == 2040,
           "超时不计入码值")
    r = compare(1, "tx,OK,20\n")
    expect(r["missing_load_control"] and not r["mean_shift_codes"], "对照数据不足")
    expect("error" in compare(2, rows + "tx,OK,4096\n"), "拒绝越界码值")


    def sample(rc, mode, *params):
        return run(work, "check_sampling.py", rc, mode, *params)

    def fold(rc, tone, band, stride="1"):
        return sample(rc, "alias", "--tone-hz", tone, "--sample-hz", "60000", "--stride", stride,
                      "--band-hz", band, "--harmonics", "2")["lines"]
    r = fold(1, "100000", "0", "3")
    expect(all(x["dc"] for x in r), "轮询降低单通道速率并折叠至直流")
    r = fold(1, "29500", "1000")
    expect(not r[0]["in_band"] and r[1]["observed_hz"] == 1000 and r[1]["in_band"], "谐波落在带宽边界")
    r = fold(1, "30000", "0")
    expect(r[0]["nyquist"] and not r[0]["aliased"] and r[1]["dc"], "区分奈奎斯特频率和直流")
    r = sample(2, "alias", "--tone-hz", "3", "--sample-hz", "10", "--band-hz", "6", "--harmonics", "1")
    expect("error" in r, "拒绝带宽超出奈奎斯特频率")

    def windows(rc, phase, *extra):
        return sample(rc, "window", "--period-ns", "10000", "--tick-ns", "50", "--edge-ns", "0", "0",
                      "--rank-ns", "100", "500", "--before-ns", "100", "--after-ns", "300",
                      "--jitter-ns", "50", "--phase-ns", phase, *extra)
    sweep = ["--edge-ns", "4000", "6000", "--rank-ns", "900", "500"]
    r = windows(1, "2800", *sweep)
    expect(r["allowed_tick_ranges"] == [[6,48],[126,168]] and r["conflicts"][0]["rank"] == 2 and
           r["conflicts"][0]["acquisition_ns"] == [3650,4250], "变化占空比下第二路采样冲突")
    r = windows(0, "1350", *sweep)
    expect(r["phase_clear"] and r["candidate"]["margin_ns"] == 1100, "最大化最小触发余量")
    r = windows(1, "9250")
    expect(not r["phase_clear"] and r["conflicts"][0]["exclusion_ns"] == [9900,10300], "排除跨周期接触边界")
    r = windows(1, "0", "--edge-ns", "0", "9050")
    expect(r["status"] == "NO_WINDOW" and not r["allowed_tick_ranges"], "识别无可用触发窗口")
    r = sample(0, "window", "--period-ns", "1000/17", "--tick-ns", "100/17", "--edge-ns", "25", "25",
               "--rank-ns", "0", "2", "--before-ns", "0", "--after-ns", "0", "--jitter-ns", "0")
    expect(r["allowed_tick_ranges"] == [[0,3],[5,9]], "分数时钟及跨零可用区间")
    expect("error" in windows(2, "301"), "拒绝无法实现的触发刻度")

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
    expect(r["mean_delta_codes"] == 0 and r["sigma_delta_codes"] == 1, "按轮次计算首样差和波动")
    r = scan(1, [("H",[103,100,100]), ("L",[97,100,100])]*2)
    expect([x["mean_delta_codes"] for x in r["groups"]] == [3,-3] and
           all(x["at_or_over_limit"] == 2 for x in r["groups"]), "分离相反方向的首样偏差")
    r = scan(1, normal + [("H",["TIMEOUT",104,105]), ("H",[101,"INVALID",100])])["groups"][0]
    expect(r["timeouts"] == r["invalid"] == 1 and r["usable_runs"] == r["failed_runs"] == 2, "失败后不把重试当作首样")
    r = scan(1, [("H",[0,100,100]), ("H",[105,98,101])])["groups"][0]
    expect(r["endpoint_runs"] == r["unstable_runs"] == 1 and "mean_delta_codes" not in r, "隔离端点码与后段不稳定数据")
    expect("error" in scan(2, normal + [("H",[100,101])]), "拒绝不完整轮次")
    expect("error" in scan(2, [("H",[4096,100,100])]), "拒绝越界的扫描码值")

    def cadence(rc, ready, *phases):
        return sample(rc, "cadence", "--period-ns", "5000", "--jitter-ns", "40",
                      "--ready-ns", ready, "--phases-ns", *phases)
    r = cadence(1, "2600", "880", "3380")
    expect(r["margin_ns"] == -180 and r["worst_transition_ns"] == [3380,880], "切换相位造成触发间隔不足")
    expect(cadence(1, "2420", "3380", "880")["margin_ns"] == 0, "就绪时间临界")
    expect(cadence(0, "2600", "3380")["margin_ns"] == 2320, "固定相位下的触发间隔")
    expect("error" in cadence(2, "100", "5000"), "拒绝超周期相位")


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
           sum(x["status"] == "PASS" for x in r["cases"]) == 7, "三路共用输入")
    expect(budget(0, common_a=2)["status"] == "PASS", "全部开关组合有余量")
    expect(budget(1, common_a=2, start_max_v=20)["status"] == "REVIEW", "临界启动")
    expect(budget(1, start_max_v=21)["start_margin_v"] == "-1", "启动电压不足")
    expect("error" in budget(2, rails=supply["rails"][:2]), "拒绝缺少支路")
    save("a.csv", "ref,pin,net\nJ1,1,AUX\nJ1,2,GND\nJ1,3,GND\nJ1,4,GND\n")
    save("map.json", harness)
    def cable(rc, line):
        save("b.csv", "ref,pin,net\nP1,1,GND\nP1,2,GND\nP1,4,GND\n" + line)
        return run(work, "check_supply.py", rc, "harness", "map.json", "a.csv", "b.csv")
    r = cable(0, "P1,3,AUX\n")
    expect((r["contacts"], r["mounting_pads"], r["distinct_planned_nets"]) == (3,2,2), "区分固定焊盘")
    expect(cable(1, "P1,3,GND\n")["differences"][0]["pin"] == "3", "识别线束错网")
    expect(cable(1, "")["differences"][0]["actual"] is None, "识别缺脚")
    expect("error" in cable(2, "P1,3,AUX\nP1,3,GND\n"), "拒绝重复触点")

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
    expect(v["margins"]["allowed_ma"] == "-40" and v["split_mv"] == "4534", "受电电流与压降")
    expect(i["cap_avg_ma"] == "470" and i["margins"]["limited_upstream_ma"] == "-40", "浪涌与限流")
    save("startup.csv", 'us,load_v,reset_n_v,vbus_v,pg_v\n0,0.2,0,4.9,0\n20,3.2,0,4.9,0\n40,3.3,0,4.9,3.2\n60,2.9,0,4.5,0\n80,3.2,0,4.9,3.2\n100,3.3,0,4.9,3.2\n120,3.3,0,4.9,3.2\n140,3.3,3.2,4.9,3.2\n160,3.3,3.2,4.9,3.2\n180,3.3,3.2,4.9,3.2\n')
    r = run(work, "check_startup.py", 1, *['startup.csv', '--low', '3', '--high', '3.6', '--vil', '0.4', '--vih', '2', '--error', '0.01', '--setup-us', '50', '--time-error-us', '2', '--max-gap-us', '20', '--post-us', '30'])
    expect(r["stable_start"]["us"] == "80" and r["setup_margin_us"] == "-12", "二次跌落后重新计时")
    save("off.csv", 'us,vio_v,pin_v\n0,0.10,0.05\n10,0.05,3.30\n20,0.02,0.01\n')
    r = run(work, "check_debug.py", 1, *['off', 'off.csv', '--rail-max-v', '0.2', '--delta-max-v', '2.5', '--pin-min-v', '-0.3', '--error-v', '0.01', '--max-gap-us', '10'])
    expect(r["worst"]["pin_relative"]["margin_v"] == "-0.77", "掉电接收端")
    save("boot.csv", 'us,vio_v,pin_v\n0,3.30,0.10\n10,3.30,0.12\n20,3.30,0.88\n30,3.30,0.12\n40,3.30,2.90\n')
    r = run(work, "check_debug.py", 1, *['strap', 'boot.csv', '--early-us', '10', '--late-us', '15', '--setup-us', '0', '--hold-us', '15', '--skew-us', '0', '--level', 'low', '--threshold-v', '0.8', '--rail-min-v', '3.0', '--rail-max-v', '3.6', '--error-v', '0.01', '--max-gap-us', '10'])
    expect(r["worst"]["strap"]["us"] == "20" and r["checked"] == 3, "绑带保持窗口")


if __name__ == "__main__":
    if sys.version_info < (3, 9):
        sys.exit("请使用 Python 3.9 或更高版本。")
    with tempfile.TemporaryDirectory(prefix="eda test ") as folder:
        check(Path(folder))
    print("离线自检通过 54/54。尚未检查编辑器连接。")
