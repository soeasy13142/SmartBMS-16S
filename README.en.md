# smart-bms-16s

![Altium Designer 26](https://img.shields.io/badge/EDA-Altium%20Designer%2026-334155?style=flat-square)
![Release](https://img.shields.io/github/v/release/soeasy13142/smart-bms-16s?style=flat-square&color=0f766e)
![License](https://img.shields.io/badge/License-CERN--OHL--P%20v2-475569?style=flat-square)

[简体中文](README.md) · **English**

A **16S smart BMS 6-layer core board (Rev A1)** for 48 V / 51.2 V energy-storage and traction packs. Designed end-to-end in Altium Designer 26 with 7 hierarchical schematic sheets, controlled-impedance 6-layer PCB layout, dual-engine SPICE verification, and dual-variant JLCPCB manufacturing outputs.

![Altium Designer 26 Full-Board 3D View](docs/assets/ad26_pcb_3d_view.png)
<sub>Altium Designer 26 3D view: 120 × 90 mm 6-layer board with full 3D component modeling and dual assembly variants</sub>

## Core Specifications

| Subsystem | Design |
| :--- | :--- |
| **MCU & AFE** | `STM32G474` + `TI BQ76952` (16S pack, `36–67.2 V` operating range, 80 V transient clamp) |
| **Active Balancing** | `4×4S` modular bidirectional isolated flyback (150 kHz, amp-level inter-group transfer) + AFE passive trim |
| **Online IMD** | ±12 V bipolar pulse-injection bridge supporting 0 V self-test, bus-ripple rejection, and +/- isolation splitting |
| **Power & Sensing** | Low-side 4-wire Kelvin dual-redundant current sensing; dual assembly variants for **40 A solid-state MOSFETs** or **cluster contactors** |
| **Stackup & Isolation** | 6-layer controlled-impedance stackup · **2.5 kVrms five-domain isolation** with a 5 mm copper-free moat |

## System Architecture

![SmartBMS-16S Hardware Architecture](docs/assets/01_system_architecture.png)

- **Hybrid Active/Passive Balancing**: Splits 16S into 4 physically identical flyback rooms to match loop parasitics; primary gate drivers self-power from each 4S group, eliminating four auxiliary isolated supplies.
- **Guarded Online IMD**: Differential bipolar excitation decouples bus voltage fluctuations, while a milled creepage slot and 3-layer active guard ring protect accuracy under humidity and 80 V hard faults.
- **Single-PCB Dual Variants**: Altium Variants cleanly switch between onboard high-side back-to-back MOSFETs and triple smart contactor drivers without separate board spins.

## Hardware & SPICE Verification

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/assets/ad26_pcb_2d_layout.png" width="100%" alt="AD26 6-Layer PCB 2D Layout" /><br />
      <sub><b>6-Layer PCB Layout</b>: 4 symmetric balancing rooms, 5 mm isolation moat, and IMD creepage slot</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/assets/04_3d_closeup_active_balancing.png" width="100%" alt="4x4S Balancing Array 3D Closeup" /><br />
      <sub><b>4×4S Balancing Array</b>: identically replicated power stages for matched switching parasitics</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <img src="docs/simulations/fig_balancing_rcd_clamp_stress.png" width="100%" alt="Full-Charge RCD Clamp SPICE Verification" /><br />
      <sub><b>Flyback Drain Stress</b>: unclamped 173 V spike vs. RCD-clamped <b>138 V</b> at 67.2 V full charge</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/simulations/fig_imd_transfer_curve_and_error.png" width="100%" alt="Online IMD Transfer Curve and Error" /><br />
      <sub><b>Dual-Engine SPICE</b>: ngspice and Altium SPICE cross-check across the full IMD measurement range</sub>
    </td>
  </tr>
</table>

## Key Failure Modes & Mitigations

| Failure Risk | Engineering Mitigation |
| :--- | :--- |
| **Flyback secondary avalanche at 67.2 V** | Unclamped turn-off spikes reach 173 V (exceeding 100 V MOSFETs) → upgraded to 200 V MOSFET + RCD snubber, clamped to **138 V** in both SPICE engines |
| **Capacitive bus precharge resistor burnout** | Standard 1 W 2512 fails single-pulse surge → upgraded to 2 W pulse-rated resistor with **>4× SOA margin** and hard timeout contract |
| **Balance/fault backfeed into sense harness** | Sense-to-power board jumpers locked DNP across both variants to prevent high current from entering thin balance leads |
| **DC arcing & comm ground loops** | Input fuse upgraded to 125 V DC breaking rating; CAN-FD, USB-C, and isoSPI split into isolated sub-domains |

## Deliverables & Documentation

This repository covers hardware design and SPICE verification (embedded firmware is out of scope; pinouts and protection thresholds are frozen in the interface contract).

| Path | Contents |
| :--- | :--- |
| [`hardware/`](hardware/) | Altium Designer 26 source project (7 schematic sheets, 6-layer PCB, atomic libraries, 3D STEP) |
| [`release/`](release/) | Vector schematic/assembly/fab PDFs, full-board STEP, and dual-variant JLCPCB Gerber / BOM / CPL |
| [`docs/design_spec.md`](docs/design_spec.md) | Circuit derivations, component selection rationale, and full FMEA boundaries |
| [`docs/verification_report.md`](docs/verification_report.md) | ERC/DRC, controlled impedance, QSPI skew, creepage/clearance, and DFM audit |
| [`docs/simulations/spice_verification_report.md`](docs/simulations/spice_verification_report.md) | ngspice & AD26 netlists, scripts, waveforms, and accuracy reconciliation |
| [`docs/interface_contract.md`](docs/interface_contract.md) | STM32 pin/timer mapping and staged board bring-up plan ([`bringup_and_test_plan.md`](docs/bringup_and_test_plan.md)) |

> Licensed under [CERN-OHL-P v2](LICENSE) · Production packages mirrored in [GitHub Releases](https://github.com/soeasy13142/smart-bms-16s/releases)
