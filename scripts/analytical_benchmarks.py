import math

# 1. Geometry (Pipe)
D = 0.05 # Pipe Diameter [m]
R = D / 2.0 # Pipe radius [m]
L = 2.0 # Pipe length [m] (L/D = 40)

# 2. Fluid properties (Air at 300K)
rho = 1.177 # Density [kg/m^3]
mu = 1.846e-5 # Dynamic viscosity [Pa*s]
nu = mu / rho # Kinematic viscosity [m^2/s]
cp = 1005.0 # Specific heat [J/(kg*K)]
k_f = 0.02624 # Thermal conductivity [W/(m*K)]
Pr = mu * cp / k_f # Prandtl number[-] 

# 3. Flow & Thermal Conditions
Re = 20000.0 # Reynolds Number [-]
U_in = Re * nu / D # Inlet velocity [m/s]
T_in = 300.0 # Inlet Temperature [K]
q_wall = 500.0 # Constant wall heat flux [W/m^2]

# 4. Mass Flow Rate & Energy Balance (First law)
A_cross = math.pi * R**2
m_dot = rho * A_cross * U_in
A_wall = math.pi * D * L
Q_total = q_wall * A_wall
dT_bulk = Q_total / (m_dot * cp)
T_out_expected = T_in + dT_bulk
dT_dn_wall = q_wall / k_f

# 5. Friction Factor (Petukhov) & Wall Shear Stress 
f_petukhov = (0.790 * math.log(Re) - 1.64)**(-2)   # For fully developed turbulent flow in smotth pipe
tau_w = (f_petukhov / 8.0) * rho * U_in**2
tau_w_kin = tau_w / rho
u_tau = math.sqrt(tau_w_kin)
dp_dx = 4.0 * tau_w / D
dp_dev = dp_dx * L

# 6. Heat transfer (Gnielinski Nusselt Number)
Nu_gnielinski = ((f_petukhov / 8.0) * (Re - 1000.0) * Pr) / (1.0 + 12.7 * math.sqrt(f_petukhov / 8.0) * (Pr**(2.0 / 3.0) - 1.0))
h_expected = Nu_gnielinski * k_f / D
dT_wall_bulk = q_wall / h_expected

# 7. Inlet Turbulence Quantities (k and omega)
I = 0.16 * (Re**(-1.0 / 8.0))
k_in = 1.5 * (U_in * I)**2
l_t = 0.07 * D
C_mu = 0.09
omega_in = math.sqrt(k_in) / ((C_mu**0.25) * l_t)

print("=== TURBULENT HEATED PIPE: ANALYTICAL BENCHMARKS ===")
print(f"Kinematic viscosity (nu)      : {nu:.4e} m^2/s")
print(f"Prandtl number (Pr)           : {Pr:.3f}")
print(f"Inlet velocity (U_in)         : {U_in:.4f} m/s")
print(f"Mass flow rate (m_dot)        : {m_dot:.5f} kg/s ({m_dot*1000:.2f} g/s)")
print(f"Total heat input (Q)          : {Q_total:.2f} W")
print(f"Expected outlet T_b           : {T_out_expected:.2f} K (dT = +{dT_bulk:.2f} K)")
print(f"Wall temp gradient (dT/dn)    : {dT_dn_wall:.1f} K/m")
print("----------------------------------------------------")
print(f"Petukhov friction factor (f)  : {f_petukhov:.5f}")
print(f"Wall shear stress (tau_w)     : {tau_w:.4f} Pa")
print(f"Kinematic tau_w/rho (OF mag)  : {tau_w_kin:.4f} m^2/s^2")
print(f"Friction velocity (u_tau)     : {u_tau:.4f} m/s")
print(f"Developed pressure drop (2 m) : {dp_dev:.2f} Pa")
print("----------------------------------------------------")
print(f"Gnielinski Nusselt (Nu)       : {Nu_gnielinski:.2f}")
print(f"Heat transfer coeff (h)       : {h_expected:.2f} W/(m^2*K)")
print(f"Expected (T_wall - T_bulk)    : {dT_wall_bulk:.2f} K")
print("----------------------------------------------------")
print(f"Inlet turbulence intensity    : {I*100:.2f} %")
print(f"Inlet k                       : {k_in:.4f} m^2/s^2")
print(f"Inlet omega                   : {omega_in:.2f} 1/s")
