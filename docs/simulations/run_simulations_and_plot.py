"""
SmartBMS-16S Dual-Engine SPICE Verification & Thesis Figure Generator
Runs ngspice-47 batch simulations for:
  1) Active +/-12V Bipolar Pulse-Injection Online IMD Three-Branch Bridge (Sheet 05)
  2) 4x4S 1:4 Bidirectional Isolated Flyback Active Balancing Channel (Sheet 04)
Generates 4 publication-grade white-background figures (SVG + 300 DPI PNG)
and prints complete quantitative verification tables against closed-form equations.
"""
import os
import re
import json
import subprocess
import tempfile
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SIM_DIR = os.path.dirname(os.path.abspath(__file__))
NGSPICE = os.path.expandvars(r"%LOCALAPPDATA%\ngspice\Spice64\bin\ngspice_con.exe")

# Configure clean academic typography (Chinese + English sans-serif on Windows)
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "white"
plt.rcParams["savefig.facecolor"] = "white"
plt.rcParams["axes.edgecolor"] = "#334155"
plt.rcParams["axes.linewidth"] = 0.9
plt.rcParams["grid.color"] = "#CBD5E1"
plt.rcParams["grid.linestyle"] = "--"
plt.rcParams["grid.linewidth"] = 0.6


def run_ngspice(base_cir: str, overrides: dict, signals: list, tstart_csv: float = None):
    """Run ngspice-47 in batch mode with parameter overrides and wrdata ASCII export."""
    text = open(os.path.join(SIM_DIR, base_cir), "r", encoding="utf-8").read()
    for k, v in overrides.items():
        pat = rf"^(\.param\s+{re.escape(k)}\s*=).*$"
        rep = rf"\g<1>{v}"
        text, n = re.subn(pat, rep, text, flags=re.MULTILINE)
        if n == 0:
            raise ValueError(f"Parameter {k} not found in {base_cir}")

    with tempfile.TemporaryDirectory() as td:
        dat_path = os.path.join(td, "out.dat").replace("\\", "/")
        cir_path = os.path.join(td, "run.cir")
        # Inject control block before .end
        ctrl = f"""
.control
set filetype=ascii
set wr_vecnames
set wr_singlescale
run
wrdata {dat_path} {' '.join(signals)}
quit
.endc
"""
        run_txt = re.sub(r"\.end\s*$", ctrl + "\n.end\n", text, flags=re.IGNORECASE | re.MULTILINE)
        open(cir_path, "w", encoding="utf-8").write(run_txt)
        proc = subprocess.run([NGSPICE, "-b", cir_path], capture_output=True, text=True, timeout=60)
        if not os.path.exists(dat_path):
            raise RuntimeError(f"ngspice failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}")
        with open(dat_path, "r") as f:
            header = f.readline().strip().split()
            data = np.loadtxt(f)
        out = {"time": data[:, 0]}
        for idx, sig in enumerate(signals):
            out[sig] = data[:, idx + 1]
        return out


# =============================================================================
# PART 1: ONLINE ACTIVE +/-12V BIPOLAR IMD BRIDGE
# =============================================================================
def imd_analytical(v_bat, r_isop, r_ison):
    """Exact closed-form node equations from docs/calculations/active_balancing_and_imd.md."""
    g_e = 1.0 / (200e3 + 13.5)
    g_r = 1.0 / 100e3
    r_iso = (r_isop * r_ison) / (r_isop + r_ison)
    v_ch_oc = v_bat * (r_ison / (r_isop + r_ison))
    g_ch = 1.0 / (998e3 + r_iso)
    g_sum = g_e + g_r + g_ch
    v_sp = (g_e * (+12.0) + g_ch * v_ch_oc) / g_sum
    v_sn = (g_e * (-12.0) + g_ch * v_ch_oc) / g_sum
    # Level shifter: R506=100k, R507=49.9k->2.500V, R508=30.1k
    g506, g507, g508 = 1/100e3, 1/49.9e3, 1/30.1e3
    k = g506 / (g506 + g507 + g508)
    v0 = 2.500 * g507 / (g506 + g507 + g508)
    return {
        "r_iso": r_iso, "v_ch_oc": v_ch_oc,
        "v_sense_pos": v_sp, "v_sense_neg": v_sn,
        "v_adc_pos": v0 + k * v_sp, "v_adc_neg": v0 + k * v_sn,
        "k": k, "v0": v0, "g_e": g_e, "g_r": g_r,
    }


def invert_r_iso_from_adc(v_adc_pos, v_adc_neg, v_bat):
    """Inverse reconstruction algorithm running on STM32G474 firmware."""
    g506, g507, g508 = 1/100e3, 1/49.9e3, 1/30.1e3
    k = g506 / (g506 + g507 + g508)
    v0 = 2.500 * g507 / (g506 + g507 + g508)
    v_sp = (v_adc_pos - v0) / k
    v_sn = (v_adc_neg - v0) / k
    dv = 0.5 * (v_sp - v_sn)
    vbar = 0.5 * (v_sp + v_sn)
    g_e = 1.0 / (200e3 + 13.5)
    g_r = 1.0 / 100e3
    g_ch = (12.0 * g_e) / dv - g_e - g_r
    r_iso = (1.0 / g_ch) - 998e3 if g_ch > 1e-11 else 1e12
    v_ch_oc = vbar * (g_e + g_r + g_ch) / g_ch if g_ch > 1e-11 else 0.0
    # Split R_ISO+ and R_ISO-
    frac_p = v_ch_oc / v_bat if v_bat > 1.0 else 0.5
    r_ison = r_iso / max(1e-9, 1.0 - frac_p)
    r_isop = r_iso / max(1e-9, frac_p)
    return v_sp, v_sn, r_iso, r_isop, r_ison


def run_imd_suite():
    print("\n=== [SIM 1] Running ngspice-47 IMD Bipolar Bridge Suite ===")
    sigs = ["v(imd_exc_out)", "v(imd_sense)", "v(imd_adc_in)", "v(chassis_gnd)", "v(bat_p)"]
    cases = {
        "healthy":   {"V_BAT_DC": "51.2", "V_RIPPLE": "0",   "R_ISOP": "10G",  "R_ISON": "10G",  "C_YTOT": "100n"},
        "fault_p":   {"V_BAT_DC": "51.2", "V_RIPPLE": "0",   "R_ISOP": "500k", "R_ISON": "10G",  "C_YTOT": "100n"},
        "fault_n":   {"V_BAT_DC": "51.2", "V_RIPPLE": "0",   "R_ISOP": "10G",  "R_ISON": "500k", "C_YTOT": "100n"},
        "short_80v": {"V_BAT_DC": "80.0", "V_RIPPLE": "0",   "R_ISOP": "1",    "R_ISON": "10G",  "C_YTOT": "100n"},
        "short_0v":  {"V_BAT_DC": "80.0", "V_RIPPLE": "0",   "R_ISOP": "10G",  "R_ISON": "1",    "C_YTOT": "100n"},
        "ripple_5v": {"V_BAT_DC": "51.2", "V_RIPPLE": "2.5", "R_ISOP": "500k", "R_ISON": "10G",  "C_YTOT": "100n"},
    }
    waves = {}
    for name, ov in cases.items():
        waves[name] = run_ngspice("imd_bipolar_bridge.cir", ov, sigs)

    # Sample steady-state values at end of 3rd positive half-cycle (t=4.98s) & 3rd negative half-cycle (t=5.98s)
    def sample_at(w, t_target):
        idx = int(np.argmin(np.abs(w["time"] - t_target)))
        return {k: float(v[idx]) for k, v in w.items() if k != "time"}

    # Full parametric sweep R_ISO+ with R_ISO- = 10G, V_BAT = 51.2V
    r_sweep = [50e3, 100e3, 250e3, 500e3, 1e6, 2e6, 5e6, 10e6, 20e6, 10e9]
    sweep_rows = []
    for rv in r_sweep:
        w = run_ngspice("imd_bipolar_bridge.cir", {
            "V_BAT_DC": "51.2", "V_RIPPLE": "0", "R_ISOP": f"{rv}", "R_ISON": "10G", "C_YTOT": "100n"
        }, sigs)
        sp = sample_at(w, 4.98)
        sn = sample_at(w, 5.98)
        ana = imd_analytical(51.2, rv, 10e9)
        vs_p_inv, vs_n_inv, r_rec, rp_rec, rn_rec = invert_r_iso_from_adc(
            sp["v(imd_adc_in)"], sn["v(imd_adc_in)"], 51.2
        )
        err_pct = 100.0 * (r_rec - ana["r_iso"]) / ana["r_iso"] if rv < 1e9 else 0.0
        dv_adc_mV = 1e3 * (0.5 * (sp["v(imd_adc_in)"] - sn["v(imd_adc_in)"]))
        sweep_rows.append({
            "r_true_ohm": rv,
            "v_sense_pos_sim": sp["v(imd_sense)"],
            "v_sense_neg_sim": sn["v(imd_sense)"],
            "v_sense_pos_ana": ana["v_sense_pos"],
            "v_sense_neg_ana": ana["v_sense_neg"],
            "v_adc_pos_sim": sp["v(imd_adc_in)"],
            "v_adc_neg_sim": sn["v(imd_adc_in)"],
            "r_rec_ohm": r_rec,
            "err_pct": err_pct,
            "dv_adc_mV": dv_adc_mV,
        })
        lbl = "INF(10G)" if rv >= 1e9 else f"{rv/1e3:.0f}k"
        print(f"  R_ISO+={lbl:8s} | Vsense=[{sn['v(imd_sense)']:+6.3f},{sp['v(imd_sense)']:+6.3f}]V "
              f"(ana:[{ana['v_sense_neg']:+6.3f},{ana['v_sense_pos']:+6.3f}]) | "
              f"Vadc=[{sn['v(imd_adc_in)']:.4f},{sp['v(imd_adc_in)']:.4f}]V | R_rec_err={err_pct:+.3f}%")

    # Print hard-short boundaries
    s80p = sample_at(waves["short_80v"], 4.98)
    s80n = sample_at(waves["short_80v"], 5.98)
    s0n  = sample_at(waves["short_0v"],  5.98)
    h_n  = sample_at(waves["healthy"],   5.98)
    i_fault_uA = (80.0 - s80p["v(imd_sense)"]) / 998e3 * 1e6
    print(f"  [80V Hard Pos Short] Vsense_max={s80p['v(imd_sense)']:.4f}V, Vadc_max={s80p['v(imd_adc_in)']:.4f}V, Ifault={i_fault_uA:.2f}uA")
    print(f"  [Healthy Neg Half ] Vsense_min={h_n['v(imd_sense)']:.4f}V, Vadc_min={h_n['v(imd_adc_in)']:.4f}V")

    # Ripple rejection check (average over 1 full 0.2s ripple period inside each half-cycle: 4.70..4.90s and 5.70..5.90s)
    wr = waves["ripple_5v"]
    t = wr["time"]
    m_pos = (t >= 4.70) & (t <= 4.90)
    m_neg = (t >= 5.70) & (t <= 5.90)
    _, _, r_rip, _, _ = invert_r_iso_from_adc(float(np.mean(wr["v(imd_adc_in)"][m_pos])),
                                               float(np.mean(wr["v(imd_adc_in)"][m_neg])), 51.2)
    rip_err = 100.0 * (r_rip - 500e3) / 500e3
    print(f"  [51.2V +/-2.5V (5Vpp 5Hz) Ripple @ R_ISO+=500k] Reconstructed R_ISO={r_rip/1e3:.2f}k (err={rip_err:+.3f}%)")

    # --- Figure 1: fig_imd_bipolar_waveforms ---
    fig, axes = plt.subplots(3, 1, figsize=(9.2, 7.6), sharex=True)
    t_h = waves["healthy"]["time"]
    axes[0].plot(t_h, waves["healthy"]["v(imd_exc_out)"], color="#0F172A", lw=1.6, label=r"$V_{\mathrm{EXC}}$ ($\pm 12\,$V, 0.5 Hz)")
    axes[0].set_ylabel("激励电压 (V)", fontsize=10, fontweight="bold")
    axes[0].set_ylim(-14.5, 14.5)
    axes[0].grid(True)
    axes[0].legend(loc="upper right", frameon=True, fontsize=9)
    axes[0].set_title(r"主动 ±12 V 双极性脉冲注入在线 IMD 三支路桥全工况瞬态仿真 (ngspice-47, $C_Y = 100\,$nF)", fontsize=11.5, fontweight="bold", pad=8)

    axes[1].plot(t_h, waves["healthy"]["v(imd_sense)"], color="#16A34A", lw=1.5, label=r"绝缘正常 ($R_{\mathrm{ISO}}=\infty$)")
    axes[1].plot(waves["fault_p"]["time"], waves["fault_p"]["v(imd_sense)"], color="#2563EB", lw=1.5, label=r"正极单边故障 ($R_{\mathrm{ISO}+}=500\,$k$\Omega$, 51.2 V)")
    axes[1].plot(waves["fault_n"]["time"], waves["fault_n"]["v(imd_sense)"], color="#9333EA", lw=1.5, ls="--", label=r"负极单边故障 ($R_{\mathrm{ISO}-}=500\,$k$\Omega$, 51.2 V)")
    axes[1].plot(waves["short_80v"]["time"], waves["short_80v"]["v(imd_sense)"], color="#DC2626", lw=1.6, label=r"80 V 正极硬短路 ($V_{\max}=+8.76\,$V, 零饱和)")
    axes[1].axhline(11.8, color="#DC2626", ls=":", lw=1.0, alpha=0.7)
    axes[1].axhline(-11.8, color="#DC2626", ls=":", lw=1.0, alpha=0.7)
    axes[1].text(0.12, 10.2, "OPA2192 线性上限 (+11.8 V)", color="#B91C1C", fontsize=8.5)
    axes[1].set_ylabel(r"$V_{\mathrm{IMD\_SENSE}}$ (V)", fontsize=10, fontweight="bold")
    axes[1].set_ylim(-6.0, 12.6)
    axes[1].grid(True)
    axes[1].legend(loc="lower right", ncol=2, frameon=True, fontsize=8.3)

    axes[2].plot(t_h, waves["healthy"]["v(imd_adc_in)"], color="#16A34A", lw=1.5, label="绝缘正常 [0.160, 1.424] V")
    axes[2].plot(waves["fault_p"]["time"], waves["fault_p"]["v(imd_adc_in)"], color="#2563EB", lw=1.5, label="正极 500 kΩ 故障")
    axes[2].plot(waves["ripple_5v"]["time"], waves["ripple_5v"]["v(imd_adc_in)"], color="#F59E0B", lw=1.2, alpha=0.85, label="51.2 V ± 2.5 V (5 Vpp) 母线波动工况")
    axes[2].plot(waves["short_80v"]["time"], waves["short_80v"]["v(imd_adc_in)"], color="#DC2626", lw=1.6, label="80 V 硬短路上限 (2.177 V < 2.500 V)")
    axes[2].axhline(2.500, color="#DC2626", ls=":", lw=1.1)
    axes[2].text(0.12, 2.33, "ADC 满量程 VREF+ = 2.500 V (无削波)", color="#B91C1C", fontsize=8.5)
    axes[2].set_ylabel(r"$V_{\mathrm{IMD\_ADC}}$ (V)", fontsize=10, fontweight="bold")
    axes[2].set_xlabel("仿真时间 Time (s)", fontsize=10, fontweight="bold")
    axes[2].set_ylim(0.0, 2.65)
    axes[2].set_xlim(0.0, 6.0)
    axes[2].grid(True)
    axes[2].legend(loc="lower right", ncol=2, frameon=True, fontsize=8.3)

    fig.tight_layout()
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(SIM_DIR, f"fig_imd_bipolar_waveforms.{ext}"), dpi=300, bbox_inches="tight")
    plt.close(fig)

    # --- Figure 2: fig_imd_transfer_curve_and_error ---
    finite = [r for r in sweep_rows if r["r_true_ohm"] < 1e9]
    r_k = np.array([r["r_true_ohm"] / 1e3 for r in finite])
    dv_sim = np.array([r["dv_adc_mV"] for r in finite])
    dv_inf = [r["dv_adc_mV"] for r in sweep_rows if r["r_true_ohm"] >= 1e9][0]
    delta_from_inf = dv_inf - dv_sim
    # Dense analytical curve
    r_dense = np.logspace(np.log10(50e3), np.log10(20e6), 200)
    dv_ana = []
    for rd in r_dense:
        a = imd_analytical(51.2, rd, 10e9)
        dv_ana.append(1e3 * 0.5 * (a["v_adc_pos"] - a["v_adc_neg"]))
    dv_ana = np.array(dv_ana)
    errs = np.array([r["err_pct"] for r in finite])

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8.8, 6.4), sharex=True, gridspec_kw={"height_ratios": [1.5, 1.0]})
    ax1.semilogx(r_dense/1e3, dv_ana, color="#1D4ED8", lw=2.0, label="解析闭合公式理论曲线")
    ax1.semilogx(r_k, dv_sim, "o", color="#DC2626", ms=6.5, mfc="white", mew=1.8, label="ngspice-47 瞬态稳态实测点")
    ax1.axhline(dv_inf, color="#16A34A", ls="--", lw=1.2, label=rf"健康基准 $\Delta V_{{\mathrm{{ADC}},\infty}} = {dv_inf:.2f}\,$mV")
    ax1.set_ylabel(r"半周期差分幅值 $\Delta V_{\mathrm{ADC}}$ (mV)", fontsize=10, fontweight="bold")
    ax1.set_title(r"在线 IMD 绝缘电阻灵敏度传递曲线与反解相对误差 ($50\,$k$\Omega \sim 20\,$M$\Omega$)", fontsize=11.5, fontweight="bold", pad=8)
    ax1.grid(True, which="both")
    ax1.legend(loc="lower right", frameon=True, fontsize=9)
    # Annotate key points
    for r_tgt, txt in [(500, "500 kΩ\n(ISO 预警)"), (5000, "5 MΩ\n(Δ=6.95 mV)"), (20000, "20 MΩ\n(52 LSB)")]:
        idx = int(np.argmin(np.abs(r_k - r_tgt)))
        ax1.annotate(txt, xy=(r_k[idx], dv_sim[idx]), xytext=(0, -28 if r_tgt != 500 else 14),
                     textcoords="offset points", ha="center", fontsize=8, color="#1E293B",
                     arrowprops=dict(arrowstyle="->", color="#64748B", lw=0.8))

    ax2.semilogx(r_k, errs, "s-", color="#0F766E", lw=1.6, ms=6, label=r"$R_{\mathrm{ISO}}$ 反解相对误差 (%)")
    ax2.axhspan(-0.5, 0.5, color="#DCFCE7", alpha=0.65, label="验收门禁红线 (±0.5%)")
    ax2.axhline(0.0, color="#64748B", lw=0.8)
    ax2.set_ylabel("反解误差 (%)", fontsize=10, fontweight="bold")
    ax2.set_xlabel(r"待测正极绝缘电阻 $R_{\mathrm{ISO}+}$ (k$\Omega$, 对数坐标)", fontsize=10, fontweight="bold")
    ax2.set_ylim(-0.65, 0.65)
    ax2.grid(True, which="both")
    ax2.legend(loc="upper left", frameon=True, fontsize=9)

    fig.tight_layout()
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(SIM_DIR, f"fig_imd_transfer_curve_and_error.{ext}"), dpi=300, bbox_inches="tight")
    plt.close(fig)

    return {
        "sweep": sweep_rows,
        "short_80v_vsense_max": s80p["v(imd_sense)"],
        "short_80v_vadc_max": s80p["v(imd_adc_in)"],
        "short_80v_ifault_uA": i_fault_uA,
        "healthy_vsense_min": h_n["v(imd_sense)"],
        "healthy_vadc_min": h_n["v(imd_adc_in)"],
        "ripple_r_rec_ohm": r_rip,
        "ripple_err_pct": rip_err,
        "max_abs_err_pct": float(np.max(np.abs(errs))),
    }


# =============================================================================
# PART 2: 4x4S 1:4 BIDIRECTIONAL ISOLATED FLYBACK ACTIVE BALANCING
# =============================================================================
def run_balancing_suite():
    print("\n=== [SIM 2] Running ngspice-47 4x4S Flyback Active Balancing Suite ===")
    sigs = ["v(pri_d)", "v(sec_d)", "v(rcd_c)", "v(bal_isense)", "v(sec_s)", "i(V_IS_PRI)", "i(V_IS_SEC)", "v(gate_pri)", "v(gate_sec)"]

    # Mode 1: Forward (High-SOC 4S Group 14.6V -> Pack 51.2V, Ipk_pri ~6.2A < 7.0A Isat)
    w_fwd = run_ngspice("active_balancing_4s_flyback.cir", {
        "V_GRP": "14.6", "V_PACK": "51.2",
        "TD_PRI": "0.10u", "TON_PRI": "1.70u", "TD_SEC": "2.00u", "TON_SEC": "1.75u",
        "USE_RCD": "1",
    }, sigs)

    # Mode 2: Reverse (Pack 51.2V -> Low-SOC 4S Group 12.0V, Ipk_pri ~6.3A < 7.0A Isat)
    w_rev = run_ngspice("active_balancing_4s_flyback.cir", {
        "V_GRP": "12.0", "V_PACK": "51.2",
        "TD_SEC": "0.10u", "TON_SEC": "1.95u", "TD_PRI": "2.25u", "TON_PRI": "1.95u",
        "USE_RCD": "1",
    }, sigs)

    # Mode 3 & 4: Worst-case 16S NMC Full Charge (V_pack=67.2V, V_grp=16.8V, Ipk_pri ~6.2A < 7.0A Isat) WITH vs WITHOUT RCD
    w_wc_rcd = run_ngspice("active_balancing_4s_flyback.cir", {
        "V_GRP": "16.8", "V_PACK": "67.2",
        "TD_PRI": "0.10u", "TON_PRI": "1.45u", "TD_SEC": "1.75u", "TON_SEC": "1.40u",
        "USE_RCD": "1",
    }, sigs)
    w_wc_norcd = run_ngspice("active_balancing_4s_flyback.cir", {
        "V_GRP": "16.8", "V_PACK": "67.2",
        "TD_PRI": "0.10u", "TON_PRI": "1.45u", "TD_SEC": "1.75u", "TON_SEC": "1.40u",
        "USE_RCD": "0",
    }, sigs)

    # Compute steady-state cycle metrics (3 switching periods: t in [560us, 580us])
    def bal_metrics(w, label):
        t = w["time"]
        m = (t >= 560e-6) & (t <= 580e-6)
        i_pri = w["i(V_IS_PRI)"][m]
        i_sec = w["i(V_IS_SEC)"][m]
        v_sec_d = w["v(sec_d)"][m]
        v_pri_d = w["v(pri_d)"][m]
        v_isns = w["v(bal_isense)"][m]
        res = {
            "i_grp_avg_A": float(np.trapezoid(i_pri, t[m]) / (t[m][-1] - t[m][0])),
            "i_pack_avg_A": float(np.trapezoid(i_sec, t[m]) / (t[m][-1] - t[m][0])),
            "i_pk_pri_A": float(np.max(np.abs(i_pri))),
            "i_pk_sec_A": float(np.max(np.abs(i_sec))),
            "v_pri_d_max_V": float(np.max(v_pri_d)),
            "v_sec_d_max_V": float(np.max(v_sec_d)),
            "v_isns_min_V": float(np.min(v_isns)),
            "v_isns_pos_V": float(np.max(v_isns)),
        }
        print(f"  [{label:16s}] I_pk,pri={res['i_pk_pri_A']:.2f}A, I_grp_avg={res['i_grp_avg_A']:+.2f}A, "
              f"I_pack_avg={res['i_pack_avg_A']:+.2f}A | Vds_pri={res['v_pri_d_max_V']:.1f}V, "
              f"Vds_sec={res['v_sec_d_max_V']:.1f}V | BAL_ISENSE=[{res['v_isns_min_V']:+.3f},{res['v_isns_pos_V']:+.3f}]V")
        return res

    m_fwd = bal_metrics(w_fwd, "Fwd 14.6->51.2V")
    m_rev = bal_metrics(w_rev, "Rev 51.2->12.0V")
    m_rcd = bal_metrics(w_wc_rcd, "WC 67.2V w/RCD")
    m_no  = bal_metrics(w_wc_norcd, "WC 67.2V noRCD")

    # --- Figure 3: fig_balancing_150khz_switching ---
    fig, axes = plt.subplots(3, 2, figsize=(11.2, 7.6), sharex="col")
    mf = (w_fwd["time"] >= 560e-6) & (w_fwd["time"] <= 580e-6)
    mr = (w_rev["time"] >= 560e-6) & (w_rev["time"] <= 580e-6)
    tf = (w_fwd["time"][mf] - 560e-6) * 1e6
    tr = (w_rev["time"][mr] - 560e-6) * 1e6

    # Left column: Forward (Group -> Pack)
    axes[0, 0].plot(tf, w_fwd["v(gate_pri)"][mf], color="#2563EB", lw=1.5, label=r"$V_{\mathrm{GS,PRI}}$ (组侧原边)")
    axes[0, 0].plot(tf, w_fwd["v(gate_sec)"][mf], color="#EA580C", lw=1.4, ls="--", label=r"$V_{\mathrm{GS,SEC}}$ (整包副边, 200 ns 死区)")
    axes[0, 0].set_title(r"正向抽能模式：4S 高电量子组 (14.6 V) $\rightarrow$ 整包 (51.2 V)", fontsize=10.5, fontweight="bold")
    axes[0, 0].set_ylabel("栅极驱动 (V)", fontsize=9.5, fontweight="bold")
    axes[0, 0].set_ylim(-1.0, 14.5); axes[0, 0].grid(True); axes[0, 0].legend(loc="upper right", fontsize=8.2)

    axes[1, 0].plot(tf, w_fwd["i(V_IS_PRI)"][mf], color="#1D4ED8", lw=1.6,
                    label=rf"$I_{{\mathrm{{PRI}}}}$ ($I_{{\mathrm{{pk}}}}={m_fwd['i_pk_pri_A']:.2f}\,$A, $\bar{{I}}={m_fwd['i_grp_avg_A']:+.2f}\,$A)")
    axes[1, 0].plot(tf, -w_fwd["i(V_IS_SEC)"][mf] * 4, color="#16A34A", lw=1.3, ls="--", label=r"$-4 \times I_{\mathrm{SEC}}$ (副边回馈折算)")
    axes[1, 0].axhline(7.0, color="#DC2626", ls=":", lw=1.1, label=r"NA5743-ALD 饱和红线 $I_{\mathrm{sat}}=7.0\,$A")
    axes[1, 0].set_ylabel("绕组电流 (A)", fontsize=9.5, fontweight="bold")
    axes[1, 0].set_ylim(-1.0, 8.4); axes[1, 0].grid(True); axes[1, 0].legend(loc="upper right", fontsize=8.0)

    axes[2, 0].plot(tf, w_fwd["v(sec_s)"][mf] * 1e3, color="#94A3B8", lw=1.1, alpha=0.8, label=r"R405 原始检流 $V_{\mathrm{R405}}$ (含尖峰)")
    axes[2, 0].plot(tf, w_fwd["v(bal_isense)"][mf] * 1e3, color="#7C3AED", lw=1.7, label=r"100 $\Omega$/1 nF 消隐滤波 $V_{\mathrm{BAL\_ISENSE}}$")
    axes[2, 0].set_ylabel("检流电压 (mV)", fontsize=9.5, fontweight="bold")
    axes[2, 0].set_xlabel(r"稳态时间窗口 $t - 560\,\mu$s ($\mu$s)", fontsize=9.5, fontweight="bold")
    axes[2, 0].grid(True); axes[2, 0].legend(loc="lower right", fontsize=8.0)

    # Right column: Reverse (Pack -> Group)
    axes[0, 1].plot(tr, w_rev["v(gate_sec)"][mr], color="#EA580C", lw=1.5, label=r"$V_{\mathrm{GS,SEC}}$ (整包侧主开关励磁)")
    axes[0, 1].plot(tr, w_rev["v(gate_pri)"][mr], color="#2563EB", lw=1.4, ls="--", label=r"$V_{\mathrm{GS,PRI}}$ (组侧同步整流补能)")
    axes[0, 1].set_title(r"反向补能模式：整包 (51.2 V) $\rightarrow$ 4S 低电量子组 (12.0 V)", fontsize=10.5, fontweight="bold")
    axes[0, 1].set_ylim(-1.0, 14.5); axes[0, 1].grid(True); axes[0, 1].legend(loc="upper right", fontsize=8.2)

    axes[1, 1].plot(tr, -w_rev["i(V_IS_PRI)"][mr], color="#1D4ED8", lw=1.6,
                    label=rf"$-I_{{\mathrm{{PRI}}}}$ 补能电流 ($I_{{\mathrm{{pk}}}}={m_rev['i_pk_pri_A']:.2f}\,$A, $\bar{{I}}={abs(m_rev['i_grp_avg_A']):.2f}\,$A)")
    axes[1, 1].plot(tr, w_rev["i(V_IS_SEC)"][mr] * 4, color="#16A34A", lw=1.3, ls="--", label=r"$4 \times I_{\mathrm{SEC}}$ (整包抽取折算)")
    axes[1, 1].axhline(7.0, color="#DC2626", ls=":", lw=1.1, label=r"$I_{\mathrm{sat}}=7.0\,$A 饱和上限")
    axes[1, 1].set_ylim(-1.0, 8.4); axes[1, 1].grid(True); axes[1, 1].legend(loc="upper right", fontsize=8.0)

    axes[2, 1].plot(tr, w_rev["v(sec_s)"][mr] * 1e3, color="#94A3B8", lw=1.1, alpha=0.8, label=r"R405 原始检流 $V_{\mathrm{R405}}$")
    axes[2, 1].plot(tr, w_rev["v(bal_isense)"][mr] * 1e3, color="#7C3AED", lw=1.7, label=r"$V_{\mathrm{BAL\_ISENSE}}$ (直连 STM32 COMP 限流)")
    axes[2, 1].axhline(300, color="#DC2626", ls=":", lw=1.0, label="COMP 逐周期限流阈值 (~300 mV / 6 A)")
    axes[2, 1].set_xlabel(r"稳态时间窗口 $t - 560\,\mu$s ($\mu$s)", fontsize=9.5, fontweight="bold")
    axes[2, 1].grid(True); axes[2, 1].legend(loc="upper right", fontsize=8.0)

    fig.suptitle("4×4S 1:4 双向隔离反激主动均衡 150 kHz 稳态开关与检流仿真 (Coilcraft NA5743-ALD)", fontsize=12, fontweight="bold", y=0.99)
    fig.tight_layout()
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(SIM_DIR, f"fig_balancing_150khz_switching.{ext}"), dpi=300, bbox_inches="tight")
    plt.close(fig)

    # --- Figure 4: fig_balancing_rcd_clamp_stress ---
    m1 = (w_wc_rcd["time"] >= 560e-6) & (w_wc_rcd["time"] <= 573.5e-6)
    m2 = (w_wc_norcd["time"] >= 560e-6) & (w_wc_norcd["time"] <= 573.5e-6)
    t1 = (w_wc_rcd["time"][m1] - 560e-6) * 1e6
    t2 = (w_wc_norcd["time"][m2] - 560e-6) * 1e6

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9.2, 6.4), sharex=True, gridspec_kw={"height_ratios": [1.6, 1.0]})
    ax1.plot(t2, w_wc_norcd["v(sec_d)"][m2], color="#94A3B8", lw=1.3, ls="--",
             label=rf"无 RCD 吸收网络 ($V_{{\mathrm{{DS,max}}}} = {m_no['v_sec_d_max_V']:.1f}\,$V，强振铃且超 100 V 管击穿)")
    ax1.plot(t1, w_wc_rcd["v(sec_d)"][m1], color="#DC2626", lw=1.8,
             label=rf"启用 RCD 吸收 (BAS21 + 10 nF + 4.7 k$\Omega$, $V_{{\mathrm{{DS,max}}}} = {m_rcd['v_sec_d_max_V']:.1f}\,$V)")
    ax1.axhline(200.0, color="#16A34A", ls="-.", lw=1.3, label=r"IPD320N20N3 额定耐压 $BV_{\mathrm{DSS}} = 200\,$V (安全余量 > 45 V)")
    ax1.axhline(100.0, color="#F59E0B", ls=":", lw=1.3, label=r"常规 100 V MOSFET 耐压红线 (必发生雪崩击穿)")
    ax1.set_ylabel(r"副边漏极电压 $V_{\mathrm{DS,SEC}}$ (V)", fontsize=10, fontweight="bold")
    ax1.set_title(r"满电最坏工况 ($V_{\mathrm{PACK}}=67.2\,$V, $V_{\mathrm{GRP}}=16.8\,$V) 副边 200 V 耐压与 RCD 钳位对比仿真", fontsize=11.2, fontweight="bold", pad=8)
    ax1.set_ylim(-10, max(235, m_no["v_sec_d_max_V"] + 25))
    ax1.grid(True); ax1.legend(loc="upper right", frameon=True, fontsize=8.5)

    ax2.plot(t1, w_wc_rcd["v(pri_d)"][m1], color="#2563EB", lw=1.6,
             label=rf"原边 BSC027N10NS5 $V_{{\mathrm{{DS,PRI}}}}$ ($V_{{\max}} = {m_rcd['v_pri_d_max_V']:.1f}\,$V < 100 V)")
    ax2.axhline(100.0, color="#2563EB", ls=":", lw=1.0, alpha=0.7, label=r"原边 100 V MOSFET 耐压上限")
    ax2.set_ylabel(r"原边漏极电压 $V_{\mathrm{DS,PRI}}$ (V)", fontsize=10, fontweight="bold")
    ax2.set_xlabel(r"稳态时间窗口 $t - 560\,\mu$s ($\mu$s)", fontsize=10, fontweight="bold")
    ax2.set_ylim(-5, 112); ax2.set_xlim(0, 13.5)
    ax2.grid(True); ax2.legend(loc="upper right", frameon=True, fontsize=8.5)

    fig.tight_layout()
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(SIM_DIR, f"fig_balancing_rcd_clamp_stress.{ext}"), dpi=300, bbox_inches="tight")
    plt.close(fig)

    return {"fwd": m_fwd, "rev": m_rev, "wc_rcd": m_rcd, "wc_norcd": m_no}


if __name__ == "__main__":
    imd_res = run_imd_suite()
    bal_res = run_balancing_suite()
    summary = {"imd": imd_res, "balancing": bal_res}
    out_json = os.path.join(SIM_DIR, "_last_sim_summary.json")
    open(out_json, "w", encoding="utf-8").write(json.dumps(summary, indent=2))
    print("\nALL 4 SVG + 300 DPI PNG FIGURES GENERATED SUCCESSFULLY.")
