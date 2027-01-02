"""将嘉立创电路设计技能复制到当前用户的技能目录。"""
import argparse
import os
from pathlib import Path
import sys

NAME = "jlceda-project-design"
ROOT = Path(__file__).resolve().parent.parent
# Copy only the published files. Write SKILL.md last so incomplete copies stay inactive.
FILES = (
    "references/design-brief.md",
    "scripts/draft.py",
    "references/draft.md",
    "references/cases.md",
    "scripts/check_relayout.py",
    "references/relayout.md",
    "scripts/test_draft.py",
    "examples/schematic.json",
    "examples/place.json",
    "examples/route.json",
    "examples/bga.json",
    "examples/pair.json",
    "scripts/check_bom_budget.py",
    "references/bom-budget.md",

    "LICENSE", "START-HERE.md", "agents/openai.yaml", "references/first-connect.md",
    "references/intake-and-prompts.md", "references/schematic.md", "references/pcb.md",
    "references/exports.md", "scripts/check_exports.py", "scripts/check_wires.py",
    "references/crystal.md", "references/simulation.md",
    "scripts/simulate.py", "assets/simulation.html",
    "references/electrical-review.md", "scripts/check_limits.py",
    "references/board-review.md", "scripts/board_review.py",
    "references/rail-review.md", "scripts/check_rail.py",
    "references/adc-review.md", "scripts/check_adc.py",
    "references/sampling.md", "scripts/check_sampling.py",
    "references/usb-c-sink.md", "references/startup.md", "scripts/check_startup.py",
    "references/debug-power.md", "scripts/check_debug.py",
    "references/multi-output.md", "scripts/check_supply.py",
    "scripts/selftest.py", "scripts/install.py", "SKILL.md",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", choices=("codex", "claude"))
    parser.add_argument("--dry-run", action="store_true", help="只检查文件并显示安装位置")
    args = parser.parse_args()
    home = Path.home()
    target = home / (".agents" if args.client == "codex" else ".claude") / "skills" / NAME
    candidates = [target]
    if args.client == "codex":
        candidates.append(Path(os.environ.get("CODEX_HOME") or home / ".codex") / "skills" / NAME)
    print("目标目录：", target)
    payload = {}
    for relative in FILES:
        src = ROOT / relative
        if src.is_symlink() or ROOT not in src.resolve().parents:
            raise ValueError(f"文件位置异常： {relative}")
        payload[relative] = src.read_bytes()
        if not payload[relative]:
            raise ValueError(f"空文件： {relative}")
    for path in candidates:
        if path.exists() or path.is_symlink():
            sys.exit(f"已存在同名技能： {path}\n请先核对并备份现有版本，未覆盖文件。")
    if args.dry_run:
        print("压缩包文件齐全，本次未安装。")
        return
    target.mkdir(parents=True, exist_ok=False)
    for relative, data in payload.items():
        dest = target / relative
        dest.parent.mkdir(exist_ok=True)
        with dest.open("xb") as out:
            out.write(data)
        if dest.read_bytes() != data:
            raise OSError(f"复制后文件不一致： {relative}")
    print("已安装", NAME, "到", args.client)


if __name__ == "__main__":
    if sys.version_info < (3, 9):
        sys.exit("请使用 Python 3.9 或更高版本。")
    sys.stdout.reconfigure(errors="backslashreplace")
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(f"安装失败： {exc}")
