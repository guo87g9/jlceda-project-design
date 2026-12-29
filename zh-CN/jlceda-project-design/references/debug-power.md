# 调试线反向供电与启动绑带

适用于低压嵌入式板的断电仍亮、插调试器才启动、串口打开即复位、下载后不能运行。先记录板号、实装器件、跳线、供电组合和启动目标。只读审图时列出待测电流路径与最小对照，缺波形仍可核对接口和板图。

## 按供电状态逐线核查

| 状态 | 最小核查 |
| --- | --- |
| 调试器供电，目标电源关断 | 区分目标供电输出、参考输入、USB VBUS 和信号。核 UART TX、握手线、复位上拉、SWCLK 与双向 SWDIO 的实际方向、断电容限、隔离使能和保护网络 |
| 目标供电，拔掉串口桥 USB | 反向追目标 TX、上拉和其他外设到桥的输入，测接收端引脚和接收端 VIO。保留关断前、放电过程和稳定残压，分段查各自适用限值 |
| 两侧都有电，再打开或关闭串口 | 查驱动默认 DTR、RTS、硬件流控和下载器状态。同步看接收端 EN、绑带、供电和 ROM 启动日志，分清误复位和进入错误模式 |
| 快速重启，或局部电源独立关闭 | 对照充分放电、最短断电和断开调试信号三组。再查灯、传感器、电平转换器及外部上拉，记录各域断电顺序、最低电压和保持时间，核是否触发完整复位 |

- [SEGGER 标准 20 针 SWD 接口](https://kb.segger.com/20-pin_J-Link_Connector)的 1 脚 VTref 是参考输入，19 脚可输出 5 V。先核具体探头、供电设置、转接板和目标板，勿把供电输出接到 3.3 V 轨。其他连接器逐针重查。隔离系统查 USB 地、屏蔽和探头地是否跨越隔离边界。
- 每一方向按“源脚 → 串件或缓冲器 → 接收脚 → 本地电源 → 放电或回送路径”记录。核有效供电、掉电和斜坡区的引脚电压、单脚及总注入限制。[TI SZZA036C §4.6.20](https://www.ti.com/lit/an/szza036c/szza036c.pdf#page=42)中 Ioff 指定 VCC = 0 V 和给定端口条件，不能外推到悬浮或半供电。串阻只能在有依据的路径模型下估流，不能直接证明引脚电压合规。选缓冲或开关时查 Ioff 覆盖方向、OE 默认态、关断泄漏和 SWD 双向切换。
- 查稳压器输入与输出谁先掉电。输出被抬高时，按具体器件查反向阻断、EN 状态、放电负载、允许反压与持续时间，参见 [TI SSZT658](https://www.ti.com/lit/ta/sszt658/sszt658.pdf)。勿假定 EN 低就双向隔离。先依据手册排除可能超限的接法，再在断电下改变跳线或断开可疑支路，保留必要的安全参考地。比较同一关断延迟的 VIO 和有方向的支路电流，区分电容残压与持续供电，勿主动施加超限电压验证损坏。

## 从双层板核到模组引脚

[Adafruit ESP32 Feather V2 原理图](https://github.com/adafruit/Adafruit-ESP32-Feather-V2-PCB/blob/cbde2c6658acb3c788616ceb13423b5d36305ef0/Adafruit%20ESP32%20Feather%20V2.sch)和[同版 PCB](https://github.com/adafruit/Adafruit-ESP32-Feather-V2-PCB/blob/cbde2c6658acb3c788616ceb13423b5d36305ef0/Adafruit%20ESP32%20Feather%20V2.brd)的文件观察如下。未核实实物或发生反灌。

1. VBUS 接 IC3.7，IC3.5 和 6 共用名为 `3.45V` 的网，与 U2.5 → X3.3 的 `3.3V` 分离。网名不能代替实测。电池单供时先查 X3.31 TXD0 → IC3.20 RXD。USB 存在且 U2 关闭时反查 IC3.21 TXD → X3.30 RXD0。排针 JP1.3、JP1.2 接 IO7、IO8，测它们会漏掉下载串口。
2. [CP2102N Rev.1.5 表 5.2 与表 3.10](https://www.silabs.com/documents/public/data-sheets/cp2102n-datasheet.pdf#page=15)中，QFN24 的 VIO 为 5 脚。VIO < 3.3 V 时 UART 引脚绝对最大上界为 VIO + 2.5 V，下界为 GND − 0.3 V。若测得 VIO 为 0 V 而 RXD 仍为 3.3 V，已超过该上界 0.8 V。此为假设，绝对最大额定值仅筛应力，不能作为正常工作目标或套给 ESP32。跨表中分段条件时分开判断。
3. JP3.2 的 EN 控制 U2.3，JP1.16 的 !RESET 才接模组 X3.8 EN。R13 为四联 10 kΩ，1–8 给 !RESET 上拉并配 C4，2–7、3–6 分别把 RTS、DTR 接到 Q5 的控制端，4–5 给 GPIO2 下拉。Q5 的库名是 MOSFET-N_DUAL，值却是 DUAL NPN。先核 BOM、实装和管脚排列，再按实际器件推导电流，不能仅凭库符号判断体二极管或基极电流。
4. X3.23 GPIO0 同接 LED1 数据输入和 Q5.6。X3.22 GPIO2 同接 U1.3，使能供给 LED1 与连接器的 V_NEOI2C。查灯未供电时数据端负载、外接上拉和固件何时切换 GPIO2。IO12 还接 JP3.5，按模组 Flash 电压与 eFuse 配置查 MTDI 条件。

[乐鑫 esptool](https://docs.espressif.com/projects/esptool/en/latest/esp32/advanced-topics/boot-mode-selection.html)说明 DTR、RTS 低有效。记录物理电平而非串口 API 布尔值。对已确认的交叉双 NPN 接法，DTR 低且 RTS 高时拉低 GPIO0，DTR 高且 RTS 低时拉低 EN，同高或同低时两路均释放。释放后的电压仍由上拉、负载和 RC 决定。记录切换途中是否经过同态，查 EN 实际过阈时 GPIO0 是否已经有效。直连或其他接法另推。

[ESP32-PICO-MINI-02 v1.8 表 5、6](https://documentation.espressif.com/esp32-pico-mini-02_datasheet_en.pdf#page=14)列出 SPI 启动 GPIO0 高，联合下载 GPIO0 和 GPIO2 均低。绑带 tSU 最小 0 ms，tH 最小 1 ms。[表 9](https://documentation.espressif.com/esp32-pico-mini-02_datasheet_en.pdf#page=17)另要求供电预稳定和有效复位低宽分别至少 50 µs。不能用绑带 tSU 免去供电等待。按表 15 及工作条件分别核 EN 和 GPIO 门限，其他系列重新查表。

双层沿 TX、RX、EN 及绑带逐段查背面地，示例 TXD0、RXD0、!RESET、GPIO0 各有两只过孔，需另看回流。四层核入口和换层处相邻参考面的缝隙与返回路径。六层叠看 SW、栅极及电源岛边缘对复位和绑带的跨层耦合。各层数在接收端和两侧电源域留测点，评估探头对高阻节点的影响。

## 同步 CSV 离线筛查

[check_debug.py](../scripts/check_debug.py) 只读，Python 3.9+ 标准库。每次一根信号，在技能目录运行。UTF-8 CSV 严格三列，时间单位 µs 且递增，电压单位 V，以接收端局部地为参考。以下均为合成数据。记录阈值依据和仪器误差，禁止拼接不同次测量。数值绝对值不超过 10¹²，最多 12 位小数。

### 关断后的端口应力

```csv
us,vio_v,pin_v
0,0.10,0.05
10,0.05,3.30
20,0.02,0.01
```

```powershell
python -B scripts/check_debug.py off off.csv --rail-max-v 0.2 --delta-max-v 2.5 --pin-min-v -0.3 --error-v 0.01 --max-gap-us 10
```

截取规定关断延迟之后、适用同一限值表达式的记录。逐点分别检查项目残压上限、引脚对地下限和引脚相对电源的上界。相对余量 = 允许差值 − (pin_v − vio_v) − 2 × 单通道误差上界。示例在 10 µs 最差为 −0.77 V。只在手册允许用 VIO 加定值的区间运行，须把误差计入区间选择。VIO 加误差后仍为负时提示复核。固定上限、其他分段、负压限值、注入电流与实际反灌来源另核。

### 复位释放前后的绑带电平

```csv
us,vio_v,pin_v
0,3.30,0.10
10,3.30,0.12
20,3.30,0.88
30,3.30,0.12
40,3.30,2.90
```

```powershell
python -B scripts/check_debug.py strap boot.csv --early-us 10 --late-us 15 --setup-us 0 --hold-us 15 --skew-us 0 --level low --threshold-v 0.8 --rail-min-v 3.0 --rail-max-v 3.6 --error-v 0.01 --max-gap-us 10
```

- 从[同一次启动记录](startup.md)取最后确认低、首次确认高的时刻作为释放前后界。只有确认为单次干净上升沿且时基一致时才可用。缺边沿或有抖动时先分段定位，不能从两个独立截图拼窗口。保留供电与复位检查的所有问题。
- 检查区间包含两端，从最早界减建立时间和额外时差，到最晚界加保持时间和额外时差。时差含剩余对齐误差，避免重复扣减。要求电源在指定窗口内，并对低电平用 VIL 上限，对高电平用 VIH 下限。随电源变化的阈值先取适用范围内最严的固定界。示例仅检查 10 至 30 µs，20 µs 时低电平余量为 −0.09 V。示例保持时间不适用于上述 ESP32。多个必需绑带用同一释放区间逐一检查。
- 两模式退出码 0 为所检样点有正余量。1 包含负余量 FAIL 和临界、间隔超限、绑带窗口覆盖不足或边界样点不确定的 REVIEW，负余量优先。2 为无效输入。绑带窗口边界无精确样点时，若最近外侧样点不满足要求则提示复核。输出每项最差点和同时刻读数。测量不确定度导致余量不足时仍需复测。工具不能判断采样点之间的毛刺、完整引脚耐压、复位成功或实际启动模式。
