# 嘉立创 EDA / EasyEDA Pro 电路设计技能

**简体中文** · [English](README.en.md) · [版本发布](https://github.com/guo87g9/jlceda-project-design/releases) · [MIT](LICENSE)

让 Codex、Claude Code 等能使用本地技能的 AI 助手参与电路设计：从确认需求、核对原理图引脚到检查多层 PCB 的真实铜皮、回流和制造文件。可以只检查导出文件，也可以在已连接的专业版桌面客户端中操作工程。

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
