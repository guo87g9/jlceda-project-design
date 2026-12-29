# ADC 采样精度、电源噪声与射频干扰

适用于单端或差分模拟前端的审图和排错。下方计算工具只覆盖单极点采样模型和无符号码值。先确认具体器件、板卡版本、信号范围、ADC 单元与通道、衰减、分辨率、实际采样窗口、触发源、扫描顺序、基准来源、固件版本、带宽及误差预算。区分绝对误差、重复性、丢样和响应时间。缺少实测时给出可复现的排查步骤。

若涉及开关频率、PWM 触发相位或通道切换，先按[采样时序](sampling.md)检查真实采样率、逐路窗口和芯片勘误，再解释均值与波动。

## 从错误现象选验证方法

| 观察 | 先做什么 | 如何缩小范围 |
| --- | --- | --- |
| 启用无线后出现零值或缺样 | 记录返回码、超时和有效样本数 | 先排除共享引脚、ADC 单元争用、缓冲区溢出和复用切换。失败读取不填零、不沿用上一帧 |
| 切换通道后的首个值偏向前一通道 | 交换高低压通道顺序，固定输入后分别延长采样窗口、降低源阻抗 | 若偏移随前一通道和采样时间变化，复核采样电容建立、缓冲器驱动及通道切换要求。保留首样证据 |
| 开关电源运行时出现周期纹波或慢拍 | 固定输入，小幅改变采样频率和 PWM 相位，核对开关频率及谐波 | 若谱线随采样率移动，检查混叠与前端抗混叠滤波。同步采样可能掩盖固定相位偏差 |
| 发射时均值变化而标准差变化小 | 无线关闭，用可控负载复现同电源支路的电流边沿和持续时间 | 对比供电、参考、局部地和前端输出。供电因素排查后再查天线耦合、线束和放大器输入整流 |
| 噪声随输入幅值变化 | 在两个以上稳定输入点重复，与可信基准表对照 | 区分偏置、增益、参考漂移、输入饱和与比率测量。零输入单点不能判增益或全量程精度 |

### 两个共享资源的实例

- ESP32-S3 的 [ESP-IDF 单次采样驱动](https://github.com/espressif/esp-idf/blob/8b02bb0caf82d78220da9e776d8fba8aa391f375/docs/en/api-reference/peripherals/adc/adc_oneshot.rst#L127-L164)说明 ADC2 与 Wi-Fi 共用，单次驱动有保护。遇到 ESP_ERR_TIMEOUT 结果无效。核实实际芯片和驱动版本，并按[校准指南](https://docs.espressif.com/projects/esp-idf/en/stable/esp32s3/api-reference/peripherals/adc/adc_calibration.html)匹配单元、衰减、位宽与支持的校准方案。输入旁路电容先核带宽和建立时间。
- [Pico W 板级资料](https://www.raspberrypi.com/documentation/microcontrollers/pico-series.html)和[官方示例](https://github.com/raspberrypi/pico-examples/blob/0d62f75bafc2c8120d3276c3343d1a9195e909e9/adc/read_vsys/power_status/power_status.c#L36-L75)展示了无线 SPI 时钟与 VSYS 监测共享路径。检查总线空闲、访问互斥、分压比例和首次采样。示例中的丢样数和标称参考电压不能直接套给另一块板。

### 双层板实例

在 [Adafruit Feather ESP32-S3 的 8 MB 无 PSRAM 版](https://github.com/adafruit/Adafruit-Feather-ESP32-S3-PCB/tree/2c95ed51a500d929fd6d8f519b895f0c4daeb982)中，A0 从 JP1.12 接 U1.22，A5 从 JP1.7 接 U1.12。按[乐鑫引脚表](https://docs.espressif.com/projects/esp-hardware-design-guidelines/en/latest/esp32s3/schematic-checklist.html)对应 GPIO18 / ADC2_CH7 和 GPIO8 / ADC1_CH7。审查无线相关异常前先记下真实 ADC 单元。两网各换层一次，查通道差异时还需控制各自走线与信号源差异。换脚是定位手段，不能单独证明耦合原因。

## 原理图、布局和供电复核

1. 从被测物理点沿正负输入追到 ADC。核对分流器 Kelvin 取样、共模范围、运放输入偏置及输出摆幅、输入钳位、过载恢复和参考地。按规格记录偏置、增益、INL、温漂、量化、基准及前端误差，统一折算到输入端。总误差指标已含的项避免重复计入。独立随机项有依据才按方和根合并。
2. 对理想单极性线性 ADC，1 LSB 近似等于输入跨度除以 2^N。输入不变时，参考相对变化会使未饱和码值出现近似相反的相对变化。比率输入同源时检查两条路径的带宽和时延，不能默认完全抵消。参考脚和模拟电源分别查原厂去耦、动态电流和稳定性，内部参考不要虚构外部探点。[TI 参考回路](https://e2e.ti.com/blogs_/archives/b/precisionhub/posts/sar-adc-pcb-layout-the-reference-path)
3. 双层沿输入和参考下方检查回流连续性，避开天线禁布、SW、栅极和大电流返回。四层检查信号相邻参考面、滤波器到管脚的走线和接地过孔。六层再叠看相邻信号层平行耦合、电源岛边缘、反焊盘和换层回流。按实际叠层和原厂接地要求复核，不凭 AGND/DGND 名称割地。
4. [ADI AN-671](https://www.analog.com/media/en/technical-documentation/application-notes/an-671.pdf)解释仪表放大器输入整流会将 RF 变为直流偏置。检查输入侧平衡滤波、两臂公差与共模抑制，改动后重查建立时间和稳定性。输出低通无法去掉已整流的直流分量。按[ADI AN-2003](https://www.analog.com/en/resources/app-notes/an-2003.html)，平均对零均值、不相关噪声有帮助，不能靠平均保证消除系统偏差。

## 离线工具

在技能目录用 Python 3.9+ 运行 [check_adc.py](../scripts/check_adc.py)。下列数据均为合成示例。

### SAR 采样建立

```text
python -B scripts/check_adc.py settle --bits 12 --source-ohm 9000 --switch-ohm 1000 --hold-pf 10 --acquire-us 0.8 --budget-lsb 0.5
```

仅用于线性戴维南源、一个开关及一个采样电容。分压源按上下电阻并联再加串联阻抗。用最坏开关电阻、电容和最短采样窗口，不用整个转换周期。τ=(R源+R开关)×C采样。初始误差为 step_fs×2^N LSB，所需时间为 max(0, τ×ln(初始误差/分配的建立误差))。--step-fs 默认满跨度 1，可按最坏相邻通道阶跃指定。示例至少需 0.9011 µs，0.8 µs 后残余约 1.374 LSB。另核芯片最小采样时间。多极 RC、显著外接电容、运放压摆限制或未知内部参数应改用原厂模型或实测。[ST AN2834 §4.2.6](https://www.st.com/resource/en/application_note/cd00211314-how-to-optimize-the-adc-accuracy-in-the-stm32-mcus-stmicroelectronics.pdf) · [TI SPRACT6A](https://www.ti.com/lit/an/spract6a/spract6a.pdf)

### 三组对照

保持直流输入、温度、采样顺序、采样率、带宽与配置一致，交错重复。quiet 为无线关闭基线，load 为关闭无线并施加匹配的动态负载，tx 为实际发射。另记电流、发射时刻、参考电压及测量不确定度，用[供电复核](rail-review.md)分析同步波形。若负载无法匹配，明确残余差异。

```csv
state,status,code,rail_mv
quiet,OK,2047,3300
quiet,OK,2049,3300
load,OK,2043,3270
load,OK,2045,3270
tx,OK,2039,3270
tx,OK,2041,3270
tx,TIMEOUT,,3260
```

```text
python -B scripts/check_adc.py compare samples.csv --bits 12 --min-samples 2 --expected-code 2048
```

UTF-8 CSV，每次尝试一行。rail_mv 整列可省，有则每行填同一测点同步电压。OK 只接受无符号整数原始码，TIMEOUT 或 INVALID 留空码值。按项目要求指定各组最少有效样本数，示例的两个点只演示计算。可选的预期码须来自已知输入和标定关系。输出总体标准差、峰峰值、均值与偏差，电源统计包含失败尝试。示例三组均值 2048、2044、2040，标准差均为 1 码。发射相对负载组仍低 4 码，另有一次超时。仅提示调查，不足以认定 RF 整流。没有已知输入不能据此给出绝对精度或 ENOB。

退出 0 表示模型时间足够或完成描述统计。1 表示时间不足、边界或需复核，包括缺负载对照、端点码、失败读取和样本不足。2 表示输入错误。quiet 和 tx 必须存在。统计工具不自动判定电路合格。
