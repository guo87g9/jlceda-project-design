# 嘉立创 EDA / EasyEDA Pro 电路设计技能

**简体中文** · [English](README.en.md) · [版本发布](https://github.com/guo87g9/jlceda-project-design/releases) · [MIT](LICENSE)

**第一次画板，可以先跑通一盏 LED。已有工程，可以从检查电源路径、网表或成本开始。**

[下载含新示例的源码 ZIP](https://github.com/guo87g9/jlceda-project-design/archive/refs/heads/main.zip) · [从零上手](zh-CN/jlceda-project-design/references/draft.md) · [五块板的工程记录](zh-CN/jlceda-project-design/references/cases.md) · [安装教程](zh-CN/jlceda-project-design/START-HERE.md)

![BB90 三路电源功率板与信号板](docs/boards.png)

## 先画一个小电路

解压源码，打开 zh-CN 下的 jlceda-project-design 文件夹，在地址栏输入 powershell 并回车。使用 Python 3.9+，找不到 python 时可试 py -3。前两步无需嘉立创客户端。

~~~sh
python -B scripts/test_draft.py
python -B scripts/draft.py examples/schematic.json
~~~

看到 OK，再看第二条输出。J1 供电，R1 限流，D1 发光。核对 6 个端点、3 条导线和 geometry_ok。输出为坐标与网络草稿。接入桌面编辑器后还需要选真实器件和封装。

## 从需求到拿到第一块板

| 步骤 | 你给什么或要做什么 | 应拿到的结果 |
|---|---|---|
| 01 明确需求 | 说出输入电压、要带的负载、接口、尺寸、数量、总预算 | 规格表和缺失信息，确认后再画 |
| 02 拆分电路 | 画出供电、控制、测量和保护的关系 | 系统框图、功耗表、接口方向 |
| 03 选料核价 | 核查原厂资料、可买数量、小批价格和替代料 | [物料清单 BOM 与原始预算](zh-CN/jlceda-project-design/references/bom-budget.md)，未批准不涨预算 |
| 04 连接工程 | 打开专业版工程，运行 lceda-pro doctor，确认项目、板和页 | [连接检查与备份](zh-CN/jlceda-project-design/references/first-connect.md) |
| 05 生成原理图 | 先画一小组，核对每个脚号和网络再复制 | [单页连线](zh-CN/jlceda-project-design/references/schematic.md)、电气规则检查、修改前后差异 |
| 06 同步到 PCB | 预览工程变更 ECO，核对新增、删除和换封装 | 正确的焊盘与待连接网络 |
| 07 选择层数与摆位 | 先固定接口和安装孔，再放保护、电源、去耦和信号 | [板框、叠层、禁布区与摆位](zh-CN/jlceda-project-design/references/pcb.md) |
| 08 布线与铺铜 | 先看供电回路，再处理敏感信号和普通连线 | [候选路径与回流检查](zh-CN/jlceda-project-design/references/board-review.md)，重新铺铜 |
| 09 复核设计 | 看设计规则检查 DRC、未连接飞线、实铜、孔距和极性 | 问题清单、修改后回读，未解决项单列 |
| 10 打样准备 | 对比 Gerber 制造图、物料表、贴片坐标 | [制造文件检查](zh-CN/jlceda-project-design/references/exports.md)和最终报价 |
| 11 上电验证 | 确认极性、短路与限流，按安全条件逐路测试 | 电压、纹波、温升和采样记录，记录下次修改依据 |

### 六项绘图能力怎么试

把第二条命令的文件名替换为下表中的示例。每项只生成局部候选，实际工程写入需要编辑器连接、坐标转换和复核。

| 能力 | 输入示例 | 重点看什么 |
|---|---|---|
| 原理图生成 | [LED 模块](zh-CN/jlceda-project-design/examples/schematic.json) | 从给定引脚和网络生成正交连线 |
| 原理图排版 | [同一模块](zh-CN/jlceda-project-design/examples/schematic.json) | 改动 near 再运行，看符号位置与连线如何变化 |
| PCB 布局 | [去耦摆位](zh-CN/jlceda-project-design/examples/place.json) | 锁定 U1，给 C1、C2 找不重叠的位置 |
| PCB 布线 | [障碍绕行](zh-CN/jlceda-project-design/examples/route.json) | 单层网格寻路，封死通道后应失败 |
| BGA 扇出 | [球阵列](zh-CN/jlceda-project-design/examples/bga.json) | 四象限引出与过孔冲突预检 |
| 高速差分 | [一对信号](zh-CN/jlceda-project-design/examples/pair.json) | 生成两条等长折线，实际阻抗和时序另算 |

## 工程展示 · 点击每层放大

以下来自已有工程快照。按物理叠层从顶向下排列，底面未镜像。青色显示走线和铜区，金色为简化焊盘，灰色为过孔。图形按工程数据重绘，异形焊盘、弧线、热焊盘和孔可能简化，省略丝印、阻焊等非铜图层。仅供浏览。案例不代表新脚本自动完成整板，也不代表实板测试通过。

### BB90 三路实验电源 · 六层功率板

253 个组件记录。从输入保护追到三路输出，逐项检查八种开关组合、功率回流和采样分支。先对比 L1 和 L6，再在中间四层跟踪同一个过孔。

L1 TOP | L2 IN1 | L3 IN2
:---: | :---: | :---:
<a href="docs/power-1.png"><img src="docs/power-1.png" width="300" alt="power L1 TOP"></a> | <a href="docs/power-2.png"><img src="docs/power-2.png" width="300" alt="power L2 IN1"></a> | <a href="docs/power-3.png"><img src="docs/power-3.png" width="300" alt="power L3 IN2"></a>

L4 IN3 | L5 IN4 | L6 BOTTOM
:---: | :---: | :---:
<a href="docs/power-4.png"><img src="docs/power-4.png" width="300" alt="power L4 IN3"></a> | <a href="docs/power-5.png"><img src="docs/power-5.png" width="300" alt="power L5 IN4"></a> | <a href="docs/power-6.png"><img src="docs/power-6.png" width="300" alt="power L6 BOTTOM"></a>

### BB90 三路实验电源 · 双层信号板

80 个组件记录。对照上下层检查控制接口、去耦、ADC 参考和回流。

L1 TOP | L2 BOTTOM
:---: | :---:
<a href="docs/signal-1.png"><img src="docs/signal-1.png" width="400" alt="signal L1 TOP"></a> | <a href="docs/signal-2.png"><img src="docs/signal-2.png" width="400" alt="signal L2 BOTTOM"></a>

### WS63 最小系统板 · 双层

48 个组件记录。对照两面检查天线禁布、USB 和供电路径。

L1 TOP | L2 BOTTOM
:---: | :---:
<a href="docs/ws63-1.png"><img src="docs/ws63-1.png" width="180" alt="ws63 L1 TOP"></a> | <a href="docs/ws63-2.png"><img src="docs/ws63-2.png" width="180" alt="ws63 L2 BOTTOM"></a>

### 无刷电机驱动 · 四层

34 个组件记录。对照母线、桥臂和采样回路，区分功率铜和控制线。

L1 TOP | L2 IN1
:---: | :---:
<a href="docs/bldc-1.png"><img src="docs/bldc-1.png" width="360" alt="bldc L1 TOP"></a> | <a href="docs/bldc-2.png"><img src="docs/bldc-2.png" width="360" alt="bldc L2 IN1"></a>

L3 IN2 | L4 BOTTOM
:---: | :---:
<a href="docs/bldc-3.png"><img src="docs/bldc-3.png" width="360" alt="bldc L3 IN2"></a> | <a href="docs/bldc-4.png"><img src="docs/bldc-4.png" width="360" alt="bldc L4 BOTTOM"></a>

### Buck200W · 持续优化记录

从 RevD 主路与孔距复核到 K20 实铜近邻、限流与成本审核。[查看改版依据](zh-CN/jlceda-project-design/references/cases.md)。

<img src="docs/buck-1.png" width="260" alt="Buck200W RevD">

<details><summary>展开六层版图</summary>

L1 TOP | L2 IN1 | L3 IN2
:---: | :---: | :---:
<a href="docs/buck-1.png"><img src="docs/buck-1.png" width="250" alt="buck L1 TOP"></a> | <a href="docs/buck-2.png"><img src="docs/buck-2.png" width="250" alt="buck L2 IN1"></a> | <a href="docs/buck-3.png"><img src="docs/buck-3.png" width="250" alt="buck L3 IN2"></a>

L4 IN3 | L5 IN4 | L6 BOTTOM
:---: | :---: | :---:
<a href="docs/buck-4.png"><img src="docs/buck-4.png" width="250" alt="buck L4 IN3"></a> | <a href="docs/buck-5.png"><img src="docs/buck-5.png" width="250" alt="buck L5 IN4"></a> | <a href="docs/buck-6.png"><img src="docs/buck-6.png" width="250" alt="buck L6 BOTTOM"></a>


</details>

## 安装与工具目录

本次新功能请下载 main 源码。下方独立 ZIP 为历史发布渠道，内容可能较旧。

| 语言 | 独立下载 | 安装与使用 | 技能入口 |
| --- | --- | --- | --- |
| 简体中文 | [中文版 ZIP](https://github.com/guo87g9/jlceda-project-design/releases/latest/download/jlceda-project-design-zh-CN.zip) | [中文教程](zh-CN/jlceda-project-design/START-HERE.md) | [SKILL.md](zh-CN/jlceda-project-design/SKILL.md) |
| English | [English ZIP](https://github.com/guo87g9/jlceda-project-design/releases/latest/download/jlceda-project-design-en.zip) | [Getting started](en/jlceda-project-design/START-HERE.md) | [SKILL.md](en/jlceda-project-design/SKILL.md) |

## 快速安装

[下载 main 最新源码](https://github.com/guo87g9/jlceda-project-design/archive/refs/heads/main.zip)，解压后按语言选择子目录。上表独立 ZIP 对应最近一次正式发布。

选择一种语言，解压后进入含 `SKILL.md` 的 `jlceda-project-design` 文件夹。两个版本共用同一技能名，安装一个即可。如果下载的是整个仓库，请先进入 `zh-CN` 或 `en` 目录。

| 客户端 | 安装命令（Python 3.9+） | 新会话中调用 |
| --- | --- | --- |
| Codex | `python scripts/install.py codex` | `$jlceda-project-design` |
| Claude Code | `python scripts/install.py claude` | `/jlceda-project-design` |

Windows 也可使用 `py -3`，macOS 和 Linux 可使用 `python3`。支持 `--dry-run` 查看安装位置。同名目录已存在时，安装器停止并提示先备份。手动安装和离线自检见[教程](zh-CN/jlceda-project-design/START-HERE.md)。

## 可以这样开始

> 请用 $jlceda-project-design 只读审查我的六层降压板。按输入、保护、开关管、电感、输出和回流逐段查找铜颈，区分电容支路和主电流路径。给出最窄处的层、网络、坐标和实际间距。

| 任务 | 工作方式 |
| --- | --- |
| [新板与改版](zh-CN/jlceda-project-design/references/intake-and-prompts.md) | 分轮确认关键参数，先展示完整设计提示词，用户确认后执行。 |
| [原理图](zh-CN/jlceda-project-design/references/schematic.md) | 从手册和设计意图建立逐脚表，检查符号、封装及网络映射。 |
| [PCB 与制造](zh-CN/jlceda-project-design/references/pcb.md) | 先规划参考面与短回路，核对并联铜、分流孔、Kelvin 采样、补锡开窗和丝印。 |
| [三路电源与双板线束](zh-CN/jlceda-project-design/references/multi-output.md) | 核算全部八种开关组合，按脚号比对电气触点与固定焊盘 |
| [调试器反向供电与启动绑带](zh-CN/jlceda-project-design/references/debug-power.md) | 核对掉电端口电压和复位释放前后的绑带窗口 |
| [热插拔浪涌与复位](zh-CN/jlceda-project-design/references/startup.md) | 分段检查软启动电流、限流上下界和供电稳定到复位释放的余量 |
| [USB-C 受电与边充边用](zh-CN/jlceda-project-design/references/usb-c-sink.md) | 核对正反插、充电支路、公共段电流与压降 |
| [PWM 同步采样](zh-CN/jlceda-project-design/references/sampling.md) | 按通道核算纹波混叠、触发窗口、相位切换余量和换通道后的首样偏差。 |
| [ADC 与射频干扰](zh-CN/jlceda-project-design/references/adc-review.md) | 估算采样建立时间，比较静默、等效负载和发射三组码值，分开统计超时与偏移。 |
| [电源波形](zh-CN/jlceda-project-design/references/rail-review.md) | 检查稳压器输入、输出与负载端同步波形，定位最低裕量。 |
| [电气裕量](zh-CN/jlceda-project-design/references/electrical-review.md)与[板级复核](zh-CN/jlceda-project-design/references/board-review.md) | 检查逻辑电平、I²C 上拉、最小尺寸、候选通路、铜损和差分偏斜。 |
| [晶振](zh-CN/jlceda-project-design/references/crystal.md) | 用到具体器件时，按板层核对护环、过孔、禁布和长度。 |
| [电路仿真](zh-CN/jlceda-project-design/references/simulation.md) | 接入实际求解器或已有结果，按网络压差筛查间距，生成并打开离线 HTML 报告。 |
| [文件核对](zh-CN/jlceda-project-design/references/exports.md) | 对比网表、实体焊盘、物料清单和贴片坐标，输出可追溯的差异。 |

## 运行条件与范围

内置脚本只用 Python 标准库。操作原生工程需要[专业版桌面客户端和可用的 CLI](zh-CN/jlceda-project-design/references/first-connect.md)。仿真模型、求解器和设计文件由项目提供。报告工具不会凭空生成仿真数据。离线检查及 DRC 不能替代实物温升、耐压或环路验证。

本项目为社区技能，按 [MIT 许可证](LICENSE) 开源。各指南注明了参考资料。提交问题时请附客户端版本、已脱敏的输入示例、预期结果与实际现象。
