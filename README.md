# 嘉立创 EDA / EasyEDA Pro 电路设计技能

**简体中文** · [English](README.en.md) · [版本发布](https://github.com/Namouhu/jlceda-project-design/releases) · [MIT](LICENSE)

**第一次画板，可以先跑通一盏 LED。已有工程，可以从检查电源路径、网表或成本开始。**

[下载含新示例的源码 ZIP](https://github.com/Namouhu/jlceda-project-design/archive/refs/heads/main.zip) · [从零上手](zh-CN/jlceda-project-design/references/draft.md) · [五块板的工程记录](zh-CN/jlceda-project-design/references/cases.md) · [安装教程](zh-CN/jlceda-project-design/START-HERE.md)

## 先问清楚，再动手画板

**分轮提问 → 助手写完整设计提示词 → 展示预算明细 → 用户确认范围与费用 → 开始设计**

只知道大致用途也能开始。先告诉助手你想做什么，接下来的问题由它根据你的回答逐步提出。每轮只问少量关键问题，已给过的数据直接沿用。

| 先聊什么 | 例如 | 得到什么 |
|---|---|---|
| 用途和边界 | 给谁供电？同时带几路负载？最高输入是多少？ | 工作范围、最坏工况、必须保护的对象 |
| 数量与费用 | 做几套？预算含不含打板、贴装和运费？ | 原始上限、费用范围、各模块分配 |
| 技术与结构 | 哪些接口不能动？是否手焊？精度和外壳有什么限制？ | 候选器件、板框、层数及取舍 |
| 如何验收 | 有哪些仪器？本轮交付到哪一步？ | 测试点、合格依据与停止点 |

**[查看一份完整的设计提示词和逐项预算](zh-CN/jlceda-project-design/references/design-brief.md)** · [选型与预算规则](zh-CN/jlceda-project-design/references/bom-budget.md)

五套双通道采集板的教学算例，人民币，以下均为假设价格。

| MCU | 稳压保护 | 两路前端 | 接口阻容 | 裸板 | 运费 | 整批预估 | 每套 | 原始上限 | 余量 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 40 | 15 | 20 | 20 | 20 | 10 | **125** | **25** | **150** | **25** |

每次改版都保留最早预算，列出上版金额、本版金额和差额。缺少报价的器件单列。**同意技术方案不会自动提高预算。**

> 可以直接这样说：我想做一块采集板，第一次画 PCB。请先分几轮问我需要做什么，再帮我写出整份设计提示词，列出关键参数、成本、替代料和测试方案。等我确认后再开始画。

## 从提出需求到实测改进

~~~mermaid
flowchart TD
 A[分轮确认用户需求] --> B[系统架构设计] --> C[电气参数与边界估算]
 C --> D[元器件选型与预算控制] --> E[展示完整提示词和预算]
 E --> F{用户确认}
 F -->|调整| A
 F -->|确认| G[详细计算与原理图绘制] --> H[电气与网表检查]
 H --> I[PCB 布局布线] --> J[制造文件复核]
 J --> K[实物焊接与限流上电] --> L[采集实际测试数据]
 L --> M[故障分析与设计改进] --> N[记录经验和复测条件]
 N -.下一版.-> A
~~~

焊接、上电和测量由操作人员完成。助手可准备步骤、分析提供的数据并整理改版记录。确认前只做需求澄清和必要的只读资料核对，估算采用已提供的资料。

## 功能清单

点击展开。**脚本**需要提供相应输入，**复核**由助手结合数据手册、实际工程和测量证据完成。**候选**需要在编辑器复查后才能用于设计。

<details>
<summary><b>01　原理图设计与改版</b> · 从接口定义到网表一致性</summary>

| 环节 | 已有功能 | 入口 |
|---|---|---|
| 需求梳理 | 多轮问答、规格归纳、系统架构与模块划分、确认执行范围 | [复核](zh-CN/jlceda-project-design/references/intake-and-prompts.md) |
| 逐脚设计 | 查原厂资料、核对型号、封装、脚序、供电、未用脚与接口方向 | [复核](zh-CN/jlceda-project-design/references/schematic.md) |
| 模块绘制 | 根据指定引脚和网络生成单页连接，计算位置与正交走线 | [候选](zh-CN/jlceda-project-design/references/draft.md) |
| 连线预检 | 检查连线端点、接点、交叉和分离网络组 | [脚本](zh-CN/jlceda-project-design/scripts/check_wires.py) |
| 改版审查 | 按脚核对断接、错接、误并、物料、封装与不贴装状态，复查对齐与可读性 | [脚本与复核](zh-CN/jlceda-project-design/references/relayout.md) |
| 同步 | 预览 ECO、确认变更对象，保存后重新读取，续画旧工程 | [复核](zh-CN/jlceda-project-design/references/first-connect.md) |

</details>

<details>
<summary><b>02　PCB 布局与布线</b> · 层数、回流、温升与制造间距</summary>

| 环节 | 已有功能 | 入口 |
|---|---|---|
| 叠层与布局 | 比较双层、四层、六层的电流、散热、EMI 与密度要求，规划电源、完整地与功能分区 | [复核](zh-CN/jlceda-project-design/references/pcb.md) |
| 摆位和寻路 | 比较候选摆位、路径长度、过孔代价、回流条件，筛选单层绕障候选 | [脚本](zh-CN/jlceda-project-design/scripts/board_review.py) |
| 密集封装与差分 | BGA 四象限引出、过孔碰撞筛查、双线折线草稿，另核参考平面与偏斜 | [候选](zh-CN/jlceda-project-design/references/draft.md) |
| 安全间距 | 分开检查空气间隙、爬电距离、实际规则与给定阈值 | [脚本与复核](zh-CN/jlceda-project-design/references/board-review.md) |
| 大电流 | 铜损与温升估算、最窄铜颈、并联铜层分流、接地与散热过孔、补锡开窗及导线补强 | [复核](zh-CN/jlceda-project-design/references/pcb.md) |
| 晶振与板面 | 晶振起振条件、引线与包地适用性，丝印方向、极性、位号和装配视图 | [复核](zh-CN/jlceda-project-design/references/crystal.md) |

</details>

<details>
<summary><b>03　电源设计</b> · 多路供电、浪涌、热回路与复位</summary>

| 环节 | 已有功能 | 入口 |
|---|---|---|
| 开关电源 | 按 Buck、Boost 或升降压实际拓扑核查电流通路、去耦、开关节点、反馈与 Kelvin 引出 | [复核](zh-CN/jlceda-project-design/references/pcb.md) |
| 多路输出 | 三路八种开关组合、共享输入功率、重复通道、双板连接器与逐脚线束 | [脚本与复核](zh-CN/jlceda-project-design/references/multi-output.md) |
| 上电 | 热插拔浪涌、限流、负载开关软启动、二次跌落、欠压与复位释放时间 | [脚本与复核](zh-CN/jlceda-project-design/references/startup.md) |
| 动态负载 | 对齐同步波形，核算稳压器输入输出、LDO 压差与负载端余量 | [脚本](zh-CN/jlceda-project-design/scripts/check_rail.py) |
| USB 供电 | CC、VBUS 电流与压降、正反插、充电和边充边用路径 | [复核](zh-CN/jlceda-project-design/references/usb-c-sink.md) |

</details>

<details>
<summary><b>04　ADC 采样与干扰排查</b> · 找出偏移、首样异常和电源噪声</summary>

| 环节 | 已有功能 | 入口 |
|---|---|---|
| 采样建立 | 源阻抗、采样保持时间、RC 滤波和参考电压，按输入条件判断裕量 | [脚本与复核](zh-CN/jlceda-project-design/references/adc-review.md) |
| 原始数据 | 分组比较码值、偏移与波动，分开统计读取失败、通道切换和首样异常 | [脚本](zh-CN/jlceda-project-design/scripts/check_adc.py) |
| PWM 与混叠 | 触发窗口、逐通道间隔、纹波与谐波折叠频率、占空比变化 | [脚本](zh-CN/jlceda-project-design/scripts/check_sampling.py) |
| 射频干扰 | 对比发射前后供电跌落、模拟与数字回流、参考端及输入端波形 | [复核](zh-CN/jlceda-project-design/references/rail-review.md) |

可用于电压电流采集、电池监测、电机控制、传感器、无线终端及多通道 MCU 采样。结论取决于实际输入数据。

</details>

<details>
<summary><b>05　嵌入式硬件与调试</b> · 上电不启动、下载失败和反向供电</summary>

| 环节 | 已有功能 | 入口 |
|---|---|---|
| MCU 最小系统 | 电源域、晶振与外部时钟、复位、启动绑带、SWD/JTAG、自动下载 | [复核](zh-CN/jlceda-project-design/references/debug-power.md) |
| 接口电平 | 推挽 GPIO 高低电平裕量、I²C 上拉阻值区间和不同电源域 | [脚本](zh-CN/jlceda-project-design/scripts/check_limits.py) |
| 掉电异常 | 检查调试器或串口反灌、关机仍亮、绑带采样窗口与复位时序 | [脚本](zh-CN/jlceda-project-design/scripts/check_debug.py) |
| 插拔故障 | 分别核对 Type-C 正反插、数据脚、受电和拔线复位路径 | [复核](zh-CN/jlceda-project-design/references/usb-c-sink.md) |

</details>

<details>
<summary><b>06　器件选型和预算控制</b> · 常备低价料、替代与多轮改版</summary>

| 环节 | 已有功能 | 入口 |
|---|---|---|
| 选型与询价 | 先满足规格，优先量大常备通用料，按实际小批量核对库存、阶梯价和起订量 | [复核](zh-CN/jlceda-project-design/references/bom-budget.md) |
| 缺货与降本 | 比较总采购价、交期和替代方案。已打板时逐项核实同封装、焊盘、引脚、功能与极性 | [复核](zh-CN/jlceda-project-design/references/schematic.md) |
| 预算 | 保留原始上限和批准记录，分开列单板、整套和整批，计入重复通道、线束和未报价项 | [脚本](zh-CN/jlceda-project-design/scripts/check_bom_budget.py) |
| 改版 | 展示上轮与本轮差额、贵料原因和节省额。未明确批准增加金额与范围时暂停超支方案 | [流程](zh-CN/jlceda-project-design/references/design-brief.md) |

</details>

<details>
<summary><b>07　仿真、制造与交付</b> · 从设计文件到实物复测</summary>

| 环节 | 已有功能 | 入口 |
|---|---|---|
| 仿真 | 使用已有模型与求解器，或读取已完成结果，生成本地 HTML 报告 | [脚本](zh-CN/jlceda-project-design/references/simulation.md) |
| 文件一致性 | 原理图与 PCB 网表、实体焊盘、BOM、贴片坐标、已装与不贴装状态核对 | [脚本](zh-CN/jlceda-project-design/references/exports.md) |
| 打样前 | 复查 Gerber、钻孔、板框、阻焊、正反面预览、原生 DRC 和飞线 | [复核](zh-CN/jlceda-project-design/references/pcb.md) |
| 工程保护 | 修改前备份、确认版本与页面、断线后恢复、保存后重读和比对 | [流程](zh-CN/jlceda-project-design/references/first-connect.md) |
| 实测改进 | 记录仪器和工况、测量点、复现方法、原因假设、修改前后同条件数据与遗留问题 | [复核](zh-CN/jlceda-project-design/references/rail-review.md) |

</details>


![BB90 三路电源功率板与信号板](docs/power-1.png)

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

以下 20 张图由嘉立创 EDA 专业版 4.1.148 逐层截取原生 PCB 画布，按物理叠层从顶向下排列，底层未镜像。颜色由编辑器的网络和图层配置决定。保留板框及多层焊盘。截图供浏览，实际生产以复核后的制造文件为准。

### 3D 装配预览

WS63 | Buck200W RevD
:---:|:---:
<a href="docs/ws63-3d.png"><img src="docs/ws63-3d.png" width="215" alt="WS63 3D"></a> | <a href="docs/buck-3d.png"><img src="docs/buck-3d.png" width="425" alt="Buck200W RevD 3D"></a>

已有工程的 3D 预览，Buck 图截取自编辑器画布区域。模型外观仅供参考，不能据此认定装配间隙或实测性能。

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

首次安装可直接下载下方对应语言的独立 ZIP。需要查看工程截图和最新开发内容时可下载 main 源码。

| 语言 | 独立下载 | 安装与使用 | 技能入口 |
| --- | --- | --- | --- |
| 简体中文 | [中文版 ZIP](https://github.com/Namouhu/jlceda-project-design/releases/latest/download/jlceda-project-design-zh-CN.zip) | [中文教程](zh-CN/jlceda-project-design/START-HERE.md) | [SKILL.md](zh-CN/jlceda-project-design/SKILL.md) |
| English | [English ZIP](https://github.com/Namouhu/jlceda-project-design/releases/latest/download/jlceda-project-design-en.zip) | [Getting started](en/jlceda-project-design/START-HERE.md) | [SKILL.md](en/jlceda-project-design/SKILL.md) |

## 快速安装

[下载 main 最新源码](https://github.com/Namouhu/jlceda-project-design/archive/refs/heads/main.zip)，解压后按语言选择子目录。上表独立 ZIP 对应最近一次正式发布。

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
