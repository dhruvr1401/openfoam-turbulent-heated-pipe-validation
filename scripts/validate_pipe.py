import os
import math
import glob
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Compatibility for NumPy 1.x (trapz) and NumPy 2.x (trapezoid)
trapz_fn = getattr(np, "trapezoid", np.trapz)

# Paths
BASE_DIR = os.path.expanduser("~/openfoam_projects/turbulent_heated_pipe")
DATA_DIR = os.path.join(BASE_DIR, "data")
PLOTS_DIR = os.path.join(BASE_DIR, "plots")
os.makedirs(PLOTS_DIR, exist_ok=True)

# 1. Analytical Benchmarks (Air at 300 K, Re = 20,000)
D = 0.05                 # Pipe diameter [m]
R = D / 2.0              # Pipe radius [m]
y_w = 0.0249762          # Wedge wall y-coordinate [m]
L = 2.0                  # Pipe length [m]
rho = 1.177              # Density [kg/m^3]
mu = 1.846e-5            # Dynamic viscosity [Pa*s]
nu = mu / rho            # Kinematic viscosity [m^2/s]
cp = 1005.0              # Specific heat [J/(kg*K)]
k_f = 0.02624            # Thermal conductivity [W/(m*K)]
Pr = mu * cp / k_f       # Prandtl number [-]
Re = 20000.0
U_in = Re * nu / D       # 6.2736 m/s
T_in = 300.0             # [K]
q_wall = 500.0           # [W/m^2]
m_dot = rho * math.pi * R**2 * U_in

f_petukhov = (0.790 * math.log(Re) - 1.64)**(-2)
Nu_gnielinski = (
    (f_petukhov / 8.0) * (Re - 1000.0) * Pr
) / (1.0 + 12.7 * math.sqrt(f_petukhov / 8.0) * (Pr**(2.0 / 3.0) - 1.0))
h_gnielinski = Nu_gnielinski * k_f / D

x_eval = 1.6             # Fully developed station (x/D = 32)
T_b_analytical_1p6 = T_in + (q_wall * math.pi * D * x_eval) / (m_dot * cp)


def read_latest_yplus(case_name):
    files = glob.glob(os.path.join(BASE_DIR, case_name, "postProcessing", "yPlus", "*", "yPlus.dat"))
    if not files:
        return np.nan
    files.sort(key=lambda p: float(os.path.basename(os.path.dirname(p))))
    with open(files[-1], "r") as f:
        lines = [ln.strip() for ln in f if ln.strip() and not ln.strip().startswith("#")]
    parts = lines[-1].split()
    return float(parts[-1])  # average y+


cases = [
    ("coarse_mesh", "Coarse", 4200),
    ("medium_mesh", "Medium", 9000),
    ("fine_mesh",   "Fine",   16800),
]

results = []
profiles = {}

for folder, label, n_cells in cases:
    cdir = os.path.join(DATA_DIR, folder)

    # Load radial profile at x = 1.6 m
    df_rad = pd.read_csv(os.path.join(cdir, "radial_x1p6_T_U.csv")).sort_values("y")

    # Load wall face data along x
    wall_T = np.loadtxt(os.path.join(cdir, "T_wall_data.raw"), comments="#")
    wall_T = wall_T[np.argsort(wall_T[:, 0])]

    wall_p = np.loadtxt(os.path.join(cdir, "p_rgh_wall_data.raw"), comments="#")
    wall_p = wall_p[np.argsort(wall_p[:, 0])]

    wall_tau = np.loadtxt(os.path.join(cdir, "wallShearStress_wall_data.raw"), comments="#")
    wall_tau = wall_tau[np.argsort(wall_tau[:, 0])]

    x_T, T_w = wall_T[:, 0], wall_T[:, 3]
    T_w_1p6 = float(np.interp(x_eval, x_T, T_w))

    # Append exact centerline (r=0) and wall (r=y_w, u=0, T=T_w) endpoints
    r = np.concatenate(([0.0], df_rad["y"].to_numpy(), [y_w]))
    u = np.concatenate(([df_rad["U_0"].iloc[0]], df_rad["U_0"].to_numpy(), [0.0]))
    T_r = np.concatenate(([df_rad["T"].iloc[0]], df_rad["T"].to_numpy(), [T_w_1p6]))

    # Mass-weighted bulk temperature at x = 1.6 m
    T_b_1p6 = float(trapz_fn(u * T_r * r, r) / trapz_fn(u * r, r))

    # Local convective heat transfer coeff & Nusselt number at x = 1.6 m
    h_cfd = q_wall / (T_w_1p6 - T_b_1p6)
    Nu_cfd = h_cfd * D / k_f
    Nu_err_pct = (Nu_cfd - Nu_gnielinski) / Nu_gnielinski * 100.0

    # Darcy friction factor from wall shear stress at x = 1.6 m
    tau_kin_1p6 = float(np.interp(x_eval, wall_tau[:, 0], -wall_tau[:, 3]))
    tau_pa_1p6 = tau_kin_1p6 * rho
    f_tau = 8.0 * tau_kin_1p6 / (U_in**2)
    f_tau_err_pct = (f_tau - f_petukhov) / f_petukhov * 100.0

    # Cross-check Darcy friction factor from fully developed dp/dx (1.2 <= x <= 1.9 m)
    mask_dev = (wall_p[:, 0] >= 1.2) & (wall_p[:, 0] <= 1.9)
    slope_p_kin, _ = np.polyfit(wall_p[mask_dev, 0], wall_p[mask_dev, 3], 1)
    f_dp = (-2.0 * slope_p_kin * D) / (U_in**2)
    f_dp_err_pct = (f_dp - f_petukhov) / f_petukhov * 100.0

    avg_yplus = read_latest_yplus(folder)

    results.append({
        "Mesh": label,
        "Cells": n_cells,
        "Avg_yPlus": avg_yplus,
        "Tb_1p6_K": T_b_1p6,
        "Tw_1p6_K": T_w_1p6,
        "tau_w_Pa": tau_pa_1p6,
        "f_tau": f_tau,
        "f_tau_err_%": f_tau_err_pct,
        "f_dp": f_dp,
        "f_dp_err_%": f_dp_err_pct,
        "h_W_m2K": h_cfd,
        "Nu_CFD": Nu_cfd,
        "Nu_err_%": Nu_err_pct,
    })

    profiles[label] = {
        "r_norm": r / y_w,
        "u_norm": u / U_in,
        "T_r": T_r,
        "x_T": x_T,
        "T_w": T_w,
        "T_b_1p6": T_b_1p6,
    }

res_df = pd.DataFrame(results)

# Print Clean Validation Summary
print("\n=====================================================================")
print("      TURBULENT HEATED PIPE (Re = 20,000) — CFD VALIDATION TABLE     ")
print("=====================================================================")
print(f"Benchmarks at x = {x_eval:.1f} m (x/D = {x_eval/D:.0f}):")
print(f"  Analytical Bulk Temp T_b(1.6 m) : {T_b_analytical_1p6:.2f} K")
print(f"  Petukhov Friction Factor (f)    : {f_petukhov:.5f}")
print(f"  Gnielinski Nusselt Number (Nu)  : {Nu_gnielinski:.2f} (h = {h_gnielinski:.2f} W/m^2K)")
print("---------------------------------------------------------------------")
print(res_df[["Mesh", "Cells", "Avg_yPlus", "Tb_1p6_K", "Tw_1p6_K", "f_tau", "f_tau_err_%", "f_dp", "Nu_CFD", "Nu_err_%"]].to_string(index=False, float_format=lambda v: f"{v:.4f}"))

# Medium-to-Fine Grid Independence Shifts
med = res_df[res_df["Mesh"] == "Medium"].iloc[0]
fin = res_df[res_df["Mesh"] == "Fine"].iloc[0]
shift_f = abs(fin["f_tau"] - med["f_tau"]) / fin["f_tau"] * 100.0
shift_Nu = abs(fin["Nu_CFD"] - med["Nu_CFD"]) / fin["Nu_CFD"] * 100.0
print("---------------------------------------------------------------------")
print(f"Medium -> Fine Grid Shift : f = {shift_f:.2f}% | Nu = {shift_Nu:.2f}%")
print("=====================================================================\n")

# Save CSV summary table for GitHub/Report
res_df.to_csv(os.path.join(DATA_DIR, "validation_summary.csv"), index=False)

# =====================================================================
# PLOT 1: Axial Temperature Rise & Local Nusselt Number (Fine Mesh)
# =====================================================================
fine_p = profiles["Fine"]
x_vals = fine_p["x_T"]
T_w_vals = fine_p["T_w"]
T_b_line = T_in + (q_wall * math.pi * D * x_vals) / (m_dot * cp)
Nu_local = (q_wall / (T_w_vals - T_b_line)) * (D / k_f)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4.8), dpi=300)

ax1.plot(x_vals, T_w_vals, color="#C62828", lw=2.2, label="CFD Wall Temp $T_w(x)$ (Fine)")
ax1.plot(x_vals, T_b_line, color="#1565C0", lw=2.0, ls="--", label="Analytical Bulk Temp $T_b(x)$")
ax1.scatter([x_eval], [fine_p["T_b_1p6"]], color="#0D47A1", s=55, zorder=5, label=f"CFD Integrated $T_b(1.6\\,\\mathrm{{m}}) = {fine_p['T_b_1p6']:.2f}$ K")
ax1.axvspan(1.0, 2.0, color="#ECEFF1", alpha=0.7, label="Fully Developed Zone ($x/D \\geq 20$)")
ax1.set_xlabel("Axial Position $x$ [m]")
ax1.set_ylabel("Temperature [K]")
ax1.set_title("Axial Wall & Bulk Temperature Development")
ax1.grid(True, ls=":", alpha=0.6)
ax1.legend(fontsize=8.5, loc="upper left")

ax2.plot(x_vals / D, Nu_local, color="#2E7D32", lw=2.2, label="CFD Local $Nu(x)$ (Fine)")
ax2.axhline(Nu_gnielinski, color="#111111", lw=1.8, ls="--", label=f"Gnielinski Benchmark ($Nu = {Nu_gnielinski:.2f}$)")
ax2.axhspan(Nu_gnielinski * 0.95, Nu_gnielinski * 1.05, color="#B0BEC5", alpha=0.35, label="$\\pm 5\\%$ Validation Band")
ax2.set_xlim(0, 40)
ax2.set_ylim(35, 95)
ax2.set_xlabel("Dimensionless Axial Distance $x/D$ [-]")
ax2.set_ylabel("Local Nusselt Number $Nu$ [-]")
ax2.set_title("Thermal Entry Decay & Gnielinski Validation")
ax2.grid(True, ls=":", alpha=0.6)
ax2.legend(fontsize=8.5, loc="upper right")

plt.tight_layout()
plt.savefig(os.path.join(PLOTS_DIR, "plot1_axial_temp_and_nusselt.png"))
plt.close()

# =====================================================================
# PLOT 2: 3-Grid Mesh Independence Study (Friction Factor & Nusselt)
# =====================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6), dpi=300)
cell_counts = res_df["Cells"].to_numpy()

ax1.plot(cell_counts, res_df["f_tau"], "o-", color="#1565C0", lw=2.2, ms=7, label="CFD $f$ (Wall Shear Stress)")
ax1.plot(cell_counts, res_df["f_dp"], "s--", color="#00897B", lw=1.8, ms=6, label="CFD $f$ (Pressure Gradient $dp/dx$)")
ax1.axhline(f_petukhov, color="#111111", lw=1.8, ls=":", label=f"Petukhov ($f = {f_petukhov:.5f}$)")
ax1.axhspan(f_petukhov * 0.95, f_petukhov * 1.05, color="#CFD8DC", alpha=0.4, label="$\\pm 5\\%$ Band")
ax1.set_xticks(cell_counts)
ax1.set_xticklabels(["Coarse\n(4,200)", "Medium\n(9,000)", "Fine\n(16,800)"])
ax1.set_ylabel("Darcy Friction Factor $f$ [-]")
ax1.set_title("Grid Independence: Friction Factor")
ax1.grid(True, ls=":", alpha=0.6)
ax1.legend(fontsize=8.2)

ax2.plot(cell_counts, res_df["Nu_CFD"], "o-", color="#C62828", lw=2.2, ms=7, label="CFD $Nu$ at $x/D = 32$")
ax2.axhline(Nu_gnielinski, color="#111111", lw=1.8, ls=":", label=f"Gnielinski ($Nu = {Nu_gnielinski:.2f}$)")
ax2.axhspan(Nu_gnielinski * 0.95, Nu_gnielinski * 1.05, color="#CFD8DC", alpha=0.4, label="$\\pm 5\\%$ Band")
ax2.set_xticks(cell_counts)
ax2.set_xticklabels(["Coarse\n(4,200)", "Medium\n(9,000)", "Fine\n(16,800)"])
ax2.set_ylabel("Nusselt Number $Nu$ [-]")
ax2.set_title("Grid Independence: Nusselt Number")
ax2.grid(True, ls=":", alpha=0.6)
ax2.legend(fontsize=8.5)

plt.tight_layout()
plt.savefig(os.path.join(PLOTS_DIR, "plot2_mesh_independence.png"))
plt.close()

# =====================================================================
# PLOT 3: Fully Developed Radial Profiles at x = 1.6 m (All 3 Meshes)
# =====================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.6), dpi=300)
styles = {
    "Coarse": ("--", "#78909C", 1.8),
    "Medium": ("-.", "#1565C0", 2.0),
    "Fine":   ("-",  "#C62828", 2.2),
}

for label, (ls, col, lw) in styles.items():
    p = profiles[label]
    ax1.plot(p["r_norm"], p["u_norm"], ls=ls, color=col, lw=lw, label=f"{label} Mesh")
    ax2.plot(p["r_norm"], p["T_r"], ls=ls, color=col, lw=lw, label=f"{label} Mesh")

ax1.set_xlabel("Normalized Radius $r / R$ [-]")
ax1.set_ylabel("Normalized Axial Velocity $u(r) / U_{\\mathrm{in}}$ [-]")
ax1.set_title("Developed Velocity Profile ($x/D = 32$)")
ax1.grid(True, ls=":", alpha=0.6)
ax1.legend(fontsize=9)

ax2.set_xlabel("Normalized Radius $r / R$ [-]")
ax2.set_ylabel("Fluid Temperature $T(r)$ [K]")
ax2.set_title("Developed Temperature Profile ($x/D = 32$)")
ax2.grid(True, ls=":", alpha=0.6)
ax2.legend(fontsize=9)

plt.tight_layout()
plt.savefig(os.path.join(PLOTS_DIR, "plot3_radial_profiles_x1p6.png"))
plt.close()

print("Saved 3 validation plots to:", PLOTS_DIR)
