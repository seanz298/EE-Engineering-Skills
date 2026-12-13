# 高校实验与验证

## 1　采样、FFT 和仪器指标

- 从 [MIT 6.341 讲义 5、15–19](https://ocw.mit.edu/courses/6-341-discrete-time-signal-processing-fall-2005/pages/lecture-notes/) 学采样率变换、DFT 和周期图。[Penn State 窗函数实验](https://www.me.psu.edu/cimbala/me345/Lectures/Windowing_FFTs.pdf) 对比落格与偏半格的正弦。先用 48 kSa/s、4800 点、1 kHz 和 1005 Hz，再比较矩形和 Hann。Δf=Fs/N，增加观测时长能改善分辨能力。补零只加密显示。对照 [SciPy periodogram](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.periodogram.html) 保持窗、去均值和 scaling 一致。PSD 单位为输入单位²/Hz，幅度谱密度为其平方根。
- 用 |((f+Fs/2) mod Fs)−Fs/2| 找实数采样后的折叠位置。频谱不能唯一恢复原始频率，先查模拟抗混叠响应，再轻微改变 Fs 追踪峰位。以 48 kSa/s 采样时，30 kHz 的干扰会折叠到 18 kHz，幅度取决于前端抑制。量化抖动用实际模拟输入频率。
- 按 [ADI AN-835](https://www.analog.com/en/resources/app-notes/an-835.html) 及器件数据手册定义指标。选取覆盖足够码型的相干频率，设置主瓣积分范围与谐波阶数。剔除 DC，避免基波、谐波、镜像及杂散掩码重叠，未分离时注明不可辨。SNR 分母为剔除指定谐波等后的噪声，SINAD 分母包含噪声和失真。SFDR 记录参考为 dBc 或 dBFS。近满量程正弦的常用 ENOB 估算为 (SINAD_dB−1.76)/6.02，非满幅需注明输入幅度和归一化定义。
- 频带噪声可做 Welch 平均，注明段长、重叠、窗和带宽。先在线性功率域平均。时变信号用短时频谱或按触发切段，不用单个长 FFT 掩盖短时故障。

## 2　滤波器与实时定点实现

- [UT Austin ECE445S 实验手册](https://users.ece.utexas.edu/~bevans/courses/realtime/lectures/laboratory/stm32h735gdk/index.html) 的 [Lab 3](https://users.ece.utexas.edu/~bevans/courses/realtime/lectures/laboratory/stm32h735gdk/lab3/index.html) 用 STM32H735G 练数字滤波。移植时换成当前 MCU 的时钟、FPU、内存与 DMA 设置。[MIT 6.341 讲义 6–11](https://ocw.mit.edu/courses/6-341-discrete-time-signal-processing-fall-2005/pages/lecture-notes/) 用于量化、IIR/FIR 和多速率结构。
- 先列 Fs、通带边缘及纹波、阻带边缘及衰减、允许群延迟、算力和存储。不要默认把通带边界设成软件的 cutoff。[firwin](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.firwin.html) 的单截止设计采用半幅点。线性相位对称 FIR 的群延迟为 (抽头数−1)/2 个样本。IIR 优先用 [SOS](https://docs.scipy.org/doc/scipy/reference/generated/scipy.signal.sosfilt.html)，检查量化后每节极点和节间峰值。实时路径不得套用离线前后向零相位结果。
- 抽取前按目标保留频带检查所有折叠到通带的频段，先低通再降采样。插值检查镜像与增益。多相实现要对每个相位验证首样本、有效延迟、分块边界和尾样本。
- [WPI ECE503 量化](https://spinlab.wpi.edu/courses/ece503_2014/9-2coefficient_quantization_fir.pdf) 训练系数误差。明确有符号总位数、小数位数、乘积和累加器宽度、截位点、舍入及饱和。FIR 幅值上界可用 max|x|×Σ|h|。核对 [CMSIS-DSP 实数 FFT](https://arm-software.github.io/CMSIS-DSP/v1.14.0/group__RealFFT.html) 的具体 API 和版本，浮点 fast RFFT 的首对通常打包 DC 与 Nyquist。核对系数排列、反馈符号和定点内部移位。
- 用冲激、阶跃、扫频、双音、满幅交替、接近零的输入和固定种子噪声比较浮点、量化参考与目标输出。补偿约定延迟后报告最大误差、RMS、饱和次数、通阻带最坏值及其频率。将连续记录切成不等长块验证状态连续。块周期预算=CPU 时钟×每通道块长/每通道 Fs，另扣搬运、中断和其他任务时间。

## 3　AWG、LCR 与控制

- 按 [UT Austin Lab 2](https://users.ece.utexas.edu/~bevans/courses/realtime/lectures/laboratory/stm32h735gdk/index.html) 思路生成正弦。DDS 相位字为 round(fout×2^N/Fupdate)，回算实际频率和误差。相位截断、LUT、DAC 非线性和重建滤波分开验证。多个通道核对更新边沿、相位重置与连续切频。区分采样率、输出频率和模拟带宽。
- LCR 采用同一参考相位，按 exp(−jωt) 解调 V 与 I，先去除偏置与瞬态，优先取整数周期。非整数周期可对 sin、cos 和常数做最小二乘。结合采样拓扑与跨阻反相校正复增益、通道偏斜，再算 Z=V/I。电流落入噪声底时标记不可辨。频率、量程、夹具变化后重验开短负载补偿。区分等效串并联模型，不混用相角与幅值误差。
- [Cornell PID 分析](https://vanhunteradams.com/PID/PID_Analytical.html)、[Michigan CTMS 数字控制](https://ctms.engin.umich.edu/CTMS/index.php?example=Introduction&section=ControlDigital) 与 [Caltech CDS 101/110](https://murray.cds.caltech.edu/CDS_101/110_-_PID_Control) 用于由连续对象到离散控制。记录模型来源、Ts、传感器滤波、计算和执行延迟、驱动极性、单位与执行器限幅。区分连续 Ki、Kd 和已含采样周期的离散系数。没有对象模型时先给辨识或仿真流程，避免猜测可上机增益。
- 例如后向差分设计可用误差积分 Ki×Ts×e、对测量微分 −Kd×Δy/Ts，微分加低通。限幅时做条件积分或回算，切换模式时保持输出平滑。对线性模型验证闭环极点与裕量，再仿真阶跃、扰动、噪声、卡死、饱和恢复及采样抖动。报告超调、稳定时间容差带、稳态误差及执行上限。实际热控必须另核传感器故障和独立停机机制。
