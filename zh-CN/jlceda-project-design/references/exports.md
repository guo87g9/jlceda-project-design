# 离线复核网表、BOM 和位置表

[check_exports.py](../scripts/check_exports.py) 仅用 Python 3.9+ 标准库，仅读取导出文件，向标准输出写 UTF-8 JSON。无网络调用，不修改工程。下例中的脚本路径相对 `SKILL.md` 所在目录，输入文件用实际路径替换。代理应传入解析后的绝对路径并保留原文件、来源、修订和转换记录。根据系统选择 `python`、`python3` 或 `py -3`。

```text
python -B scripts/check_exports.py nets "预期连接.csv" "schematic.enet"
```

每次运行后立即取退出码，PowerShell 用 `$LASTEXITCODE`，Bash 或 zsh 用 `$?`。`0` 表示所比较的字段一致，`1` 表示有差异，`2` 表示输入或参数无法可靠比较，需先修复。其他非零或无有效 JSON 时查执行环境。保存记录时用新文件名，不覆盖输入和旧证据。表格支持带或不带 BOM 的 UTF-8、带 BOM 的 UTF-16，分隔符为逗号或制表符。表头按下文拼写，含英文逗号的字段用双引号包裹。

## 逐脚对比

一侧来自设计意图、已确认的旧版或原理图，另一侧来自独立回读的原理图或 PCB。确认板、页范围、版本、变体和标识映射一致，不能拿同一导出物的两个副本作证。两边各可用下列形式。

- `.enet` 或 `.json` 使用 JLCEDA 格式的 `components → props.Designator / pinInfoMap`，脚号取 `number`，缺失时取键。所有列出的器件都参与对比，不自动删除未转板或未入 BOM 的项。参见 [EasyEDA 网表结构](https://github.com/easyeda/easyeda-schematic-review-skill/blob/e025efc9dae1bd7018b4184426a0ee234ba2f811/references/netlist-format.md)。
- 规范 CSV 每脚一行，列为 `ref,pin,net` 或 `位号,引脚,网络`。引脚号按字符串保留前导零和字母。支持以下示例。只有确实记录为空网才留空，未查的脚不能填成空网来凑数。
- 分组 CSV 可用 `网络,焊盘数,焊盘`，末列如 `"C1.1,U1.3"`，一行一组，计数必须吻合。标识本身含点号时改为逐脚 CSV。

```csv
ref,pin,net
J1,1,VCC
J1,2,GND
C1,1,VCC
C1,2,GND
```

```text
python -B scripts/check_exports.py nets '原理图.enet' 'PCB.enet'
python -B scripts/check_exports.py nets '网络连通.csv' '飞针逐盘.csv' --physical
```

- `differences` 给出位号、脚号和两边网络。`null` 表示该脚在这边缺失，`""` 表示存在但为空网。`blank_actual_pins` 仍需结合显式 NC 和原厂要求判断。`split_candidates`、`merge_candidates` 是共同脚位上观察到的一对多或多对一网名关系，逐条确认。改名、自动网名、大小写变化仍会报差异，不能仅凭此断定断路或短路。
- 默认每个位号与脚号只能出现一次。遇多单元、同脚分盘、符号到封装异号或非 PCB 件时，先核对分组、器件 ID 和转换表。按核实的关系生成两份同口径 CSV，保留原始数、归并明细和未映射对象。遇未知结构、Protel2 或仿真网表，重新导出或用已验证的对应解析器转换，不能仅改扩展名。
- `--physical` 仅用于两侧都是**每实体焊盘一条**的 CSV/TSV 或等价分组表，按位号和脚号保留每个同网焊盘的数量，同号异网拒绝比较。飞针文件要先按焊盘实体 ID 或可核验的面别、孔型、坐标、位号和脚号归并双面同一插件孔的重复记录，取飞针侧实际网名。异坐标同脚号不能合并。未分配焊盘单独核对，若不在另一侧统计内，明确列出排除数与原因。脚数及焊盘数相同也不证明几何位置或实铜连通。

`getNetlistFile` 的 `JLCEDA_PRO` 枚举值可能为 `JLCEDA`，查安装版 `doc api`，核对实际返回文件。原理图 Source 写后先等画布，保存交付前还需等持久化。不能依靠 `designRule.netRule` 计数代替真实引脚。

### 飞针对照表转换示例

仅适用于已有“飞针文件逐条比对”表，且已确认双面插件盘在原始飞针数据中每个实体重复两次、其它各一次的情形。先用孔型、位置和两面焊盘投影确认，原始插件记录的层字段可能两条都为 T。不同导出格式先建立独立映射，不套用此计数。下面的示例在该对照表目录运行，输出新文件后再与 `网络连通.csv` 作 `--physical` 对比。输入的工程网络列只用于区分未分配盘，实际比对取飞针网络列。

```python
import csv
from collections import defaultdict
from pathlib import Path

pads = defaultdict(list)
with Path("飞针文件逐条比对.csv").open(encoding="utf-8-sig", newline="") as src:
    for row in csv.DictReader(src):
        key = tuple(row[k] for k in ("焊盘", "焊盘面", "距左边mm", "距下边mm"))
        pads[key].append((row["工程网络"], row["飞针网络"]))
assigned, unused = [], {}
for (pad, side, x, y), values in pads.items():
    expected = {"双面": 2, "正面": 1, "背面": 1}.get(side)
    if len(values) != expected or len(set(values)) != 1 or pad.count(".") != 1:
        raise ValueError((pad, side, x, y, values))
    design, actual = values[0]
    if not design or not actual or not x or not y:
        raise ValueError((pad, side, x, y, values))
    if design == "未分配":
        if actual in unused:
            raise ValueError(("未分配盘共用编号", actual))
        unused[actual] = (pad, side, x, y)
    else:
        assigned.append([*pad.split("."), actual])
if not assigned or set(unused).intersection(line[2] for line in assigned):
    raise ValueError("没有可对比记录或未分配编号与有网焊盘冲突")
print("已分配实体数", len(assigned), "未分配实体数", len(unused), unused)
with Path("飞针逐盘.csv").open("x", encoding="utf-8-sig", newline="") as dst:
    csv.writer(dst).writerows([["ref", "pin", "net"], *assigned])
```

代码只验证转换所需的字段和重复次数。若原始报告已按工程网名回填或无法还原飞针侧数据，须注明非独立证据。

## 装配对比

```text
python -B scripts/check_exports.py assembly 'BOM.csv' '坐标.csv' --unit mm
python -B scripts/check_exports.py assembly 'BOM.csv' '位置参考.csv' --placement-only 'TP1=已核实为裸测试焊盘'
```

| 内容 | 支持的表头，每项选一个 |
| --- | --- |
| 两表必需 | `Designator / 位号 / ref`，`Footprint / 封装 / footprint` |
| 两表可选 | `Supplier Part / 立创编号 / 商城编号 / LCSC`。两侧均有值时比较，查看 `supplier_parts_compared` 覆盖数 |
| BOM 必需 | `Quantity / 数量 / 装用数 / qty`，按一块板、一种装配方案展开位号后核数量 |
| 坐标必需 | `Mid X / 原点X_mm / X_mm / x` 和同形式 Y 列，`Layer / 正反面 / 面别 / side`，`Rotation / EDA角度 / 角度 / rotation` |

位号匹配忽略英文大小写。BOM 可用空格、逗号、分号或顿号分组，范围写法先人工核实并展开。坐标每位号一行，层别支持 T/B、Top/Bottom、顶面/底面或正面/背面。坐标带 mm、mil 后缀或表头带 `_mm` 时可自动识别，裸数按原始依据传 `--unit mm` 或 `--unit mil`，禁止混用。脚本只查坐标/角度数值、层别与单位，不验证原点、正负方向、封装旋转定义或板框内外。

先看完整差异，再对明确的单侧位号逐个加 `--bom-only '位号=依据'` 或 `--placement-only '位号=依据'`。可重复指定，不支持全局忽略。过期、反向、重复和无理由例外报错。DNP、手焊、外购和测试点按实际装配清单判断。两表同时漏掉的器件、相同位号下选错的料、仓库库存及厂家上传兼容性仍需独立核验。[BOM 与坐标复核思路](https://github.com/jackwang988/jlceda-pcb-ai-workflow/blob/4d7068f242749087e3c1ace6b6d3469946756026/references/bom-cpl.md)
