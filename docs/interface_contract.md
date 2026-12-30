# SmartBMS-16S 硬件引脚分配与接口契约（`STM32G474VET6` LQFP-100）

> 全部引脚号、复用功能（AF）、ADC 通道与内部比较器映射均逐行核验自 ST 官方手册 `DS12288 Rev 6`（Table 12 p. 57–72, Table 13 p. 73–79），全 100 脚 **0 复用冲突**。

## 1. 供电、时钟、复位与调试引脚

| 引脚号 | 端口/名称 | 网络名 | 硬件配置与说明 |
| :--- | :--- | :--- | :--- |
| `24, 49, 64, 75, 100` | `VDD` (×5) | `V3V3_DIG` | 每脚就近 `100 nF` + 全局 `4.7 µF` MLCC |
| `23, 48, 63, 74, 99` | `VSS` (×5) | `GND` | 直接过孔至 L2 完整地平面 |
| `37 / 35` | `VDDA / VSSA` | `V3V3_ANA / AGND` | 经磁珠与 `10 nF + 1 µF` 低噪去耦 |
| `36` | `VREF+` | `VREF_2V5` | 接 `REF5025AIDR` 2.500 V 精密基准（`100 nF + 1 µF`） |
| `6` | `VBAT` | `V3V3_DIG` | 接 `V3V3_DIG` + `100 nF` 去耦 |
| `14` | `PG10-NRST` | `MCU_NRST` | `10 kΩ` 上拉 + `100 nF` 对地 + 复位微动开关 |
| `95` | `PB8-BOOT0` | `MCU_BOOT0` | `10 kΩ` 下拉至 `GND`（预留 2-pin 烧录跳线） |
| `12 / 13` | `PF0 / PF1` | `HSE_IN / HSE_OUT` | `16 MHz` 晶振 `X322516MLB4SI` (`CL = 9 pF`, `±10 ppm`) + `2 × 10 pF` C0G (`C211/C212`) |
| `8 / 9` | `PC14 / PC15` | `LSE_IN / LSE_OUT` | `32.768 kHz` 晶振 `FC-135` + `2 × 15 pF` C0G |
| `76 / 77 / 90` | `PA13 / PA14 / PB3` | `SWDIO / SWCLK / SWO` | 10-pin 1.27 mm ARM Cortex SWD 调试接口 |

## 2. 外设总线与功能控制引脚映射（0 冲突核验）

| 子系统 | 信号网络名 | 引脚号 | MCU 端口 | 复用模式 (AF / Analog) | 方向 | 硬件契约与注意事项 |
| :--- | :--- |---:| :--- | :--- | :--- | :--- |
| **QSPI 黑匣子** (`W25Q64JVSSIQ`) | `QSPI_CLK` | **41** | `PE10` | `AF10 (QUADSPI1_CLK)` | Out | `33 Ω` 源端串阻，`xSignals` 组内等长 `±2.0 mm` |
| | `QSPI_NCS` | **42** | `PE11` | `AF10 (QUADSPI1_BK1_NCS)` | Out | 必接 `10 kΩ` 上拉至 `V3V3_DIG`（追踪 VCC） |
| | `QSPI_IO0` | **43** | `PE12` | `AF10 (QUADSPI1_BK1_IO0)` | I/O | `33 Ω` 串阻 + `xSignals` 等长 |
| | `QSPI_IO1` | **44** | `PE13` | `AF10 (QUADSPI1_BK1_IO1)` | I/O | `33 Ω` 串阻 + `xSignals` 等长 |
| | `QSPI_IO2` | **45** | `PE14` | `AF10 (QUADSPI1_BK1_IO2)` | I/O | `-IQ` 固定 `QE=1`，`33 Ω` 串阻 + `xSignals` 等长 |
| | `QSPI_IO3` | **46** | `PE15` | `AF10 (QUADSPI1_BK1_IO3)` | I/O | `-IQ` 固定 `QE=1`，`33 Ω` 串阻 + `xSignals` 等长 |
| **16S AFE (`SPI1`)** (`BQ7695204PFBR`) | `AFE_SPI1_CS` | **26** | `PA4` | GPIO Out | Out | 接 `U301 Pin 29 (CFETOFF/SPI_CS)`，10 kΩ 上拉 |
| | `AFE_SPI1_SCK` | **27** | `PA5` | `AF5 (SPI1_SCK)` | Out | 接 `U301 Pin 26 (SCL/SPI_SCLK)`，≤ 2 MHz, Mode 0 |
| | `AFE_SPI1_MISO` | **28** | `PA6` | `AF5 (SPI1_MISO)` | In | 接 `U301 Pin 27 (SDA/SPI_MISO)`（`-04` 配 REG1=3.3V） |
| | `AFE_SPI1_MOSI` | **29** | `PA7` | `AF5 (SPI1_MOSI)` | Out | 接 `U301 Pin 28 (HDQ/SPI_MOSI)` |
| | `AFE_ALERT` | **22** | `PA2` | GPIO EXTI | In | 接 `U301 Pin 25`，硬件过压/短路/过温中断 |
| | `AFE_RST_SHUT` | **19** | `PF2` | GPIO Out | Out | 接 `U301 Pin 33`（`1 kΩ` 下拉），复位/关断控制 |
| **isoSPI 主机 (`SPI3`)** (`LTC6820HMS`) | `ISOSPI_SCK` | **79** | `PC10` | `AF6 (SPI3_SCK)` | Out | 4 脚连续排布极利布线；接 `U605 Pin 4`（Mode 3） |
| | `ISOSPI_MISO` | **80** | `PC11` | `AF6 (SPI3_MISO)` | In | 接 `U605 Pin 3`（开漏需 `4.7 kΩ` 上拉至 `V3V3_DIG`） |
| | `ISOSPI_MOSI` | **81** | `PC12` | `AF6 (SPI3_MOSI)` | Out | 接 `U605 Pin 2` |
| | `ISOSPI_CS` | **84** | `PD2` | GPIO Out | Out | 接 `U605 Pin 5`，10 kΩ 上拉 |
| **隔离 CAN-FD (`×2`)** (`ISO1042BDWVR`) | `FDCAN1_RX / TX` | **82 / 83** | `PD0 / PD1` | `AF9 (FDCAN1)` | I/O | `CAN1`（EMS/逆变器，最高 5 Mbps CAN-FD） |
| | `FDCAN2_RX / TX` | **92 / 93** | `PB5 / PB6` | `AF9 (FDCAN2)` | I/O | `CAN2`（板块级联）；**固件必设 `PWR_CR3.UCPD1_DBDIS=1`** |
| **隔离 USB-C** (`ISOUSB111DWR`) | `USB_DM / DP` | **72 / 73** | `PA11 / PA12` | `USB_DM / USB_DP` | I/O | USB 2.0 FS (12 Mbps) 接 `U604 DD-/DD+` |
| **4×4S 主动均衡 (`HRTIM1`)** | `HRTIM_BAL1_PRI / SEC` | **69 / 70** | `PA8 / PA9` | `AF13 (HRTIM1_CHA1/2)` | Out | 接 `U401 (UCC21520)` `INA/INB`（CH1: VC0–VC4） |
| | `HRTIM_BAL2_PRI / SEC` | **51 / 52** | `PB12 / PB13` | `AF13 (HRTIM1_CHC1/2)` | Out | 接 `U421 (UCC21520)` `INA/INB`（CH2: VC4–VC8） |
| | `HRTIM_BAL3_PRI / SEC` | **67 / 68** | `PC8 / PC9` | **`AF3`** `(HRTIM1_CHE1/2)` | Out | 接 `U441 (UCC21520)` `INA/INB`（CH3: VC8–VC12，**注意 AF3**） |
| | `HRTIM_BAL4_PRI / SEC` | **65 / 66** | `PC6 / PC7` | `AF13 (HRTIM1_CHF1/2)` | Out | 接 `U461 (UCC21520)` `INA/INB`（CH4: VC12–VC16） |
| | `BAL_FLT1 / BAL_FLT2` | **78 / 47** | `PA15 / PB10` | `AF13 (HRTIM1_FLT2/3)` | In | 硬件故障封波输入 |
| | `BAL_DRV_DIS` | **89** | `PD7` | GPIO Out | Out | 全局关断 4 路 `UCC21520 DISABLE`（默认 `10 kΩ` 上拉禁用，上电安全！） |
| **精密模拟采集 + 硬件比较器** | `IMD_ADC_IN` | **20** | `PA0` | `ADC12_IN1` | Analog | 接 `OPA2192B` 平移输出 (`0.160–2.177 V`，覆盖 0–80V 全故障无削波) |
| | `ISENSE_B_OUT` | **21** | `PA1` | `ADC12_IN2 + COMP1_INP` | Analog | 接 `INA240A1` 冗余检流 (`0.25–2.25 V`) + 硬件过流比较器 |
| | `BAL_ISENSE1` | **25** | `PA3` | `ADC1_IN4 + COMP2_INP` | Analog | 均衡 CH1 副边峰值检流 + 硬件比较器 |
| | `BAL_ISENSE2` | **16** | `PC1` | `ADC12_IN7 + COMP3_INP` | Analog | 均衡 CH2 副边峰值检流 + 硬件比较器 |
| | `BAL_ISENSE3` | **32** | `PB0` | `ADC3_IN12 + COMP4_INP` | Analog | 均衡 CH3 副边峰值检流 + 硬件比较器 |
| | `BAL_ISENSE4` | **59** | `PD12` | `ADC345_IN9 + COMP5_INP` | Analog | 均衡 CH4 副边峰值检流 + 硬件比较器 |
| | `NTC_4..NTC_8` | **15, 17, 18, 30, 31** | `PC0, PC2..5` | `ADC12_IN6/8/9`, `ADC2_IN5/11` | Analog | 5 路板载/外置 NTC（另 3 路 `NTC_1..3` 直连 `BQ76952 TS1..3`） |
| **IMD 激励 / 接触器 / 状态** | `IMD_EXC_P` | **1** | `PE2` | GPIO / `TIM3_CH1` | Out | 驱动 `ADG5419 IN` (`0.5–1.0 Hz` 双极性切换) |
| | `IMD_EN` | **2** | `PE3` | GPIO Out | Out | 硬件控制 `U106 (TPS63700) Pin 4 EN` 启停 `-12V_IMD` 电源（`10 kΩ` 下拉默认关闭） |
| | `CONT_MAIN_P / N / PRECHG` | **3 / 4 / 5** | `PE4 / PE5 / PE6` | GPIO / `TIM3_CH3/4` | Out | Variant B 三路 `TPS1H100` 高边接触器驱动（支持 PWM 节能） |
| | `CONT_DIAG_ST` | **96** | `PB9` | GPIO In | In | 三路 `TPS1H100` 开漏故障 `ST` 线与汇总（`10 kΩ` 上拉） |
| | `WELD_DET_P / N` | **97 / 98** | `PE0 / PE1` | GPIO In | In | Variant B 接触器低压机械辅助干接点粘连回读 |
| | `LED_RUN / FLT / BAL / CAN` | **85..88** | `PD3..PD6` | GPIO Out | Out | 4 路状态指示 LED（`270 Ω` 限流，避开 `PC13` 低驱能力引脚） |
| | `PGOOD_12V` | **91** | `PB4` | GPIO In | In | `LM5164 PGOOD` 电源就绪监测 |

## 3. `STM32G474VET6` 时钟树与外设分频契约（`HSE = 16 MHz`）

| 时钟域 / 外设 | 源时钟与分频/倍频配置 | 目标频率 | 工程说明 |
| :--- | :--- | :---: | :--- |
| **主系统时钟 (`SYSCLK/HCLK/PCLK1/PCLK2`)** | `HSE (16 MHz)` → `PLLM = /4 (4 MHz)` → `PLLN = ×85 (VCO = 340 MHz)` → `PLLR = /2` | **`170 MHz`** | `STM32G474` 满速运行（Flash 4 WS，Boost Mode） |
| **高分辨率定时器 (`HRTIM1`)** | `f_HRTIM = 170 MHz` × DLL `32` 倍频（`f_HRCK = 5.44 GHz`） | **`183.8 ps` 分辨率** | `150 kHz` 主动均衡周期计数 `PER = 36,267`，硬件死区与移相精度 `< 0.2 ns` |
| **USB 2.0 FS (`USB_DP/DM`)** | 内部 `HSI48` + `CRS`（SOF 自动校准） | **`48.00 MHz` (±0.25%)** | 独立于主 PLL，免除 `170 MHz` 与 `48 MHz` 整数分频冲突 |
| **双路 CAN-FD (`FDCAN1/2`)** | `PLL1Q`（`PLLQ = /4 → 85 MHz` 或 `PCLK1 = 170 MHz` 二分频 `85 MHz`） | **`85 MHz`** | 精确分频 `1 Mbps` 仲裁段 + `5 Mbps` 数据段（`17 TQ/bit`，采样点 `82.4%`） |
| **QSPI 黑匣子 (`QUADSPI1`)** | `SYSCLK / 2` 或 `/4` | **`42.5 ~ 85 MHz`** | 匹配 `W25Q64JVSSIQ`（最高 133 MHz）与 `QSPI_XSIG` `22.66 ps` 等长总线 |
| **高精度 ADC (`ADC1..5`)** | `SYSCLK / 4` 同步时钟 | **`42.5 MHz`** | 满足 `STM32G474` ADC `≤ 60 MHz` 上限，16× 硬件过采样支撑 IMD 16-bit 有效分辨率 |

## 4. 上电与固件安全约束备忘
1. **上电默认安全态**：`BAL_DRV_DIS (PD7)` 硬件 `10 kΩ` 上拉至 `V3V3_DIG`，在 MCU 复位或跑飞期间强制拉高 `UCC21520 DISABLE`，保证 4 路主动均衡功率级默认完全关闭。
2. **UCPD 死电池下拉解除**：固件初始化 `FDCAN2` 与 `HRTIM1_CHA` 前，必须先置位 `PWR_CR3.UCPD1_DBDIS = 1` 以屏蔽 `PB6` 内部 `5.1 kΩ` 下拉。
3. **AFE 通信速率与模式**：`BQ7695204PFBR` 采用 SPI Mode 0（CPOL=0, CPHA=0），时钟 `≤ 2 MHz`，帧间间隔 `≥ 50 µs`，CRC-8 默认开启。
4. **采排-母线隔离与预充超时**：`R333`/`R334` 默认不贴（DNP），严禁依赖 17P 采排承载主功率或均衡电流；高边预充（`R523 = 100 Ω 2W` 抗脉冲，按 `C_bus = 1000 µF` 标定 `5τ = 0.50 s`）固件必须配置 **`t_timeout = 800 ms`** 超时保护及 `≥ 10 s` 热冷却间隔。
