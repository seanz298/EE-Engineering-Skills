# 高校课程与仪器实验路线

按问题选一站，先借高校实验推导关系，再用下文对应器件资料、板厂参数及项目要求定限值。回答教学请求时附高校原始链接、章节定位和一个可复现实验。以下为自行设计的迁移练习，未复制课程内容。例子使用合成参数。应用前核对实际器件、版本及假设。

## 1　采样时钟与 ADC 动态性能

读 [UC Berkeley EECS 247 Lecture 15，Clock Jitter，讲义页 61–62](https://www-inst.cs.berkeley.edu/~ee247/fa10/files07/lectures/L15_2_f10.pdf) 的斜率误差图。用同幅低频和高频正弦解释同样的采样时间误差为何产生不同的电压误差。

- 从模拟输入最高关注频率 fin 和分给抖动的 SNR 指标反推总 RMS 抖动。小误差、正弦输入下 SNRj ≈ −20 log10(2π fin σt)，用 Hz 和秒。这里的 fin 是采样前频率，欠采样时不能换成混叠频率。
- 检查参考源、PLL 输出、分配和 ADC 孔径抖动。列出积分频带、滤波、测量节点、典型或最坏值。PLL 输出已包含的参考噪声不再计入；仅独立贡献可平方和开方。分开记录杂散。核查时钟芯片输出模式、耦合、电平、接收偏置、端接与占空比。相噪转换参考 [ADI MT-008](https://www.analog.com/media/en/training-seminars/tutorials/mt-008.pdf)。
- 假设例，技能目录下运行 `python3 scripts/acquisition.py jitter --fin-mhz 100 --rms-fs 300 400 --target-db 60`。两项共 500 fs，抖动单项上限约 70.06 dB。additional_independent_fs 为还能分配给独立来源的 RMS，null 表示已超预算。不要将该上限当作整机 SINAD 或 ENOB。
- 实验时固定幅度、量程与采样配置，改变 fin，记录信号源纯度、抗混叠条件、FFT 长度、相干性、窗函数及积分频点。区分基波、谐波、直流与噪声。对比 SNR、SINAD 和 SFDR。接近满幅正弦时 ENOB≈(SINAD−1.76)/6.02。用替换时钟或信号源的对照实验区分抖动与前端损失。

## 2　LVDS 数据与 FPGA

读 [MIT 6.205 Fall 2024 Lecture 4，Sequential Logic Timing](https://fpga.mit.edu/6205/_static/F24/lectures/L04.pdf)，分别画最早和最晚数据边沿。落地参考 [AMD UG949 源同步约束模板](https://docs.amd.com/r/en-US/ug949-vivado-design-methodology/Using-XDC-Templates-Source-Synchronous-Interfaces) 与 [UG903 输入延迟示例](https://docs.amd.com/r/en-US/ug903-vivado-using-constraints/Use-of-set_input_delay-Command-Options)。

1. 区分采样时钟、位时钟和帧时钟。核对串化比、相位、启动配置和时钟边沿。若发送端已经居中，不要重复移相。
2. 假设无编码且各数据对均分，运行 `python3 scripts/acquisition.py ddr --msps 80 --channels 1 --bits 12 --lanes 4`。每对 240 Mb/s，UI 约 4.17 ns，DDR 位时钟 120 MHz。
3. 逐 lane 从 ADC 输出到 FPGA 管脚核对 连接器、走线 和过孔。以相同发射沿为基准，在 ADC 管脚数据相对 LCLK 的最早/最晚变化值上分别加 数据最短−时钟最长、数据最长−时钟最短。用一致的参考沿和周期处理负延迟、相位以及跨周期变化。只计一次封装、占空比误差、抖动和工具已建模的项。将结果移交给时序约束。不能用采样时钟周期代替 UI。
4. 核实 FPGA Bank、电压、时钟管脚、终端及接收资源。在 Vivado 为随路时钟建模，覆盖上升和下降沿各自的 min/max，检查 -clock_fall 和 -add_delay 的使用。检查未约束路径及实现后的 setup/hold。缺端口、界限或相位时只给约束草案。用 deskew 图样扫接收延迟并记录每 lane 无误码区间，再用 sync 验证帧边界、通道顺序和重启一致性。
5. PS DDR4 另查 [AMD UG583](https://docs.amd.com/r/en-US/ug583-ultrascale-pcb-design/DDR4-SDRAM-Routing-Constraints)，确认实际 PS 控制器、封装、颗粒组织、rank 和拓扑适用后再取表值。将字节组 DQ/DQS 与地址命令/CK 分开，核实是否含封装走线。禁止沿用 ADC 的 DDR 数据线预算。

## 3　板间互连的时域与频域验证

- [UCSB MAT 288 Lab 2，TDR](https://courses.ece.ucsb.edu/MAT288/MAT288_Sp10Cohen/Lab%202%20Time%20domain%20measurements.pdf) 用已知开路、短路、匹配负载建立基线。记录参考面，按反射时间差乘传播速度再除二估算位置，多段介质分段扣除。对照连接器、过孔和参考面切换点。注明阶跃上升时间限制的空间分辨率。
- [Baylor 高频电子实验 2，VNA](https://web.ecs.baylor.edu/faculty/baylis/ELC4383/ELC4383_Laboratory2.pdf) 先练单端反射校准和直通检查。扩展到差分时使用完整四端口或等效混合模数据，确认端口配对、极性、参考阻抗、频带和夹具去嵌。画 Sdd11 与 Sdd21，区分负 dB 曲线和以正数报告的损耗。查看差模转共模 Scd21。单端二端口实验不能证明差分合规。
- 用直通测试板对照含 BTB 的测试板。保存校准面、原始 Touchstone、去嵌后曲线和通道限值来源。连接器模型缺失时只报告已知段，不能假定零损耗。

## 4　输入网络与信号源

读 [Caltech Physics 5 Experiment 2，图 2-31 与探头补偿](https://www.sophphx.caltech.edu/Physics_5/Experiment_2.pdf)。假设补偿分压器上臂 90 kΩ、下臂 10 kΩ，下臂总电容 45 pF。由两臂 RC 时间常数相等，上臂总电容应为 5 pF。按寄生和公差复核调节范围。

用已知低压方波比较欠补偿、过补偿和正常波形，对比不同挡位和负载。再测幅相响应和稳定时间，分开记录源端与负载端幅度，使用独立参考校验。

## 5　精密测量与 LCR

读 [UW–Madison Physics 321 Experiment 3，Bridge Circuits](https://www.physics.wisc.edu/courses/home/fall2023/321/Lab%20Instructions/lab03.pdf)。借用其交流电桥和不确定度传播方法，实际项目按相参采样架构建模。参照 [Keysight 阻抗测量手册 §4.3](https://www.keysight.com/us/en/assets/7018-06840/application-notes/5950-3000.pdf)。

- 固定参考面、激励和夹具，分别测通道幅相失配、开路寄生、短路残余和已知负载。按频点、量程、温度保存系数。用未参与拟合的标准件复测，分别报告模值相对误差、相位误差和重复性。不要用校准件自身残差证明精度达标。
- 由 Z=V/I 的复数比计算误差。时差 Δt 对应相位 360° f Δt，100 kHz 下 1 ns 对应 0.036°。将固定偏差与随机抖动分开，按目标量传播，不能把角度直接换算成所有阻抗的百分比误差。
- 直流精度另查 [TI 精密 ADC 噪声教程](https://www.ti.com/lit/eb/slyy192a/slyy192a.pdf)。按 PGA、数据率、数字滤波和切换后建立时间估算输入等效噪声。用短路、标准源和全通道对照分离偏移、增益、参考和漂移。检查测试仪器接地是否意外桥接浮地隔离。

## 6　电源与混合信号干扰

参考 [MIT 6.622 Spring 2023 Buck 设计项目](https://ocw.mit.edu/courses/6-622-power-electronics-spring-2023/pages/design-project/)，从负载范围、输入输出滤波、磁件、损耗、热与控制瞬态逐项验证。配合 board.md 及 [TI SNVA886 §3.3](https://www.ti.com/lit/an/snva886/snva886.pdf) 检查开关热回路。结合 [ADI MT-031](https://www.analog.com/media/en/training-seminars/tutorials/MT-031.pdf) 区分功能分区和电气隔离。比较转换器不同负载、数字接口静止/翻转时的 ADC 频谱，记录杂散与开关频率及谐波的关系，改变单一条件验证耦合路径。
