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


if __name__ == "__main__":
    if sys.version_info < (3, 9):
        sys.exit("请使用 Python 3.9 或更高版本。")
    with tempfile.TemporaryDirectory(prefix="eda test ") as folder:
        check(Path(folder))
    print("离线自检通过 8/8。尚未检查编辑器连接。")
