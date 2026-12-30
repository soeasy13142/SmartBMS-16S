# SmartBMS-16S 4×4S 主动均衡、在线 IMD 与双冗余 Kelvin 计算书

---

## 1. 4×4S 双向主动能量转移均衡计算（`Sheet 04`）

### 1.1 拓扑与电压应力核算
16 串电池均分为 4 个标称 `12.8 V` 的 4S 子组（`CH1: VC0–VC4`, `CH2: VC4–VC8`, `CH3: VC8–VC12`, `CH4: VC12–VC16`），每路采用完全相同的 **1:4 双向隔离反激电路**连接至整包母线 `BAT_P / BAT_N`（`36.0 ~ 67.2 V`，标称 `51.2 V`）：
- **磁性件**：Coilcraft `NA5743-ALD`（`C19268005`，`N = 1:4`，原边并联 `Lp = 4.0 µH ±10%`，`I_sat = 7.0 A`，`DCR_pri ≤ 12 mΩ`，`L_lk ≤ 0.116 µH`，`1500 Vrms`，12 W / 150 kHz）。
- **组侧（原边）MOSFET 应力**：
  $$V_{DS,\text{pri(max)}} = V_{\text{grp(max)}} + \frac{V_{\text{pack(max)}}}{4} + V_{\text{spike}} = 16.8 + 16.8 + 15 = \mathbf{48.6\text{ V}}$$
  选用 `BSC027N10NS5`（`100 V / 2.1 mΩ`），耐压余量 > 2.0×。
- **整包侧（副边）MOSFET 应力（关键核算）**：
  $$V_{DS,\text{sec(max)}} = V_{\text{pack(max)}} + 4 \cdot V_{\text{grp(max)}} + V_{\text{spike}} = 67.2 + 67.2 + 20 = \mathbf{154.4\text{ V}}$$
  **严禁使用 100 V 管！** 冻结选用 Infineon **`IPD320N20N3 G`**（`200 V / 34 A / <32 mΩ`，`C148274`），留足 45 V 耐压裕量，副边绕组并联 RCD 吸收网络（`BAS21` / `10 nF 250V X7R` / `4.7 kΩ 0805`）抑制漏感尖峰。

### 1.2 工作点、峰值电流与驱动参数
- **开关频率与占空比**：$f_{\text{SW}} = 150\text{ kHz}$（`STM32G474 HRTIM1` 184 ps 分辨率精准同步整流控制），标称 $V_{\text{grp}} = 12.8\text{ V}, V_{\text{pack}} = 51.2\text{ V} \Rightarrow D = \frac{1}{1 + \frac{N V_{\text{grp}}}{V_{\text{pack}}}} = \mathbf{0.50}$。
- **能量传输与峰值电流**：按 `NA5743-ALD` 12 W 额定连续功率（短时 2.0 A / 25 W 脉冲），BCM/DCM 临界模式单周期传输功率：
  $$P_{\text{avg}} = \frac{1}{2} L_p I_{\text{pk,pri}}^2 f_{\text{SW}} \quad\Longrightarrow\quad I_{\text{pk,pri}} = 6.0\text{ A} \ (< 7.0\text{ A } I_{\text{sat}}) \Rightarrow P_{\text{avg}} = \mathbf{10.8\text{ W}}$$
  对应连续组侧有效均衡电流 $\approx 0.85 \sim 1.2\text{ A}$（CCM 连续模式峰值 6.8 A 时可达 **`1.5 ~ 2.0 A`** 组侧转移电流）。
- **隔离驱动供电（零额外隔离电源巧思）**：每通道 1 颗 `UCC21520DWR`（通道间隔离 `1500 V`），Channel A (`VDDA–VSSA`) 直接由对应 4S 组压（`10.0 ~ 16.8 V`，在 `9.2 ~ 25 V` 允许范围内，加 `10 Ω` RC 滤波与 `BZT52C16` 16 V 钳位）供电驱动原边 `Q_PRI`；Channel B (`VDDB–VSSB`) 由 `V12V_AUX` (`12 V`) 供电驱动副边 `Q_SEC`。死区编程电阻 `R_DT = 20 kΩ`（并联 `1 nF`），按公式 $t_{\text{DT}} \approx 10 \times R_{\text{DT}}(\text{k}\Omega)$ 设定硬件互锁死区 **`200 ns`**。
- **副边逐周期峰值检流**：在副边 `Q_SEC` 源极至 `BAT_N` 串接 **`0.20 Ω` (1206 1% 0.5 W)** 检流电阻；原边 `6.0 A` 峰值折算至副边为 `1.5 A`，产生 `0.30 V` 采样信号经 `100 Ω + 1 nF` 消隐滤波直连 `STM32G474` 独立通道 `BAL_ISENSE[1..4]`（每路自带独立 `ADC + COMP2/3/4/5` 内部硬件比较器实现纳秒级逐周期限流）。

---

## 2. 主动 ±12 V 双极性低频脉冲注入在线 IMD 计算（`Sheet 05`）

### 2.1 三支路抗饱和激励桥与安全限流
- **双极性激励源与按需使能**：`U106 (TPS63700DRCT)` 由 `STM32G474 PE3 (IMD_EN)` 硬件控制使能（`VEN_H ≥ 1.4 V`，休眠静态电流仅 `0.2 µA`，级联从板亦可软件关断）；`U501 (ADG5419BRMZ)`（供电 `±12 V`，3.3 V 原生逻辑控制）由 `PE2 (IMD_EXC_P)` 驱动，以 **`0.5 ~ 1.0 Hz`** 在 `+12.0 V`（`SA`）与 `-12.0 V`（`SB`）间无直通（86 ns BBM）切换输出方波 $V_{\text{EXC}}$。
- **三支路星形注入-检测桥（核心节点 `IMD_SENSE`）**：
  - 支路 1（激励支路）：`IMD_EXC_OUT (±12 V)` 经 `R504 = 200 kΩ (0.1% 0805, C728645)` 接至 `IMD_SENSE`（$G_E = 5.0\ \mu\text{S}$）；
  - 支路 2（基准下拉）：`IMD_SENSE` 经 `R503 = 100 kΩ (0.1% 0805, C129513)` 接至 `AGND (= BAT_N)`（$G_R = 10.0\ \mu\text{S}$）；
  - 支路 3（高压爬电注入串）：`IMD_SENSE` 经串联 **`R501 + R502 = 2 × 499 kΩ = 998 kΩ` (1206 1%)** 跨越 `≥ 1.5 mm` 物理铣削爬电槽接至 `CHASSIS_GND`（$G_{\text{CH}}(R_{\text{ISO}}) = \frac{1}{R_{\text{INJ}} + R_{\text{ISO}}}$）。
  - **人体安全故障限流**：即使 `BAT_P = 80 V` 硬短路至机壳地，最大故障漏电流 $I_{\text{fault(max)}} = \frac{80\text{ V}}{998\text{ k}\Omega} = \mathbf{80.2\ \mu\text{A}}$（远低于 `500 µA` 人体感知阈值与 ISO 6469-3 `500 Ω/V` 要求）。
- **精确线性叠加方程与全工况零饱和校验**：
  令未知绝缘等效电阻 $R_{\text{ISO}} = R_{\text{ISO}+} \parallel R_{\text{ISO}-}$，机壳地开路戴维南电势 $V_{\text{CH,oc}} = V_{\text{BAT}}\frac{R_{\text{ISO}-}}{R_{\text{ISO}+} + R_{\text{ISO}-}} \in [0, V_{\text{BAT}}]$，则稳态节点电势：
  $$V_{\text{SENSE}}(V_{\text{EXC}}) = \frac{G_E V_{\text{EXC}} + G_{\text{CH}} V_{\text{CH,oc}}}{G_E + G_R + G_{\text{CH}}}$$
  - **全工况不饱和校验（`U502` `±12 V` 供电）**：
    - 最低电势（$R_{\text{ISO}} = \infty, V_{\text{EXC}} = -12\text{ V}$）：$V_{\text{SENSE(min)}} = \mathbf{-4.00\text{ V}}$（距 `-12 V` 留有 `8.0 V` 余量）；
    - 最高电势（`BAT_P = 80 V` 硬正极接地短路 $R_{\text{ISO}+} = 0, V_{\text{EXC}} = +12\text{ V}$）：$V_{\text{SENSE(max)}} = \frac{5\mu\times 12 + 1.002\mu\times 80}{16.002\mu} = \mathbf{+8.76\text{ V}}$（`67.2 V` 时为 `+7.96 V`，距 `+12 V` 留有 `> 3.2 V` 余量，**0~80 V 全正负极短路故障均绝不饱和**）。
  - **双参数同步解耦（同测 $R_{\text{ISO}+}$ 与 $R_{\text{ISO}-}$）**：
    - 半周期差分幅值 $\Delta V_{\text{SENSE}} = \frac{V_{\text{SENSE}}(+12\text{V}) - V_{\text{SENSE}}(-12\text{V})}{2} = \frac{12 G_E}{G_E + G_R + G_{\text{CH}}}$ 完全消去电池电压 $V_{\text{BAT}}$ 与直流偏置，直接唯一定解总绝缘 $R_{\text{ISO}}$；
    - 半周期均值 $\bar{V}_{\text{SENSE}} = \frac{V_{\text{SENSE}}(+12\text{V}) + V_{\text{SENSE}}(-12\text{V})}{2} = \frac{G_{\text{CH}} V_{\text{CH,oc}}}{G_E + G_R + G_{\text{CH}}}$ 同时给出 $V_{\text{CH,oc}}$，从而可精确拆分正极绝缘 $R_{\text{ISO}+}$ 与负极绝缘 $R_{\text{ISO}-}$！
  - **建立时间**：若整包对地 $C_Y \le 0.5\ \mu\text{F}$，等效源阻 $R_{\text{th}} \approx R_{\text{INJ}} + (R_E \parallel R_R) = 1.06\text{ M}\Omega$，在 $C_Y \le 0.22\ \mu\text{F}$ 时 $\tau \le 0.23\text{ s}$，取 `0.5 Hz`（半周期 `1.0 s`）即可稳定采样（对大 $C_Y$ 可固件降频至 `0.25 Hz`）。

### 2.2 Active Guard Ring 与无削波 ADC 接口（`OPA2192IDR` 单芯双通道）
- **通道 A（`U502A`）**：单位增益电压跟随器直连高阻节点 `IMD_SENSE`（输入偏置电流 `±5 pA typ`，在 `1 MΩ` 上仅产生 `5 µV` 误差），输出 **`IMD_GUARD`** 在 Top / L3 / Bottom 三层紧密包围 `IMD_SENSE` 焊盘与走线，将 PCB 表面湿气漏电电势差压至 `< 5 µV`（与 `≥ 1.5 mm` 物理铣削爬电槽协同工作）。
- **通道 B（`U502B`）**：三电阻精密平移衰减网络（`R506 = 100 kΩ 0.1% C122538` 接 `IMD_GUARD`，`R507 = 49.9 kΩ 0.1% C705780` 接 `VREF_2V5 = 2.500 V`，`R508 = 30.1 kΩ 0.1% C705764` 接 `AGND`）+ 单位增益缓冲器：
  $$V_{\text{IMD\_ADC}} = 0.792\text{ V} + 0.1581 \cdot V_{\text{SENSE}}$$
  - 全故障包络 `[-4.00 V, +8.76 V]` 精确映射至 **`[0.160 V, 2.177 V]`**（`67.2 V` 时上限 `2.050 V`），全程落在 `STM32G474 PA0 (ADC12_IN1, VREF+ = 2.500 V)` 线性区内；
  - 配合 `STM32G474` 硬件 16× 过采样（有效 16-bit，`38.1 µV/LSB`）：`R_ISO = 20 MΩ` 相对 `∞` 产生 `1.99 mV`（`52 LSB`）明确变化，`5 MΩ` 产生 `6.95 mV`（`182 LSB`），`500 kΩ` 产生 `26.9 mV`（`706 LSB`）；后接 `1 kΩ + 100 nF` 低通滤波（$f_c = 1.59\text{ kHz}$）与 `BAT54S` 钳位二极管防过压。

---

## 3. 双冗余四线 Kelvin 检流与 Variant B 接触器驱动计算

### 3.1 四线 Kelvin 双路径校验（`R320 = CSS4J-4026R-1L00F`, `1.0 mΩ ±1%`）
- **路径 A（`BQ7695204` `SRP/SRN`）**：从 `R320` 内侧独立 Sense 焊盘引出差分对，经 TI 官方推荐 `100 Ω + 100 nF` 差分滤波（$f_c = \frac{1}{2\pi \cdot 200 \cdot 100\text{nF}} = 7.96\text{ kHz}$）进入 `SRP/SRN`。`±50 A → ±50 mV`，完全位于手册 `±200 mV` 线性量程与 `±200 mV` 共模限值内；硬件短路保护 SCD 可配至 `150 mV (150 A)` 纳秒级快断。
- **路径 B（`INA240A1DR`, `G = 20 V/V`）**：同一对内侧 Sense 焊盘以 `0 Ω` 直接接入 `IN+/IN−`（消除手册 Table 9-1 外部串阻增益衰减），`REF1 = VREF_2V5 (2.500 V)`、`REF2 = AGND`，空载中点精确为 `1.250 V`：
  $$V_{\text{ISENSE\_B}} = 1.250\text{ V} + 20 \cdot (I_{\text{pack}} \times 0.001\ \Omega) \quad\Longrightarrow\quad \pm 50\text{ A} \leftrightarrow \mathbf{0.250\text{ V} \sim 2.250\text{ V}}$$
  输出经 `100 Ω + 10 nF`（$f_c = 159\text{ kHz}$）送入 `STM32G474 PA1 (ADC12_IN2 + COMP1_INP)`，实现软件采样与硬件比较器独立双冗余过流封波。
- **采排-功率母线隔离（`R333 / R334` 默认 DNP）与变体 B (`CLUSTER_CONTACTOR`) 外接分流器标定**：
  - `R333`（`CELL_TAP0 ↔ BAT_N`）与 `R334`（`CELL_TAP16 ↔ BAT_P`）在两套量产变体中均锁定为 **`Not Fitted (DNP)`**（仅保留 0805 焊盘作实验室单电源台架测试可选短接位），确保 4×4S 主动均衡脉冲电流不会经 `J301` 2.54 mm 细采排线回流而污染第 1/16 串单体电压精度，同时消除现场先断开主负极导致采排线烧毁的经典隐患；
  - 在变体 B（`CLUSTER_CONTACTOR`）中，**保留 `J501 (BAT_P)` 与 `J503 (BAT_N)` 实装**作为 4×4S 主动均衡总包侧母线与 `LM5164` 板级供电专用入口；外接低边四线分流器（经 `J304 EXT_SHUNT_KELVIN` 接入）按工业标准 **`200 A / 50 mV (0.25 mΩ)`** 标定：
    $$V_{\text{shunt,B}} = \pm 200\text{ A} \times 0.25\text{ m}\Omega = \mathbf{\pm 50\text{ mV}} \quad\Longrightarrow\quad V_{\text{ISENSE\_B}} = \mathbf{0.250\text{ V} \sim 2.250\text{ V}}$$
    无需更改任何硬件增益电阻即可 `1:1` 复用 `BQ76952` `SRP/SRN` 与 `INA240A1` 的完整线性动态范围；外接分流器电池侧（`BAT-`）与 `J503 (BAT_N)` 低阻直连，严格将 `SRP/SRN` 共模电压锚定在 `|V_CM| ≤ 50 mV < ±200 mV` 芯片绝对限值以内。

### 3.2 Variant B 三路 12 V 接触器驱动（`3× TPS1H100AQPWPRQ1`）
- **可编程限流电阻（`SLVSCM2D` Eq. 12, p. 33）**：目标吸合峰值限流 `4.0 A`：
  $$R_{\text{CL}} = \frac{V_{\text{CL,th}} \cdot K_{\text{CL}}}{I_{\text{LIM}}} = \frac{1.233 \times 2000}{4.0} = 616.5\ \Omega \xrightarrow{\text{E96}} \mathbf{619\ \Omega}\ (I_{\text{LIM}} = 3.98\text{ A})$$
- **保护与逻辑接口**：`EXT_12V_COIL` 输入设 `10 A` 保险丝与 `SMBJ18A` TVS；`GND` 引脚经 `1 kΩ || BAS21` 防反接网络；`IN/DIAG_EN/ST` 串联 `10 kΩ` 限流保护电阻直连 `STM32G474` 3.3 V GPIO（兼容 `TIM3` 2 kHz PWM 节能保持）。
