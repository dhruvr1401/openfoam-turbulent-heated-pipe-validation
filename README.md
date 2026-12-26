# Turbulent Heated Pipe CFD Validation (OpenFOAM + Python)

Steady-state RANS CFD validation of turbulent forced convection inside a smooth circular pipe under uniform wall heat flux ($Re = 20{,}000$, air at $300\text{ K}$), built in **OpenFOAM v2406** (`buoyantBoussinesqSimpleFoam`) and verified with automated **Python** post-processing against exact First-Law energy balance, Petukhov's friction correlation, and Gnielinski's Nusselt correlation.


> **Full Technical Report:** [Download 3-Page CFD Validation Report (PDF)](results/Turbulent_Heated_Pipe_CFD_Validation_Report.pdf)

## Problem Definition

| Parameter | Value | Engineering Basis |
| :--- | :--- | :--- |
| Geometry | $D = 0.05\text{ m}$, $L = 2.0\text{ m}$ ($L/D = 40$) | 5-degree axisymmetric wedge; guarantees fully developed flow for $x/D \ge 20$ |
| Working Fluid | Air at $300\text{ K}$ ($\rho = 1.177\text{ kg/m}^3$, $\nu = 1.5684 \times 10^{-5}\text{ m}^2/\text{s}$, $\text{Pr} = 0.707$) | Constant-property forced convection ($g = 0$, $\beta = 0$) |
| Inlet Conditions | $U_{\text{in}} = 6.2736\text{ m/s}$, $T_{\text{in}} = 300\text{ K}$, $Re = 20{,}000$ | Mass flow rate $\dot{m} = 0.01450\text{ kg/s}$; turbulence intensity $I = 4.64$% |
| Thermal Wall Load | Uniform heat flux $q'' = 500\text{ W/m}^2$ ($\partial T / \partial n = 19{,}054.9\text{ K/m}$) | Total heat input $Q = 157.08\text{ W}$; exact bulk rise $\Delta T_b = +10.78\text{ K}$ |
| Turbulence & Numerics | $k\text{-}\omega$ SST ($\text{Pr}_t = 0.85$), low $y^+$ resolved mesh, 2nd-order `linearUpwind` | SIMPLEC steady-state convergence down to residuals $< 10^{-8}$ |

## 3-Grid Mesh Independence & Benchmark Validation ($x/D = 32$)

| Mesh | Cells | Avg $y^+$ | Outlet $T_b$ [K] | $T_b(1.6\text{ m})$ [K] | $T_w(1.6\text{ m})$ [K] | $f_\tau$ | Error vs. Petukhov (`0.02615`) | $\text{Nu}_{\text{CFD}}$ | Error vs. Gnielinski (`51.65`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Coarse** | 4,200 | 1.198 | 310.79 | 308.64 | 327.70 | 0.0242 | -7.64% | 50.00 | -3.19% |
| **Medium** | 9,000 | 0.488 | 310.79 | 308.64 | 326.82 | 0.0253 | -3.07% | 52.40 | +1.44% |
| **Fine** | 16,800 | 0.297 | 310.79 | 308.64 | 326.48 | **0.0259** | **-1.08%** | **53.38** | **+3.35%** |

* **Energy Conservation:** Outlet bulk temperature converged to **310.79 K** across all three grids vs. exact First-Law target **310.78 K** (**0.10% error** in $\Delta T_b$).
* **Grid Independence:** Medium-to-fine refinement shifted friction factor by **2.01%** and Nusselt number by **1.85%**.
* **Momentum Cross-Check:** Fully developed axial pressure gradient ($1.2 \le x \le 1.9\text{ m}$) gave $f_{dp} = 0.0251$ on the fine mesh, closely corroborating wall-shear friction $f_\tau = 0.0259$.

## Key Validation Plots

### 1. Axial Temperature Development & Local Nusselt Decay
![Axial Temperature and Nusselt Validation](images/plot1_axial_temp_and_nusselt.png)

### 2. Three-Grid Mesh Independence Study
![Mesh Independence Study](images/plot2_mesh_independence.png)

### 3. Fully Developed Radial Velocity & Temperature Profiles ($x/D = 32$)
![Developed Radial Profiles](images/plot3_radial_profiles_x1p6.png)

## Flow & Thermal Field Visuals (ParaView)

### Near-Wall Boundary Layer Mesh (True Scale)
![Wall Boundary Layer Mesh](images/01_mesh_wall_zoom.png)

### Velocity Magnitude Contour (Y-Axis Scaled 15x for Clarity)
![Velocity Contour](images/02_velocity_contour.png)

### Static Temperature Contour (Y-Axis Scaled 15x for Clarity)
![Temperature Contour](images/03_temperature_contour.png)

## How to Reproduce

```bash
# 1. Verify analytical benchmarks
python3 scripts/analytical_benchmarks.py

# 2. Generate mesh and run fine_mesh case in OpenFOAM v2406
cd case_fine
blockMesh
checkMesh
buoyantBoussinesqSimpleFoam | tee log.run

# 3. Extract profiles and run Python validation
postProcess -func sampleRadial -latestTime
postProcess -func sampleWall -latestTime

```
