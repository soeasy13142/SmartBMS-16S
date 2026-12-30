# SmartBMS-16S 系统架构与硬件设计规格书（Rev A1）

- **项目代号**：`SmartBMS-16S`（Rev `A1`）
- **定位**：16 串储能 / 动力电池智能 BMS 核心板（完整纯硬件与仿真闭环）
- **设计平台与工艺**：Altium Designer 26 · `ngspice-47` / Altium SPICE · **JLCPCB 6 层受控阻抗工艺 (`JLC06161H-3313`)**

---

## 1. 选题背景与设计动机

在 48 V / 51.2 V 工商业储能电池模组、通信备电与工业动力电池包中，传统低成本 BMS 普遍存在三类突出的工程瓶颈：

1. **被动耗散均衡效率低、发热集中**：仅依靠几十毫安的旁路电阻消耗高电量单体能量，大容量模组均衡耗时极长，电芯木桶效应加速整包循环寿命衰减。
2. **在线绝缘监测（IMD）抗干扰与安规能力不足**：电池包正负极对机壳地在潮湿/粉尘工况下发生绝缘劣化时，传统被动分压法在静态 0 V 或充放电母线波动时误差大，且常缺乏物理爬电铣槽与高阻表面漏电屏蔽，易受板面湿气漏电污染。
3. **单通道检流缺少安全冗余、单板形态难以跨场景复用**：单路检流失效即丧失过流/短路保护；同时，户用/中小功率模组需要板载固态开关方案，而高压电池簇需要驱动外部高压接触器并支持多模块级联。

**SmartBMS-16S** 将 **16 串高精度监测 AFE**、**模块化 4×4S 组间双向主动能量转移均衡（叠加 16 串内部被动精调）**、**主动 `±12 V` 双极性低频脉冲注入在线 IMD（带穿透爬电铣槽与三层有源保护环）**、**低边四线 Kelvin 双冗余检流** 以及 **双装配变体 + 2.5 kVrms 加强隔离多总线** 集成于一块 `120 mm × 90 mm` 6 层工业级核心板中，形成可直接打样贴片的完整硬件工程。

---

## 2. 关键架构决策与工程取舍

| 决策维度 | 备选方案对比 | 最终方案与工程理由 |
| :--- | :--- | :--- |
| **实时控制核心** | ① **STM32G474VET6 (LQFP-100)**<br>② TI TMS320F280039C<br>③ STM32H743VIT6 | **STM32G474VET6**：内置 12 通道 `184 ps` 高分辨率定时器 `HRTIM1`（精准驱动 4 路双向反激均衡与死区控制）、7 路高速比较器（纳秒级逐周期硬件限流）、3 路原生 FDCAN 与原生 USB；`16 MHz HSE → 170 MHz PLL`，LQFP-100 扇出规整、供货稳定。 |
| **主开关拓扑侧** | ① **高边背靠背开关 (`BAT_P → LOAD_P`)**<br>② 低边开关 (`BAT_N → LOAD_N`) | **高边主开关**：`BQ76952` 内置高边电荷泵（`V_BAT + 11 V`）原生驱动 `CHG/DSG/PCHG`；采用高边通断可使低边 `BAT_N → 1 mΩ 分流器 → PACK_N` 持续接地，严格满足 `SRP/SRN` `±0.2 V` 共模约束并保持通信参考地连续。 |
| **主动均衡拓扑** | ① **4×4S 组间双向隔离反激 + AFE 16S 被动精调**<br>② 全 16S 32 开关双向矩阵 | **方案①（主/被动混合）**：16S 均分为 4 个 4S 子组，4 路完全对称的 `1:4` 双向隔离反激通道使用 Coilcraft 现货贴片耦合电感（`NA5743-ALD`）实现组↔整包双向大电流转移（整包侧采用 `200 V` `IPD320N20N3` + RCD 钳位，克服 67.2 V 满电反射尖峰），组内由 `BQ76952` 完成 mV 级被动精调；PCB 上 4 通道 100% 等距物理复制，保证寄生参数一致。 |
| **在线 IMD 方案** | ① **主动 `±12 V` 双极性低频脉冲注入 + Active Guard Ring + 爬电槽**<br>② 被动三态不平衡电桥 | **方案①**：板载微功率 `±12 V` 激励桥以 `0.5~1 Hz` 注入双极性方波，静态 0 V 亦可自检并天然差分抵消母线电压波动；三支路星形桥确保 `80 V` 正极硬短路仍零饱和，配合 `1.60 × 10.50 mm` 物理铣槽与 `OPA2192A`（`±5 pA`）三层保护环消除表面漏电。 |
| **通信与级联架构** | ① **双隔离 CAN-FD (`CAN1` EMS + `CAN2` 级联) + 隔离 USB-C + `isoSPI` 主机扩展口**<br>② 用 `LTC6820` 做双主板互连 | **方案①**：`LTC6820` 为单向主机桥接芯片，不能做双 MCU 互连；改由 `CAN2` 承担多块 `SmartBMS-16S` 间级联，同时保留 1 路 **`isoSPI` 主机扩展口**（芯片置 `GND` 侧、脉冲变压器 `HM2102NLT` 跨越 5.0 mm 隔离带），原生兼容扩展外部菊花链从板。 |
| **板级载流与热设计** | ① **6 层 1 oz 外层 (`JLC06161H-3313`) + 多层并联铜皮与阻焊开窗加强**<br>② 2 oz 外层重算全套阻抗 | **方案①**：采用标准 6 层受控阻抗叠层，Zone C 通过 L1/L4/L6 多层并联铜皮 + 密集热过孔 + 底层阻焊开窗加锡/铜条增强，标定为 **自然对流 25 A 连续 / 铜条或散热加强 40 A 连续（150 A 硬件短路快断）**。 |

---

## 3. 核心电气与物理指标

| 参数项 | 设计规格 | 实现说明 |
| :--- | :--- | :--- |
| **电池包配置** | 16S LFP / NMC（兼容 12~16S） | 标称 `51.2 V` (LFP) / `59.2 V` (NMC)，工作范围 `36.0 ~ 67.2 V`，瞬态耐压 `80 V`（TVS 钳位、输入 `F101 = 2 A / 125 V DC`） |
| **单体电压与温度** | 16 串单体（±1.5 mV 典型）+ 6 路外置 NTC + 芯片结温 | TI `BQ7695204PFBR`（TQFP-48），自带一级/二级硬件 OV/UV/OCD/SCD 保护 |
| **主动能量转移均衡** | 4 路对称 4S↔整包双向反激（150 kHz / 12 W 级）+ 16S 被动精调 | `NA5743-ALD` (1:4) + `BSC027N10NS5` (100 V 原边) + `IPD320N20N3` (200 V 副边 + RCD 钳位) + `UCC21520` 组压自供电 200 ns 死区驱动 |
| **在线绝缘监测 (IMD)** | `±12 V` 双极性 `0.5~1.0 Hz` 脉冲注入，范围 `50 kΩ ~ 20 MΩ` | `ADG5419` + 三支路桥（`200 kΩ / 100 kΩ / 998 kΩ`）+ `1.60 × 10.50 mm` 穿透铣槽 + `OPA2192A` 三层 Guard Ring，80 V 硬短路漏流 `71.4 µA` |
| **双冗余四线 Kelvin 检流** | `±50 A` 连续（Variant A）/ `±200 A` 外接（Variant B），150 A 短路快断 | 板载 `CSS4J-4026R-1L00F` (`1 mΩ / 8 W`) 四线分流器 → 路径 A（AFE `SRP/SRN`）+ 路径 B（`INA240A1` G=20 → MCU ADC + `COMP1`） |
| **主回路双装配变体** | `STD_MOSFET_40A`（默认） / `CLUSTER_CONTACTOR`（簇级） | 变体 A：3×2 高边背靠背 `BSC027N10NS5` + `100 Ω / 2 W` 抗脉冲预充；变体 B：3× `TPS1H100A` 智能高边接触器驱动 + 粘连回读 + `J501/J503` 共模锚定 |
| **安规隔离与通信** | `2.5 kVrms` 加强隔离（`5.00 mm` 全 6 层无铜带） | 双路 5 Mbps 隔离 CAN-FD (`ISO1042B`, 120 Ω)、独立隔离 USB-C (`ISOUSB111`, 90 Ω)、4.3 kV `isoSPI` 扩展口 (`LTC6820 + HM2102NLT`, 100 Ω)、5 kVAC 隔辅电源 (`H0505S-1WR3`) |
| **非易失黑匣子** | 64 Mbit Quad-SPI NOR Flash (`W25Q64JVSSIQ`) | `85 MHz` 50 Ω 源端匹配，`xSignals` 组内实测偏斜 `22.66 ps ≤ 25 ps` |
| **板级规模与外形** | `120.0 × 90.0 mm` 6 层板，共 **394 颗** 元器件 / 60 种封装 | 全表贴 + M5 铜鼻 / M3 机壳安装孔，无 BGA，全库 60/60 彩色 3D STEP 模型 |

---

## 4. 七页层次化原理图架构

工程采用严格的自顶向下层次化原理图设计（A2 标准工程图幅、100 mil 栅格、按页分百段位号）：

| 图纸文件 | 位号段 | 功能模块与核心电路 |
| :--- | :--- | :--- |
| `00_Top_Hierarchy.SchDoc` | — | 顶层系统框图：6 个子模块 Sheet Symbols 与 106 路跨页端口互联 |
| `01_Power_Tree_Protection.SchDoc` | `100` 段 | `125 V DC` 输入熔断/80 V TVS 防护；`LM5164` (`BAT_P → 12 V`) → `TPS54302` (`5 V`) → 双路超低噪 LDO `TPS7A2033` (`V3V3_DIG` / `V3V3_ANA`)、`REF5025A` (`2.500 V` 基准) 及 `TPS63700` (`-12 V` IMD 专用反相轨) |
| `02_MCU_Control_Storage.SchDoc` | `200` 段 | `STM32G474VET6`（LQFP-100）、`16 MHz` HSE（`10 pF` 匹配）与 `32.768 kHz` LSE、10-pin SWD、`W25Q64JV` QSPI 黑匣子（33 Ω 源端匹配）、硬件故障锁存与 LED 状态指示 |
| `03_AFE_16S_Kelvin_Sensing.SchDoc` | `300` 段 | 16S 采排接口（`J301`）、16 路 RC 滤波与保护、`BQ7695204`、6 路 NTC 热敏监测；低边四线 Kelvin 分流器 `R320` → 路径 A（AFE）+ 路径 B（`INA240A1`）；`R333/R334` 默认 DNP 防采排过流烧毁 |
| `04_Active_Balancing_4x4S.SchDoc` | `400` 段 | 4 路全对称 4S↔整包 `1:4` 双向隔离反激通道（`NA5743-ALD` + `BSC027N10NS5` + `IPD320N20N3` + RCD 钳位 + `UCC21520` 200 ns 死区驱动 + `0.20 Ω` 副边逐周期检流） |
| `05_Online_IMD_PowerPath.SchDoc` | `500` 段 | 主动 `±12 V` 双极性脉冲 IMD 桥（`ADG5419` + `200 kΩ/100 kΩ/998 kΩ` + `OPA2192A/B` 有源保护环与无削波电平平移）；高边背靠背 MOSFET + `100 Ω 2 W` 预充（Variant A）与 3 路 `TPS1H100A` 接触器驱动 + 粘连回读（Variant B） |
| `06_Isolated_Comms_DaisyChain.SchDoc` | `600` 段 | `H0505S-1WR3` 隔离电源、双路 `ISO1042B` CAN-FD（带共模扼流圈与 ESD）、独立地域 `ISOUSB111` USB-C 与 `LTC6820 + HM2102NLT` `isoSPI` 级联扩展口 |

---

## 5. 六层板叠层与 `120 × 90 mm` 六分区布局

本板采用 JLCPCB 标准 6 层受控阻抗压合叠层 **`JLC06161H-3313`**（成品标称 1.6 mm / 压合实算 1.54 mm，外层 1.0 oz / 内层 0.5 oz），完整叠层厚度与四组微带阻抗求解参数详见 [叠层与受控阻抗规范表](../release/SmartBMS_16S_Stackup_Impedance_JLC06161H-3313.md) 及 [叠层剖面图](assets/02_stackup_and_impedance.png)。

```text
  Y=90mm  (M3)                                                                      (M3)
  +---------------------------+---------------------------------+---+-------------------+
  |                           |  ZONE B: 4x4S Active Balancing  |   | ZONE F:           |
  | ZONE A:                   |  +------+------+------+------+  |   | 2.5kV Isolated    |
  | 16S Cell Header (VC0..16) |  | CH 1 | CH 2 | CH 3 | CH 4 |  | I | Comms & Expansion |
  | RC Filter + ESD + NTC     |  | 1:4  | 1:4  | 1:4  | 1:4  |  | S | - isoSPI Master   |
  | BQ76952 AFE (TQFP-48)     |  +------+------+------+------+  | O |   (100R diff)     |
  |                           |    (4-Channel Symmetric Copy)   |   | - USB-C Debug     |
  +---------------------------+---------------------------------+ M |   (90R diff)      |
  | ZONE C: High-Side Power   |  ZONE E: Digital Control & Pwr  | O | - CAN-FD 1 (EMS)  |
  | & Dual Kelvin Sensing     |  - Wide-Vin 12V/5V/3V3 PowerTree| A | - CAN-FD 2 (Stack)|
  | - BAT_P -> HS FETs->LOAD_P|  - STM32G474VET6 (LQFP-100)     | T |   (120R diff)     |
  |   (Open-Mask Copper Boost)|  - W25Q64 QSPI Blackbox (xSig)  |   | - H0505S Iso PSU  |
  | - BAT_N -> 1mR -> PACK_N  |  - SWD + Fault Latch + Status   |5mm|                   |
  |   (4-Wire Kelvin Dual A/B)+---------------------------------+   |                   |
  | - Variant B: EXT_12V_COIL |  ZONE D: Active Pulse IMD       |   |                   |
  |   + 3x Contactor + DryAux |  [1.60x10.50mm Creepage Slot]   |   |                   |
  |                           |  ±12V Exc + <10pA Active Guard  |   |                   |
  +---------------------------+---------------------------------+---+-------------------+
  Y=0mm   (M3)                                                                      (M3)
  X=0mm                      X=38mm                            X=88  X=93          X=120mm
```

---

## 6. 关联工程文档索引

- **器件手册核验**：[docs/datasheets/part_verification_matrix.md](datasheets/part_verification_matrix.md)
- **参数设计计算书**：[主动均衡、IMD 与检流计算](calculations/active_balancing_and_imd.md) · [电源树、热设计与阻抗计算](calculations/power_and_thermal.md)
- **SPICE 电路仿真报告**：[docs/simulations/spice_verification_report.md](simulations/spice_verification_report.md)
- **软硬件接口与时钟树契约**：[docs/interface_contract.md](interface_contract.md)
- **首板分级上电与实验规程**：[docs/bringup_and_test_plan.md](bringup_and_test_plan.md)
- **设计验证与 DFM 验收报告**：[docs/verification_report.md](verification_report.md)
