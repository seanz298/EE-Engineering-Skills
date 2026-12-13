---
name: signal-processing
description: 数字信号处理、实时 DSP 与离散控制的分析、教学、代码实现和验证。用于 ADC/DAC、FFT 频谱与 PSD、混叠、SNR/SINAD/ENOB、FIR/IIR、抽取和插值、DDS/AWG、定点与 CMSIS-DSP、LCR 幅相、PID 和采样控制。Use for measured signals, spectral analysis, digital filters and control loops on MCU and FPGA.
---

# 数字信号处理与控制

用用户的语言回答。先给结论、单位与有效条件。按任务阅读 [高校实验与验证](references/labs.md) 的测量、滤波、波形或控制部分。学习时给高校原始资料、一个可重复练习和预期现象。开发时给可复现代码、黄金向量、容差和实际测试结果。

## 设置分析边界

1. 读数据及元信息。核对时基、实际每通道采样率、交织顺序、码制、端序、位宽、偏置、增益、探头倍率、模拟带宽和饱和。区分 ADC 端、探头端、算法内部单位与显示刻度。缺少标定时报告 counts，缺时钟时报告 cycles/sample。不可假设显示刷新率就是采样率。
2. 查丢样、时间戳间隔、毛刺、削顶、启动瞬态和非平稳段。对不规则时间序列先解释采样模型，按目的分段、重建或用非均匀方法。不能悄悄将断点拼接为连续数据。
3. 选择频谱、时域、复数解调、滤波或闭环模型。记录算式、单位、参数、样本索引与预处理。分别给原始数据特征、处理后结果、误差来源和复验办法。只给设计要求时用清楚标注的合成数据验证。不要把仿真结果当作板卡实测。
4. 部署到 MCU 时与 embedded-systems 对齐块大小、采样触发和周期预算；部署到 RTL 时与 fpga-design 对齐 Q 格式、舍入、饱和、有效拍、流水延迟和复位状态。硬件噪声、模拟带宽与时钟抖动交由 pcb-design-review 核实。跨工具统一参考面、数据单位、采样率与版本。

## 单通道频谱工具

技能目录下的 `scripts/spectrum.py` 需要 Python 3 与 NumPy。读取均匀采样的实数 CSV，列号从 0 开始，默认无表头。单列也可。文件名 - 表示标准输入。只在数据已确认连续且未交织时直接使用。缺 NumPy 时用可用数值环境按下列定义实现，说明运行情况。

```bash
python3 scripts/spectrum.py adc.csv --skip 1 --column 1 --fs 48000 --unit V --window hann --out spectrum.csv
python3 scripts/spectrum.py counts.csv --fs 48000 --zero 2048 --scale 0.0008 --unit V --window rect --band 100 2000
```

- 标定关系为 (输入−zero)×scale，示例系数仅为演示。保留原始均值及 RMS。默认分析前减均值，可加 --keep-mean 保留。主峰始终搜索非直流格点，保留均值时注意窗引起的直流泄漏。输出中无显著交流量时主峰为 null。
- 用周期 Hann 或矩形窗。实数单边谱中，内部格点幅值为 2|FFT(xw)|/Σw，功率谱密度为 2|FFT(xw)|²/(Fs Σw²)。直流和偶数点的奈奎斯特格不翻倍。幅值是峰值标度，适用于隔离且落格的单音。频带 RMS 对选中的格点中心（含端点）累加 PSD×Δf 后开方，包含噪声与信号。不要把每格幅值平方相加当总功率。
- 报告 N、Fs、Δf、窗、等效噪声带宽和单位。偏离格点时主峰格仅为估计，改用正弦拟合或主瓣积分。工具不自动推断信号源或计算 ENOB。输出文件使用新名称，避免覆盖原始数据。
