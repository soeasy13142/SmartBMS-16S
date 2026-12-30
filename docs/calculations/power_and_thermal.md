# SmartBMS-16S 电源树、热设计与叠层阻抗计算书

所有参数均依据器件官方 Datasheet 闭式公式与 Altium Designer 26 叠层场求解器核算。

---

## 1. 宽压多域电源树计算

### 1.1 `U101` — `LM5164DDAR` (`BAT_P 36~80 V → V12V_AUX 12.0 V / 1 A`)
依据 `SNVSAU4D` Eq. 15–26 (p. 17–19)，$V_{\text{ref}} = 1.20\text{ V}$，目标 $f_{\text{SW}} = 300\text{ kHz}$：
- **导通时间电阻**：$R_{\text{RON}} = \frac{12 \times 2500}{300} = 100\text{ k}\Omega$（E96 1%）。最小导通时间校验：$V_{\text{IN(max)}} = \frac{12}{50\text{ ns} \times 300\text{ kHz}} = 800\text{ V} \gg 80\text{ V}$。
- **反馈分压**：$R_{\text{FB1}} = 453\text{ k}\Omega$，$R_{\text{FB2}} = 49.9\text{ k}\Omega \Rightarrow V_{\text{OUT}} = 1.2 \times (1 + \frac{453}{49.9}) = \mathbf{12.094\text{ V}}$（误差 `+0.78%`）。
- **主电感**：按 $V_{\text{IN}}=51.2\text{ V}, V_{\text{OUT}}=12\text{ V}, I_{\text{OUT}}=1\text{ A}, f_{\text{SW}}=300\text{ kHz}$ 及 40% 纹波比算得理论值 `76.8 µH`（峰值 `1.20 A`）；选用 TI 典例标准值 **`68 µH / 3 A`**（`C7431083`），51.2 V 时纹波 `450 mA`（45%），峰值 `1.23 A < 3 A` 饱和电流。
- **Type-3 纹波注入网络**：按 TI Fig. 7-1 典例取 $R_A = 453\text{ k}\Omega$，$C_A = 3.3\text{ nF}$，$C_B = 56\text{ pF}$ (C0G)，$C_{\text{BST}} = 2.2\text{ nF}$ (50V X7R，严格在手册 `1.5–2.5 nF` 范围内！)。
- **输入/输出电容**：$C_{\text{IN}} = 2 \times 2.2\ \mu\text{F} / 100\text{ V}$ X7R + $100\text{ nF} / 100\text{ V}$；$C_{\text{OUT}} = 2 \times 22\ \mu\text{F} / 25\text{ V}$ X7R。

### 1.2 `U102` — `TPS54302DDCR` (`V12V_AUX 12 V → V5V_SYS 5.0 V / 2 A 负载`)
依据 `SLVSDG6C` Eq. 6–16 & Table 7-2 (p. 15–18)，$V_{\text{FB}} = 0.596\text{ V}$，$f_{\text{SW}} = 400\text{ kHz}$：
- **反馈分压**：$R_2 = 97.6\text{ k}\Omega$（或 TI 典例 `100 kΩ`），$R_3 = 13.3\text{ k}\Omega \Rightarrow V_{\text{OUT}} = \mathbf{4.970\text{ V}}$（`-0.61%`），并联前馈电容 $C_{\text{ff}} = 75\text{ pF}$ (C0G)。
- **主电感**：理论计算 `10.5 µH`（峰值 `2.35 A`）→ 选用 **`10 µH / 4 A`** 一体成型电感（`C5189958`）。
- **电容与自举**：$C_{\text{IN}} = 10\ \mu\text{F} / 25\text{ V} + 100\text{ nF}$，$C_{\text{BOOT}} = 100\text{ nF}$，$C_{\text{OUT}} = 2 \times 22\ \mu\text{F} / 16\text{ V}$ X7R。

### 1.3 超低噪 LDO、精密基准与 `-12V` 反相轨
- **`U103` (`V3V3_DIG`) & `U104` (`V3V3_ANA`) — `TPS7A2033PDBVR`**：独立数字/模拟 3.3 V 轨（7 µVrms、95 dB PSRR @1 kHz），`EN` Pin 3 经 10 kΩ 上拉至 `V5V_SYS`（避开内部 500 kΩ 下拉导致关断），$C_{\text{IN}} = 1\ \mu\text{F}$，$C_{\text{OUT}} = 2.2\ \mu\text{F}$ X7R。
- **`U105` — `REF5025AIDR` (`VREF_2V5 = 2.500 V`)**：由 `V5V_SYS` 供电（裕量 `2.5 V >> 0.2 V` 压差），`CIN = 1 µF`，`TRIM/NR` 接 `1 µF`，`VOUT` 接 `1 µF + 10 µF`（驱动 `STM32G474 VREF+`、`INA240A1 REF1` 及 `OPA2192B` 偏置中点）。
- **`U106` — `TPS63700DRCT` (`V5V_SYS → V12V_NEG_IMD = -12.03 V`)**：依据 `SLVS530D` Fig. 15 (p. 15)：
  - $V_{\text{OUT}} = -V_{\text{REF}} \times \frac{R_3}{R_2} = -1.213 \times \frac{1.2\text{ M}\Omega}{121\text{ k}\Omega} = \mathbf{-12.03\text{ V}}$（$R_3$ 并联 `10 pF`）；
  - $L = 10\ \mu\text{H}$ (`C5189958`)，$D_1 = \text{SS34}$ (`C8678`)，$C_{\text{COMP}} = 4.7\text{ nF}$，$C_{\text{VREF}} = 220\text{ nF}$，`VIN` 逻辑滤波 `10 Ω + 100 nF`，$C_{\text{OUT}} = 4 \times 4.7\ \mu\text{F} / 25\text{ V} + 10\text{ nF}$。

### 1.4 隔离域电源预算（`U601` — `H0505S-1WR3`, 5000 VAC 加强隔离）
- 孤立负载：`2 × ISO1042BDWVR` 副边（隐性态共 ~10 mA，双路满载显性态峰值 ~140 mA）+ 输出泄放网络（`470 Ω` + 绿 LED 约 `12 mA`）。
- 注意：`ISOUSB111DWR` Side 1 直接取 USB Type-C Host `VBUS` 供电，不占用 `U601` 功率！
- 总负载范围：**`22 mA`（11% > 10% 最小稳压负载）~ `152 mA`（76% < 200 mA 额定上限）**，完全落在 `H0505S-1WR3` 最优高效区间，隔离耐压 `5000 VAC` 为系统 2.5 kVrms 指标的 2 倍。

---

## 2. 高边主功率级热设计与铜皮载流计算（Variant A: `STD_MOSFET_40A`）

采用 **3×2 并联背靠背高边 `BSC027N10NS5`**（3 颗并联充电 + 3 颗并联放电，共 6 颗 SuperSO8 5×6）：
- **导通电阻（`BSC027N10NS5` Rev 2.1 p. 4, 8）**：$25^\circ\text{C}$ 最大 `2.7 mΩ`，$125^\circ\text{C}$ 系数 `1.64×` $\Rightarrow 4.43\text{ m}\Omega$ max（典型 `3.45 mΩ`）。
- **背靠背总阻（125°C 最坏值）**：$R_{\text{total}} = \frac{4.43}{3} + \frac{4.43}{3} = \mathbf{2.95\text{ m}\Omega}$。
- **功耗与结温校核**：
  - **25 A 自然对流**：$P_{\text{tot}} = 25^2 \times 0.00295 = \mathbf{1.84\text{ W}}$（单管 `0.31 W`），即使按保守 $\theta_{JA} = 45^\circ\text{C/W}$ 计算，$\Delta T = 14^\circ\text{C}$（$T_a = 45^\circ\text{C}$ 时 $T_j \approx 59^\circ\text{C}$），极其裕余！
  - **40 A 配散热/铜条加强**：$P_{\text{tot}} = 40^2 \times 0.00295 = \mathbf{4.72\text{ W}}$（单管 `0.79 W`），在 $\theta_{JA} = 40^\circ\text{C/W}$ 下 $\Delta T = 31.6^\circ\text{C} \Rightarrow T_j = \mathbf{76.6^\circ\text{C}} \ll 150^\circ\text{C}$。
- **热过孔与铜皮载流校核（IPC-2152 / 热阻模型）**：
  - 按 `0.3 mm` 钻孔、1.6 mm 板厚、`P = 4 W`、`ΔT = 15°C` 校核，需 **52 颗 `0.3 mm` 热过孔**（热阻 `3.7 K/W`，每颗 MOSFET 漏极焊盘下方阵列布置 9 颗热过孔，共 54 颗）。
  - 按 1 oz 外层、`ΔT = 20°C` 校核：25 A 需 `16.7 mm`，40 A 需 `32.0 mm` → 在 Zone C 通过 **Top (1 oz) + Bottom (1 oz) + L4 (0.5 oz) 三层并联 10–12 mm 宽铜皮**（等效 > 2.5 oz）叠加 **顶/底层阻焊开窗露铜加锡/铜条增强带**，满足 25 A 自冷与 40 A 加强连续载流。
- **4 端 Kelvin 分流器功耗（`CSS4J-4026R-1L00F`, 8 W @70°C）**：40 A 时 $P = 40^2 \times 0.001 = \mathbf{1.60\text{ W}}$（仅为额定 8 W 的 20%）。

### 2.2 高边预充回路 RC 瞬态与单脉冲焦耳能量 SOA 校核（`Q507` + `R523`）
针对 48 V / 51.2 V 储能逆变器典型直流母线电容基准 $C_{\text{bus}} = \mathbf{1000\ \mu\text{F}}$、16S NMC 最高满电电压 $V_{\text{BAT(max)}} = \mathbf{67.2\text{ V}}$，高边预充支路采用 `Q507`（`DMP10H400SE-13`, `-100 V / -6 A`）串联 `R523`（`Bourns CRM2512-FX-1000ELF`, **`100 Ω ±1% / 2 W` 抗脉冲浪涌 2512 电阻**）：
- **RC 时间常数与建立时间**：
  $$\tau = R_{523} \cdot C_{\text{bus}} = 100\ \Omega \times 1000\ \mu\text{F} = \mathbf{0.10\text{ s}} \quad\Longrightarrow\quad 5\tau = \mathbf{0.50\text{ s}}\ (V_{\text{LOAD}} \ge 99.3\%\,V_{\text{BAT}})$$
- **峰值电流与 `Q507` 安全裕量**：
  $$I_{\text{pk}} = \frac{V_{\text{BAT(max)}}}{R_{523}} = \frac{67.2\text{ V}}{100\ \Omega} = \mathbf{0.672\text{ A}} \ll 6.0\text{ A}\ (I_{D,\text{cont}}\text{ 裕量 } 8.9\times)$$
- **瞬态峰值功率与单脉冲焦耳能量 SOA**：
  $$P_{\text{pk}} = \frac{V_{\text{BAT(max)}}^2}{R_{523}} = \mathbf{45.16\text{ W}},\qquad E_{\text{pulse}} = \frac{1}{2} C_{\text{bus}} V_{\text{BAT(max)}}^2 = \frac{1}{2}\times 10^{-3}\times 67.2^2 = \mathbf{2.258\text{ J}}$$
  在 $5\tau = 0.50\text{ s}$ 窗口内等效平均耗散功率为 $P_{\text{avg}} = \frac{2.258}{0.50} = \mathbf{4.52\text{ W}}$。普通 1 W 2512 厚膜贴片电阻在此单脉冲能量下存在过热开路风险；升级为 `2 W` 抗脉冲浪涌 `CRM2512` 规格（单脉冲 0.1–0.5 s 耐受能力 `> 10 J`）后，单次预充能量裕量 **`> 4.4×`**。同时在 [interface_contract.md](../interface_contract.md) 中锁定固件预充超时保护 **`t_timeout = 800 ms`**（超时判定外部短路并立即切断 `PCHG`）及重复预充冷却间隔 **`≥ 10 s`**。
- **高压辅助电源输入保险丝耐压校核（`F101`）**：原选 `0466002.NR` 直流灭弧额定仅 `63 V DC < 67.2 V`；已升级为 `125 V DC / 2.0 A` 贴片直流保险丝 `AEM F1206HI2000V125T`（原 `FUSE_1206` 焊盘直接兼容），全工况直流分断电压覆盖 `67.2 V` 满电及 `80 V` 瞬态钳位。

---

## 3. 6 层叠层阻抗与等长计算（`JLC06161H-3313`）

数据经 Altium `Layer Stack Manager` 2D 场求解器（`JLC06161H-3313` 覆阻焊外层微带，`h = 0.099 mm`，$\varepsilon_r = 4.10$）核算，并与 `SmartBMS_16S.PcbDoc` 实际布线 DRC 规则严格一致：
- **外层覆阻焊微带（L1/L6 参考 L2/L5）**：
  - `50 Ω` 单端（`S50_SE`，实算 `50.01 Ω`）：线宽 `0.181 mm (7.14 mil)`
  - `90 Ω` USB-C 差分（`D90_USB`，实算 `89.97 Ω`）：线宽 `0.175 mm (6.89 mil)`，间距 `0.152 mm (6.00 mil)`
  - `100 Ω` `isoSPI` 差分（`D100_ISOSPI`，实算 `100.04 Ω`）：线宽 `0.153 mm (6.02 mil)`，间距 `0.203 mm (8.00 mil)`
  - `120 Ω` `CAN1/CAN2` 差分（`D120_CANFD`，实算 `120.01 Ω`）：线宽 `0.117 mm (4.59 mil)`，间距 `0.381 mm (15.00 mil)`（严格高于全板 `0.110 mm` 最小线宽与 JLCPCB `0.090 mm` 工艺下限）
- **QSPI 黑匣子等长预算**：微带传播延迟 `0.1371 ps/mil` (`5.40 ps/mm`)；目标组内偏斜 `≤ 25 ps` 对应最大长度差 `4.63 mm`，工程上按 **`±2.0 mm`（`±10.8 ps`）** 控制，并在 `QSPI_CLK / IO0..3` 串联 `33 Ω` 源端匹配电阻构成 `xSignals`。
- **晶振与 LED 计算**：
  - `16 MHz` HSE (`X322516MLB4SI`, `CL = 9 pF`, `Cstray = 4 pF`) → $C_1 = C_2 = 2(C_L - C_{\text{stray}}) = \mathbf{10\text{ pF}}$（选用标准 `10 pF` C0G `CL05C100JB5NNNC`）；
  - `32.768 kHz` LSE (`FC-135`, `CL = 12.5 pF`, `Cstray = 5 pF`) → `C1 = C2 = 15 pF` C0G；
  - `3.3 V` 状态 LED (`Vf = 2.0 V, I = 5 mA`) → `R = 261 Ω`（选用 `270 Ω` 0402）。
