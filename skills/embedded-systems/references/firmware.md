# 固件实验与排查

按任务选读。下列练习为课程方法在项目上的应用。实际硬件以当前设计为准。

## MCU 启动与总线

- [Tufts EE152 2026 日程](https://www.ece.tufts.edu/ee/152RTE/misc/cal.html) 按 Lab 1–5 顺序对比裸机、FreeRTOS、UART、DAC 与 DMA。日程仅用作选课索引。[Cornell ECE4760](https://ece4760.github.io/) 的 [SPI](https://vanhunteradams.com/Protocols/SPI/SPI.html) 和 [链式 DMA 波形生成](https://vanhunteradams.com/Pico/DAC/DMA_DAC.html) 可迁移数据流思路。RP2040 的 PIO、链式触发与 STM32 外设能力要逐一对照。
- 启动无输出时沿向量表、复位入口、栈顶、.data 拷贝、.bss 清零、系统时钟、外设时钟门控和首个 GPIO 边沿定位。检查 bootloader 偏移及 VTOR。HardFault 先保存堆栈中的 PC/LR、异常返回值与可用的故障寄存器，用同一次构建的 ELF 定位。避免在故障处理里依赖阻塞日志。
- [F76x/F77x RM0410](https://www.st.com/resource/en/reference_manual/rm0410-stm32f7-series.pdf) 与 [G4 RM0440](https://www.st.com/resource/en/reference_manual/dm00355726.pdf) 分别核对总线、实际定时器时钟、触发路由、DMA 请求和可访问 RAM。边沿对齐向上计数且每次溢出触发时，频率为定时器输入频率除以 (PSC+1)(ARR+1)。另查 APB 倍频、重复计数、中心对齐与触发选择。用测试引脚测触发和完成时间。
- SPI 检查首位建立、CPOL/CPHA、CS 保持和最后一位真正移完的标志。I²C 对照 7 位地址与具体 HAL 的移位约定，核查总线超时、上拉和设备复位。UART 用起止和校验位算净吞吐，分开处理粘包、拆包、奇偶校验及缓冲回绕。CAN 核实实际位时序、过滤器、仲裁延迟、终端与 bus-off 恢复。

## DMA 缓冲与中断

1. 用定时器触发 → 外设 → DMA → 半满/全满事件 → 消费者构成闭环。记录数据宽度、样本交织、每半区字节数、所有权和事件序号。双半区连续采集时，从完成到重用通常仅剩一个半区填充时间。核对中断延迟、计算和重新提交总时长。用序号检查丢失，不能仅靠布尔 ready。
2. Cortex-M7 参考 [ST AN4839](https://www.st.com/resource/en/application_note/dm00272913-level-1-cache-on-stm32f7-series-and-stm32h7-series-stmicroelectronics.pdf)。确认缓存策略与 DMA 主机可达性。可缓存非一致性区使用独占且对齐的完整 cache line；TX 在交出前 clean，RX 在交出前防止脏行回写覆盖（必要时 clean+invalidate），完成后在 CPU 读前 invalidate。交接时依平台执行屏障，DMA 占有期间禁止 CPU 访问。检查双半区边界和邻接对象，避免扩大维护范围污染别的数据。不要把 F7 做法机械应用于 G4 或 Linux。
3. [UT Austin ECE445M Labs 2–3](https://users.ece.utexas.edu/~valvano/EE445M/labs.html) 对比线程切换、阻塞信号量与优先级调度。按 [FreeRTOS 配置说明](https://www.freertos.org/Documentation/02-Kernel/03-Supported-devices/02-Customization/) 验证优先级分组、实现位数、移位表示和允许调用内核的 IRQ 范围。Cortex-M 数值越小紧迫度越高。合规 ISR 用匹配的 FromISR 调用和端口切换宏。互斥锁留给任务。避免高优先级忙等低优先级持有者。
4. [Yale CS422 实时调度讲义](https://www.cs.yale.edu/flint/cs422/lectureNotes/L22-Realtime.pdf) 的响应时间迭代用于技能脚本。高负载下用 GPIO、周期计数器或时间戳记录最大响应、队列水位与超时。测量最大值通常只是已观察下界。

## USB 与无线输入设备

- [NYU 键盘实验](https://itp.nyu.edu/physcomp/lab-keyboard-control/) 用于按下/释放状态映射。按 [USB HID 1.11](https://www.usb.org/sites/default/files/hid1_11.pdf) 区分 Boot/Report 协议、描述符长度、Report ID 和端点轮询。BLE 可参考 [Zephyr HID Peripheral](https://docs.zephyrproject.org/latest/samples/bluetooth/peripheral_hids/README.html)，另查板载无线模块的接口及连接参数。
- 若使用并入串出移位寄存器，先查具体后缀的并行装载脉宽、时钟禁止端、首位与采样边沿。用单热输入验证级联方向、位序与有效电平。每链移位下界为 每片位数×芯片数/SPI 时钟，再加装载和总线开销。按时间戳逐键去抖，检查多键、长按、短按和传输繁忙期间的释放事件。独立输入与矩阵扫描的鬼键机制要分开。
- 分别测装载、扫描、去抖、排队、端点提交、主机接收。切换 USB/BLE/接收器时处理旧连接释放和新连接状态同步。对热插拔、睡眠唤醒及显示刷新抢占做回归。QSPI、显示和 LED 的 DMA 要纳入总线竞争。不要从轮询频率直接推出端到端延迟。

## 外部采集与 Linux

- 使用定时器驱动采样时，检查定时器和外部 ADC 的实际转换握手，切换量程后等待模拟与数字滤波建立。记录通道间相位、参考、校准版本与采样有效标志。外部 SPI ADC 和 MCU 片内 ADC 的触发机制分开处理。
- [Stanford CS140e](https://cs140e.sergio.bz/about/) 用于理解启动、虚拟内存与驱动边界。Linux 落地参考 [Bootlin 课程](https://bootlin.com/training/embedded-linux/) 以及 [内核 DMAEngine 指南](https://docs.kernel.org/driver-api/dmaengine/client.html)。使用 Zynq 时，核实启动链、设备树 compatible、reg、IRQ、clock、reset、dmas 与实际硬件导出版本。先读版本寄存器和回环数据，再接真实采集。
- 区分 CPU 虚拟地址、物理地址和 DMA 地址。查 DMA mask、IOMMU、映射方向及流式缓冲的 sync 归属。区分 DMAEngine 客户端与直接拥有寄存器的驱动。停止时先截断请求并同步正在运行的回调，再释放映射和存储。核查应用退出、断流与驱动卸载。记录序号、丢帧、有效字节、时间基准和错误计数。
- 升级参考 [MCUboot 设计](https://docs.mcuboot.com/design.html) 的试运行与确认机制。区分 MCU 镜像和 Linux A/B 根文件系统。核对选槽、校验、试启动、健康确认与回退，模拟每一阶段掉电。看门狗由关键任务进度联合驱动。按实测唤醒代价选择低功耗模式。显示/UI 以快照或降采样数据刷新，避免阻塞采集。
