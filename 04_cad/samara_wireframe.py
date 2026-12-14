"""
Parametric airframe geometry for the Sycamore samara wing — Project Sycamore, 04_cad.

Geometry-as-code scaffold for the wing + root + hub/pod envelopes. Takes a
`samara_bem.Config` (single source of truth for R, chords, pitch, hub cutout) and
emits watertight triangle meshes for each part, binary STL exports, wireframe and
planform figures, and a mesh-vs-mass-model cross-check.

Scope of this module (Phase: airframe scaffold):
  * blade   — thin plate from r_hub to R, the aero blade (matches samara_mass wing)
  * root    — constant root section from the boss to r_hub (root attachment, assumed)
  * boss    — central cylinder on the spin axis (root attachment, assumed)
  * pod     — nose-prop envelope on the spin axis, z = +z_prop (placeholder envelope)
  * core    — decoupled sensor-core envelope, z = −z_core (placeholder envelope)

Tiering: every number that is not taken from 01_aero/ is an [Indicative] input
(section thickness, material, root/boss/pod/core dimensions) and is declared below.
Nothing here changes the aero or mass solvers.

Run:  ~/sycamore-cad-env/bin/python 04_cad/samara_wireframe.py
"""
from __future__ import annotations

import pathlib
import struct
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "01_aero"))
import samara_bem as sb    # noqa: E402  single source of geometry numbers
import samara_mass as sm   # noqa: E402  validated mass model (cross-check target)

OUT = HERE / "output"

# ── [Indicative] inputs — not in 01_aero/; bench-confirm before relying on them ──
RHO_PRINT = 1240.0        # kg/m³, PLA assumed (LW-PLA would be lower)            [Indicative]
T_LE_FULL = 0.0030        # full section thickness at leading edge [m]           [Indicative]
T_TE_FULL = 0.0010        # full section thickness at trailing edge [m]          [Indicative]
N_SIDE = 24               # points per surface per section                        (mesh res)
N_SPAN = 60               # spanwise stations along the blade                     (mesh res)
BOSS_R, BOSS_H = 0.008, 0.020   # central boss cylinder [m]                       [Indicative]
POD_R, POD_H = 0.012, 0.030     # nose-prop pod envelope [m]                       [Indicative]
CORE_R, CORE_H = 0.015, 0.030   # decoupled sensor-core envelope [m]               [Indicative]
N_CYL = 32                # facets per cylinder
TOL_VOL = 0.005           # mesh volume vs analytic section integral (relative)
TOL_KR2 = 0.01            # radial second-moment agreement with mass model (relative)


# ── thin-plate section ────────────────────────────────────────────────────
def half_thickness(s):
    """Half-thickness of the plate at chord fraction s (LE=0 → TE=1). Thickened LE taper."""
    return 0.5 * (T_TE_FULL + (T_LE_FULL - T_TE_FULL) * (1.0 - s) ** 2)


def section_loop(n_side=N_SIDE):
    """Closed (s, z) loop: upper surface LE→TE, then lower surface TE→LE. No duplicate points."""
    beta = np.linspace(0.0, np.pi, n_side + 1)
    s = 0.5 * (1.0 - np.cos(beta))            # cosine spacing clusters points at the LE
    h = half_thickness(s)
    upper = np.column_stack([s, +h])
    lower = np.column_stack([s[::-1], -h[::-1]])
    return np.vstack([upper, lower])


def station_points(loop, r, c, theta):
    """Place a section at spanwise radius r, chord c, pitch theta (rad).
    Chord runs along Y (rotation direction), thickness along Z (rotor-plane normal),
    span along X. Pitch rotates each section about the spanwise (X) axis, about the
    quarter-chord pitch axis."""
    u = (loop[:, 0] - 0.25) * c
    z = loop[:, 1]
    cth, sth = np.cos(theta), np.sin(theta)
    y = u * cth - z * sth
    zz = u * sth + z * cth
    return np.column_stack([np.full_like(u, r), y, zz])


# ── generic closed-mesh utilities ─────────────────────────────────────────
def _signed_volume(V, F):
    return float(np.einsum("ij,ij->i", V[F[:, 0]], np.cross(V[F[:, 1]], V[F[:, 2]])).sum() / 6.0)


def _orient(V, F):
    """Make triangle winding consistent (BFS over shared edges), then outward (volume > 0)."""
    F = F.copy()
    edge_faces = {}
    for fi, (a, b, c) in enumerate(F):
        for e in ((a, b), (b, c), (c, a)):
            edge_faces.setdefault(frozenset(e), []).append(fi)
    seen = np.zeros(len(F), dtype=bool)
    seen[0] = True
    stack = [0]
    while stack:
        fi = stack.pop()
        a, b, c = F[fi]
        for e in ((a, b), (b, c), (c, a)):
            for fj in edge_faces[frozenset(e)]:
                if seen[fj]:
                    continue
                fa, fb, fc = F[fj]
                same = (e in ((fa, fb), (fb, fc), (fc, fa)))
                if same:                      # neighbour runs the edge the same way → flip it
                    F[fj] = F[fj][::-1]
                seen[fj] = True
                stack.append(fj)
    if _signed_volume(V, F) < 0:
        F = F[:, ::-1].copy()
    return V, F


def is_closed_manifold(F):
    """Every directed edge appears once and its reverse appears once."""
    d = set()
    for a, b, c in F:
        for e in ((a, b), (b, c), (c, a)):
            if e in d:
                return False
            d.add(e)
    return all((b, a) in d for (a, b) in d)


def loft(r, c, th, loop=None):
    """Ruled loft through spanwise stations, with planar caps at both ends."""
    loop = section_loop() if loop is None else loop
    L, M = len(loop), len(r)
    pts = np.vstack([station_points(loop, r[i], c[i], th[i]) for i in range(M)])
    V = [p for p in pts]
    F = []

    def idx(i, j):
        return i * L + (j % L)

    for i in range(M - 1):
        for j in range(L):
            a, a1, b, b1 = idx(i, j), idx(i, j + 1), idx(i + 1, j), idx(i + 1, j + 1)
            F.append((a, a1, b1))
            F.append((a, b1, b))
    for i in (0, M - 1):                        # caps: fan from the section centroid
            cen = len(V)
            V.append(pts[i * L:(i + 1) * L].mean(axis=0))
            for j in range(L):
                F.append((cen, idx(i, j), idx(i, j + 1)))
    return _orient(np.array(V), np.array(F, dtype=np.int64))


def cylinder(radius, z0, z1, n=N_CYL, axis_xy=(0.0, 0.0)):
    """Closed cylinder along Z from z0 to z1, centred on axis_xy."""
    ang = np.linspace(0, 2 * np.pi, n, endpoint=False)
    ring = np.column_stack([axis_xy[0] + radius * np.cos(ang), axis_xy[1] + radius * np.sin(ang)])
    bot = np.column_stack([ring, np.full(n, z0)])
    top = np.column_stack([ring, np.full(n, z1)])
    V = [*bot, *top,
         np.array([axis_xy[0], axis_xy[1], z0]),   # n*2 = bottom centre
         np.array([axis_xy[0], axis_xy[1], z1])]   # n*2+1 = top centre
    F = []
    for j in range(n):
        k = (j + 1) % n
        F.append((j, k, n + k)); F.append((j, n + k, n + j))
        F.append((2 * n, k, j))                    # bottom cap
        F.append((2 * n + 1, n + j, n + k))        # top cap
    return _orient(np.array(V), np.array(F, dtype=np.int64))


def solid_props(V, F, rho):
    """Mass, centroid and second moments M_ij = ∫ρ x_i x_j dV (about the origin), via
    signed tetrahedra (origin, A, B, C). Origin-based: M_xx+M_yy is the polar moment
    about the spin (Z) axis through the origin."""
    A, B, C = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    dv = np.einsum("ij,ij->i", A, np.cross(B, C)) / 6.0
    vol = float(dv.sum())
    cen = ((A + B + C) / 4.0 * dv[:, None]).sum(0) / vol
    S = A + B + C
    M = np.zeros((3, 3))
    for i in range(3):
        for j in range(3):
            M[i, j] = rho * np.sum(dv / 20.0 * (A[:, i] * A[:, j] + B[:, i] * B[:, j]
                                              + C[:, i] * C[:, j] + S[:, i] * S[:, j]))
    return dict(vol=vol, mass=rho * vol, cen=cen, M=M)


# ── assemble the airframe from a samara_bem Config ─────────────────────────
def cone(VF, coning_deg):
    """Tilt a blade solid up by the cone angle β about the hub's chordwise (Y)
    axis through the origin: x' = x·cosβ − z·sinβ, z' = x·sinβ + z·cosβ. Same
    geometry samara_mass uses for the coned wing (station r → (r·cosβ, r·sinβ))."""
    V, F = VF
    b = np.deg2rad(coning_deg)
    x, z = V[:, 0].copy(), V[:, 2].copy()
    V = V.copy()
    V[:, 0] = x * np.cos(b) - z * np.sin(b)
    V[:, 2] = x * np.sin(b) + z * np.cos(b)
    return V, F


def build_airframe(cfg, coning_deg=0.0):
    """Return dict of named (V, F) solids for the given Config (baseline or optimum).
    coning_deg tilts the blade and root up by β about the hub (0 = flat part, as
    printed for a hinged/flexing blade; cfg.blade_coning_deg for a built-in cone)."""
    R, r_hub = cfg.R, cfg.hub_frac * cfg.R
    r = np.linspace(r_hub, R, N_SPAN)
    t = (r - r_hub) / (R - r_hub)
    c = cfg.c_root + (cfg.c_tip - cfg.c_root) * t
    th = np.deg2rad(cfg.theta_root_deg + (cfg.theta_tip_deg - cfg.theta_root_deg) * t)

    # root: constant root section from the boss to the aero cutout (assumed attachment)
    r_root = np.linspace(BOSS_R, r_hub, 4)
    root = loft(r_root, np.full(4, cfg.c_root), np.full(4, np.deg2rad(cfg.theta_root_deg)))

    return dict(
        blade=cone(loft(r, c, th), coning_deg),
        root=cone(root, coning_deg),
        boss=cylinder(BOSS_R, -BOSS_H / 2, BOSS_H / 2),
        pod=cylinder(POD_R, sm.MassModel(cfg).z_prop - POD_H / 2, sm.MassModel(cfg).z_prop + POD_H / 2),
        core=cylinder(CORE_R, -sm.MassModel(cfg).z_core - CORE_H / 2, -sm.MassModel(cfg).z_core + CORE_H / 2),
        _grid=dict(r=r, c=c, th=th, r_hub=r_hub, coning_deg=coning_deg),
    )


# ── exports ───────────────────────────────────────────────────────────────
def write_binary_stl(path, V, F, name="sycamore", units=1000.0):
    """Binary STL. V is multiplied by `units` on write: the meshes here are in metres
    and slicers read STL as millimetres, so the default writes mm. Pass units=1.0
    for a mesh already in mm."""
    V = np.asarray(V, float) * units
    n = len(F)
    with open(path, "wb") as fh:
        header = name.encode()[:80].ljust(80, b" ")
        fh.write(header)
        fh.write(struct.pack("<I", n))
        for a, b, c in F:
            p0, p1, p2 = V[a], V[b], V[c]
            nrm = np.cross(p1 - p0, p2 - p0)
            ln = np.linalg.norm(nrm)
            nrm = nrm / ln if ln > 0 else nrm
            fh.write(struct.pack("<12fH", *nrm, *p0, *p1, *p2, 0))


# ── validation & cross-check against the validated mass model ─────────────
def cross_check(cfg, parts):
    mm = sm.MassModel(cfg)
    blade = parts["blade"]
    V, F = blade
    p = solid_props(V, F, RHO_PRINT)

    # (1) mesh validity: closed, outward, volume = analytic ∫ section-area dr
    closed = is_closed_manifold(F) and p["vol"] > 0
    s_fine = np.linspace(0, 1, 4001)
    area_per_chord = np.trapezoid(2 * half_thickness(s_fine), s_fine)   # ∫ 2h ds
    g = parts["_grid"]
    V_analytic = np.trapezoid(g["c"] * area_per_chord, g["r"])
    vol_err = abs(p["vol"] - V_analytic) / V_analytic

    # (2) mass-model wing: 1-D chord-proportional line, same wing mass fraction
    r_line = g["r"]
    dm_line = mm.m_wing * (g["c"] * np.gradient(r_line)) / np.sum(g["c"] * np.gradient(r_line))
    # normalise both to unit mass so only the spanwise distribution is compared
    kr2_line = np.sum(dm_line * r_line ** 2) / np.sum(dm_line)
    # along-blade coordinate s = x·cosβ + z·sinβ (the line model's r), so a coned
    # blade compares like with like
    b = np.deg2rad(g.get("coning_deg", 0.0)); cb, sbt = np.cos(b), np.sin(b)
    M = p["M"]
    M_ss = cb * cb * M[0, 0] + 2 * cb * sbt * M[0, 2] + sbt * sbt * M[2, 2]
    kr2_mesh = M_ss / p["mass"] if p["mass"] > 0 else np.nan
    kr2_err = abs(kr2_mesh - kr2_line) / kr2_line
    rcg_line = np.sum(dm_line * r_line) / np.sum(dm_line)
    rcg_mesh = p["cen"][0] * cb + p["cen"][2] * sbt
    # coned CG height: mesh centroid z vs line model Σdm·r·sinβ (samara_mass coned wing)
    zcg_line = np.sum(dm_line * r_line * sbt) / np.sum(dm_line)
    zcg_mesh = p["cen"][2]
    # chord-wise second moment — the term the 1-D line model omits by construction
    ky2 = p["M"][1, 1] / p["mass"]

    masses = {k: solid_props(*parts[k], RHO_PRINT)["mass"] for k in ("blade", "root", "boss", "pod", "core")}
    return dict(
        closed=closed, vol_mesh=p["vol"], vol_analytic=V_analytic, vol_err=vol_err,
        m_blade=masses["blade"], m_budget_wing=mm.m_wing,
        r_cg_mesh=rcg_mesh, r_cg_line=rcg_line, z_cg_mesh=zcg_mesh, z_cg_line=zcg_line,
        kr2_mesh=kr2_mesh, kr2_line=kr2_line, kr2_err=kr2_err,
        ky2_chordwise=ky2,
        masses=masses,
        budget=dict(prop=mm.m_prop, core=mm.m_core, struct=mm.m_struct),
        pass_closed=closed,
        pass_vol=vol_err < TOL_VOL,
        pass_kr2=kr2_err < TOL_KR2,
    )


# ── figures ───────────────────────────────────────────────────────────────
def _ring_lines(loop, r, c, th, coning_deg=0.0):
    """Section outline as built: placed at (r, c, θ), then tilted by the cone."""
    P = station_points(loop, r, c, th)
    return cone((P, None), coning_deg)[0]


def make_figures(cfg, parts, tag):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

    g = parts["_grid"]
    loop = section_loop()
    OUT.mkdir(exist_ok=True)

    # 3-D wireframe: section outlines + spanwise rails + hub/pod/core envelopes
    fig = plt.figure(figsize=(9, 7))
    ax = fig.add_subplot(111, projection="3d")
    beta = g.get("coning_deg", 0.0)
    sel = np.linspace(0, len(g["r"]) - 1, 14).astype(int)
    for i in sel:
        P = _ring_lines(loop, g["r"][i], g["c"][i], g["th"][i], beta)
        ax.plot(P[:, 0], P[:, 1], P[:, 2], color="#2b6e4e", lw=0.7)
    for j in (0, len(loop) // 2, len(loop) - 1):     # LE, mid-chord-ish, TE rails
        rails = np.array([_ring_lines(loop, g["r"][i], g["c"][i], g["th"][i], beta)[j]
                          for i in range(len(g["r"]))])
        ax.plot(rails[:, 0], rails[:, 1], rails[:, 2], color="#1d4a33", lw=0.9)
    for name, col in (("boss", "#888"), ("pod", "#c0572b"), ("core", "#3b6fb6")):
        V, F = parts[name]
        ax.scatter(V[:, 0], V[:, 1], V[:, 2], s=1, color=col)
    ax.set_xlabel("span x [m]"); ax.set_ylabel("chord y [m]"); ax.set_zlabel("axial z [m]")
    ax.set_title(f"Sycamore airframe wireframe — {tag} (cone {beta:.0f}°)\n{cfg.name}", fontsize=10)
    ax.set_box_aspect((1, 1, 0.5))
    fig.tight_layout()
    fig.savefig(OUT / f"wireframe3d_{tag}.png", dpi=160)
    plt.close(fig)

    # planform + spanwise distributions
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 5))
    V, F = parts["blade"]
    leading = np.array([V[i * len(loop)] for i in range(len(g["r"]))])
    trailing = np.array([V[i * len(loop) + len(loop) // 2] for i in range(len(g["r"]))])
    a1.fill(np.r_[leading[:, 0], trailing[::-1, 0]], np.r_[leading[:, 1], trailing[::-1, 1]],
            color="#bfe3cf", ec="#2b6e4e")
    a1.add_patch(plt.Circle((0, 0), g["r_hub"], fill=False, ls="--", color="#888"))
    a1.set_aspect("equal"); a1.set_xlabel("x (span) [m]"); a1.set_ylabel("y (chord) [m]")
    a1.set_title("Planform (top view)")
    a2.plot(g["r"], g["c"] * 1e3, color="#2b6e4e", label="chord c(r) [mm]")
    a2b = a2.twinx()
    a2b.plot(g["r"], np.rad2deg(g["th"]), color="#c0572b", ls="--", label="pitch θ(r) [deg]")
    a2.axvline(g["r_hub"], color="#888", ls=":")
    a2.set_xlabel("radius r [m]"); a2.set_ylabel("chord [mm]"); a2b.set_ylabel("pitch [deg]")
    a2.set_title("Chord and pitch schedule")
    fig.tight_layout()
    fig.savefig(OUT / f"planform_{tag}.png", dpi=160)
    plt.close(fig)


# ── main ──────────────────────────────────────────────────────────────────
def main():
    cfg = sb.SAMARA   # baseline (team default); optimum variant is a follow-up
    tag = "baseline"
    parts = build_airframe(cfg)
    cc = cross_check(cfg, parts)

    OUT.mkdir(exist_ok=True)
    stl_dir = OUT / "stl"; stl_dir.mkdir(exist_ok=True)
    for name in ("blade", "root", "boss", "pod", "core"):
        V, F = parts[name]
        write_binary_stl(stl_dir / f"sycamore_{tag}_{name}.stl", V, F, name=f"{tag}-{name}")
    make_figures(cfg, parts, tag)

    print(f"== Sycamore airframe — {cfg.name} ==")
    print(f"closed/outward mesh: blade={cc['closed']}  "
          f"volume mesh={cc['vol_mesh']*1e6:.3f} cm³ vs analytic {cc['vol_analytic']*1e6:.3f} cm³ "
          f"(err {cc['vol_err']*100:.2f}%)  → {'PASS' if cc['pass_vol'] and cc['pass_closed'] else 'FAIL'}")
    print(f"blade mass (PLA {RHO_PRINT:.0f} kg/m³): {cc['m_blade']*1e3:.1f} g  "
          f"vs wing budget {cc['m_budget_wing']*1e3:.2f} g  "
          f"(ratio {cc['m_blade']/cc['m_budget_wing']:.2f})")
    print(f"radial gyration k_r² mesh {cc['kr2_mesh']*1e4:.2f} vs line model {cc['kr2_line']*1e4:.2f} (×1e-4 m²)  "
          f"err {cc['kr2_err']*100:.2f}% → {'PASS' if cc['pass_kr2'] else 'FAIL'}")
    print(f"wing CG radial: mesh {cc['r_cg_mesh']*100:.2f} cm vs line {cc['r_cg_line']*100:.2f} cm")
    print(f"chord-wise gyration ky (omitted by 1-D line model): {np.sqrt(cc['ky2_chordwise'])*100:.2f} cm")
    print("component masses (PLA) vs budget:")
    for k, v in cc["masses"].items():
        extra = {"pod": f"prop budget {cc['budget']['prop']*1e3:.1f} g",
                 "core": f"core budget {cc['budget']['core']*1e3:.1f} g"}.get(k, "")
        print(f"  {k:6s} {v*1e3:7.2f} g   {extra}")
    print(f"STL (mm) → {stl_dir}")

    # built-in cone variant (the "fixed cone" design): the printed part carries β.
    # A hinged / flexing blade prints flat (the baseline STL above) and finds its
    # own β in flight — see 01_aero/samara_coning.py.
    beta = cfg.blade_coning_deg
    tagc = f"cone{beta:.0f}"
    pc = build_airframe(cfg, coning_deg=beta)
    ccc = cross_check(cfg, pc)
    for name in ("blade", "root"):
        V, F = pc[name]
        write_binary_stl(stl_dir / f"sycamore_{tagc}_{name}.stl", V, F, name=f"{tagc}-{name}")
    make_figures(cfg, pc, tagc)
    ok = ccc["pass_closed"] and ccc["pass_vol"] and ccc["pass_kr2"] and \
        abs(ccc["z_cg_mesh"] - ccc["z_cg_line"]) < 0.02 * max(abs(ccc["z_cg_line"]), 1e-9)
    print(f"\n== built-in {beta:.0f}° cone (blade + root STL: sycamore_{tagc}_*.stl) ==")
    print(f"blade CG height mesh {ccc['z_cg_mesh']*100:.2f} cm vs coned line model "
          f"{ccc['z_cg_line']*100:.2f} cm; k_r² err {ccc['kr2_err']*100:.2f}%  → {'PASS' if ok else 'FAIL'}")


if __name__ == "__main__":
    main()
