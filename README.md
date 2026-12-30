<div align="center">

# SmartBMS-16S

**16 串储能 / 动力电池智能 BMS 核心板（Rev A1）**

主/被动混合能量转移均衡 · 主动双极性在线绝缘监测（IMD） · 低边四线 Kelvin 双冗余检流 · 双硬件变体

[![Altium Designer 26](https://img.shields.io/badge/EDA-Altium%20Designer%2026-A5915F.svg)](hardware/SmartBMS_16S/SmartBMS_16S.PrjPcb)
[![PCB: 6-Layer](https://img.shields.io/badge/PCB-6L%20JLC06161H--3313-2E7D32.svg)](release/SmartBMS_16S_Stackup_Impedance_JLC06161H-3313.md)
[![ERC/DRC: 0 Violations](https://img.shields.io/badge/ERC%20%2F%20DRC-0%20Violations-2EA44F.svg)](docs/verification_report.md)
[![SPICE Verified](https://img.shields.io/badge/SPICE-ngspice%20%2B%20AD26-0A66C2.svg)](docs/simulations/spice_verification_report.md)
[![License: CERN-OHL-P v2](https://img.shields.io/badge/License-CERN--OHL--P%20v2-blue.svg)](LICENSE)

<br />

<img src="docs/assets/ad26_pcb_3d_view.png" alt="Altium Designer 26 整板 3D 视图" width="96%" />

<sub>Altium Designer 26 工程实拍：120 × 90 mm 六层核心板（394 颗元器件 / 60 种封装全 3D STEP 建模），左侧为完整 7 页层次化原理图与双装配变体工程树</sub>

</div>

---

## 选题背景与设计目标

常规 48 V / 16 串锂电 BMS 方案（如单芯片 AFE + 被动电阻均衡）在工商业储能与动力电池场景中存在三个典型短板：

1. **被动均衡耗散发热大、均衡速度慢**：几十毫安的旁路电阻很难拉齐大容量电芯的一致性差异，木桶效应直接缩短整包寿命。
2. **在线绝缘监测（IMD）在潮湿环境和母线波动下易失准**：传统被动分压检测在静态零压或充放电母线抖动时误差偏大，板面若缺乏物理爬电开槽和高阻屏蔽，极易受湿气表面漏电干扰。
3. **检流缺少硬件冗余、单板形态受限**：单一采样链路故障即丧失过流保护；同时，中小功率模组需要板载固态开关，而高压电池簇需要驱动外部接触器并支持多板级联。

**SmartBMS-16S** 围绕上述问题，在 `120 × 90 mm` 六层板内完成了从架构选型、手册核验、7 页层次化原理图、6 层受控阻抗 PCB、双引擎 SPICE 仿真到嘉立创双变体制造包的全流程纯硬件研发与验证。

---

## 系统架构与核心电路设计

<p align="center">
  <img src="docs/assets/01_system_architecture.png" alt="SmartBMS-16S 系统硬件架构与信号流" width="96%" />
</p>

本板基于 **STM32G474VET6**（16 MHz HSE → 170 MHz PLL，184 ps HRTIM1 + 硬件比较器）与 **TI BQ7695204** 16S AFE 构建，核心硬件取舍如下：

- **4×4S 组间双向主动均衡 + 16S 组内被动精调**：将 16 串均分为 4 个 4S 子组，通过 4 路全对称 1:4 双向隔离反激（Coilcraft `NA5743-ALD`，150 kHz）实现子组与整包母线间的能量转移，组内残余压差再由 AFE 做 mV 级被动精调。针对 67.2 V 满电工况下的反射电压与漏感尖峰，整包侧选用 200 V MOSFET（`IPD320N20N3`）并配置 RCD 钳位；隔离驱动（`UCC21520`，200 ns 硬件死区）原边直接取对应 4S 组压自供电，省去 4 路独立辅助隔离电源；副边串接检流电阻直连 MCU 比较器，实现逐周期限流。
- **主动 ±12 V 双极性脉冲注入在线 IMD**：以 0.5~1 Hz 向机壳地注入双极性方波，通过半周期差分算法天然抵消电池母线电压波动，且在 0 V 静态下也可完成自检。三支路星形电阻桥保证了即使 80 V 正极硬短路至机壳，运放与 ADC 仍处于线性区、安全漏电流低于 80 µA。PCB 上专门铣出 `1.60 × 10.50 mm` 穿透爬电槽，并以 `OPA2192A`（±5 pA 偏置电流）在 L1/L3/L6 三层驱动 `IMD_GUARD` 有源保护环包围高阻节点，抑制板面湿气漏电。
- **高边主开关 + 低边四线 Kelvin 双冗余检流**：采用高边通断让低边 `1 mΩ` 四线合金分流器（`R320`）始终维持接地连续。分流器内侧独立采样端同时引出两路差分：路径 A 进入 AFE `SRP/SRN` 执行纳秒级硬件短路关断，路径 B 进入独立零漂电流放大器（`INA240A1`）送往 MCU ADC 与内部比较器，构成独立双冗余过流保护。
- **2.5 kVrms 加强隔离多总线域**：板卡右侧设置贯穿全部 6 层的 `5.00 mm` 无铜隔离沟槽，按功能细分为 CAN-FD 隔离域（双路 5 Mbps `ISO1042B`）、独立 USB-C 地域（`ISOUSB111`，避免 PC 地环路）以及 `isoSPI` 扩展域（`LTC6820` 置电池侧，脉冲变压器 `HM2102NLT` 跨带输出），域间均强制保留 ≥ 1.5 mm 净空。

---

## Altium Designer 26 工程实拍

### 层次化原理图（7 页 A2 图幅 · ERC 0 违规）

工程按电源树、MCU 与存储、16S AFE 与检流、4×4S 主动均衡、在线 IMD 与主功率级、隔离通信拆分为 6 张功能子页 + 1 张顶层互联页，全部采用本地自建原子库（65 符号 / 60 封装）并标注完整 LCSC 料号与手册参数。

<p align="center">
  <img src="docs/assets/ad26_sch_imd_power.png" alt="AD26 原理图编辑器：在线 IMD 与双模主功率路径" width="96%" />
</p>
<p align="center"><sub>AD26 原理图界面实拍（Sheet 05：主动 ±12 V IMD 前端、高边背靠背 MOSFET / 预充与三路接触器驱动）· <a href="release/SmartBMS_16S_Schematics_7Sheets_RevA1.pdf">查看完整 7 页矢量原理图 PDF</a></sub></p>

### 6 层受控阻抗 PCB（`JLC06161H-3313` · DRC 0 违规）

采用 `L1(Sig/Pwr) - L2(GND1) - L3(Sig) - L4(Pwr) - L5(GND2) - L6(Sig/Pwr)` 双地屏蔽叠层，全板 6 分区隔离布局：上方 4 路均衡通道采用完全等距对称复制以保证寄生参数一致；左下方 40 A 主功率区采用三层并联铜皮与底层阻焊开窗加锡加强；右侧 5.0 mm 无铜隔离带与底部 1.6 mm IMD 物理铣槽清晰可见。四组受控阻抗（50 Ω QSPI / 90 Ω USB / 100 Ω isoSPI / 120 Ω CAN-FD）按 Altium 场求解结果布通，QSPI `xSignals` 组内偏斜实测 `22.66 ps ≤ 25 ps`。

<p align="center">
  <img src="docs/assets/ad26_pcb_2d_layout.png" alt="AD26 6层 PCB 2D 布局布线视图" width="96%" />
</p>
<p align="center"><sub>AD26 PCB 2D 实拍：6 层堆栈、4 路对称均衡 Room、5.0 mm 隔离沟槽与 Zone D IMD 物理爬电槽（265 网络 100% 连通，DRC = 0）</sub></p>

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/assets/04_3d_closeup_active_balancing.png" alt="4x4S 对称主动均衡区 3D 特写" width="100%" /><br />
      <sub>4×4S 对称反激均衡矩阵（Coilcraft NA5743 + 隔离驱动阵列）</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/assets/05_3d_closeup_imd_creepage_slot.png" alt="IMD 物理爬电铣槽 3D 特写" width="100%" /><br />
      <sub>Zone D 穿透爬电铣槽（1.60 × 10.50 mm）与高阻保护区</sub>
    </td>
  </tr>
</table>

---

## SPICE 电路仿真验证

针对本板最容易在实物阶段暴露风险的两个模拟/电力电子核心模块，基于实际 BOM 器件参数在 **ngspice-47** 与 **Altium Designer 26 内置 SPICE** 中完成了交叉仿真验证（完整网表、绘图脚本与数据对账见 [SPICE 仿真报告](docs/simulations/spice_verification_report.md)）：

- **主动双极性 IMD 桥**：在 `50 kΩ ~ 20 MΩ` 范围内反解相对误差 ≤ `0.401%`（叠加 `5 Vpp / 5 Hz` 母线波动时误差仅 `-0.006%`）；80 V 正极硬短路至机壳时 ADC 峰值 `2.177 V`（零削波）、漏流 `71.4 µA`；两套仿真引擎结果偏差 `< 0.05 mV`。
- **4×4S 150 kHz 双向反激均衡**：正/反向能量转移峰值电流均低于 `NA5743-ALD` `7.0 A` 饱和红线；最坏 67.2 V 满电关断工况下，撤除 RCD 时副边漏极尖峰冲至 `172.8 V`，投入 RCD 吸收后稳定钳位于 `138.5 V`（Altium 复测 `137.69 V`），为 200 V 开关管留出 > 60 V 安全裕量。

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/simulations/fig_imd_transfer_curve_and_error.png" alt="在线 IMD 灵敏度曲线与反解误差" width="100%" /><br />
      <sub>在线 IMD 传递灵敏度曲线与 50 kΩ–20 MΩ 反解相对误差</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/simulations/fig_balancing_150khz_switching.png" alt="4x4S 主动均衡 150 kHz 稳态开关与检流仿真" width="100%" /><br />
      <sub>4×4S 双向反激 150 kHz 稳态开关、绕组电流与消隐检流波形</sub>
    </td>
  </tr>
</table>

---

## 双硬件装配变体

同一块 PCB 通过 Altium Variants 原生支持两套工程形态，未贴装器件均自动执行 DNP 钢网禁涂：

| 装配变体 | 适用场景 | 功率通断与检流配置 | 制造文件 |
| :--- | :--- | :--- | :--- |
| **`STD_MOSFET_40A`**（默认） | 独立 16S 储能模组（25 A 自冷 / 40 A 加强） | 板载 3×2 高边背靠背 MOSFET + `100 Ω / 2 W` 预充 + 板载 `1 mΩ` 四线分流器 | [Gerber/Drill ZIP](release/STD_MOSFET_40A/SmartBMS_16S_STD_MOSFET_40A_JLCPCB_Gerber_Drill.zip) · [BOM](release/STD_MOSFET_40A/SmartBMS_16S_STD_MOSFET_40A_BOM_JLCPCB.csv) · [CPL](release/STD_MOSFET_40A/SmartBMS_16S_STD_MOSFET_40A_CPL_JLCPCB.csv) |
| **`CLUSTER_CONTACTOR`** | ≥ 200 A 高压电池簇主控 | 3 路 `TPS1H100A` 智能高边接触器驱动 + 辅助干接点粘连回读 + 外接 `200 A / 50 mV` 分流器（保留 `J501/J503` 共模锚定） | [Gerber/Drill ZIP](release/CLUSTER_CONTACTOR/SmartBMS_16S_CLUSTER_CONTACTOR_JLCPCB_Gerber_Drill.zip) · [BOM](release/CLUSTER_CONTACTOR/SmartBMS_16S_CLUSTER_CONTACTOR_BOM_JLCPCB.csv) · [CPL](release/CLUSTER_CONTACTOR/SmartBMS_16S_CLUSTER_CONTACTOR_CPL_JLCPCB.csv) |

---

## 工程文档与仓库导航

详细的器件核验依据、闭式参数计算、STM32G474 引脚与外设契约、首板分级上电调试规程以及直接用于制板贴片的交付文件，均按模块归档于仓库中：

```text
SmartBMS-16S/
├── hardware/
│   ├── SmartBMS_16S/               # Altium Designer 26 主工程（7 页原理图 / 6 层 PCB / 3 套 OutJob）
│   └── libs/                       # 本地原子库（65 符号 SchLib / 60 封装 PcbLib / 60 个 3D STEP）
├── docs/
│   ├── design_spec.md              # 系统架构与硬件设计规格书
│   ├── verification_report.md      # ERC / DRC / 阻抗 / 隔离与 DFM 验收报告
│   ├── interface_contract.md       # STM32G474 引脚分配、时钟树与软硬件接口契约
│   ├── bringup_and_test_plan.md    # 首板 Stages 0–6 分级上电与双变体硬件实验规程
│   ├── calculations/               # 主动均衡、IMD、检流、电源树、预充与热设计计算书
│   ├── datasheets/                 # 核心 IC 官方手册参数核验矩阵
│   ├── simulations/                # ngspice-47 网表 (.cir)、绘图脚本 (.py)、波形与仿真报告
│   └── assets/                     # AD26 界面实拍、架构/叠层/隔离矢量图及 3D 渲染
└── release/
    ├── SmartBMS_16S_Schematics_7Sheets_RevA1.pdf       # 7 页全彩矢量原理图
    ├── SmartBMS_16S_Assembly_Drawings_RevA1.pdf        # 顶/底独立装配图
    ├── SmartBMS_16S_Fabrication_Drawings.pdf           # 含外框/孔距/铣槽尺寸的制板工程图
    ├── SmartBMS_16S_RevA1.step                         # 带 78 处钻孔与 394 颗器件的整板 3D STEP
    ├── SmartBMS_16S_Stackup_Impedance_JLC06161H-3313.md # 6 层叠层与受控阻抗制板规范
    ├── SmartBMS_16S_Variant_Matrix.csv                 # 双变体 394 行全量装配矩阵
    ├── STD_MOSFET_40A/                                 # 变体 A 嘉立创 Gerber/Drill/BOM/CPL 及 DRC 报告
    └── CLUSTER_CONTACTOR/                              # 变体 B 嘉立创 Gerber/Drill/BOM/CPL
```

> **说明**：本项目聚焦纯硬件与 SPICE 仿真闭环，不包含嵌入式固件源码；软硬件交接所需的全部引脚定义、定时器通道、DMA 映射、保护阈值与预充超时约束已完整记录于 [docs/interface_contract.md](docs/interface_contract.md)。

## 开源协议

本项目硬件源文件、文档与仿真脚本基于 [CERN Open Hardware Licence Version 2 – Permissive (CERN-OHL-P v2)](LICENSE) 开源发布。
