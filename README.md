# smart-bms-16s

![Altium Designer 26](https://img.shields.io/badge/EDA-Altium%20Designer%2026-334155?style=flat-square)
![Release](https://img.shields.io/github/v/release/soeasy13142/smart-bms-16s?style=flat-square&color=0f766e)
![License](https://img.shields.io/badge/License-CERN--OHL--P%20v2-475569?style=flat-square)

**简体中文** · [English](README.en.md)

面向 48 V / 51.2 V 储能与动力电池包的 **16 串智能 BMS 六层核心板（Rev A1）**。在单块 `120 × 90 mm` 硬件内完成层次化原理图、六层受控阻抗 PCB、双引擎 SPICE 仿真与双装配变体制造包，解决常规单 AFE 方案在均衡效率、在线绝缘监测与高压隔离上的瓶颈。

![Altium Designer 26 整板 3D 视图](docs/assets/ad26_pcb_3d_view.png)
<sub>Altium Designer 26 整板 3D 实拍：6 层板、全器件 3D 封装建模与双装配变体工程</sub>

## 核心规格

| 维度 | 工程方案 |
| :--- | :--- |
| **主控与采集** | `STM32G474` + `TI BQ76952`（16S 电池组，工作电压 `36–67.2 V`，80 V 瞬态钳位） |
| **主动均衡** | `4×4S` 模块化双向隔离反激（150 kHz，组间安培级能量转移）+ AFE 组内被动精调 |
| **在线绝缘监测** | ±12 V 双极性脉冲注入桥，支持 0 V 静态自检、抗母线波动与正/负极阻值独立拆分 |
| **功率与检流** | 低边四线 Kelvin 双冗余检流（AFE 硬件快断 + 独立比较器）；同板支持 **40 A 固态开关**与**高压簇接触器**两套变体 |
| **叠层与安规** | JLCPCB 6 层受控阻抗叠层 · **2.5 kVrms 五域电气隔离**与 5 mm 贯穿无铜隔离带 |

## 系统架构

![SmartBMS-16S 系统硬件架构与信号流](docs/assets/01_system_architecture.png)

- **主/被动混合均衡**：将 16 串拆为 4 路物理对称的反激通道，兼顾安培级均衡效率与器件规模；原边驱动直接从各自 4S 组取电，省去 4 路独立隔离电源。
- **抗干扰在线 IMD**：采用双极性差分激励消除电池母线充放电波动，并结合穿透爬电铣槽与三层有源等电位保护环，兼顾潮湿板面精度与 80 V 硬短路安全。
- **一板双形态**：通过 Altium Variants 切换板载高边背靠背 MOSFET 与 3 路智能接触器驱动，覆盖户储固态通断和高压电池簇两种场景。

## 工程实拍与仿真验证

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/assets/ad26_pcb_2d_layout.png" width="100%" alt="AD26 6层 PCB 2D 布局布线" /><br />
      <sub><b>6 层 PCB 分区布局</b>：4 路对称均衡区、右侧 5 mm 隔离带与底部 IMD 爬电槽</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/assets/04_3d_closeup_active_balancing.png" width="100%" alt="4x4S 主动均衡区 3D 特写" /><br />
      <sub><b>4×4S 均衡阵列 3D 特写</b>：等距物理复制，保证四路开关回路寄生参数一致</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/simulations/fig_balancing_rcd_clamp_stress.png" width="100%" alt="67.2V 满电副边有/无 RCD 钳位仿真对比" /><br />
      <sub><b>满电反激耐压仿真</b>：无吸收尖峰 173 V 击穿风险 → RCD 钳位压至 <b>138 V</b></sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/simulations/fig_imd_transfer_curve_and_error.png" width="100%" alt="在线 IMD 全量程灵敏度与反解误差" /><br />
      <sub><b>双引擎 SPICE 校验</b>：ngspice 与 AD26 交叉验证 IMD 全量程反解一致性</sub>
    </td>
  </tr>
</table>

## 关键难点与工程解法

| 失效风险 | 工程解法与验证收益 |
| :--- | :--- |
| **满电反激副边雪崩击穿** | 67.2 V 满电关断尖峰达 173 V，超出常规 100 V 管耐压 → 副边升级 200 V MOSFET + RCD 吸收，双引擎 SPICE 实测压至 **138 V** |
| **容性母线预充电阻热开路** | 常规 1 W 贴片电阻难抗单脉冲冲击 → 改用 2 W 抗脉冲电阻，留出 **>4× 单脉冲能量裕量** 并在接口契约锁定硬超时 |
| **主负断开倒灌细采排线** | 禁止板内采样端与主功率端短接（双量产变体强制 DNP），从物理上切断均衡脉冲与故障大电流的误回流路径 |
| **高压拉弧与通信地环路** | 辅助电源入口升级 125 V DC 直流分断熔丝；隔离副边的 CAN-FD、USB-C 与 isoSPI 进一步拆分为独立子域 |

## 交付文件与深度文档

本仓库聚焦纯硬件研发与 SPICE 仿真，不含嵌入式固件；软硬件交接引脚与保护阈值均已归档在接口契约中。

| 目录 / 文档 | 内容说明 |
| :--- | :--- |
| [`hardware/`](hardware/) | Altium Designer 26 源文件（7 页原理图、6 层 PCB、本地原子库与 3D 模型） |
| [`release/`](release/) | 矢量原理图/装配/制板 PDF、整板 3D STEP 与双变体嘉立创 Gerber / BOM / CPL |
| [`docs/design_spec.md`](docs/design_spec.md) | 完整电路机理推导、器件选型依据与 FMEA 边界分析 |
| [`docs/verification_report.md`](docs/verification_report.md) | ERC/DRC、六层受控阻抗、等长偏斜、安规爬电间隙与 DFM 审查详表 |
| [`docs/simulations/spice_verification_report.md`](docs/simulations/spice_verification_report.md) | ngspice 与 AD26 双引擎网表、脚本、全工况波形与误差对账 |
| [`docs/interface_contract.md`](docs/interface_contract.md) | STM32 引脚/定时器映射及首板分级上电测试规程（[`bringup_and_test_plan.md`](docs/bringup_and_test_plan.md)） |

> 基于 [CERN-OHL-P v2](LICENSE) 开源 · 制造包同步发布于 [GitHub Releases](https://github.com/soeasy13142/smart-bms-16s/releases)
