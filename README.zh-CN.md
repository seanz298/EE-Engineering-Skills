# EE-Engineering-Skills

[English](README.md) · [授权与署名](NOTICE.md)

四个可独立使用的电子工程技能，附五个 Python 工具。可以让智能体按检查流程工作，也能直接运行脚本核算结果。

| 技能 | 典型问题 | 工具 |
| --- | --- | --- |
| [PCB 设计与审查](skills/pcb-design-review/SKILL.md) | 换层后两段走线的延迟相差多少？ | 走线延迟、反射、ADC 抖动和数据率 |
| [嵌入式系统](skills/embedded-systems/SKILL.md) | CPU 占用只有 33%，为什么 USB 任务还会超时？ | 固定优先级最坏响应时间估算 |
| [FPGA 设计](skills/fpga-design/SKILL.md) | 包长正确，数据为什么会错？ | AXI4-Stream 逐周期检查 |
| [数字信号处理](skills/signal-processing/SKILL.md) | 如何区分直流、交流峰值和带内有效值？ | FFT、功率谱密度和带内 RMS |

## 快速验证

在仓库根目录使用 Python 3.10 或更新版本，建议用虚拟环境。只有频谱工具需要 NumPy。

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python skills/embedded-systems/scripts/response.py scan,30,125 usb,70,1000,120,25 display,200,10000
python examples/tone.py | python skills/signal-processing/scripts/spectrum.py - --fs 48000 --unit V --band 980 1020
```

第一例的平均利用率为 33%，USB 任务在最坏情况下需要 125 微秒，超过截止时间 5 微秒。第二例是合成信号，均值 1.65 V，交流主峰 1 kHz，峰值 0.2 V，带内有效值约 0.1414 V。

## 复现一次数据错误

```sh
python skills/fpga-design/scripts/axis_trace.py examples/stall.csv --width-bytes 2 --packet-bytes 4
```

示例刻意保留了一次背压错误。第 2 拍的数据从 0x3322 变成了 0x4422，脚本会返回退出码 1。把样例复制一份，将最后一拍改回 0x3322，再次检查。

## 用于智能体

从 [skills](skills/) 选择一个完整子目录，复制到宿主支持的技能位置。保留脚本、参考目录与授权说明。也可让能读本地文件的智能体直接读取指定 SKILL.md，在相应技能目录下运行示例。各平台的自动发现与执行权限可能不同。

## 贡献与授权

欢迎提交最小复现、合成测试输入、预期输出及可核对的资料链接。标明单位、芯片型号、版本、适用条件和误差范围，提交前运行全套测试。勿上传私人设计、凭据或无再分发授权的课件。代码采用 [MIT](LICENSE)，PCB 目录内的 Markdown 文档按 CC BY-SA 4.0 发布，详见[授权说明](NOTICE.md)。工具结果需结合实板和目标平台验证。
