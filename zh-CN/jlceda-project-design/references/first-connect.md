# 首次连接、读写与恢复

## 按任务查环境

- 规划、手册审查、已有导出物的离线检查不需要编辑器。Python 辅助脚本只用标准库，先确认可用命令为 Python 3.9 或以上。没有 Python 时仍可按表格和原生工具核对可见项，明确缺失的自动检查。
- 操作原生工程需要能运行本地命令、能访问目标文件和专业版桌面客户端的环境。远程容器、网页聊天、WSL 或远程终端可能看不到桌面端。优先到实际运行客户端的一侧执行。无法访问时说明具体缺口，继续可做的离线部分，不能声称已保存。
- 根据用户使用的发行版发现 `lceda-pro`（嘉立创）或 `easyeda-pro`（国际版）。若两者同时存在，按项目和用户指定的版本选择，无法确定时才询问。PATH 未配置时查应用安装位置或用户给出的可执行文件，核实发行方，带空格的路径作为单个参数传入。勿从当前项目目录盲目运行同名文件。

## 发现与诊断

PowerShell 下先列出候选路径，核实后再对选中的一项运行第二段。下例假定使用国内版，国际版替换命令名。如果目标程序不在 PATH，将 `$edaCli` 设为已核对的完整路径。

```powershell
Get-Command -Name lceda-pro,easyeda-pro -CommandType Application -ErrorAction SilentlyContinue
```

```powershell
$edaCli = (Get-Command -Name lceda-pro -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
$doctorText = & $edaCli doctor | Out-String
$doctorExit = $LASTEXITCODE
$doctor = $doctorText | ConvertFrom-Json -ErrorAction Stop
$doctorText
```

Bash 或 zsh 下先分别发现命令。选定客户端后再诊断，下面以国际版为例。

```sh
command -v lceda-pro
command -v easyeda-pro
```

```sh
eda_cli=easyeda-pro
doctor_text=$("$eda_cli" doctor)
doctor_exit=$?
printf '%s\n' "$doctor_text"
```

查[嘉立创官方指南](https://prodocs.lceda.cn/public/docs/cli-for-ai.html)及 [EasyEDA CLI 发行版说明](https://github.com/easyeda/easyeda-cli-skill)。只有用户需要安装时才按对应发行版和平台查[嘉立创专业版](https://lceda.cn/page/download)或 [EasyEDA](https://easyeda.com/page/download)。不要指定固定版本、降级已有客户端或安装同名第三方包。安装或更改客户端遵守用户授权和系统提示。

检查进程退出码、完整 JSON、`ok`、连接状态、版本匹配和返回通道。字段以本机为准。`connected=false` 时还没有可用端点，外层成功不能证明连接。以下命令均是传给选中程序的参数，如 PowerShell 的 `& $edaCli --help`、Bash 的 `"$eda_cli" --help`。

1. 先查 `--help`、`session list` 和 `open --help`。查不到会话不代表用户没有窗口。避免重复打开同一同步工程。确实需要新端点时，按帮助打开空编辑器，支持隐藏模式且任务适用时才传 `--headless true`。记录新会话 ID，再运行 `doctor`。版本不合或仍未连通时暂停工程写入。
2. 用 `mode query` 或本机帮助列出的方式读取模式。沿用满足项目要求的模式。若用户需要本地工程和在线查库，可核实半离线模式是否适用。切换全局模式可能影响所有窗口且重启后保留，先说明并确认，切换后复读。
3. 按当前任务确认新工程目录或已有工程身份。禁止默认沿用别人的路径、版本、项目名、会话 ID 和个人账号。

## 调用前查本机接口

通过当前可执行文件查以下参数，核实可用的类、方法和调用选项。

```text
doc api --search getGeometry
doc api --class-name SCH_SourcePin --method-name getGeometry
invoke --help
```

按 `callPath` 和签名使用接口。大段 JS 优先 `invoke --session <id> --code-file <path>`，把参数作为对象传入。调用内显式检查 `false`、`undefined`、嵌套 `ok`、异常和预期数量。禁止并发改写同一文档。Source 操作用目标工程、原理图和页的明确标识，图元 ID 连同页 ID 一起保存。跨页和切换 PCB 后重新确认当前文档，避免误用上一页选区或坐标系。

以下四种等待方式参考 [EasyEDA CLI 技能](https://github.com/easyeda/easyeda-cli-skill/blob/0bbcd31e0903db6b4ca2db35129d8a68fea27bb0/SKILL.md)。旧版本可能缺少接口，先查 `doc api`。下表是不同操作需要的等待条件，按依赖选择。

| 接下来要用什么 | 调用和判断 |
| --- | --- |
| 工程树 | `eda.dmt_Project.waitForReady(projectUuid, timeoutMs)`。返回 false 时查超时或工程被切走，勿按空工程重新创建 |
| 已打开的标签页 | `eda.dmt_EditorControl.waitForDocumentReady(tabId, timeoutMs)`。延迟加载页先激活，返回 true 后再取画布 |
| 原理图网表、DRC、区域或渲染 | 先 await 每批写入并查结果，激活原理图，再 `eda.sch_Document.waitForAllDocsConsistent({timeoutMs:60000})`。`ok=false` 且 `timeout=false`、耗时为零时查编辑器是否激活，超时则查 details |
| 原理图 Source 写入后的磁盘状态 | `eda.sch_SourceDocument.waitForPersistReady({projectId})`。检查返回值，`PERSIST_TIMEOUT` 可加长等待后复核一次，`PERSIST_FAILED` 先查故障。云端 `notApplicable` 不证明本机有文件 |

上述原理图等待不证明 PCB 已保存或铺铜已刷新。若接口缺失，查当前版本支持的保存、回读、重开和独立导出方式，用目标计数、关键网及文件内容复核。固定休眠或文件时间戳不足以证明成功。

## 中断或恢复现场

1. 读取上次回执、备份、任务会话 ID 与本次会话列表。`origin=cli` 也可能属于其他任务。记录用户原有窗口，不对它们执行 close、abort、stop。
2. 对照当前路径、工程 UUID、板、页和目标对象。目标已实现就验证后跳过，只写缺少部分。出现意外差异先隔离冲突，保留后续用户修改。超时不等于回滚。
3. 保存并按上述条件等待。支持时在任务会话重开核对关键结果。备份、日志、临时文件及导出物放在同步目录外，避免污染工程。确认没有待落盘变化后仅释放本轮创建且无需保留的会话。复读会话列表，若未能确认则明确说明。
