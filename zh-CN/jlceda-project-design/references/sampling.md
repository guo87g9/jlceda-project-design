# Buck 纹波、PWM 同步采样与多通道首样

遇到慢拍、固定相位偏差、跨通道串扰或发射时码值变化，先画一条时间轴。记录器件和硅修订、PWM 模式及实测边沿、ADC 时钟、触发源及极性、每次触发的通道顺序、采样与转换时长、DMA 排列、丢样和控制更新时间。缺参数就标明未知，保留原始码。配合 [ADC 建立与射频对照](adc-review.md) 及 [电源波形](rail-review.md) 使用。

## 从开源实现还原时序

| 可核对的工程 | 用在审查中的检查 |
| --- | --- |
| [TI C2000Ware ePWM 突发采样](https://github.com/TexasInstruments/c2000ware-core-sdk/blob/699b8c6aa190cf7430a36bdcf7f5b1ea2e928063/driverlib/f280015x/examples/adc/adc_ex11_burst_mode_epwm.c#L10-L16)及[配置](https://github.com/TexasInstruments/c2000ware-core-sdk/blob/699b8c6aa190cf7430a36bdcf7f5b1ea2e928063/driverlib/f280015x/examples/adc/adc_ex11_burst_mode_epwm.syscfg#L20-L42) | A0、A1 每次都有，第三个位置轮流给 A2、A3、A4。逐次核对结果寄存器与轮询指针。若每次触发都被接受，后三个通道各自的采样率是触发率的 1/3。 |
| [STM32G4 同步 Buck 初始化](https://github.com/STMicroelectronics/STM32CubeG4/blob/2a7a2117dfa11a6ba4baceadceb085e6a1c8752e/Projects/B-G474E-DPOW1/Examples_MIX/HRTIM/HRTIM_Buck_Sync_Rect/Src/main.c#L280-L302)及[运行中更新](https://github.com/STMicroelectronics/STM32CubeG4/blob/2a7a2117dfa11a6ba4baceadceb085e6a1c8752e/Projects/B-G474E-DPOW1/Examples_MIX/HRTIM/HRTIM_Buck_Sync_Rect/Src/stm32g4xx_it.c#L214-L229) | HRTIM Timer C 的 CMP2 触发 ADC1 注入组，CH2 后接 CH4。中断里 CMP2 跟随 CMP1 的一半。另查初始化、首次装载和预装载生效时刻。占空比中点只给出触发位置，第二路采样还要加前序耗时。 |
| [Yuri Matsumoto Santos 等的 STM32F103 Buck](https://github.com/YuriMatsumotoSantos/conversor-buck-controle-digital/blob/bbab3a1bbe6ac5d0987d71caec8133c7f9cf76b4/Core/Src/main.c#L295-L308)及[回调](https://github.com/YuriMatsumotoSantos/conversor-buck-controle-digital/blob/bbab3a1bbe6ac5d0987d71caec8133c7f9cf76b4/Core/Src/main.c#L369-L380) | 中心对齐 TIM3 经更新事件输出 TRGO，DMA 回调按计数方向筛选。分别数上行、下行的硬件事件、转换结果和控制执行次数，核对方向读取前的中断延迟。软件筛选不会撤销已发生的转换。 |

以上只借鉴设计方法。工具独立实现，未打包第三方固件。运行 [check_sampling.py](../scripts/check_sampling.py) 需要 Python 3.9+。下例均为合成数据。频率、时间、码差可用非负十进制数或分数，如 170 MHz 的一个时钟周期可写 `100/17` ns。边界按有理数判断，JSON 中显示近似小数。退出 0 表示完成且未触发本项复核，1 表示需复核，2 表示输入错误。结果不证明硬件合格。

## 1. 纹波会落在哪个频率

```text
python -B scripts/check_sampling.py alias --tone-hz 500000 --sample-hz 49900 --band-hz 1500 --harmonics 3
```

用同一通道**等间隔**的真实采样率 fs。已知均匀事件率且该通道每 K 次事件采一次，可填事件率并加 `--stride K`，不要重复除。若硬件每次都采而软件隔 K 次读取，先按全部转换分析，再核读取前的滤波和降采样。每次只分析一个采样级。对抽取前后分别核算，另核抽取滤波。非均匀触发、缺样、扩频和跳脉冲要查时间戳和实测频谱。

第 h 次谐波取 r = (h × f干扰) mod fs，观测频率为 min(r, fs − r)。示例前三项落到 1、2、3 kHz，第一项落在 0 至 1.5 kHz 内。改成 50 kS/s 都落在直流，可能表现为相位相关的固定偏差。偏移量和谱线强弱需实测。工具区分原本在基带、折叠、直流和奈奎斯特边界，落入指定闭区间即提示复核。[ADI 频谱与抗混叠](https://www.analog.com/en/resources/analog-dialogue/articles/ac-and-dc-data-acquisition-signal-chains-made-easy.html)

保持直流输入和负载，独立改变监测采样率与相位，观察谱线、均值和波动。闭环供电优先用独立监测通道，改控制周期前先验算稳定性和保护时间。先查模拟输入滤波与驱动建立，已折入通带的信号无法仅靠事后平均区分来源。

## 2. 全部采样窗口能否避开开关沿

```text
python -B scripts/check_sampling.py window --period-ns 10000 --tick-ns 50 --edge-ns 0 0 --edge-ns 4000 6000 --rank-ns 100 500 --rank-ns 900 500 --before-ns 100 --after-ns 300 --jitter-ns 50 --phase-ns 2800
```

- 周期 T 为实际开关周期，tick 为可实现的相位步长，T 须为其整数倍。相位从同一时间原点计。每个 `--edge-ns` 填最早、最晚边沿。固定边沿填两次同值。示例覆盖边沿对齐 PWM 的 40% 到 60% 占空比全范围。跨零范围拆成两段，中心对齐要分别输入两个移动边沿。
- 从门极、SW 到放大器输出实测波形，取边沿前后需要避开的最坏时间，计入死区、传播差、振铃和前端恢复，避免重复计入。各边沿共用保守界限。低边分流还要排除电流不经过分流器的区间，可将不可观测区作为额外边沿范围保守排除。[TI 电流采样时序](https://www.ti.com/document-viewer/lit/html/SBOA587/GUID-915C0393-540E-4DBA-B00B-2A6B52D87277)
- 每个 `--rank-ns` 填触发至该路采样**开始**的累计延迟 d 和采样长度 a，包含同步等待及前序采样、转换和间隙。抖动 J 取双向最坏界限，不能直接用 RMS。对相位 p，完整区间 [p+d−J, p+d+a+J] 必须与所有周期内的边沿禁区严格分离。只接触边界也排除。ISR 中翻转 GPIO 只测到中断响应。[Microchip 测量示例](https://github.com/microchip-pic-avr-examples/dspic33ck-power-pwm-adc-trigger/tree/f7ff118e067451ed3dda74bbddfd66b41a3bd65f)
- 返回可用刻度闭区间和最坏余量最大的一处候选。示例为 6–48、126–168，候选 1.35 µs，边界余量 1.10 µs。现有相位 2.80 µs 时第二路 3.65–4.25 µs 与禁区 3.90–6.30 µs 相交。`conflicts` 按输入顺序从 1 编号。刻度是经过时间，需按计数方向和实际寄存器映射。
- `NO_WINDOW` 表示指定网格和约束下没有固定相位。可按工况重算随占空比调整的触发，复核寄存器同步装载、最小脉宽、故障恢复和突变周期。另查每路最短建立时间、整串转换是否赶得上下次触发、参考在逐次逼近期间的扰动、控制算法和 PWM 更新期限。窗口工具只检查给定周期内的重复干扰与采样区间。

## 3. 变相位后下一次触发会不会过早

```text
python -B scripts/check_sampling.py cadence --period-ns 5000 --phases-ns 880 3380 --ready-ns 2600 --jitter-ns 40
```

每周期触发一次，假设任意相位切换都可能发生。固定相位只填一个值。最短间隔下界 = T − 最晚相位 + 最早相位 − 2 × 单次触发抖动界限。`--ready-ns` 是从触发到能再次接收触发的最坏时长，包括触发同步、整组转换和重新就绪，避免与抖动重复计入。示例从 3380 ns 切至 880 ns，名义间隔 2500 ns，最坏下界 2420 ns，余量 −180 ns。零余量也需复核。下界非正时连触发次序都无法保证。若禁止某些切换，按允许的有向转移逐项计算。一个周期内多次触发、有排队或抢占时另画调度表。检查监测与控制是否共用 ADC，分别统计触发、完成、丢失和软件读取。

**原厂实例复算。** 上述 G4 工程按 [Timer C 设置](https://github.com/STMicroelectronics/STM32CubeG4/blob/2a7a2117dfa11a6ba4baceadceb085e6a1c8752e/Projects/B-G474E-DPOW1/Examples_MIX/HRTIM/HRTIM_Buck_Sync_Rect/Src/main.c#L389-L403)、[周期常量](https://github.com/STMicroelectronics/STM32CubeG4/blob/2a7a2117dfa11a6ba4baceadceb085e6a1c8752e/Projects/B-G474E-DPOW1/Examples_MIX/HRTIM/HRTIM_Buck_Sync_Rect/Inc/main.h#L67)和 [RM0440 表 231](https://www.st.com/resource/en/reference_manual/dm00355726.pdf#page=889)，假设时钟 170 MHz，周期 21760 ÷ (170 MHz × 32) = 4 µs。ADC 同步四分频为 42.5 MHz 时，[第一路采样](https://github.com/STMicroelectronics/STM32CubeG4/blob/2a7a2117dfa11a6ba4baceadceb085e6a1c8752e/Projects/B-G474E-DPOW1/Examples_MIX/HRTIM/HRTIM_Buck_Sync_Rect/Src/main.c#L249-L302)的 247.5 个时钟就要约 5.82 µs。即使忽略转换和第二路，也不能假设每个 PWM 周期都有一组新结果。核对实际时钟、忙时触发规则及完成时间戳，勿由比较事件数推算丢样数。

**把两档放在一起选。** 例设 T = 5000 ns，刻度 10 ns，第一边沿固定为零，第二边沿分成 1200–2500 与 2500–3800 ns 两档。边沿前后避让 100、250 ns。两路延迟 50、520 ns，各采 320 ns，抖动界限 40 ns。用 `window` 分档计算，得到可用刻度 275–401 和 25–151。各档单独最优的 3380、880 ns 正好构成上面的负余量例子。枚举 127 × 127 组相位对，对每一对取两档各自的最坏边沿余量与 `cadence` 余量三者中的最小值，再最大化该值。可选 3100、1160 ns，各档边沿余量均为 360 ns，切换就绪余量 380 ns。实际还需确认该相位能测到目标电流、切换时序和闭环稳定性。

## 4. 首样误差会不会被平均抵消

固定目标通道 M 的直流输入，轮换高、低电压前驱 H 与 L。每轮先实际采前驱，再在同一 ADC 上连续采 M。将 M 的每次尝试按原序写入 UTF-8 `scan.csv`。下一通道、间隔、触发相位和源阻抗等条件改变时另存文件。每轮 run 唯一，index 从 1 连续计数。

```csv
run,previous,channel,index,status,code
1,H,M,1,OK,2054
1,H,M,2,OK,2047
1,H,M,3,OK,2049
2,L,M,1,OK,2042
2,L,M,2,OK,2048
2,L,M,3,OK,2048
3,H,M,1,OK,2052
3,H,M,2,OK,2048
3,H,M,3,OK,2048
4,L,M,1,OK,2044
4,L,M,2,OK,2047
4,L,M,3,OK,2049
```

```text
python -B scripts/check_sampling.py scan scan.csv --bits 12 --samples 3 --min-runs 2 --limit-codes 3 --tail-pp-codes 2
```

每轮计算首码减后段均值。默认从第 2 次开始作对照，`--tail-from` 可推迟，至少保留两个后段值。按前驱和目标分组，报告有效轮数、均值、总体标准差和绝对差最大的一轮。示例两组均值分别 +5、−5 码，混算就变成零。逐轮绝对差达到门限即复核。两轮只演示计算，门限按项目预算决定。

OK 需填无符号原始码，TIMEOUT、INVALID 留空。依次排除含失败、端点码或后段峰峰值超限的整轮，保留计数并提示复核。缺行、重号、乱序或越界视为输入错误。保留原 CSV，避免把失败后的读数补作首样。后段稳定仍可能存在共同偏差。另用精密输入及降低源阻抗、延长采样时间的独立对照核实。[ADI 多路建立](https://www.analog.com/en/resources/analog-dialogue/articles/demystifying-data-acquisition-systems.html)

**先查勘误再决定保留哪次。** 以 STM32G474 的 [ES0430 Rev 9 表 2、3 和 §2.7.8–9](https://www.st.com/resource/en/errata_sheet/dm00500968-stm32g471xx473xx474xx483xx484xx-device-errata-stmicroelectronics.pdf#page=17) 为例，切换干扰项只列于 Z 版，扫描规避方法为同通道成对采样保留第一笔。另一个问题覆盖 Z、Y、X，距校准或上次转换超过 1 ms 时建议连续转换两次保留第二笔。若条件重叠，分别验证两类问题并核对当前手册，不能机械丢首样。两次转换的勘误试验单独记录，勿套用三次起的统计工具。

## 5. 把结论落到原理图和 PCB

从分流器 Kelvin 脚或分压点沿 RC、缓冲器追到 ADC，列出位号、引脚、采样顺序和时间预算。标出 SW、门极、射频馈线、天线禁布、模拟参考和测试点。双层查回流绕行，四层查相邻参考面及换层回流，六层叠看相邻信号层重合、反焊盘和电源岛边界。查 VREF 与 VSSA 的实际去耦回路、高频滤波器阻尼和脉冲负载后的恢复，勿随意串大电感。[ST AN5346](https://www.st.com/resource/en/application_note/dm00625282.pdf)

在同一相位分别对照无线关闭、等效负载、真实发射，再逐组扫相位，记录有效率、均值、标准差、VREF 和局部供电波形。先分辨真实被测电流纹波与采样误差。发射专有的剩余偏差再排查总线争用、输入整流和耦合路径。结论随附层号、网络、实测条件、证据与仍需复测的项目。
