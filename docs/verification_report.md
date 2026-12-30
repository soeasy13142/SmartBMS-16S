# SmartBMS-16S Rev A1 硬件设计验证与 DFM 验收报告

> **工程版本**：`SmartBMS-16S` Rev A1 (`v1.1-revA1`)  
> **工程入口**：[SmartBMS_16S.PrjPcb](../hardware/SmartBMS_16S/SmartBMS_16S.PrjPcb) · [SmartBMS_16S.PcbDoc](../hardware/SmartBMS_16S/pcb/SmartBMS_16S.PcbDoc)  
> **叠层基准**：JLCPCB 6 层受控阻抗工艺 `JLC06161H-3313`（`120.0 × 90.0 mm`，1.54 mm / 1.6 mm 标准级）

---

## 1. 整板量化验收总表

| 验证维度 | 检查范围与基准 | 最终实测结果 | 结论 |
| :--- | :--- | :--- | :---: |
| **原理图电气规则检查 (ERC)** | 全工程 7 页层次化原理图编译与 ERC | **`0` 错误 / `0` 警告**，106 路跨页端口无悬空/冲突 | **PASS** |
| **元件库封装与手册一致性** | 本地原子库 `65` 符号 / `60` 封装 + 9 颗核心 IC 焊盘核验 | **100% 引脚-焊盘匹配**，**60/60** 封装绑定彩色 AP214 STEP 3D 模型 | **PASS** |
| **原理图–PCB 网表同步** | 整板器件、封装与网络一致性比对 | **`394 / 394` 器件 100% 同步**，`265 / 265` 网络 100% 连通，0 飞线 | **PASS** |
| **Altium Batch DRC** | 25 项完整规则（含 5 项高压/隔离安规硬规则 + 阻焊/丝印检查） | **`0` 违规 / `0` 警告**，`SilkToSolderMask = 0`、`SilkToSilk = 0`、`Modified Polygon = 0` | **PASS** |
| **几何与布线质量检查** | 拐角、焊盘进线、铺铜孤岛、器件碰撞与板边净空 | **`0` 锐角/直角走线**、**`0` 器件碰撞/越界**、`19/19` 单连通铜皮（**`0` 孤岛**）、`2,859` 泪滴全保留 | **PASS** |
| **受控阻抗与时序等长** | 4 组微带阻抗 + 10 组差分对 + QSPI 源端串阻 `xSignals` | 10/10 差分对全布通；`QSPI_XSIG` 最大偏斜 **`22.66 ps ≤ 25 ps`** | **PASS** |
| **JLCPCB 6 层 DFM 制造审查** | 6 层标准 1 oz 外层 / 0.5 oz 内层工艺红线 | **全项通过**：最细线 `0.112 ≥ 0.090 mm`、最小钻孔 `0.150 mm`、最小焊环 `0.075 ≥ 0.050 mm`、最小间距 `0.125 ≥ 0.090 mm`、最小孔距 `0.231 ≥ 0.200 mm` | **PASS** |
| **双引擎 SPICE 电路仿真** | `ngspice-47` + Altium Designer 26 内置 SPICE 交叉验证 | IMD `50 kΩ~20 MΩ` 反解误差 **`≤ 0.401%`**、80 V 硬短路零饱和（`71.4 µA`）；67.2 V 反激 RCD 钳位 **`138.5 V < 200 V`**（双引擎偏差 `0.58%`） | **PASS** |

- 完整 Altium 原生 HTML 报告归档：[DRC 报告](../release/STD_MOSFET_40A/Reports/DRC/SmartBMS_16S.html) · [封装一致性报告](../release/STD_MOSFET_40A/Reports/FootprintComparison/SmartBMS_16S.html)

---

## 2. 物理规模、差分对与 QSPI 等长实测

整板物理统计：`120.0 × 90.0 mm` 6 层板，共 **`394`** 颗元器件、**`1,322`** 个焊盘、**`1,153`** 颗过孔（含全板过孔盖油与 `74` 颗地缝合/高速回流过孔）、**`9,172`** 条走线段（含 **`2,859`** 处泪滴）、**`19`** 块单连通铺铜、**`12`** 颗测试点（7 Top + 5 Bottom）及 **`3`** 处 40 A 底层阻焊开窗加锡加强带。

### 2.1 受控阻抗差分对与四线 Kelvin 匹配（10 / 10）

| 差分对名称 | 正 / 负网络 | 目标规格 | 正端长度 (mm) | 负端长度 (mm) | 长度差 (mm) |
| :--- | :--- | :--- | ---: | ---: | ---: |
| `DP_USB_MCU` | `USB_DP` / `USB_DM` | 90 Ω 差分 | 35.908 | 35.979 | **0.071** |
| `DP_USB_ISO` | `USB_C_DP_ISO` / `USB_C_DM_ISO` | 90 Ω 差分 | 22.822 | 23.766 | **0.944** |
| `DP_ISOSPI_PRI` | `ISOSPI_IP_PRI` / `ISOSPI_IM_PRI` | 100 Ω 差分 | 7.146 | 7.592 | **0.446** |
| `DP_ISOSPI_EXP` | `ISOSPI_EXP_P` / `ISOSPI_EXP_N` | 100 Ω 差分 | 21.985 | 21.985 | **0.000** |
| `DP_CAN1_IC` | `CAN1_H_IC` / `CAN1_L_IC` | 120 Ω 差分 | 4.875 | 4.875 | **0.000** |
| `DP_CAN1_ISO` | `CAN1_H_ISO` / `CAN1_L_ISO` | 120 Ω 差分 | 28.023 | 25.194 | **2.829** |
| `DP_CAN2_IC` | `CAN2_H_IC` / `CAN2_L_IC` | 120 Ω 差分 | 4.875 | 4.875 | **0.000** |
| `DP_CAN2_ISO` | `CAN2_H_ISO` / `CAN2_L_ISO` | 120 Ω 差分 | 45.816 | 48.773 | **2.956** |
| `DP_KELVIN` | `KELVIN_P` / `KELVIN_N` | 四线 Kelvin 屏蔽对 | 77.714 | 78.705 | **0.991** |
| `DP_AFE_SR` | `AFE_SRP` / `AFE_SRN` | 四线 Kelvin 屏蔽对 | 34.263 | 35.158 | **0.895** |

### 2.2 QSPI 黑匣子穿通串阻等长（`QSPI_XSIG`，85 MHz 50 Ω）

| 信号路径（`U201 → 33 Ω 串阻 → U202`） | 走线总长 (mm) | 传播延时 (ps) |
| :--- | ---: | ---: |
| `QSPI_CLK` (`U201.41 → R204 → U202.6`) | 37.193 | **211.61** |
| `QSPI_IO0` (`U201.43 → R205 → U202.5`) | 37.537 | **234.27** |
| `QSPI_IO1` (`U201.44 → R206 → U202.2`) | 35.726 | **221.08** |
| `QSPI_IO2` (`U201.45 → R207 → U202.3`) | 35.781 | **221.60** |
| `QSPI_IO3` (`U201.46 → R208 → U202.7`) | 37.190 | **224.11** |
| `QSPI_NCS` (`U201.42 → U202.1`) | 34.632 | **228.77** |
| **组内最大偏斜（Skew = max − min）** | **2.905 mm** | **`22.66 ps ≤ 25 ps` (PASS)** |

---

## 3. 高压安规电气间隙与物理隔离实测

五项高压与隔离规则在 PCB DRC 中全部锁定强制执行（同时开启 `ViasUnderSMD_NoVIP` 禁止非热焊盘盘中孔）：

| 实测边界 / 跨带对象 | 适用规则 | 要求下限 | PCB 实测间隙 | 状态 |
| :--- | :--- | ---: | ---: | :---: |
| `U601` 隔辅电源 (`GND` ↔ `GND_ISO`) | `ISO_2K5V_Barrier` | 4.000 mm | **5.820 mm** | **PASS** |
| `U602` CAN1 隔离器 (`V3V3_DIG` ↔ `V5V_ISO`) | `ISO_2K5V_Barrier` | 4.000 mm | **8.900 mm** | **PASS** |
| `U603` CAN2 隔离器 (`V3V3_DIG` ↔ `V5V_ISO`) | `ISO_2K5V_Barrier` | 4.000 mm | **8.900 mm** | **PASS** |
| `U604` USB 隔离器 (`GND` ↔ `GND_USB_ISO`) | `ISO_2K5V_Barrier` | 4.000 mm | **7.250 mm** | **PASS** |
| `T601` `isoSPI` 脉冲变压器原/副边 | `ISO_2K5V_Barrier` | 4.000 mm | **11.550 mm** | **PASS** |
| `H502 (CHASSIS_GND)` ↔ `J502 (LOAD_P)` | `CHASSIS_HV_Clearance` | 1.500 mm | **1.500 mm** | **PASS** |
| Zone D 高压 IMD 穿透爬电铣槽（NPTH） | 机械开槽 `X=81.6–83.2, Y=1.5–12.0` | ≥ 1.500 mm | **1.600 × 10.500 mm** | **PASS** |
| `ISO_Subdomain` / `ISO_USB_to_ISOSPI` 子域间净空 | 隔离三子域互隔 | 1.500 mm | **≥ 1.500 mm** | **PASS** |

---

## 4. 双硬件装配变体与 DNP 钢网禁涂核验

工程通过 Altium Variants 管理两套互斥硬件形态，默认激活 `STD_MOSFET_40A`，完整 394 行变体清单见 [SmartBMS_16S_Variant_Matrix.csv](../release/SmartBMS_16S_Variant_Matrix.csv)：

| 变体名称 | 贴装数量 | DNP 数量 | 关键工程差异与钢网处理 | 制造包入口 |
| :--- | :---: | :---: | :--- | :--- |
| **`STD_MOSFET_40A`**（默认） | 362 | **32** | 实贴 3×2 高边背靠背 `BSC027N10NS5` + `100 Ω 2 W` 预充 + `1 mΩ` Kelvin 分流器；接触器驱动及防烧保护位 `R333/R334` 共 **98 个 DNP 焊盘已执行钢网禁涂** | [Gerber/Drill ZIP](../release/STD_MOSFET_40A/SmartBMS_16S_STD_MOSFET_40A_JLCPCB_Gerber_Drill.zip) · [BOM](../release/STD_MOSFET_40A/SmartBMS_16S_STD_MOSFET_40A_BOM_JLCPCB.csv) · [CPL](../release/STD_MOSFET_40A/SmartBMS_16S_STD_MOSFET_40A_CPL_JLCPCB.csv) |
| **`CLUSTER_CONTACTOR`** | 364 | **30** | 实贴 3× `TPS1H100A` 接触器驱动与干接点回读；**保留 `J501 (BAT+)` & `J503 (BAT-)` 实装**以锚定外接 `200 A / 50 mV` 分流器共模；板载 MOSFET 阵与 `R320` 执行 DNP | [Gerber/Drill ZIP](../release/CLUSTER_CONTACTOR/SmartBMS_16S_CLUSTER_CONTACTOR_JLCPCB_Gerber_Drill.zip) · [BOM](../release/CLUSTER_CONTACTOR/SmartBMS_16S_CLUSTER_CONTACTOR_BOM_JLCPCB.csv) · [CPL](../release/CLUSTER_CONTACTOR/SmartBMS_16S_CLUSTER_CONTACTOR_CPL_JLCPCB.csv) |

---

## 5. 关键可视化与 3D 细节核验

- **Altium Designer 26 工程视图**：[3D 整板视图](assets/ad26_pcb_3d_view.png) · [6 层 PCB 2D 视图](assets/ad26_pcb_2d_layout.png) · [顶层层次原理图](assets/ad26_sch_hierarchy.png) · [IMD 与功率级原理图](assets/ad26_sch_imd_power.png)
- **关键结构 3D 特写**：[4×4S 对称主动均衡区](assets/04_3d_closeup_active_balancing.png) · [IMD 爬电铣槽与 Guard Ring](assets/05_3d_closeup_imd_creepage_slot.png) · [5.0 mm 2.5 kV 隔离带](assets/06_3d_closeup_2k5v_isolation_moat.png) · [整板顶面/底面 3D](assets/pcb_3d_top.png) / [底面](assets/pcb_3d_bottom.png)
- **系统图与仿真曲线**：[系统架构框图](assets/01_system_architecture.png) · [6 层叠层阻抗剖面](assets/02_stackup_and_impedance.png) · [五域隔离拓扑](assets/03_isolation_and_grounding_domains.png) · [双引擎 SPICE 仿真报告](simulations/spice_verification_report.md)
