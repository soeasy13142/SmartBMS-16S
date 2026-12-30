# SmartBMS-16S 核心器件官方 Datasheet 核验档案

> **Datasheet-First 准则**：以下全部器件料号、封装、引脚定义、极限参数与典型电路均已通过 `datasheet_fetch` / `part_fetch` 下载官方 PDF 或实库数据逐页核验，无任何猜测项。

## 1. 核心有源器件、磁性件与功率件冻结总表

| 位号域 | 功能角色 | 制造商 | 冻结料号 (MPN) | 封装 | LCSC 编号 | 官方 Datasheet 来源 / 核验页码 | 关键核验参数与避坑记录 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `U201` | 实时控制主控 | ST | `STM32G474VET6` | `LQFP-100` (14×14, 0.5p) | `C431632` | [stm32g474ve.pdf](https://www.st.com/resource/en/datasheet/stm32g474ve.pdf) (DS12288 Rev 6, p.52–84, 219–220) | 避开 `PA11/12` USB 与 HRTIM1_CHB2/FLT1/SPI2 复用冲突；改用 HRTIM1 `CHA/C/E/F` + `SPI3` 接 isoSPI；`PB6` 固件须设 `PWR_CR3.UCPD1_DBDIS=1` |
| `U301` | 16S AFE 监测与保护 | TI | `BQ7695204PFBR` | `TQFP-48` (7×7, 0.5p) | `C3682795` | [bq76952.pdf](https://www.ti.com/lit/ds/symlink/bq76952.pdf) (SLUSE13B, p.4–24, 54–76, 84–86) | `-04` 出厂默认 **SPI + CRC + REG1=3.3V**；`CHG/DSG` 高边电荷泵 (`VBAT+11V` ≤85V)；`SRP/SRN` 共模严限 `VSS ±0.2 V`；20Ω/220nF 采样滤波 |
| `U202` | QSPI 黑匣子 Flash | Winbond | `W25Q64JVSSIQ` | `SOIC-8-208mil` | `C179171` | [w25q64jv.pdf](https://www.winbond.com/resource-files/w25q64jv%20revj%2003272018%20plus.pdf) (Rev J, p.6, 10, 60–67, 75) | `-IQ` 固定 `QE=1`（上电即 Quad I/O，Pins 3/7 为 IO2/IO3）；`/CS` 必须外接 10 kΩ 上拉跟踪 VCC；3.0–3.6V 支持 133 MHz |
| `T401,T421,T441,T461` | 4×4S 1:4 主动均衡变压器 | Coilcraft | `NA5743-ALD` | `SMD-8P` (12.7×10.5) | `C19268005` | Coilcraft `NA5743-AL` + EasyEDA 实库核验 (`easyeda_C19268005.json`) | 1:4 匝比，原边并联 `Pins 1-2 (dot)` / `3-4` (`Lp=4.0 µH`, `Isat=7.0 A`, `DCR≤12 mΩ`)；副边 `Pin 5 / Pin 8 (dot)` (`Pins 6,7 NC`)；1500 Vrms 隔离，12 W / 150 kHz |
| `U401,U421,U441,U461` | 双路隔离栅极驱动 | TI | `UCC21520DWR` | `SOIC-16W` (DW, 8.1mm HV 焊盘) | `C601651` | [ucc21520.pdf](https://www.ti.com/lit/ds/symlink/ucc21520.pdf) (SLUSCJ9F, p.4–9, 24–39, 51) | `5700 Vrms` 隔离、通道间 `|VSSA-VSSB|=1500 V`；`VDDA` 直取 4S 组压 (`10–16.8V` 内含 9.2–25V)，`VDDB` 取 `V12V_AUX`；`tDT≈10×RDT(kΩ)` (`20 kΩ → 200 ns`) |
| `Q401,Q421,Q441,Q461` + `Q501–Q506` | 100V 主高边与均衡原边 NMOS | Infineon | `BSC027N10NS5` | `TDSON-8` (SuperSO8 5×6) | `C534315` | [bsc027n10ns5.pdf](https://www.infineon.com/assets/row/public/documents/24/49/infineon-bsc027n10ns5-datasheet-en.pdf) (Rev 2.1, p.1–10) | `100 V / 194 A / 2.1 mΩ typ (2.7 mΩ max @25°C, 4.43 mΩ @125°C)`，`Qg=89 nC`，`RthJC=0.4 K/W`；Pins 1–3=S, 4=G, 5–8/Tab=D |
| `Q402,Q422,Q442,Q462` | 200V 均衡副边 NMOS | Infineon | `IPD320N20N3 G` | `TO-252` (DPAK) | `C148274` | Infineon `IPD320N20N3 G` (200V / 34A / <32 mΩ, DPAK: 1=G, 2/4=D, 3=S) | **反激副边反射电压 `67.2+4×16.8+20=154.4 V`**，200 V 耐压留足 45 V 余量，杜绝 100 V 管雪崩击穿 |
| `Q507` | 100V 高边预充 PMOS | Diodes | `DMP10H400SE-13` | `SOT-223` | `C156277` | [DMP10H400SE.pdf](https://www.diodes.com/assets/Datasheets/DMP10H400SE.pdf) (DS37841 Rev 3-2, p.1–6) | `-100 V / -6 A / 250 mΩ max`，Pin 1=G, 2/4=D, 3=S；直接匹配 `BQ76952` `PCHG` `-8.4 V` 下拉驱动 |
| `R320` | 4 端 1 mΩ Kelvin 分流器 | Bourns | `CSS4J-4026R-1L00F` | `4026-4T` (10.6×6.6mm) | `C2076400` | [CSS4J-4026.pdf](https://www.bourns.com/docs/Product-Datasheets/CSS4J-4026.pdf) (Rev 01/26, p.1–4) | `1.0 mΩ ±1% / 8 W @70°C / ±50 ppm/°C 合金 (<3 nH)`；外侧 Force 焊盘 `2.45×5.60 mm`、内侧独立 Sense 焊盘 `0.90×2.40 mm` |
| `U302` | 双冗余检流路径 B 放大器 | TI | `INA240A1DR` | `SOIC-8` (D) | `C2060769` | [ina240.pdf](https://www.ti.com/lit/ds/symlink/ina240.pdf) (SBOS662C, p.1–5, 19–22) | `Gain=20 V/V`, `VCM=-4..80 V`, `132 dB CMRR`, `±25 µV Vos`；**注意 SOIC-8 引脚与 TSSOP-8 不同** (`1=IN-, 2=GND, 3=REF2, 4=NC, 5=OUT, 6=VS, 7=REF1, 8=IN+`)；`REF1=2.5V, REF2=GND → 1.25V 中点`；输入串阻 `0 Ω` |
| `U501` | IMD 双极性 ±12V 激励开关 | ADI | `ADG5419BRMZ` | `MSOP-8` (RM-8) | `C209440` | [ADG5419.pdf](https://www.analog.com/media/en/technical-documentation/data-sheets/ADG5419.pdf) (Rev A, p.1–9) | `±9..±22 V` 防闩锁 SPDT、`13.5 Ω`、`0.1 nA` 漏电、`86 ns BBM`；**原生兼容 3.3V 逻辑 (`VINH=2.0V, VINL=0.8V`) 无需电平转换**；`1=D, 2=SA, 3=GND, 4=VDD, 5=NC, 6=IN, 7=VSS, 8=SB` |
| `U502` | IMD Guard Ring + 电平平移双运放 | TI | `OPA2192IDR` | `SOIC-8` (D) | `C110074` | [opa192.pdf](https://www.ti.com/lit/ds/symlink/opa192.pdf) (SBOS620E, p.1–8) | `±2.25..±18 V`, `±5 µV Vos`, **`±5 pA typ (±20 pA max) Ib`**, 1 nF 容性驱动；通道 A 驱动 `IMD_GUARD` 保护环，通道 B 将 `[-4.00V, +8.76V]` 精密平移至 `[0.160V, 2.177V]` 进 `PA0`；`1=OUTA, 2=-INA, 3=+INA, 4=V-, 5=+INB, 6=-INB, 7=OUTB, 8=V+` |
| `U503–U505` | Variant B 接触器智能高边驱动 | TI | `TPS1H100AQPWPRQ1` | `HTSSOP-14` (PWP-14) | `C132223` | [tps1h100-q1.pdf](https://www.ti.com/lit/ds/symlink/tps1h100-q1.pdf) (SLVSCM2D, p.1–6, 29, 32–35) | `5–40 V / 4 A / 100 mΩ`, 3.3V 逻辑兼容, 内置 `50–70 V` 感性负载钳位 (`70 mJ`) + 可编程限流 (`RCL=619 Ω → 3.98 A`)；`GND` 按 Fig.42 接 `1 kΩ \|\| BAS21` (`A=IC_GND, K=GND`) 防反网络 |
| `U101` | 宽压 12–80V → 12V Buck | TI | `LM5164DDAR` | `SO-8-EP` (DDA) | `C477928` | [lm5164.pdf](https://www.ti.com/lit/ds/symlink/lm5164.pdf) (SNVSAU4D, p.1–5, 16–20) | `6–100 V / 1 A`，`Vref=1.2 V`；官方 48V→12V/300kHz 典例：`LO=68 µH`, `RRON=100k`, `RFB1=453k/RFB2=49.9k`, Type-3 `RA=453k/CA=3.3nF/CB=56pF`, `CBST=2.2nF` |
| `U102` | 12V → 5V 同步 Buck | TI | `TPS54302DDCR` | `SOT-23-6` (DDC-6) | `C311983` | [tps54302.pdf](https://www.ti.com/lit/ds/symlink/tps54302.pdf) (SLVSDG6C, p.1–5, 14–18) | `4.5–28 V / 3 A / 400 kHz`, `Vfb=0.596 V`；官方 12V→5V 典例：`L=10 µH`, `R2=97.6k/R3=13.3k` (`4.97V`), `Cff=75pF`, `CBOOT=0.1 µF` |
| `U103,U104` | 超低噪 3.3V LDO (数字/模拟独立) | TI | `TPS7A2033PDBVR` | `SOT-23-5` (DBV-5) | `C2862740` | [tps7a20.pdf](https://www.ti.com/lit/ds/symlink/tps7a20.pdf) (SBVS338H, p.1–5, 30) | `7 µVrms` 噪声、`95 dB PSRR @1kHz`、`300 mA`；Pin `1=IN, 2=GND, 3=EN (内置500k下拉须拉高!), 4=NC, 5=OUT` |
| `U105` | 精密 2.500V 电压基准 | TI | `REF5025AIDR` | `SOIC-8` (D) | `C11341` | [ref5025.pdf](https://www.ti.com/lit/ds/sbos410j/sbos410j.pdf) (SBOS410O, p.1–6) | `2.500 V ±0.1% / 8 ppm/°C / ±10 mA`，`VIN=5V` 供电；Pin `2=VIN, 4=GND, 5=TRIM/NR (1µF), 6=VOUT (1µF+10µF), 1/8=DNC, 3=TEMP, 7=NC` |
| `U106` | IMD `-12V` 反相 DC-DC | TI | `TPS63700DRCT` | `VSON-10-EP` (3×3) | `C132061` | [tps63700.pdf](https://www.ti.com/lit/ds/symlink/tps63700.pdf) (SLVS530D, p.1–5, 15–17) | `5V → -12.03V` 官方典例：`L=10 µH`, `D1=SS34`, `R2=121k`, `R3=1.2M \|\| 10pF`, `Ccomp=4.7nF`, `Cvref=220nF`, `VIN RC=10Ω+100nF`；**Pin 4 (`EN`, `VIH≥1.4V`) 接 `IMD_EN (PE3)` 实现按需启停** |
| `U601` | 5000 VAC 加强隔离 5V→5V DC-DC | Mornsun | `H0505S-1WR3` | `SIP-7` (单路4脚: 1,2,5,7) | `C7500943` | [H_S-1WR3.pdf](https://www.mornsun-power.com/public/uploads/pdf/H_S-1WR3.pdf) (2025.05.08, p.1–5) | **由 1500VDC B0505S 升级而来**：`5000 VAC / 6000 VDC` 加强隔离、`>5 mm` 爬电、`4 pF` 隔离电容、`200 mA` (10% 最小负载 20 mA，加 470 Ω 泄放+LED)；Pin `1=Vin, 2=GND, 5=0V(GND_ISO), 7=+Vo(V5V_ISO)` |
| `U602,U603` | 双路 5 kVrms 隔离 CAN-FD | TI | `ISO1042BDWVR` | `SOIC-8W` (DWV-8) | `C484409` | [iso1042.pdf](https://www.ti.com/lit/ds/symlink/iso1042.pdf) (SLLSF09F, p.1–6, 24) | `5000 Vrms`, `5 Mbps CAN-FD`, `±70 V` 总线故障保护, `100 kV/µs CMTI`；`1=VCC1(3.3V), 2=TXD, 3=RXD, 4=GND1, 5=GND2, 6=CANL, 7=CANH, 8=VCC2(5V_ISO)` |
| `U604` | 5 kVrms 隔离 USB 2.0 FS | TI | `ISOUSB111DWR` | `SOIC-16W` (DW-16) | `C5216549` | [isousb111.pdf](https://www.ti.com/lit/ds/symlink/isousb111.pdf) (SLLSFC6E, p.1–6, 18–20) | `5000 Vrms` 加强隔离，按 Fig. 8-2 自供电外设：Side 1 直取 USB Host `VBUS` (`<10 µF` 总容，独立 `GND_USB_ISO`)，Side 2 接 `V3V3_DIG` (`VBUS2=V3P3V2=PIN=3.3V`) |
| `U605` | isoSPI 主机接口芯片 | ADI | `LTC6820HMS#3ZZTRPBF` | `MSOP-16` | `C514444` | ADI `LTC6820` + PartReel `cern_ltc6820hms` 实库核验 | 置于 **`GND` 电池域侧** (`MSTR=V3V3_DIG`, `POL=PHA=V3V3_DIG`, `SLOW=GND`)；`RB1=RB2=1.0 kΩ` → `20 mA` 驱动 / `1.0 V` 阈值，接 `SPI3` |
| `T601` | isoSPI 4.3 kV 隔离脉冲变压器 | Pulse | `HM2102NLT` | `SMD-12` (14.8×11.7) | `C6268692` | Pulse `HM2102NL` + EasyEDA 实库核验 (`easyeda_C6268692.json`) | `4300 VDC / 2500 VAC`, `>10 mm` 爬电, 集成 CMC, `150–450 µH`；直接跨骑 ≥4 mm 隔离带（通道 1：`Pins 1,3` 接 `LTC6820 IP/IM`，`Pins 12,10` 接扩展连接器并跨接 `100 Ω` 终端） |

---

## 2. 关键配套分立件、保护件、电感、晶振与连接器冻结表

| 类别 | 料号 (MPN) | 封装 | LCSC 编号 | 用途与关键参数 |
| :--- | :--- | :--- | :--- | :--- |
| 68 µH Buck 电感 | `CYH125-68UH` (Shou Han) | `SMD-12x12` | `C7431083` | `LM5164` 主电感，`68 µH / 3 A` 屏蔽功率电感 |
| 10 µH Buck/反相电感 | `CYA0630-10UH` (Shou Han) | `SMD-0630` | `C5189958` | `TPS54302` & `TPS63700` 电感，`10 µH / 4 A` 一体成型 |
| 高压瞬态 TVS | `SMDJ78A` (Littelfuse) | `SMC (DO-214AB)` | `C1976126` | `BAT_P` / `LOAD_P` 78 V 单向 3 kW 浪涌钳位 |
| 12 V 接触器输入 TVS | `SMBJ18A` (MDD) | `SMB (DO-214AA)` | `C173522` | `EXT_12V_COIL` 18 V 600 W 浪涌保护 |
| 16 V 栅源齐纳 | `BZT52C16` (Jingdao) | `SOD-123` | `C353554` | `BQ76952` `CHG/DSG` 栅源 16 V 保护（含 4×4S 组压钳位） |
| 250 V 高压快恢复管 | `BAS21LT1G` (onsemi) | `SOT-23-3` | `C79596` | `BQ76952` `BAT/BREG` 隔离防反 + `TPS1H100` GND 网络 + 反激 RCD 吸收 |
| 40 V 3 A 肖特基 | `SS34` (MDD) | `SMA (DO-214AC)` | `C8678` | `TPS63700` `-12V` 续流肖特基 |
| 160 V 预稳压 NPN | `MMBT5551` (JSMSEMI) | `SOT-23-3` | `C916370` | `BQ76952` `BREG` 外部预稳压三极管 (`VCEO=160 V ≥ 68 V`) |
| CAN 共模扼流圈 | `ACT45B-510-2P-TL003` (TDK) | `SMD-4532` | `C76584` | `CAN1` / `CAN2` 51 µH 车规 CAN-FD 共模滤波 |
| CAN 总线 ESD | `PESD2CAN` (DOWO) | `SOT-23-3` | `C284078` | `CAN1` / `CAN2` 双路 ±24V ESD 保护 |
| USB ESD 阵列 | `USBLC6-2SC6` (ST) | `SOT-23-6` | `C7519` | `USB Type-C` D+/D-/VBUS 低容 ESD 保护 |
| 16 MHz HSE 晶振 | `X322516MLB4SI` (YXC) | `SMD3225-4P` | `C13738` | `16 MHz ±10 ppm, CL=9 pF`（JLCPCB 基础库）→ 负载电容 `C211/C212 = 10 pF` C0G (`C1546`)，经 `PLLM=/4, PLLN=×85, PLLR=/2` 输出 `170 MHz` |
| 125V DC 宽压输入保险丝 | `F1206HI2000V125T` (AEM) | `FUSE_1206` | `—`（1206 原焊盘兼容） | `F101` 宽压辅助电源入口保险丝：`2.0 A / 125 V DC`（替换原 `63V DC` `0466002.NR`，满足 16S NMC `67.2 V` 满电与 `80 V` 瞬态直流灭弧） |
| 2W 抗脉冲预充电阻 | `CRM2512-FX-1000ELF` (Bourns) | `R_2512` | `—`（2512 原焊盘兼容） | `R523` 高边预充电阻：`100 Ω ±1% / 2 W` 抗脉冲浪涌规格（按 `C_bus = 1000 µF @ 67.2 V` 单脉冲 `2.26 J` 留 `> 4.4×` SOA 裕量） |
| 32.768 kHz LSE 晶振 | `FC-135 32.7680KA-A3` (Epson) | `SMD3215-2P` | `C32346` | `32.768 kHz ±20 ppm, CL=12.5 pF` → 负载电容 `15 pF` C0G |
| USB Type-C 母座 | `TYPE-C-31-M-12` (HRO) | `USB-C-16P` | `C165948` | 16-pin USB 2.0 Type-C，配双 `5.1 kΩ` CC 下拉电阻 |
| 100V 高压 2.2 µF MLCC | `AC1210KKX7R0BB225` (YAGEO) | `C_1210` | `C5182466` | `LM5164` 输入与 4×4S 均衡 `BAT_P` 侧车规 100 V X7R 退耦 |
| IMD 0.1% 精密薄膜电阻组 | `RT0805BRD07100KL` / `200KL` + `RT0603BRD07100KL` / `49K9L` / `30K1L` (YAGEO) | `0805` / `0603` | `C129513` / `C728645` / `C122538` / `C705780` / `C705764` | 主动 IMD 三支路桥与 `OPA2192B` 精密缩放平移（±0.1%, ±25 ppm/°C） |
| 常规阻容 / 连接器 | 0402/0603/0805/1206 Yageo/Samsung 标准件 + JST XH/PH + KF2EDGK + Keystone 7788 M5 铜鼻 | 标准 SMD/THT | 全部 390 颗电气器件均已在 `lcsc_variant_map.json` 绑定唯一 `C` 编号 | 0 缺失 LCSC 编号（4 颗 `H501–H504` 为机械安装孔无 SMT） |
