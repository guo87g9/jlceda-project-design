# 嘉立创 AI 画电路 · 简体中文版安装与使用

原理图自动生成与排版、PCB 自动布局与布线、BGA 扇出、高速差分候选先读[模块草图](references/draft.md)，按[工程案例](references/cases.md)选检查项，改图后执行[一致性检查](references/relayout.md)。输出仅为候选，禁止未经复核直接写入。

这是一个可复制的电路设计技能包，供能读取本地技能的 AI 助手使用。它提供原理图设计、PCB 布局布线、改版和交付检查流程，附带离线检查脚本。默认用简体中文提问、编写设计提示词、说明审查结果和输出仿真报告。命令、料号、位号、网络名与 JSON 字段保持原样，便于在原工程中定位。压缩包不含 EDA 客户端、器件库、账号、授权密钥或真实工程。

## 一、选一种安装方式

解压后找到含 `SKILL.md` 的 `jlceda-project-design` 文件夹。**手动复制和命令安装任选一种**。如果已装同名技能，请先比较并备份旧版，避免丢失个人规则。

| 使用环境 | 把整个 `jlceda-project-design` 文件夹复制到 | 在新会话中调用 |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills) 个人使用 | `~/.agents/skills/` | `$jlceda-project-design` |
| [Claude Code](https://code.claude.com/docs/en/skills) 个人使用 | `~/.claude/skills/` | `/jlceda-project-design` |
| 团队项目使用 | 仓库中的 `.agents/skills/` 或 `.claude/skills/`，依客户端选择 | 同上 |

`~` 代表当前用户的主目录，Windows 文件资源管理器中可输入 `%USERPROFILE%`。目录不存在就创建。复制完成后应为 `skills/jlceda-project-design/SKILL.md`，避免多套一层同名文件夹。只复制 `SKILL.md` 会遗漏附带工具。其他兼容 Agent Skills 的应用按其文档导入，在该应用允许读取文件和执行命令时才能运行对应工具。

**命令安装**适用于默认个人目录。需要 Python 3.9 或更高版本，不需要 pip 或管理员权限。进入包含 `SKILL.md` 的文件夹，按你的客户端只执行一条。Windows 可用 `py -3` 代替 `python`，macOS 或 Linux 通常用 `python3`。

```text
python scripts/install.py codex
```

```text
python scripts/install.py claude
```

可在命令末尾加 `--dry-run` 预览路径。安装器只复制随包列出的文件，检测到目标冲突会停止，不会替你更新、删除或合并。使用自定义技能目录的用户请手动复制。安装后打开新会话，若没有识别到，检查目录层级和是否有同名副本，再重启客户端。

## 二、用 30 秒做一次离线自检

在解压或安装后的技能文件夹运行以下命令，也可以直接让助手“找到这个技能的 `scripts/selftest.py` 并运行，告诉我哪些通过了”。

```text
python scripts/selftest.py
```

看到 `离线自检通过 54/54` 说明接线、网表、装配、电气裕量、PCB、波形、ADC、PWM、USB-C、启动、调试和三路供电的示例符合预期。仅在临时目录使用合成数据，不联网，不操作工程。未验证编辑器连接或真实硬件。没有 Python 仍可手动安装和使用指南。

升级旧版时先将原技能完整备份到技能搜索目录以外，保留本地修改。把旧版移出搜索目录后安装新版，复核差异再合并自定义规则。每次只启用一种语言。

## 三、第一次使用

把下列文字接在上表的调用命令后。用户可以按自己的项目修改，技能不预设工程目录、板层、芯片、电压或加工厂。

- **新板**　我想做一块温湿度传感器板。先分轮问清需求，给我看完整设计提示词，我确认后再开始。
- **查现有板**　只读检查我提供的原理图和 PCB，重点看连接器方向、供电和封装脚序。列出具体位号与依据，不改工程。
- **核对文件**　对比我提供的 BOM 和贴片坐标，列出少件、重复位号、封装不一致和无法判断的项目。
- **检查连接**　只检查我的专业版桌面客户端和 CLI 是否可用，列出版本、连接状态和缺少的条件，不打开工程、不切换模式。

- [三路电源与线束](references/multi-output.md) · [USB-C 受电](references/usb-c-sink.md) · [启动时序](references/startup.md) · [调试反灌](references/debug-power.md)
- **同步采样**　用[采样时序工具](references/sampling.md)复核 Buck 开关频率与 ADC 混叠，按最坏占空比检查每一路采样，比较不同前驱后的首样差。
- **仿真**　先用本项目的真实模型与输入计算，按[仿真与报告](references/simulation.md)生成并自动打开离线网页。报告器支持 Python 3.9+；求解器、模型和数据由项目指定。
- **丝印**　保留电阻、电容轮廓和电容极性，成板不印位号，装配图保留位号。另做中文板面时，先检查中文笔画、开窗和底面方向。
- **大电流**　逐层检查功率回路与返回路径，先优化裸铜及分流孔。空间不足时比较局部补锡与同网绝缘粗线，附正反面标注图。
- **晶振**　实际选用晶振后再按[晶振布线](references/crystal.md)查对应芯片及晶体要求，分双层和多层复核。

## 四、需要真正操作 EDA 时

安装与系统匹配的[嘉立创 EDA 专业版](https://lceda.cn/page/download)或 [EasyEDA Pro](https://easyeda.com/page/download) 桌面客户端，并使用能访问它和项目文件的本地 AI 助手。客户端版本需带有可用的 CLI。详见[连接与恢复](references/first-connect.md)。有些远程会话或受限应用只能读取附件，可先导出文件进行审查。技能包本身没有独立绘图引擎。

将项目专有要求保留在本项目说明文件中。对外分享原始压缩包即可，勿把工程备份、客户文件、个人配置或执行记录一起打包。
