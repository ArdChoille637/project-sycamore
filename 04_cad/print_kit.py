"""
Printable drop-test kit for the Sycamore airframe morphologies — Project Sycamore, 04_cad.

Turns the morphology sweep's named designs (01_aero/samara_morphology.py) into
print-ready STL parts for hand-dropped scale tests, and predicts what each print
should do so the drop results can be checked against the simulation.

What gets printed (all STL in millimetres, every part checked watertight):
  * blade_<design>.stl  one blade, printed FLAT (flat bottom on the bed, no supports).
                        Planform = the full-size design × SCALE. Section = a thin plate
                        that thins from T_LE at the leading edge to T_TE at the trailing
                        edge, with a rectangular root tab that plugs into the hub.
  * hub_<n>blade.stl    a hub with n tab sockets. The sockets hold the 10° cone and the
                        −2.6° pitch, so the blades themselves print flat. A vertical
                        through-bore takes an M6 (or 1/4") bolt for ballast. Prints
                        upright, no supports.
Blades are interchangeable between hubs (same tab), so the twin/tri/quad rotors
reuse the baseline blade.

Scaling. Planform scales geometrically; plate thickness does NOT (it is set by what a
0.4 mm nozzle prints reliably). By luck that keeps the wing areal density close to
geometric similarity at half scale: full size σ = 2.4 kg/m² × 0.5 = 1.2 kg/m², and the
printed plate is ≈1.4 kg/m² (tab included). The "similar" ballast level adds a payload of
41.25 g × SCALE³ (the full-size prop + core + structure, scaled), so the 1-blade
baseline at half scale should fall at ≈ V_full·√SCALE ≈ 2.1 m/s.

Tiering: printed masses here are ESTIMATES (slicer and filament vary by ±15 %).
Weigh every part and use 04_cad/drop_analysis.py, which re-solves the BEM at the
weighed mass. Hub dimensions, tab and plate thickness are [Indicative] print choices.

Run:  python 04_cad/print_kit.py                 # half scale (R = 15 cm)
      python 04_cad/print_kit.py --scale 0.4     # smaller printer
      python 04_cad/print_kit.py --no-predict    # geometry only (seconds)
Out:  04_cad/print/stl/*.stl, 04_cad/print/3mf/plate*.3mf (Bambu A1 plates),
      04_cad/print/kit.md (parts, masses, predictions),
      04_cad/print/kit.csv, 04_cad/print/render_<design>.png
Needs: numpy, scipy, matplotlib, manifold3d (pip install manifold3d).
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import sys
from dataclasses import replace

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import samara_wireframe as sw            # noqa: E402  (also puts 01_aero on sys.path)
import samara_bem as sb                  # noqa: E402
import samara_mass as sm                 # noqa: E402

OUT = HERE / "print"
G = sb.G

# ── designs: the morphology sweep's named airframes, full size ─────────────
B = sb.SAMARA
_CA = 0.30 / (4.47 / 1.15)               # Sycamore A chord at R = 30 cm (as samara_morphology)
DESIGNS = {
    "baseline": dict(cfg=replace(B, name="baseline"), blade="baseline"),
    "twin":     dict(cfg=replace(B, name="twin (2 blades)", n_blades=2), blade="baseline"),
    "tri":      dict(cfg=replace(B, name="tri (3 blades)", n_blades=3), blade="baseline"),
    "quad":     dict(cfg=replace(B, name="quad (4 blades)", n_blades=4), blade="baseline"),
    "sycamoreA": dict(cfg=replace(B, name="Sycamore A planform", c_root=_CA, c_tip=_CA,
                                  hub_frac=0.12), blade="sycamoreA"),
    "optimum":  dict(cfg=replace(B, name="optimum (superseded)", theta_root_deg=-2.5,
                                 theta_tip_deg=-2.5, c_root=B.c_root * 1.8,
                                 c_tip=B.c_tip * 1.8), blade="optimum"),
}

# full-size payload (prop + core + structure) from the mass model the sweep uses
_MM0 = sm.MassModel(cfg=B)
PAYLOAD_FULL = _MM0.m_prop + _MM0.m_core + _MM0.m_struct          # 41.25 g

# ── [Indicative] print choices, millimetres ───────────────────────────────
RHO_PLA = 1.24e-3        # g/mm³ (PLA). PETG ≈ 1.27e-3, LW-PLA foamed ≈ 0.5–0.8e-3
T_LE, T_TE = 1.6, 0.8    # plate thickness at LE / TE (4 and 2 perimeters of 0.4 mm)
TAB_W, TAB_T = 10.0, 3.0  # root tab width (chordwise) and thickness
TAB_R0 = 7.0             # tab inner end (radius along the blade)
HUB_R = 14.0             # hub outer radius
HUB_Z = (-3.0, 5.5)      # hub bottom / top relative to the rotor plane
PLATE_R0 = 15.0          # where the blade plate starts (1 mm outside the hub)
BORE_R = 3.3             # through-bore for an M6 / 1/4" ballast bolt
CLEAR = 0.15             # socket clearance per side (snug; ream or sand if tight)
# Hub slicer settings the mass estimate assumes (Bambu Studio, A1, 0.4 mm nozzle):
# 2 walls of 0.42 mm, top/bottom shells ≈ 0.8 mm, 15 % gyroid. Blades are solid
# whatever the infill setting: 0.8–1.6 mm is all top/bottom shell.
WALL, INFILL_HUB = 0.84, 0.15
BALLAST_Z = -10.0        # ballast centroid (nuts under the hub) [mm]
BED = (256.0, 256.0)     # Bambu Lab A1 build plate (blades also fit a 220 mm bed)
N_SPAN = 48
EXTRA_LEVELS = (5.0, 10.0)   # ballast steps above the "similar" level [g]


# ── geometry ───────────────────────────────────────────────────────────────
def plate_loop(n=20):
    """Flat-bottomed (s, z) section, chord fraction s (LE=0), z up from the bed."""
    beta = np.linspace(0.0, np.pi, n + 1)
    s = 0.5 * (1.0 - np.cos(beta))
    top = T_TE + (T_LE - T_TE) * (1.0 - s) ** 2
    upper = np.column_stack([s, top])
    lower = np.column_stack([s[::-1], np.zeros_like(s)])
    return np.vstack([upper, lower])


HUB_PITCH = B.theta_root_deg   # every hub is cut at this pitch (−2.6°)


def scaled_cfg(cfg, scale):
    """The aero Config of the printed model: planform × scale, and the pitch the hub
    sockets actually set (the optimum's −2.5° is printed at −2.6°, as all hubs are)."""
    return replace(cfg, R=cfg.R * scale, c_root=cfg.c_root * scale, c_tip=cfg.c_tip * scale,
                   theta_root_deg=HUB_PITCH, theta_tip_deg=HUB_PITCH)


def blade_stations(cfg_s, r0=PLATE_R0):
    """Spanwise stations of the printed plate [mm]: constant root chord from r0
    (default PLATE_R0, just outside the hub) to the aero cutout, then the design's
    linear taper to the tip."""
    R, r_hub = cfg_s.R * 1e3, cfg_s.hub_frac * cfg_s.R * 1e3
    cr, ct = cfg_s.c_root * 1e3, cfg_s.c_tip * 1e3
    r_hub = max(r_hub, r0 + 1.0)
    r = np.r_[np.linspace(r0, r_hub, 4)[:-1], np.linspace(r_hub, R, N_SPAN)]
    c = np.where(r <= r_hub, cr, cr + (ct - cr) * (r - r_hub) / (R - r_hub))
    return r, c


def _mf(VF):
    import manifold3d as m3
    V, F = VF
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(V, np.float32),
                               tri_verts=np.asarray(F, np.uint32)))


def _vf(man):
    mesh = man.to_mesh()
    return np.asarray(mesh.vert_properties[:, :3], float), np.asarray(mesh.tri_verts, np.int64)


def _box(x0, x1, y0, y1, z0, z1):
    import manifold3d as m3
    return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def blade_part(cfg_s):
    """Printable blade in its print frame: span +x, chord y (LE at −¼c), bed at z = 0."""
    r, c = blade_stations(cfg_s)
    plate = _mf(sw.loft(r, c, np.zeros_like(r), loop=plate_loop()))
    tab = _box(TAB_R0, PLATE_R0 + 2.0, -TAB_W / 2, TAB_W / 2, 0.0, TAB_T)
    return plate + tab


def _rot_x(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def _rot_y_cone(b):       # same tilt as samara_wireframe.cone (tips up)
    c, s = np.cos(b), np.sin(b)
    return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])


def _rot_z(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def mount_matrix(k, n, theta_deg, cone_deg):
    """4×3 affine map: blade print frame → assembled rotor frame (mm). The tab's
    mid-thickness sits on the cone line; pitch is about the quarter chord."""
    Rm = _rot_z(2 * np.pi * k / n) @ _rot_y_cone(np.deg2rad(cone_deg)) @ _rot_x(np.deg2rad(theta_deg))
    t = Rm @ np.array([0.0, 0.0, -TAB_T / 2])
    return np.column_stack([Rm, t])


def hub_part(n, theta_deg, cone_deg):
    import manifold3d as m3
    hub = m3.Manifold.cylinder(HUB_Z[1] - HUB_Z[0], HUB_R, HUB_R, 96).translate([0, 0, HUB_Z[0]])
    bore = m3.Manifold.cylinder(40.0, BORE_R, BORE_R, 48).translate([0, 0, -20.0])
    hub = hub - bore
    sock = _box(TAB_R0 - 0.3, HUB_R + 10.0, -TAB_W / 2 - CLEAR, TAB_W / 2 + CLEAR,
                -CLEAR, TAB_T + CLEAR)
    for k in range(n):
        hub = hub - sock.transform(mount_matrix(k, n, theta_deg, cone_deg))
    return hub


def check_hub_geometry(n, theta_deg, cone_deg):
    """Sockets must stay inside the hub wall and must not cut into each other."""
    M = [mount_matrix(k, n, theta_deg, cone_deg) for k in range(n)]
    corners = np.array([[x, y, z, 1.0] for x in (TAB_R0 - 0.3, HUB_R)
                        for y in (-TAB_W / 2 - CLEAR, TAB_W / 2 + CLEAR)
                        for z in (-CLEAR, TAB_T + CLEAR)])
    zs = np.concatenate([(corners @ m.T)[:, 2] for m in M])
    roof, floor = HUB_Z[1] - zs.max(), zs.min() - HUB_Z[0]
    # neighbouring sockets: the inner corners must sit at distinct azimuths
    half = np.arctan2(TAB_W / 2 + CLEAR, TAB_R0 - 0.3)
    clash = n > 1 and (2 * half >= 2 * np.pi / n)
    return dict(roof_mm=roof, floor_mm=floor, sockets_clash=bool(clash),
                ok=bool(roof >= 0.8 and floor >= 0.8 and not clash))


# ── mesh checks and mass ───────────────────────────────────────────────────
def mesh_report(V, F):
    closed = sw.is_closed_manifold(F)
    vol = sw._signed_volume(V, F)
    A = V[F[:, 1]] - V[F[:, 0]]
    Bv = V[F[:, 2]] - V[F[:, 0]]
    area = 0.5 * np.linalg.norm(np.cross(A, Bv), axis=1).sum()
    ext = V.max(0) - V.min(0)
    return dict(watertight=bool(closed and vol > 0), volume_mm3=vol, area_mm2=area,
                extent_mm=ext, min_z=float(V[:, 2].min()))


def est_mass_g(rep, infill=1.0):
    """PLA mass estimate: solid shell of WALL mm plus infill in the core."""
    shell = min(rep["volume_mm3"], rep["area_mm2"] * WALL)
    return RHO_PLA * (shell + infill * (rep["volume_mm3"] - shell))


def fits_bed(ext):
    """Footprint fits BED straight or on the diagonal (blades are long and thin)."""
    L, W = sorted(ext[:2], reverse=True)
    if L <= max(BED) and W <= min(BED):
        return True
    return L <= np.hypot(*BED) - W        # crude diagonal test


def rho_air(temp_c=20.0, elevation_m=200.0, pressure_hpa=None):
    """Dry-air density from temperature and station pressure (or ISA pressure at
    the given elevation)."""
    p = (pressure_hpa * 100.0 if pressure_hpa
         else 101325.0 * (1 - 2.25577e-5 * elevation_m) ** 5.25588)
    return p / (287.05 * (temp_c + 273.15))


# ── predictions (BEM equilibrium + release-from-rest transient) ────────────
class _Mass:
    def __init__(self, m_total, I_spin):
        self.m_total, self._I = m_total, I_spin

    def properties(self):
        return {"I_spin": self._I}


def drop_trajectory(cfg_s, m_kg, I_spin, Om0=0.0, Vz0=0.0, t_max=12.0, eq=None):
    """Release → fall with the 2-DOF transient model (samara_transient: m·dV/dt = mg − T,
    I·dΩ/dt = Q). Returns t [s], fallen height h [m], V_z [m/s], Ω [rad/s]."""
    import samara_transient as st
    Vd, Om = eq if eq is not None else sb.solve(cfg_s, m_kg)
    tr = st.transition(cfg_s, _Mass(m_kg, I_spin), Vz0, max(Om0, 0.02 * Om), eq=(Vd, Om),
                       t_max=t_max, metrics=False)
    t, Vz = tr["t"], tr["Vz"]
    h = np.concatenate([[0.0], np.cumsum(np.diff(t) * 0.5 * (Vz[1:] + Vz[:-1]))])
    return dict(t=t, h=h, Vz=Vz, Om=tr["Om"], Vd=Vd, Om_eq=Om)


def predict(cfg_s, m_kg, I_spin=None, drops=(3.0, 6.0), rho=None):
    """Steady descent rate and RPM for the printed model at mass m_kg. With I_spin,
    also a release from rest (no spin): fall time for each drop height, and the mean
    speed and spin over the last metre of the tallest drop."""
    if rho is not None:
        cfg_s = replace(cfg_s, rho=rho)
    Vd, Om = sb.solve(cfg_s, m_kg)
    out = dict(Vd=Vd, rpm=Om * 60 / (2 * np.pi) if np.isfinite(Om) else np.nan)
    if I_spin and np.isfinite(Vd):
        tr = drop_trajectory(cfg_s, m_kg, I_spin, eq=(Vd, Om))
        for H in drops:
            out[f"t_fall_{H:g}m"] = float(np.interp(H, tr["h"], tr["t"]))
        H = max(drops)
        t1, t0 = np.interp([H, H - 1.0], tr["h"], tr["t"])
        out.update(v_last_m=1.0 / (t1 - t0),
                   spin_frac_bottom=float(np.interp(H, tr["h"], tr["Om"]) / Om))
    return out


def spin_inertia(blade_VF, n, cone_deg, theta_deg, m_blade_g, m_hub_g, m_ballast_g):
    """I_spin [kg m²] about the vertical CG axis of the assembled print (hub and
    ballast on the axis; the hub as a solid cylinder)."""
    Vb, Fb = blade_VF
    I = 0.0
    m_tot = (n * m_blade_g + m_hub_g + m_ballast_g) * 1e-3
    xy_first = np.zeros(2)
    for k in range(n):
        Mk = mount_matrix(k, n, theta_deg, cone_deg)
        V = Vb @ Mk[:, :3].T + Mk[:, 3]
        p = sw.solid_props(V * 1e-3, Fb, 1.0)
        rho = m_blade_g * 1e-3 / p["vol"]
        I += rho * (p["M"][0, 0] + p["M"][1, 1])
        xy_first += m_blade_g * 1e-3 * p["cen"][:2]
    I += 0.5 * m_hub_g * 1e-3 * (HUB_R * 1e-3) ** 2
    r_cg = xy_first / m_tot
    return I - m_tot * float(r_cg @ r_cg), float(np.hypot(*r_cg))


# ── outputs ────────────────────────────────────────────────────────────────
def render(name, parts, path):
    """Shaded perspective view plus a side elevation that shows the cone."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection

    fig = plt.figure(figsize=(11, 4.6))
    ax = fig.add_subplot(1, 2, 1, projection="3d")
    light = np.array([-0.4, -0.5, 0.75]); light /= np.linalg.norm(light)
    allV = []
    for (V, F), col in parts:
        nrm = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
        shade = 0.35 + 0.65 * np.abs(nrm @ light)
        base = np.array(matplotlib.colors.to_rgb(col))
        ax.add_collection3d(Poly3DCollection(V[F], facecolor=np.clip(base[None] * shade[:, None], 0, 1),
                                             edgecolor="none"))
        allV.append(V)
    allV = np.vstack(allV)
    lo, hi = allV.min(0), allV.max(0)
    mid, half = (lo + hi) / 2, (hi - lo)[:2].max() / 2
    ax.set_xlim(mid[0] - half, mid[0] + half); ax.set_ylim(mid[1] - half, mid[1] + half)
    ax.set_zlim(mid[2] - half / 2.5, mid[2] + half / 2.5)
    ax.set_box_aspect((1, 1, 0.4))
    ax.view_init(elev=24, azim=-58)
    ax.set_xlabel("x [mm]"); ax.set_ylabel("y [mm]"); ax.set_zlabel("z [mm]")
    ax.set_title(name, fontsize=10)

    a2 = fig.add_subplot(1, 2, 2)          # side elevation, true scale
    for (V, F), col in parts:
        a2.scatter(V[:, 0], V[:, 2], s=0.3, color=col)
    a2.axhline(0, color="0.6", lw=0.6, ls=":")
    a2.set_aspect("equal"); a2.set_xlabel("x [mm]"); a2.set_ylabel("z [mm]")
    a2.set_title("side view (true scale): blades tilt up by the cone", fontsize=10)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


def build(scale, do_predict=True, do_render=True, out=OUT):
    stl = out / "stl"
    stl.mkdir(parents=True, exist_ok=True)
    rows, blades, hubs, problems = [], {}, {}, []
    cone, theta = B.blade_coning_deg, HUB_PITCH

    for n in sorted({d["cfg"].n_blades for d in DESIGNS.values()}):
        chk = check_hub_geometry(n, theta, cone)
        V, F = _vf(hub_part(n, theta, cone))
        rep = mesh_report(V, F)
        # STL sits on the bed (bottom at z = 0); the model keeps the rotor-plane frame
        sw.write_binary_stl(stl / f"hub_{n}blade.stl", V - [0.0, 0.0, HUB_Z[0]], F,
                            name=f"sycamore hub {n}-blade mm", units=1.0)
        hubs[n] = dict(VF=(V, F), rep=rep, chk=chk, m_est=est_mass_g(rep, INFILL_HUB))
        if not (rep["watertight"] and chk["ok"]):
            problems.append(f"hub_{n}blade: watertight={rep['watertight']} {chk}")

    for key in dict.fromkeys(d["blade"] for d in DESIGNS.values()):
        cfg_s = scaled_cfg(DESIGNS[key]["cfg"], scale)
        V, F = _vf(blade_part(cfg_s))
        rep = mesh_report(V, F)
        sw.write_binary_stl(stl / f"blade_{key}.stl", V, F, name=f"sycamore blade {key} mm",
                            units=1.0)
        r, c = blade_stations(cfg_s)
        blades[key] = dict(VF=(V, F), rep=rep, m_est=est_mass_g(rep, 1.0),
                           plate_area_mm2=float(np.trapezoid(c, r)), fits=fits_bed(rep["extent_mm"]))
        if not rep["watertight"] or abs(rep["min_z"]) > 1e-3:
            problems.append(f"blade_{key}: watertight={rep['watertight']} min_z={rep['min_z']:.3f}")
        if not blades[key]["fits"]:
            problems.append(f"blade_{key}: {rep['extent_mm'][:2].round(0)} mm may not fit a "
                            f"{BED[0]:.0f}×{BED[1]:.0f} bed")

    payload_sim = PAYLOAD_FULL * 1e3 * scale ** 3       # g
    for name, d in DESIGNS.items():
        cfg, n = d["cfg"], d["cfg"].n_blades
        cfg_s = scaled_cfg(cfg, scale)
        bl, hb = blades[d["blade"]], hubs[n]
        m_wing = n * bl["m_est"]
        ballast0 = max(0.0, payload_sim - hb["m_est"])
        levels = [("similar", ballast0)] + [(f"+{e:.0f} g", ballast0 + e) for e in EXTRA_LEVELS]
        for lvl, ballast in levels:
            m_tot = m_wing + hb["m_est"] + ballast
            row = dict(design=name, n_blades=n, scale=scale, R_mm=cfg_s.R * 1e3,
                       c_root_mm=cfg_s.c_root * 1e3, c_tip_mm=cfg_s.c_tip * 1e3,
                       blade_file=f"blade_{d['blade']}.stl", hub_file=f"hub_{n}blade.stl",
                       blade_g=bl["m_est"], hub_g=hb["m_est"], level=lvl, ballast_g=ballast,
                       total_g=m_tot, sigma_kg_m2=bl["m_est"] / bl["plate_area_mm2"] * 1e3)
            if do_predict:
                I, r_cg = spin_inertia(bl["VF"], n, cone, theta, bl["m_est"], hb["m_est"], ballast)
                p = predict(cfg_s, m_tot * 1e-3, I_spin=I if lvl == "similar" else None)
                row.update(Vd=p["Vd"], rpm=p["rpm"],
                           frames_per_rev_240=240 * 60 / p["rpm"] if np.isfinite(p["rpm"]) else np.nan,
                           t_fall_3m=p.get("t_fall_3m", np.nan), t_fall_6m=p.get("t_fall_6m", np.nan),
                           v_last_m=p.get("v_last_m", np.nan),
                           spin_frac_bottom=p.get("spin_frac_bottom", np.nan),
                           orbit_mm=r_cg * 1e3, I_spin=I)
            rows.append(row)
        if do_render:
            parts = [(hb["VF"], "#9a9a9a")]
            Vb, Fb = bl["VF"]
            for k in range(n):
                Mk = mount_matrix(k, n, theta, cone)
                parts.append(((Vb @ Mk[:, :3].T + Mk[:, 3], Fb), "#3f8f63"))
            render(f"{cfg.name} — {scale:g} scale, R = {cfg_s.R*1e3:.0f} mm, 10° cone",
                   parts, out / f"render_{name}.png")
    return rows, blades, hubs, problems


# ── ready-to-slice plates (A1, 256 × 256 mm) ───────────────────────────────
PLATES = {
    # baseline blades for the 1-, 2-, 3- and 4-blade rotors (quad needs a 4th set
    # of hands-on blades: reuse these) + the 1- and 3-blade hubs
    "plate1_baseline_set": dict(blades=["baseline"] * 4, hubs=[1, 3]),
    # the single-blade variants, one spare baseline blade, and the 2- and 4-blade hubs
    "plate2_variants": dict(blades=["sycamoreA", "optimum", "baseline"], hubs=[2, 4]),
}
GAP = 8.0


def plate_layout(blades, hubs, plate_spec, bed=BED):
    """Place parts on the bed (mm): blades stacked along y, hubs in a column at the
    right. Returns [(name, V, F)] in bed coordinates, or raises if they don't fit."""
    placed, y = [], GAP
    x_bl = GAP
    w_bl = 0.0
    for i, key in enumerate(plate_spec["blades"]):
        V, F = blades[key]["VF"]
        lo, hi = V.min(0), V.max(0)
        Vp = V - [lo[0], lo[1], 0.0] + [x_bl, y, 0.0]
        placed.append((f"blade_{key}_{i+1}", Vp, F))
        y += (hi - lo)[1] + GAP
        w_bl = max(w_bl, (hi - lo)[0])
    y_used = y
    x_hub, y = x_bl + w_bl + GAP, GAP
    for n in plate_spec["hubs"]:
        V, F = hubs[n]["VF"]
        V = V - [0.0, 0.0, HUB_Z[0]]                    # bottom on the bed
        lo, hi = V.min(0), V.max(0)
        Vp = V - [lo[0], lo[1], 0.0] + [x_hub, y, 0.0]
        placed.append((f"hub_{n}blade", Vp, F))
        y += (hi - lo)[1] + GAP
    allV = np.vstack([v for _, v, _ in placed])
    ext = allV.max(0)
    if ext[0] > bed[0] - GAP / 2 or ext[1] > bed[1] - GAP / 2 or max(y_used, y) > bed[1]:
        raise ValueError(f"plate does not fit {bed}: extent {ext[:2].round(1)}")
    # centre the whole layout on the bed
    off = (np.array(bed) - (allV.max(0)[:2] + allV.min(0)[:2])) / 2
    return [(nm, V + [off[0], off[1], 0.0], F) for nm, V, F in placed]


def write_3mf(path, objects):
    """Minimal 3MF core package (units mm), one object per part, placed by the build
    transforms. Bambu Studio / PrusaSlicer / Cura open it as a multi-part plate."""
    import zipfile
    from xml.sax.saxutils import escape
    model = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">',
             '<metadata name="Title">Project Sycamore drop-test kit</metadata>',
             '<resources>']
    build = ['<build>']
    for i, (name, V, F) in enumerate(objects, start=1):
        c = np.array([(V[:, 0].min() + V[:, 0].max()) / 2, (V[:, 1].min() + V[:, 1].max()) / 2, 0.0])
        Vl = V - c                                       # mesh about its own centre
        model.append(f'<object id="{i}" type="model" name="{escape(name)}"><mesh><vertices>')
        model += [f'<vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in Vl]
        model.append('</vertices><triangles>')
        model += [f'<triangle v1="{a}" v2="{b}" v3="{d}"/>' for a, b, d in F]
        model.append('</triangles></mesh></object>')
        build.append(f'<item objectid="{i}" transform="1 0 0 0 1 0 0 0 1 '
                     f'{c[0]:.5f} {c[1]:.5f} {c[2]:.5f}"/>')
    model += ['</resources>'] + build + ['</build>', '</model>']
    ctypes = ('<?xml version="1.0" encoding="UTF-8"?>'
              '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
              '</Types>')
    rels = ('<?xml version="1.0" encoding="UTF-8"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Target="/3D/3dmodel.model" Id="rel0" '
            'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ctypes)
        z.writestr("_rels/.rels", rels)
        z.writestr("3D/3dmodel.model", "\n".join(model))


def write_plates(blades, hubs, out=OUT):
    d = out / "3mf"
    d.mkdir(parents=True, exist_ok=True)
    summary = {}
    for name, spec in PLATES.items():
        objs = plate_layout(blades, hubs, spec)
        write_3mf(d / f"{name}.3mf", objs)
        m = sum(blades[k]["m_est"] for k in spec["blades"]) + sum(hubs[n]["m_est"] for n in spec["hubs"])
        summary[name] = dict(parts=[o[0] for o in objs], m_est=m)
    return summary


def write_outputs(rows, blades, hubs, problems, scale, out=OUT, plates=None):
    cols = list(rows[0].keys())
    with open(out / "kit.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in r.items()})

    L = [f"# Drop-test print kit — scale {scale:g} (generated by `04_cad/print_kit.py`)", "",
         "All STL files are in millimetres. Masses are PLA estimates; weigh every part.", "",
         "## Parts", "",
         "| file | watertight | size x × y × z [mm] | est. mass [g] | notes |", "|---|---|---|---|---|"]
    for k, b in blades.items():
        e = b["rep"]["extent_mm"]
        L.append(f"| stl/blade_{k}.stl | {'yes' if b['rep']['watertight'] else 'NO'} | "
                 f"{e[0]:.0f} × {e[1]:.0f} × {e[2]:.1f} | {b['m_est']:.1f} | flat on bed, "
                 f"100 % solid; plate {b['plate_area_mm2']/100:.0f} cm² |")
    for n, h in hubs.items():
        e = h["rep"]["extent_mm"]
        L.append(f"| stl/hub_{n}blade.stl | {'yes' if h['rep']['watertight'] else 'NO'} | "
                 f"{e[0]:.0f} × {e[1]:.0f} × {e[2]:.1f} | {h['m_est']:.1f} | upright, "
                 f"{INFILL_HUB*100:.0f} % infill; socket roof {h['chk']['roof_mm']:.1f} mm |")
    if plates:
        L += ["", "## Ready-to-slice plates (Bambu Lab A1, 256 × 256 mm)", "",
              "| file | parts | est. filament [g] |", "|---|---|---|"]
        for k, v in plates.items():
            L.append(f"| 3mf/{k}.3mf | {', '.join(v['parts'])} | {v['m_est']:.0f} |")
    L += ["", "## What each print should do", "",
          f"\"similar\" ballast makes the hub + ballast weigh the full-size payload × scale³ "
          f"({PAYLOAD_FULL*1e3*scale**3:.1f} g). The +5 g and +10 g levels test how descent "
          "rate grows with mass. V_d and RPM are the steady autorotation values. The drop "
          "columns are the transient model for a release from rest with no spin: fall time "
          "from 3 m and 6 m, mean speed over the last metre of a 6 m drop, and spin at the "
          "bottom of that drop as a share of steady. The model spins up slowly (several "
          "seconds), so a short drop measures the spin-up as much as the steady state; "
          "`drop_analysis.py` compares each drop with the model's own trajectory.", "",
          "| design | blades | level | total [g] | V_d [m/s] | RPM | frames/rev @240 fps | "
          "t 3 m [s] | t 6 m [s] | v last m [m/s] | spin at 6 m |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    f = lambda v, fmt: (fmt.format(v) if np.isfinite(v) else "–")   # noqa: E731
    for r in rows:
        if "Vd" not in r:
            continue
        L.append(f"| {r['design']} | {r['n_blades']} | {r['level']} | {r['total_g']:.1f} | "
                 f"{r['Vd']:.2f} | {r['rpm']:.0f} | {r['frames_per_rev_240']:.1f} | "
                 f"{f(r['t_fall_3m'], '{:.2f}')} | {f(r['t_fall_6m'], '{:.2f}')} | "
                 f"{f(r['v_last_m'], '{:.2f}')} | {f(r['spin_frac_bottom']*100, '{:.0f} %')} |")
    L += ["", "## Checks", ""]
    L += [f"- PROBLEM: {p}" for p in problems] or ["- All parts watertight, blades flat on the "
                                                   "bed, sockets inside the hub wall."]
    (out / "kit.md").write_text("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--scale", type=float, default=0.5)
    ap.add_argument("--no-predict", action="store_true")
    ap.add_argument("--no-render", action="store_true")
    a = ap.parse_args()
    rows, blades, hubs, problems = build(a.scale, not a.no_predict, not a.no_render)
    try:
        plates = write_plates(blades, hubs)
    except ValueError as e:
        plates = None
        problems.append(f"plates: {e} (use the single-part STLs)")
    write_outputs(rows, blades, hubs, problems, a.scale, plates=plates)
    print((OUT / "kit.md").read_text())
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
