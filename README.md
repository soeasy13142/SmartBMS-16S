<div align="center">

# SmartBMS-16S

**16 串储能 / 动力电池智能 BMS 核心板（Rev A1）**

4×4S 双向隔离反激主动均衡 · 主动 ±12 V 双极性在线 IMD · 低边四线 Kelvin 双冗余检流 · 五域强隔离 6 层板

[![Altium Designer 26](https://img.shields.io/badge/EDA-Altium%20Designer%2026-A5915F.svg)](hardware/SmartBMS_16S/SmartBMS_16S.PrjPcb)
[![PCB: 6L JLC06161H-3313](https://img.shields.io/badge/PCB-6L%20JLC06161H--3313-2E7D32.svg)](release/SmartBMS_16S_Stackup_Impedance_JLC06161H-3313.md)
[![ERC/DRC: 0 Violations](https://img.shields.io/badge/ERC%20%2F%20DRC-0%20Violations-2EA44F.svg)](docs/verification_report.md)
[![SPICE: ngspice + AD26](https://img.shields.io/badge/SPICE-ngspice--47%20%2B%20AD26-0A66C2.svg)](docs/simulations/spice_verification_report.md)
[![License: CERN-OHL-P v2](https://img.shields.io/badge/License-CERN--OHL--P%20v2-blue.svg)](LICENSE)

<br />

<img src="docs/assets/ad26_pcb_3d_view.png" alt="Altium Designer 26 整板 3D 视图" width="96%" />

<sub>Altium Designer 26 工程实拍：`120 × 90 mm` 六层板（394 颗器件 / 60 种封装全 AP214 3D 建模），左侧为 7 页层次化原理图与双装配变体工程树</sub>

</div>

---

## 1. 项目定位与工程问题

面向 48 V / 51.2 V LFP 及 59.2 V NMC 储能模组与动力电池包（工作范围 36.0–67.2 V，80 V 瞬态钳位），常见 16 串 BMS 方案普遍停留在“单 AFE + 几十毫安被动旁路 + 简易分压绝缘检测”阶段，在大容量模组一致性维护、潮湿/波动工况绝缘监测及高压簇级扩展上存在明显瓶颈。

**SmartBMS-16S** 按研究生硬件课题与可量产标准，在单块 `120 × 90 mm` 六层板内完成了从拓扑建模、官方手册逐项核验、7 页层次化原理图、6 层受控阻抗 PCB、双引擎 SPICE 仿真到嘉立创双变体制造文件的纯硬件闭环，重点解决以下四项工程问题：

1. 在不引入 32 开关双面复杂矩阵的前提下，兼顾**安培级组间能量转移效率**与 **67.2 V 满电反激漏感耐压安全**；
2. 解决电池包 **0 V 静态自检、充放电母线波动干扰与高阻板面湿气漏电** 下的在线绝缘电阻精确解耦；
3. 实现 **AFE 硬件短路保护与 MCU 独立比较器** 的双通道低边四线 Kelvin 冗余检流，并兼容户储固态开关与高压簇接触器两套形态；
4. 在紧凑板幅内落实 **2.5 kVrms 五域电气隔离**、四组微带受控阻抗与 `IPC-2152` 40 A 多层载流散热。

---

## 2. 系统架构与核心电路机理

<p align="center">
  <img src="docs/assets/01_system_architecture.png" alt="SmartBMS-16S 系统硬件架构与信号流" width="96%" />
</p>

整板由 `STM32G474VET6`（16 MHz HSE → 170 MHz PLL，184 ps `HRTIM1` + 7 路内部比较器）协同 `TI BQ7695204` 16S AFE 构建，核心子电路机理与取舍如下：

### 2.1 模块化 4×4S 双向隔离反激主动均衡（主/被动混合）

将 16 串均分为 4 个 4S 子组，每组配置完全同构的 `1:4` 双向隔离反激通道（Coilcraft `NA5743-ALD`，150 kHz，12 W 级 / 组侧 1.5–2.0 A 脉冲转移）直连整包母线，组内残余压差由 `BQ76952` 做 mV 级被动精调。该拓扑在器件规模与均衡效率间取得平衡，且 PCB 上四路通道采用等距物理复制，保证开关回路寄生电感一致。

满电工况（$V_{\text{pack(max)}} = 67.2\text{ V}$、$V_{\text{grp(max)}} = 16.8\text{ V}$）下，整包侧（副边）开关管关断承受的漏源峰值应力为：

$$
V_{DS,\text{sec(max)}} = V_{\text{pack(max)}} + N \cdot V_{\text{grp(max)}} + V_{\text{lk}} = 67.2 + 4 \times 16.8 + V_{\text{lk}} > 134.4\text{ V}
$$

常规 100 V MOSFET 在此必然雪崩击穿；本设计副边定型 200 V `IPD320N20N3` 并配置 `BAS21 / 10 nF / 4.7 kΩ` RCD 吸收网络（后文 SPICE 实测将 172.8 V 尖峰压制至 138.5 V）。栅极驱动选用通道间隔离 1500 V 的 `UCC21520`（`R_DT = 20 kΩ` 锁定 200 ns 硬件死区），**原边直接取对应 4S 组压（10.0–16.8 V，16 V 稳压管钳位）自供电**，省去 4 路独立辅助隔离电源；副边源极串接 `0.20 Ω` + `100 Ω / 1 nF` 前沿消隐滤波直连 MCU `COMP2–5`，实现纳秒级逐周期限流。

### 2.2 主动 ±12 V 双极性脉冲注入在线 IMD

采用 `TPS63700`（支持 `PE3` 按需关断，级联从板可休眠）配合 `ADG5419` 以 0.5–1.0 Hz 向星形三支路桥（激励电阻 `200 kΩ`、基准下拉 `100 kΩ`、高压串联注入 `2 × 499 kΩ = 998 kΩ`）注入 ±12 V 双极性方波。设等效总绝缘 $R_{\text{ISO}} = R_{\text{ISO}+} \parallel R_{\text{ISO}-}$，机壳开路戴维南电势为 $V_{\text{CH,oc}}$，检测节点稳态电势与半周期差分幅值满足：

$$
V_{\text{SENSE}}(V_{\text{EXC}}) = \frac{G_E V_{\text{EXC}} + G_{\text{CH}} V_{\text{CH,oc}}}{G_E + G_R + G_{\text{CH}}}, \qquad
\Delta V_{\text{SENSE}} = \frac{V_{\text{SENSE}}(+12) - V_{\text{SENSE}}(-12)}{2} = \frac{12\,G_E}{G_E + G_R + G_{\text{CH}}}
$$

- **双参数同步解耦与抗母线波动**：差分项 $\Delta V_{\text{SENSE}}$ 完全消去电池电压 $V_{\text{BAT}}$ 与低频充放电波动，唯一反解总绝缘 $R_{\text{ISO}}$（0 V 静态亦可自检）；半周期均值 $\bar{V}_{\text{SENSE}}$ 同时提取 $V_{\text{CH,oc}}$，实现正极 $R_{\text{ISO}+}$ 与负极 $R_{\text{ISO}-}$ 的独立拆分。
- **全故障零饱和与 `ISO 6469-3` 限流**：即便 80 V 正极硬短路至机壳，检测节点峰值仅 +8.76 V（经三电阻平移映射至 `ADC = 2.177 V < 2.500 V`，运放与 ADC 均无削波），最大安全漏电流 71.4 µA（远低于 500 µA 人体感知阈值）。
- **板面湿气漏电双道防线**：`R501/R502` 跨越 `1.60 × 10.50 mm` 穿透式物理爬电铣槽，同时由 `OPA2192A`（±5 pA 偏置电流）在 L1/L3/L6 三层驱动 `IMD_GUARD` 有源等电位保护环包围 `IMD_SENSE`，将高阻节点表面漏电驱动压差压低至 `< 5 µV`。

### 2.3 高边主功率通断与低边四线 Kelvin 双冗余检流

利用 `BQ76952` 内置高边电荷泵（`V_BAT + 11 V`）在 `BAT_P → LOAD_P` 侧通断主回路，保证低边 `BAT_N → R320 (1 mΩ 四端分流器) → PACK_N` 始终维持接地连续，严格满足 AFE `SRP/SRN` 的 `±200 mV` 共模限值。分流器内侧独立 Sense 焊盘引出两路完全独立的差分链路：路径 A 进入 `BQ76952` 执行库仑积分与 150 A 硬件短路快断；路径 B 经 `0 Ω` 直连零漂高 CMRR 放大器 `INA240A1`（增益 20 V/V，1.250 V 偏置中点）送至 MCU ADC 与 `COMP1` 硬件窗口比较器，构成双冗余过流封波。

---

## 3. 关键失效模式与极限边界设计（FMEA 复盘）

下表汇总设计阶段针对高压、大脉冲与多变体工况识别并完成硬件兜底的 5 项高危边界：

| 高危失效场景 | 物理边界与失控机理 | 硬件兜底方案与量化裕量 |
| :--- | :--- | :--- |
| **满电反激副边雪崩击穿** | 67.2 V 满电关断时 $V_{\text{pack}} + 4 V_{\text{grp}} + V_{\text{lk}}$ 无吸收尖峰达 **172.8 V**，超出 100 V 管 +72.8 V | 副边定型 200 V `IPD320N20N3` + `BAS21 / 10 nF / 4.7 kΩ` RCD，尖峰压至 **138.5 V**（余量 61.5 V） |
| **容性母线预充电阻烧毁** | 典型 $C_{\text{bus}} = 1000\ \mu\text{F}$ @ 67.2 V 预充单脉冲能量 $E_{\text{pulse}} = \frac{1}{2}CV^2 = \mathbf{2.26\text{ J}}$、峰值 45.2 W，常规 1 W 2512 易热开路 | 升级 2 W 抗脉冲 `CRM2512`（100 Ω，单脉冲耐受 > 10 J，**> 4.4× SOA**）；$5\tau = 0.50\text{ s}$，接口契约锁定 800 ms 硬超时 |
| **高压辅助电源直流拉弧** | 常规 63 V DC 贴片保险丝无法在 67.2 V 满电或 80 V 瞬态下可靠灭弧 | 输入保险丝 `F101` 升级为 **125 V DC / 2.0 A** 直流分断规格（`F1206HI2000V125T`） |
| **主负断开烧毁采排线** | 若在板内短接 `VC0–BAT_N` / `VC16–BAT_P`，均衡脉冲或先断主负时大电流会灌入 2.54 mm 细采排线 | `R333 / R334` 在两套量产变体中均强制锁定 **DNP**，彻底阻断大电流经采排回流 |
| **簇级变体分流器共模漂移** | 接触器版撤除板载功率级后，外接分流器若缺少 `BAT_N` 参考极易触发 AFE 共模超限 | `CLUSTER_CONTACTOR` 保留 `J501/J503` 实装锚定基准；外接 `200 A / 50 mV (0.25 mΩ)` 分流器 1:1 复用原 `±50 mV` 满量程且 $\lvert V_{\text{CM}} \rvert \le 50\text{ mV}$ |

---

## 4. 六层叠层阻抗、五域隔离与接地工程落地（SI / EMC）

采用 JLCPCB 标准 6 层受控阻抗压合叠层 `JLC06161H-3313`（成品实算 1.54 mm，外层 1.0 oz / 内层 0.5 oz），以 `L2 (GND1)` 与 `L5 (GND2)` 构筑双参考地法拉第屏蔽腔，全板所有高速微带与敏感模拟链路严格依场求解结果布线：

- **受控阻抗与时序**：外层微带按 Altium 2D 场求解器锁定 50 Ω（QSPI / HSE / SPI）、90 Ω（隔离 USB-C）、100 Ω（`isoSPI`）与 120 Ω（双路 5 Mbps CAN-FD）；QSPI 经 33 Ω 源端串阻建立 `xSignals`，组内实测偏斜 **22.66 ps ≤ 25 ps**。
- **五域隔离与单点 Kelvin 接地**：`X = 88–93 mm` 设置贯穿全部 6 层的 **5.00 mm 无铜隔离沟槽**，仅 5 颗 5 kV 级隔离器件跨骑（实测爬电间隙 **5.82–11.55 mm**）；隔离副边细分为 CAN-FD 域（`GND_ISO`）、USB 独立域（`GND_USB_ISO`，由 VBUS 自供电切断 PC 地环路）与 `isoSPI` 浮地扩展域（脉冲变压器 `HM2102NLT` 跨带输出），子域间均强制净空 ≥ 1.50 mm；电池侧 `GND / AGND / PGND` 于分流器 `R320` 内侧精确单点汇接。
- **载流热设计（`IPC-2152`）**：Zone C 主功率回路通过 L1 + L4 + L6 三层并联铜皮（等效 > 2.5 oz）、54 颗 `0.3 mm` 漏极热过孔阵列及底层阻焊开窗加锡加强带，支持 **25 A 自然对流 / 40 A 散热加强连续运行**（40 A 时 3×2 并联背靠背总导通损耗 4.72 W，最坏结温 76.6 °C）。

<p align="center">
  <img src="docs/assets/02_stackup_and_impedance.png" alt="JLCPCB 6层压合叠层与四组微带受控阻抗求解" width="96%" />
</p>
<p align="center">
  <img src="docs/assets/03_isolation_and_grounding_domains.png" alt="五域电位隔离、物理爬电铣槽与单点 Kelvin 接地拓扑" width="96%" />
</p>

---

## 5. Altium Designer 26 工程实拍

<p align="center">
  <img src="docs/assets/ad26_sch_imd_power.png" alt="AD26 原理图编辑器实拍：Sheet 05 在线 IMD 与双模功率级" width="96%" />
</p>
<p align="center"><sub>AD26 层次化原理图实拍（Sheet 05：±12 V 双极性 IMD 前端、高边背靠背 MOSFET / 2 W 预充与三路接触器驱动，ERC = 0）· <a href="release/SmartBMS_16S_Schematics_7Sheets_RevA1.pdf">下载 7 页矢量原理图 PDF</a></sub></p>

<p align="center">
  <img src="docs/assets/ad26_pcb_2d_layout.png" alt="AD26 6层 PCB 2D 布局布线实拍" width="96%" />
</p>
<p align="center"><sub>AD26 6 层 PCB 2D 实拍：6 分区布局、4 路等距对称均衡 Room、右侧 5.0 mm 无铜隔离带与底部 1.6 mm IMD 物理爬电槽（265 网络 100% 连通，Batch DRC = 0）</sub></p>

<table>
  <tr>
    <td width="33.3%" align="center">
      <img src="docs/assets/04_3d_closeup_active_balancing.png" alt="4x4S 主动均衡区 3D 特写" width="100%" /><br />
      <sub>4×4S 全对称反激均衡阵列</sub>
    </td>
    <td width="33.3%" align="center">
      <img src="docs/assets/05_3d_closeup_imd_creepage_slot.png" alt="IMD 物理爬电铣槽 3D 特写" width="100%" /><br />
      <sub>1.60 × 10.50 mm IMD 爬电槽</sub>
    </td>
    <td width="33.3%" align="center">
      <img src="docs/assets/06_3d_closeup_2k5v_isolation_moat.png" alt="5.0 mm 2.5 kV 隔离带 3D 特写" width="100%" /><br />
      <sub>5.0 mm 2.5 kVrms 隔离跨带区</sub>
    </td>
  </tr>
</table>

---

## 6. 双引擎 SPICE 仿真与定量验收闭环

针对最易在打样阶段失效的两个模拟与电力电子核心电路，基于实际 BOM 参数在 **ngspice-47** 与 **Altium Designer 26 内置 SPICE** 进行了交叉瞬态仿真（网表与绘图脚本见 [docs/simulations/](docs/simulations/)）：

- **主动双极性 IMD 桥**：`50 kΩ–20 MΩ` 全量程反解相对误差 **≤ 0.401%**（`50 kΩ–10 MΩ` ≤ 0.133%）；在 51.2 V 母线叠加 `5 Vpp / 5 Hz` 波动时，500 kΩ 反解误差仅 **-0.006%**；两套 SPICE 引擎结果偏差 **< 0.05 mV**。
- **4×4S 150 kHz 双向反激与 RCD 钳位**：正/反向能量转移峰值电流分别为 6.23 A / 6.50 A（均低于 `NA5743-ALD` 7.0 A 饱和红线）；最坏 67.2 V 满电关断工况下，无 RCD 时副边漏极尖峰冲至 **172.8 V**，启用 RCD 后钳位于 **138.5 V**（Altium 复测 137.69 V，偏差 0.58%）。
- **DFM 与首板实验闭环**：整板通过 JLCPCB 6 层工艺审查（最细线 `0.112 ≥ 0.090 mm`、最小孔 `0.150 mm`、最小焊环 `0.075 ≥ 0.050 mm`、19/19 单连通铺铜零孤岛、`2,859` 泪滴），并配套 Stages 0–6 首板分级上电测试规程（[bringup_and_test_plan.md](docs/bringup_and_test_plan.md)）。

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/simulations/fig_imd_transfer_curve_and_error.png" alt="在线 IMD 灵敏度曲线与反解误差" width="100%" /><br />
      <sub>在线 IMD 传递灵敏度曲线与 50 kΩ–20 MΩ 反解相对误差</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/simulations/fig_balancing_rcd_clamp_stress.png" alt="67.2V 满电副边有/无 RCD 钳位对比仿真" width="100%" /><br />
      <sub>67.2 V 满电副边耐压仿真：无 RCD 172.8 V 击穿风险 vs RCD 钳位 138.5 V</sub>
    </td>
  </tr>
</table>

<details>
<summary><b>展开查看：双引擎 SPICE 补充波形与 IMD 全点位误差对账</b></summary>
<br />

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/simulations/fig_balancing_150khz_switching.png" alt="150 kHz 双向反激稳态开关与检流仿真" width="100%" /><br />
      <sub>4×4S 150 kHz 正/反向稳态开关、绕组电流与消隐检流波形</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/simulations/fig_imd_bipolar_waveforms.png" alt="IMD 全工况瞬态仿真波形" width="100%" /><br />
      <sub>IMD 正常 / 500 kΩ / 5 Vpp 母线波动 / 80 V 硬短路全工况瞬态波形</sub>
    </td>
  </tr>
</table>

| 待测 $R_{\text{ISO}+}$ | `ngspice` $V_{\text{SENSE}}(-/+)$ (V) | `ngspice` $V_{\text{ADC}}(-/+)$ (V) | 半周期差分 $\Delta V_{\text{ADC}}$ (mV) | 反解值 | 相对误差 |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 50 kΩ | -0.698 / +6.823 | 0.6816 / 1.8704 | 594.39 | 49.998 kΩ | -0.003% |
| 500 kΩ | -1.648 / +6.011 | 0.5315 / 1.7421 | 605.31 | 499.995 kΩ | -0.001% |
| 2.0 MΩ | -2.799 / +5.027 | 0.3495 / 1.5865 | 618.49 | 1.99996 MΩ | -0.002% |
| 10.0 MΩ | -3.667 / +4.284 | 0.2123 / 1.4691 | 628.40 | 9.9867 MΩ | -0.133% |
| 20.0 MΩ | -3.825 / +4.149 | 0.1873 / 1.4478 | 630.22 | 19.9198 MΩ | -0.401% |
| ∞ (正常) | -3.999 / +4.000 | 0.1598 / 1.4242 | 632.23 | > 10 GΩ | 0.000% |

完整双引擎仿真对账与建模脚本详见 [docs/simulations/spice_verification_report.md](docs/simulations/spice_verification_report.md)。

</details>

<details>
<summary><b>展开查看：受控阻抗差分对、QSPI xSignals 等长与安规实测间隙汇总</b></summary>
<br />

- **安规实测间隙（Altium DRC 0 违规）**：`U601` 隔辅 5.820 mm、`U602/U603` CAN-FD 隔离器 8.900 mm、`U604` USB 隔离器 7.250 mm、`T601` `isoSPI` 脉冲变压器 11.550 mm（均大于 4.000 mm 加强隔离红线）；机壳安装孔对高压母线 ≥ 1.500 mm；Zone D 物理铣槽 1.600 × 10.500 mm。
- **10 组差分对长度偏差**：`DP_USB_MCU` 0.071 mm、`DP_USB_ISO` 0.944 mm、`DP_ISOSPI_PRI` 0.446 mm、`DP_ISOSPI_EXP` 0.000 mm、`DP_CAN1/2_IC` 0.000 mm、`DP_KELVIN` 0.991 mm、`DP_AFE_SR` 0.895 mm。
- **QSPI `xSignals` 传播延时**：`CLK` 211.61 ps、`IO0` 234.27 ps、`IO1` 221.08 ps、`IO2` 221.60 ps、`IO3` 224.11 ps、`NCS` 228.77 ps → **组内最大偏斜 22.66 ps ≤ 25 ps**。

完整数据与 Altium 原生 HTML 报告见 [docs/verification_report.md](docs/verification_report.md)。

</details>

<details>
<summary><b>展开查看：7 页 A2 层次化原理图总览与位号分区</b></summary>
<br />

<p align="center">
  <img src="docs/assets/ad26_sch_hierarchy.png" alt="AD26 顶层层次化原理图实拍" width="94%" />
</p>

| 图纸 | 位号段 | 核心电路 |
| :--- | :---: | :--- |
| `00_Top_Hierarchy` | — | 6 模块 Sheet Symbols 与 106 路跨页端口总览 |
| `01_Power_Tree_Protection` | 100 | 125 V DC 熔断/TVS、`LM5164` (12 V) → `TPS54302` (5 V) → 双低噪 LDO、`REF5025A` 与 `TPS63700` (-12 V) |
| `02_MCU_Control_Storage` | 200 | `STM32G474VET6`、16 MHz HSE / 32.768 kHz LSE、SWD、`W25Q64JV` QSPI 黑匣子与故障锁存 |
| `03_AFE_16S_Kelvin_Sensing` | 300 | 16S 采排与 RC 防护、`BQ7695204`、6 路 NTC、1 mΩ 四线 Kelvin 双路径（AFE + `INA240A1`） |
| `04_Active_Balancing_4x4S` | 400 | 4 路全对称 `1:4` 双向隔离反激（`NA5743-ALD` + 200 V 副边 RCD + `UCC21520` + 逐周期检流） |
| `05_Online_IMD_PowerPath` | 500 | 主动 ±12 V 双极性 IMD 桥与三层保护环、高边 MOSFET / 2 W 预充及三路 `TPS1H100A` 接触器驱动 |
| `06_Isolated_Comms_DaisyChain` | 600 | `H0505S-1WR3` 隔辅、双路 `ISO1042B` CAN-FD、`ISOUSB111` USB-C 与 `LTC6820 + HM2102NLT` `isoSPI` |

</details>

---

## 7. 双硬件变体与仓库导航

同一套 PCB 通过 Altium Variants 支持两套互斥装配形态，所有未贴装 SMD 焊盘均自动执行 DNP 钢网禁涂（完整发布包亦托管于 [GitHub Release v1.1-revA1](https://github.com/soeasy13142/SmartBMS-16S/releases/tag/v1.1-revA1)）：

| 变体名称 | 贴装 / DNP | 功率通断与检流配置 | 嘉立创制造包 |
| :--- | :---: | :--- | :--- |
| **`STD_MOSFET_40A`**（默认） | 362 / 32 | 板载 3×2 高边背靠背 MOSFET + 100 Ω 2 W 预充 + 1 mΩ 四线分流器（98 个 DNP 焊盘钢网禁涂） | [Gerber/Drill ZIP](release/STD_MOSFET_40A/SmartBMS_16S_STD_MOSFET_40A_JLCPCB_Gerber_Drill.zip) · [BOM](release/STD_MOSFET_40A/SmartBMS_16S_STD_MOSFET_40A_BOM_JLCPCB.csv) · [CPL](release/STD_MOSFET_40A/SmartBMS_16S_STD_MOSFET_40A_CPL_JLCPCB.csv) |
| **`CLUSTER_CONTACTOR`** | 364 / 30 | 3 路 `TPS1H100A` 智能高边接触器驱动 + 粘连回读 + 外接 `200 A / 50 mV` 分流器（保留 `J501/J503` 共模锚定） | [Gerber/Drill ZIP](release/CLUSTER_CONTACTOR/SmartBMS_16S_CLUSTER_CONTACTOR_JLCPCB_Gerber_Drill.zip) · [BOM](release/CLUSTER_CONTACTOR/SmartBMS_16S_CLUSTER_CONTACTOR_BOM_JLCPCB.csv) · [CPL](release/CLUSTER_CONTACTOR/SmartBMS_16S_CLUSTER_CONTACTOR_CPL_JLCPCB.csv) |

```text
SmartBMS-16S/
├── hardware/
│   ├── SmartBMS_16S/              # Altium Designer 26 主工程（7 页原理图 / 6 层 PCB / 3 套 OutJob）
│   └── libs/                      # 本地原子库（65 符号 SchLib / 60 封装 PcbLib / 60 个 AP214 STEP）
├── docs/
│   ├── design_spec.md             # 系统架构与硬件设计规格书
│   ├── verification_report.md     # ERC / DRC / 阻抗 / 安规间隙与 DFM 验收报告
│   ├── interface_contract.md      # STM32G474 引脚、HRTIM/DMA 映射与保护阈值接口契约
│   ├── bringup_and_test_plan.md   # 首板 Stages 0–6 分级上电与双变体硬件实验规程
│   ├── calculations/              # 主动均衡、IMD、检流、电源树、预充 SOA 与热设计计算书
│   ├── datasheets/                # 核心器件官方手册参数核验档案
│   ├── simulations/               # ngspice-47 网表 (.cir)、绘图脚本 (.py)、波形与仿真报告
│   └── assets/                    # AD26 实拍、架构/叠层/隔离矢量图及 3D 特写
└── release/
    ├── SmartBMS_16S_Schematics_7Sheets_RevA1.pdf        # 7 页全彩矢量原理图
    ├── SmartBMS_16S_Assembly_Drawings_RevA1.pdf         # 顶/底独立装配图
    ├── SmartBMS_16S_Fabrication_Drawings.pdf            # 含外框/孔距/铣槽尺寸的制板工程图
    ├── SmartBMS_16S_RevA1.step                          # 带 78 处钻孔与 394 颗器件的整板 3D STEP
    ├── SmartBMS_16S_Stackup_Impedance_JLC06161H-3313.md # 6 层叠层与受控阻抗制板规范
    ├── SmartBMS_16S_Variant_Matrix.csv                  # 双变体 394 行全量装配矩阵
    ├── STD_MOSFET_40A/                                  # 变体 A 制造包与 Altium 原生 DRC 报告
    └── CLUSTER_CONTACTOR/                               # 变体 B 制造包
```

> **范围说明**：本仓库聚焦纯硬件研发与 SPICE 仿真闭环，不包含嵌入式固件源码；软硬件交接所需的全部引脚定义、定时器通道、DMA 映射、保护阈值与预充超时约束均已归档于 [docs/interface_contract.md](docs/interface_contract.md)。

## 开源协议

本项目硬件源文件、文档与仿真脚本基于 [CERN Open Hardware Licence Version 2 – Permissive (CERN-OHL-P v2)](LICENSE) 发布。
