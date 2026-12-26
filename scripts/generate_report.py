import os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
)
from reportlab.lib.utils import ImageReader

AUTHOR_NAME = "Dhruv"
AFFILIATION = "M.Sc. Chemical & Energy Engineering, OVGU Magdeburg"
REPO_SHORT = "github.com/dhruvr1401/openfoam-turbulent-heated-pipe-validation"

REPO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_DIR = os.path.join(REPO_DIR, "images")
RES_DIR = os.path.join(REPO_DIR, "results")
os.makedirs(RES_DIR, exist_ok=True)
PDF_PATH = os.path.join(RES_DIR, "Turbulent_Heated_Pipe_CFD_Validation_Report.pdf")

NAVY = colors.HexColor("#1B365D")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748B")
LIGHT_BG = colors.HexColor("#F1F5F9")
ACCENT_BG = colors.HexColor("#E8F0FE")
BORDER = colors.HexColor("#CBD5E1")

PAGE_W, PAGE_H = A4
MARGIN = 15 * mm
CONTENT_W = PAGE_W - 2 * MARGIN

styles = getSampleStyleSheet()
s_title = ParagraphStyle("RTitle", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=14.5, leading=18, textColor=colors.white)
s_sub = ParagraphStyle("RSub", parent=styles["Normal"], fontName="Helvetica", fontSize=8.5, leading=11.5, textColor=colors.HexColor("#CBD5E1"))
s_h1 = ParagraphStyle("RH1", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=10.5, leading=13, textColor=NAVY, spaceBefore=6, spaceAfter=3)
s_body = ParagraphStyle("RBody", parent=styles["Normal"], fontName="Helvetica", fontSize=8.5, leading=11.8, textColor=SLATE, spaceAfter=3)
s_bullet = ParagraphStyle("RBullet", parent=s_body, leftIndent=10, firstLineIndent=-7, spaceAfter=2.5)
s_cap = ParagraphStyle("RCap", parent=styles["Normal"], fontName="Helvetica-Oblique", fontSize=7.5, leading=9.5, textColor=MUTED, alignment=1, spaceBefore=2, spaceAfter=4)
s_kpi_val = ParagraphStyle("KPIVal", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=11, leading=13, textColor=NAVY, alignment=1)
s_kpi_lbl = ParagraphStyle("KPILbl", parent=styles["Normal"], fontName="Helvetica", fontSize=7.2, leading=9, textColor=MUTED, alignment=1)
s_tbl_h = ParagraphStyle("TblH", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=7.5, leading=9.5, textColor=colors.white, alignment=1)
s_tbl_c = ParagraphStyle("TblC", parent=styles["Normal"], fontName="Helvetica", fontSize=7.4, leading=9.5, textColor=SLATE, alignment=1)
s_tbl_l = ParagraphStyle("TblL", parent=s_tbl_c, alignment=0)
s_tbl_b = ParagraphStyle("TblB", parent=s_tbl_c, fontName="Helvetica-Bold", textColor=NAVY)


def fit_image(filename, max_w, max_h):
    path = os.path.join(IMG_DIR, filename)
    if not os.path.exists(path):
        print(f"WARNING: Missing image {filename} in {IMG_DIR}")
        return Paragraph(f"<i>[Image missing: {filename}]</i>", s_cap)
    ir = ImageReader(path)
    iw, ih = ir.getSize()
    scale = min(max_w / iw, max_h / ih)
    print(f"Embedded: {filename} ({iw}x{ih}px)")
    return Image(path, width=iw * scale, height=ih * scale)


def draw_header_footer(canvas, doc):
    canvas.saveState()
    page_num = canvas.getPageNumber()
    if page_num > 1:
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.6)
        canvas.line(MARGIN, PAGE_H - 11.5 * mm, PAGE_W - MARGIN, PAGE_H - 11.5 * mm)
        canvas.setFont("Helvetica-Bold", 7.5)
        canvas.setFillColor(NAVY)
        canvas.drawString(MARGIN, PAGE_H - 10 * mm, "Turbulent Heated Pipe CFD Validation (Re = 20,000 | OpenFOAM v2406)")
        canvas.setFont("Helvetica", 7.5)
        canvas.setFillColor(MUTED)
        canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 10 * mm, "k-omega SST | Petukhov & Gnielinski Benchmarks")
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(MARGIN, 11 * mm, PAGE_W - MARGIN, 11 * mm)
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(MUTED)
    canvas.drawString(MARGIN, 7.5 * mm, f"{AUTHOR_NAME} | {AFFILIATION} | {REPO_SHORT}")
    canvas.drawRightString(PAGE_W - MARGIN, 7.5 * mm, f"Page {page_num} of 3")
    canvas.restoreState()


doc = SimpleDocTemplate(
    PDF_PATH,
    pagesize=A4,
    leftMargin=MARGIN,
    rightMargin=MARGIN,
    topMargin=14 * mm,
    bottomMargin=14 * mm,
    title="Turbulent Heated Pipe CFD Validation Report",
    author=AUTHOR_NAME,
)

story = []

# ================= PAGE 1 =================
banner_data = [
    [Paragraph("Turbulent Heated Pipe CFD Validation Report", s_title)],
    [Paragraph("Steady-State Forced Convection (Re = 20,000) | OpenFOAM v2406 (buoyantBoussinesqSimpleFoam) | Python Validation", s_sub)],
    [Paragraph(f"Author: {AUTHOR_NAME} ({AFFILIATION})  |  Repo: {REPO_SHORT}", s_sub)],
]
banner = Table(banner_data, colWidths=[CONTENT_W])
banner.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), NAVY),
    ("LEFTPADDING", (0, 0), (-1, -1), 10),
    ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ("TOPPADDING", (0, 0), (0, 0), 8),
    ("TOPPADDING", (0, 1), (-1, -1), 1),
    ("BOTTOMPADDING", (0, 0), (-1, 1), 1),
    ("BOTTOMPADDING", (0, 2), (0, 2), 8),
]))
story.append(banner)
story.append(Spacer(1, 5))

kpi_data = [
    [
        Paragraph("0.10%", s_kpi_val),
        Paragraph("-1.08%", s_kpi_val),
        Paragraph("+3.35%", s_kpi_val),
        Paragraph("0.30 / 0.69", s_kpi_val),
    ],
    [
        Paragraph("Energy Balance Error<br/>(310.79 vs. 310.78 K)", s_kpi_lbl),
        Paragraph("Friction Factor Error<br/>(0.0259 vs. Petukhov 0.02615)", s_kpi_lbl),
        Paragraph("Nusselt Number Error<br/>(53.38 vs. Gnielinski 51.65)", s_kpi_lbl),
        Paragraph("Fine Mesh Wall y+<br/>(Avg / Max, Viscous Sublayer)", s_kpi_lbl),
    ],
]
kpi_tbl = Table(kpi_data, colWidths=[CONTENT_W / 4.0] * 4)
kpi_tbl.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, -1), LIGHT_BG),
    ("BOX", (0, 0), (-1, -1), 0.6, BORDER),
    ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
    ("TOPPADDING", (0, 0), (-1, 0), 5),
    ("BOTTOMPADDING", (0, 0), (-1, 0), 1),
    ("TOPPADDING", (0, 1), (-1, 1), 1),
    ("BOTTOMPADDING", (0, 1), (-1, 1), 5),
]))
story.append(kpi_tbl)
story.append(Spacer(1, 3))

story.append(Paragraph("1. Executive Summary", s_h1))
story.append(Paragraph(
    "This report validates a steady-state RANS CFD model of turbulent forced convection inside a smooth circular pipe "
    "subjected to uniform wall heat flux (q'' = 500 W/m<super>2</super>, Re = 20,000, air at 300 K). Simulations ran in "
    "OpenFOAM v2406 using buoyantBoussinesqSimpleFoam on a 5-degree axisymmetric wedge with low-y+ boundary-layer meshing "
    "and the k-omega SST turbulence model. A three-grid refinement study (4,200 to 16,800 cells) verified grid independence "
    "within 2.01% on Darcy friction factor and 1.85% on Nusselt number. Automated Python post-processing confirmed First-Law "
    "energy closure within 0.10%, friction factor agreement within -1.08% of Petukhov, and Nusselt agreement within +3.35% of Gnielinski.",
    s_body
))

story.append(Paragraph("2. Physical Domain, Boundary Conditions &amp; Numerical Setup", s_h1))
setup_rows = [
    [Paragraph("Category", s_tbl_h), Paragraph("Specification", s_tbl_h), Paragraph("Engineering Basis", s_tbl_h)],
    [Paragraph("<b>Geometry</b>", s_tbl_l), Paragraph("D = 0.05 m, L = 2.0 m (L/D = 40), 5-deg wedge", s_tbl_l), Paragraph("Guarantees fully developed flow for x/D &gt;= 20 at low CPU cost", s_tbl_l)],
    [Paragraph("<b>Fluid (Air, 300 K)</b>", s_tbl_l), Paragraph("rho = 1.177 kg/m<super>3</super>, nu = 1.5684e-5 m<super>2</super>/s, Pr = 0.707", s_tbl_l), Paragraph("Constant-property pure forced convection (g = 0, beta = 0)", s_tbl_l)],
    [Paragraph("<b>Inlet (x = 0)</b>", s_tbl_l), Paragraph("U = 6.2736 m/s, T = 300 K, k = 0.1271 m<super>2</super>/s<super>2</super>, omega = 185.96 s<super>-1</super>", s_tbl_l), Paragraph("Re = 20,000; mass flow 0.01450 kg/s; turbulence intensity I = 4.64%", s_tbl_l)],
    [Paragraph("<b>Heated Wall</b>", s_tbl_l), Paragraph("No-slip U; fixedGradient T = 19,054.9 K/m (q'' = 500 W/m<super>2</super>)", s_tbl_l), Paragraph("Fourier conduction on wall face (k_f = 0.02624 W/mK); Q = 157.08 W", s_tbl_l)],
    [Paragraph("<b>Outlet (x = 2 m)</b>", s_tbl_l), Paragraph("p_rgh = 0 m<super>2</super>/s<super>2</super>; zeroGradient for U, T, k, omega", s_tbl_l), Paragraph("Allows natural bulk temperature rise to 310.78 K analytical target", s_tbl_l)],
    [Paragraph("<b>Turbulence &amp; Wall</b>", s_tbl_l), Paragraph("k-omega SST (Pr_t = 0.85); low-y+ continuous wall functions", s_tbl_l), Paragraph("Resolves viscous sublayer directly (y+ &lt; 1) with stable core behavior", s_tbl_l)],
    [Paragraph("<b>Numerics</b>", s_tbl_l), Paragraph("SIMPLEC, 2nd-order linearUpwind (U, T), GAMG + PBiCGStab", s_tbl_l), Paragraph("Converged to residuals &lt; 1e-8 across U, p_rgh, T, k, and omega", s_tbl_l)],
]
setup_tbl = Table(setup_rows, colWidths=[30 * mm, 76 * mm, CONTENT_W - 106 * mm])
setup_tbl.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
    ("INNERGRID", (0, 0), (-1, -1), 0.3, BORDER),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 3),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ("LEFTPADDING", (0, 0), (-1, -1), 4),
    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
]))
story.append(setup_tbl)
story.append(Spacer(1, 3))

story.append(Paragraph("3. Structured Boundary-Layer Mesh Strategy", s_h1))
story.append(Paragraph(
    "Structured hexahedral wedge grids were built in blockMesh with radial grading concentrated at the heated wall: "
    "Coarse (140 x 30, grading 0.04, 4,200 cells), Medium (200 x 45, grading 0.02, 9,000 cells), and Fine "
    "(280 x 60, grading 0.015, 16,800 cells). Every mesh passed checkMesh with zero skewness or non-orthogonality errors. "
    "On the Fine grid, all wall cells reside inside the viscous sublayer (avg y+ = 0.297, max y+ = 0.689).",
    s_body
))
story.append(fit_image("01_mesh_wall_zoom.png", CONTENT_W * 0.76, 62 * mm))
story.append(Paragraph("Figure 1: Near-wall structured boundary-layer mesh at the pipe inlet (true aspect ratio, centerline at bottom, heated wall at top).", s_cap))

# ================= PAGE 2 =================
story.append(PageBreak())
story.append(Paragraph("4. Three-Grid Mesh Independence &amp; Analytical Validation (x/D = 32)", s_h1))
story.append(Paragraph(
    "Radial profiles at x = 1.6 m (x/D = 32, inside the fully developed region) and exact wall face distributions "
    "(T_w, p_rgh, wallShearStress) were extracted with OpenFOAM postProcess and analyzed in Python. Mass-weighted bulk "
    "temperature T_b(1.6 m) was integrated numerically across 500 radial points plus exact centerline and wall endpoints.",
    s_body
))

val_rows = [
    [
        Paragraph("Case", s_tbl_h), Paragraph("Cells", s_tbl_h), Paragraph("Avg y+", s_tbl_h),
        Paragraph("Outlet T_b<br/>[K]", s_tbl_h), Paragraph("Total dp<br/>[Pa]", s_tbl_h),
        Paragraph("T_b(1.6m)<br/>[K]", s_tbl_h), Paragraph("T_w(1.6m)<br/>[K]", s_tbl_h),
        Paragraph("f_tau<br/>(vs. Petukhov)", s_tbl_h), Paragraph("f_dp<br/>(dp/dx)", s_tbl_h),
        Paragraph("Nu_CFD<br/>(vs. Gnielinski)", s_tbl_h),
    ],
    [
        Paragraph("<b>Analytical</b>", s_tbl_l), Paragraph("-", s_tbl_c), Paragraph("&lt; 1.0", s_tbl_c),
        Paragraph("310.78", s_tbl_c), Paragraph("24.23*", s_tbl_c),
        Paragraph("308.62", s_tbl_c), Paragraph("327.07", s_tbl_c),
        Paragraph("0.02615", s_tbl_c), Paragraph("0.02615", s_tbl_c), Paragraph("51.65", s_tbl_c),
    ],
    [
        Paragraph("Coarse", s_tbl_l), Paragraph("4,200", s_tbl_c), Paragraph("1.198", s_tbl_c),
        Paragraph("310.79", s_tbl_c), Paragraph("24.70", s_tbl_c),
        Paragraph("308.64", s_tbl_c), Paragraph("327.70", s_tbl_c),
        Paragraph("0.0242 (-7.64%)", s_tbl_c), Paragraph("0.0234", s_tbl_c), Paragraph("50.00 (-3.19%)", s_tbl_c),
    ],
    [
        Paragraph("Medium", s_tbl_l), Paragraph("9,000", s_tbl_c), Paragraph("0.488", s_tbl_c),
        Paragraph("310.79", s_tbl_c), Paragraph("25.73", s_tbl_c),
        Paragraph("308.64", s_tbl_c), Paragraph("326.82", s_tbl_c),
        Paragraph("0.0253 (-3.07%)", s_tbl_c), Paragraph("0.0246", s_tbl_c), Paragraph("52.40 (+1.44%)", s_tbl_c),
    ],
    [
        Paragraph("<b>Fine</b>", s_tbl_b), Paragraph("<b>16,800</b>", s_tbl_b), Paragraph("<b>0.297</b>", s_tbl_b),
        Paragraph("<b>310.79</b>", s_tbl_b), Paragraph("<b>26.22</b>", s_tbl_b),
        Paragraph("<b>308.64</b>", s_tbl_b), Paragraph("<b>326.48</b>", s_tbl_b),
        Paragraph("<b>0.0259 (-1.08%)</b>", s_tbl_b), Paragraph("<b>0.0251</b>", s_tbl_b), Paragraph("<b>53.38 (+3.35%)</b>", s_tbl_b),
    ],
]
cw = [18*mm, 13*mm, 12*mm, 16*mm, 15*mm, 16*mm, 16*mm, 26*mm, 15*mm, CONTENT_W - 147*mm]
val_tbl = Table(val_rows, colWidths=cw)
val_tbl.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
    ("BACKGROUND", (0, 1), (-1, 1), LIGHT_BG),
    ("BACKGROUND", (0, 4), (-1, 4), ACCENT_BG),
    ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
    ("INNERGRID", (0, 0), (-1, -1), 0.3, BORDER),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 3.5),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
    ("LEFTPADDING", (0, 0), (-1, -1), 2),
    ("RIGHTPADDING", (0, 0), (-1, -1), 2),
]))
story.append(val_tbl)
story.append(Paragraph("*24.23 Pa represents fully developed friction loss alone; total CFD pressure drop (26.22 Pa) includes higher entrance-region shear.", s_cap))
story.append(Spacer(1, 3))

story.append(fit_image("plot2_mesh_independence.png", CONTENT_W, 74 * mm))
story.append(Paragraph("Figure 2: Three-grid mesh independence study. Medium-to-Fine shift is 2.01% for Darcy friction factor (f) and 1.85% for Nusselt number (Nu).", s_cap))
story.append(Spacer(1, 4))

story.append(fit_image("plot1_axial_temp_and_nusselt.png", CONTENT_W, 74 * mm))
story.append(Paragraph("Figure 3: Axial wall and bulk temperature development (left) and thermal entry decay of local Nu(x/D) onto the Gnielinski benchmark (right).", s_cap))

# ================= PAGE 3 =================
story.append(PageBreak())
story.append(Paragraph("5. Developed Radial Profiles &amp; 2D Flow/Thermal Field Contours", s_h1))
story.append(Paragraph(
    "At x/D = 32, velocity profiles collapse onto a single turbulent distribution peaking near u/U_in = 1.23 at the centerline, "
    "while thermal profiles show a sharp wall temperature gradient driven by the imposed 500 W/m<super>2</super> flux.",
    s_body
))
story.append(fit_image("plot3_radial_profiles_x1p6.png", CONTENT_W, 66 * mm))
story.append(Paragraph("Figure 4: Fully developed radial velocity (left) and temperature (right) profiles at x = 1.6 m across Coarse, Medium, and Fine grids.", s_cap))
story.append(Spacer(1, 2))

img_u = fit_image("02_velocity_contour.png", (CONTENT_W - 6 * mm) / 2.0, 52 * mm)
img_t = fit_image("03_temperature_contour.png", (CONTENT_W - 6 * mm) / 2.0, 52 * mm)
contour_tbl = Table([
    [img_u, img_t],
    [
        Paragraph("Figure 5: Velocity magnitude U contour (Y scaled 15x).", s_cap),
        Paragraph("Figure 6: Static temperature T contour (Y scaled 15x).", s_cap),
    ],
], colWidths=[CONTENT_W / 2.0, CONTENT_W / 2.0])
contour_tbl.setStyle(TableStyle([
    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("LEFTPADDING", (0, 0), (-1, -1), 2),
    ("RIGHTPADDING", (0, 0), (-1, -1), 2),
    ("TOPPADDING", (0, 0), (-1, -1), 2),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
]))
story.append(contour_tbl)
story.append(Spacer(1, 3))

story.append(Paragraph("6. Engineering Discussion, Error Attribution &amp; Limitations", s_h1))
bullets = [
    "<b>Global Conservation &amp; Momentum Cross-Check:</b> Outlet bulk temperature stabilized at 310.79 K across all three grids against the exact First-Law target of 310.78 K (0.10% error in delta-T). On the Fine mesh, friction factor derived from axial pressure gradient (1.2 &lt;= x &lt;= 1.9 m) reached f_dp = 0.0251, closely corroborating direct wall shear stress (f_tau = 0.0259).",
    "<b>Discretization Error vs. Turbulence Modeling Bias:</b> On the Coarse grid (avg y+ = 1.20), coarse near-wall resolution underpredicted wall shear (-7.64%) and heat transfer (-3.19%). Refining to the Fine grid (avg y+ = 0.30) eliminated discretization error on friction (-1.08% vs. Petukhov) while Nu converged to 53.38 (+3.35% vs. Gnielinski). The Medium mesh appeared closer (+1.44%) due to partial cancellation between grid coarseness and the known 2% to 4% overprediction of pipe Nu by k-omega SST at constant Pr_t = 0.85.",
    "<b>Industrial Validation Verdict:</b> Gnielinski's empirical correlation carries a +/-5% to +/-10% experimental uncertainty band. Converging to -1.08% on friction, +3.35% on Nusselt number, and 0.10% on energy balance with &lt;=2.01% mesh sensitivity fully validates the workflow.",
    "<b>Modeling Scope &amp; Future Extensions:</b> Constant thermophysical properties at 300 K remain accurate across a 10.78 K bulk rise, and setting g = 0, beta = 0 isolated forced convection on a 5-degree axisymmetric wedge. Higher heat loads or vertical mixed-convection cases would extend naturally to a full 3D pipe with temperature-dependent properties in buoyantSimpleFoam or rhoSimpleFoam.",
]
for b in bullets:
    story.append(Paragraph(f"&bull; {b}", s_bullet))

doc.build(story, onFirstPage=draw_header_footer, onLaterPages=draw_header_footer)
print("Successfully compiled 3-page PDF:", PDF_PATH)
