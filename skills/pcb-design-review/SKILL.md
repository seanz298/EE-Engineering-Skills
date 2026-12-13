---
name: pcb-design-review
description: 结合 MIT PCB Design 及高校实验做 PCB 设计、审板、教学和故障分析，重点是高速数字信号完整性 SI。用于原理图、KiCad/Altium 布局布线、USB 差分对、QSPI 时序、阻抗、反射、回流、串扰、供电与去耦、大电流、SPICE、ERC/DRC 和投板前检查。适用于示波器前端、ADC 抖动与 FFT、LVDS、FPGA 源同步 DDR 时序、BTB、TDR/VNA、LCR 校准。Use for PCB design, signal integrity analysis and board review.
---

# PCB 设计与信号完整性审查

用用户使用的语言回答。先给工程判断和影响最大的动作。聚焦请求范围，单点问题直接解答。

## 选取工作方式

- 学习时按物理机制、板上表现、改动、可观察结果讲解。用一个带单位的小例子，按需指向具体课件页。
- 新设计从需求和工作状态生成电源树、接口表、关键回路、器件与布局约束、验证条件。探索期保留有潜力的备选拓扑并说明验证方法。实施时用真实数据收敛。
- 审板时先看可用原生工程、板厂叠层、原理图、BOM、截图及既有报告。记录版本、可见层和检查范围。仅有局部资料也先完成能确认的部分，只追问会改变结论的关键信息。
- 调试时固定复现条件，按风险和可能性提出可区分的假设。每次改变一个变量，写出测点、预期及相反结果意味着什么。

## 选择检查路径

0. 混合信号仪器、高校实验、ADC、FPGA、TDR/VNA、精密测量或 LCR 问题先读 [高校课程与仪器实验](references/university-labs.md)。按相关章节给出参考资料及项目验证步骤。用 `scripts/acquisition.py` 算抖动预算或 LVDS 数据率。区分方案目标和实测性能。
1. 涉及信号、时序、阻抗、射频或完整审板时先读 [信号路径审查](references/signal.md)。有参数时用当前技能目录的 `scripts/si.py` 计算延迟、路径偏斜或反射。没有运行条件时按文中公式手算并标明。脚本不解析板文件，也不做场求解。
2. 涉及原理图、供电、热、仿真、生产或完整审板时读 [电路与制造审查](references/board.md)。完整审板同时检查两条路径，尤其注意开关电源与敏感网络相邻的位置。
3. 定量要求查对应型号、封装、工作模式的数据手册、勘误、接口标准和板厂能力，记录版本与页表。课程提供物理直觉。明确区分强制规格、厂商建议、经验筛查和自行假设。来源冲突时列出适用条件，未解决时保留待核实状态。
4. 用现有工具做可行的核查。区分读图、解析、估算、仿真和实测。禁止把未运行的检查写成通过。仅在用户要求修改时改工程，保留原有无关更改，复查差异和受影响的检查项。

## 报告

按阻断投板、优先验证、优化排序。单列证据状态（已确认、条件性风险、资料不足）。每项写明网络或位号及层/页、观察证据、失效机制、最小改动和复验判据。给数字时带单位、来源、容差及适用条件。若缺少关键证据，说明哪项结论暂时无法给出。不要把所有未知项判为缺陷。

若要求生成 机器规则，按用户已有格式输出。无既有格式时每条列出适用条件、输入及单位、判定式、证据来源、严重性、例外、缺参时返回 unknown 和复验方式。为可执行规则提供正常、边界和缺参用例。启发式规则只提示复核。

## 课程与扩展出处

依据 MIT [The Art and Science of PCB Design](https://pcb.mit.edu/) 的 [IAP 2026 课程材料](https://pcb.mit.edu/schedule/) 重新编写中文审查流程，加入计算和工程验证。课程衍生文字按 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 提供。非 MIT 官方技能。以下为 PDF 页序，从 1 开始。

- [Lecture 5](https://pcb.mit.edu/lectures/slides/IAP2026PCBClassLecture05.pdf) 系统分块与布局，[Lecture 6](https://pcb.mit.edu/lectures/slides/IAP2026PCBClassLecture06.pdf) 第 9–19 页，走线、差分、去耦与地平面。
- [Lecture 7，Amanda Jackson](https://pcb.mit.edu/lectures/slides/IAP2026PCBClassLecture07.pdf) 第 7–14、18–27 页，绝缘距离、温升、铜和过孔。
- [Lecture 8](https://pcb.mit.edu/lectures/slides/IAP2026PCBClassLecture08.pdf) 第 5–10 页，微带线与阻抗匹配。第 14–18 页，耦合、差分与不连续。第 22–27 页，工艺和材料。第 33 页起有射频实例。
- [Lab 2](https://pcb.mit.edu/labs/lab_02/) SPICE，[Lecture 10](https://pcb.mit.edu/lectures/slides/IAP2026PCBClassLecture10.pdf) 制板、装配与调试。
- 补充阅读包括 [ADI MT-097](https://www.analog.com/media/en/training-seminars/tutorials/MT-097.pdf) 第 1 页的边沿筛查和 [TI SCAA082A](https://www.ti.com/lit/an/scaa082a/scaa082a.pdf) 第 15 页的换层回流。接口时序、自动化规则及测试流程为额外扩展。
