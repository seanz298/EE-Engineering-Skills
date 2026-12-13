# 高校实验与工程检查

## 1　从 RTL 到自检

- [HDLBits](https://hdlbits.01xz.net/) 练组合、时序与状态机。[MIT 6.205 cocotb](https://fpga.mit.edu/6205/F25/documentation/cocotb) 练 Python 驱动和断言。按 [cocotb 调度说明](https://docs.cocotb.org/en/stable/timing_model.html) 固定采样相位。握手判断用边沿采到的值，寄存器更新结果在稳定后读，不要把下一拍输出回填本拍。
- 最小练习为带一拍存储的 ready/valid 单元。先写同时出入、满时停顿、空闲输入、复位清空四种转移，再测试长时间停顿后的第一拍。下游接受才弹出数据。允许同拍弹出并覆盖，核查是否引入从 ready 到 ready 的跨级长组合路径。
- 参考队列在源端接受时入队、目的端接受时出队。两端同周期事件按真实旁路语义处理。结束时排空并核对所有样本、通道、标志与帧数。随机化 valid、ready 和独立时钟相位，用已知固定种子复现。仿真设超时，区分合法等待与死锁。

## 2　时钟、CDC 与 STA

- [MIT 6.205 时序讲义](https://fpga.mit.edu/6205/_static/F24/lectures/L04.pdf) 从时钟到输出、组合路径、建立保持与偏差画最早/最晚到达。列输入与派生时钟、相位和异步关系。对同源时钟查实际时序关系，不凭名称分异步组。
- [University of Washington EE/CSE371 L13](https://courses.cs.washington.edu/courses/cse371/24sp/lectures/13/EECSE371-Sp24-13-CDC_ink.pdf) 区分稳定电平、单次事件、相关多位值与连续流。电平同步按 MTBF 和目标器件选级数。窄脉冲用展宽、翻转或握手，检查连续事件间隔和两端复位状态。相关多位用握手保持总线或异步 FIFO，不能逐位独立同步后重组。
- 异步 FIFO 分别在写域计算满、读域计算空，考虑同步滞后。优先验证厂商 IP 的读模式、读延迟及复位忙信号，实例见 [AMD XPM_FIFO_ASYNC](https://docs.amd.com/r/en-US/ug974-vivado-ultrascale-libraries/XPM_FIFO_ASYNC)。自写 Gray 指针时检查每次只前进一步、深度和回绕假设及物理位间偏斜限制。按 [UG949](https://docs.amd.com/r/en-US/ug949-vivado-design-methodology/Constraints-on-Individual-CDC-Paths) 核实路径例外是否覆盖了仍需约束的总线。复位释放按各域同步，验证一端独立复位能否造成假事件或陈旧数据。
- 检查 clock interaction、未约束端点、[report_cdc](https://docs.amd.com/r/en-US/ug906-vivado-design-analysis/Understanding-the-Clock-Domain-Crossings-Report-Rules)、setup/hold、脉宽与恢复移除。实现后按逻辑级数、布线、扇出和拥塞定位 WNS/TNS、WHS/THS。流水化要同步 valid、地址与帧标记。禁止用宽泛 false path 或多周期掩盖失败。

## 3　多通道采集与输出

假设单通道 12 bit、4 对数据线、无额外编码，每通道 80 MSa/s，每对 240 Mb/s、UI 约 4.17 ns、DDR 位时钟 120 MHz、总计 120 MB/s。存入 16 bit 容器时需 160 MB/s。

1. 根据目标 ADC 输出格式和寄存器设置区分采样时钟、随路位时钟和帧标志。核对采样相位、极性、位序和通道重组，用已知图样测数据窗口和重启一致性。
2. 在同一参考沿上按 数据最早−时钟最晚 和 数据最晚−时钟最早 叠加外部相对时序及板延迟。勿把同一相位偏移计入两次。按 [AMD UG903](https://docs.amd.com/r/en-US/ug903-vivado-using-constraints/Use-of-set_input_delay-Command-Options) 为 DDR 上下沿分别建 min、max，确认 -clock_fall 和 -add_delay 及约束的有效端口数量。缺界限时写符号预算，不直接生成确定 XDC 数值。
3. AWG 从 DAC 接收端反推输出延迟，查 setup、hold、反馈时钟、跨连接器偏斜和相位调节范围。检查输出码制、更新速率、首个有效样本和欠载时输出策略。时钟边沿与模拟输出频率分开。
4. 对连续源，停止服务期间 FIFO 最低新增字节 = ceil(输入字节率 × 最长完全停顿秒数)。再加既有积压、在途写入、跨域反馈和余量，向上取整到存储字。1 GB/s 遇到 20 µs 空窗至少新增 20,000 B。恢复期消化速度为有效服务率减去持续输入率。若长期净消化速度不为正，单靠扩 FIFO 无法消除积压。对周期性停顿用累计到达量减累计服务量的最大增量核对。RLE 必须计最坏膨胀、元数据和时间戳。

## 4　Zynq 数据流与 DMA

- [Oakland University Zynq Unit 8](https://www.secs.oakland.edu/~llamocca/Tutorials/EmbSys/Tutorial%20-%20Unit%208.pdf) 用于认识内存搬运与外设。再做 [PYNQ DMA 实验](https://discuss.pynq.io/t/tutorial-pynq-dma-part-1-hardware-design/3133)，用 [PG021](https://docs.amd.com/r/en-US/pg021_axi_dma) 校对实际 IP。区分 AXI4-Lite 控制、AXI4 内存访问和 AXI4-Stream 数据通路，分清 S2MM 与 MM2S。不同代际 Zynq 的地址、时钟、端口和一致性机制需重新核对。
- 源端不能等 ready 才发 valid。valid 且未 ready 时保持有效载荷及所有关联字段，直到握手。TLAST 随最后一拍保持，TKEEP 对应有效字节。包长依实际 DMA 配置确认，检查非整拍帧、字节通道、地址对齐与描述符大小。回环时先准备接收端，再启动源。
- 用计数样本替代 ADC，在采样入口、FIFO、打包器和 DMA 端分别记录成交数、丢弃数、帧号和最大积压。ILA 同时抓握手与 FIFO 水位，按域采集并用共同事件或时间戳对齐。区分硬件实际传输、描述符完成与 CPU 读取。对不可停采的源明确满时策略，保留丢样计数和时间断点。
