"""
Giant samaras — Project Samara, 04_cad.

Two things for the sycamore samara (species_kit.SPECIES["acer_pseudoplatanus"]) far
above the drop-test scale:

1. 15x split print (PETG, Bambu Lab A1). The species_kit wing at k = 15 (670 mm long),
   with the membrane, veins and edge rim thickened for that size, cut spanwise into
   pieces that fit the 256 mm bed. Each joint gets carbon pins through the spine and a
   glue-on splice strip under the flat bottom. Out: giant/x15/ (STL per piece, one 3MF
   per plate, render).

2. 50x and 100x skeletons for a fabric-covered span. At those sizes a solid printed
   wing would weigh tens of kilograms and take hundreds of plates, so the wing becomes a
   frame: a tapered tube spar inside a printed golden-section spine fairing (the same
   section species_kit gives the leading edge), vein ribs as rods following
   species_kit's vein network (Y-forks become printed node fittings), an edge rod or
   cord along the ragged trailing edge, a printed nut hub, and fabric over the whole
   planform. Out: giant/skeleton_<k>x.png and the generated giant/SKELETON.md with
   lengths, counts, areas and rough weights.

Run:  python 04_cad/giant_kit.py               # both
      python 04_cad/giant_kit.py --skip-print  # skeletons only (fast)
Needs: numpy, scipy, matplotlib, manifold3d.
"""
from __future__ import annotations

import argparse
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import species_kit as sk                 # noqa: E402
sk.LATTICE = None    # the 15x split keeps the solid spine: its pins and splice strips run
                     # through the spine, and its cells would need their own design
import print_kit as pk                   # noqa: E402
import samara_wireframe as sw            # noqa: E402

OUT = HERE / "giant"
KEY = "acer_pseudoplatanus"
PHI = sk.PHI
RHO_PETG = 1.27e-3            # g/mm³

# ── 15x print settings (0.4 mm nozzle, 0.2 mm layers) ──────────────────────
K15 = 15.0
K_REF = 5.25                  # the species_kit sycamore print the vein sizes were tuned on
MEM15 = 1.2                   # membrane: 6 layers at 0.2 mm (0.44 mm would tear at 670 mm)
GAP = 6.0                     # bed margin
# Sized for flight (2026-12-18, flight_x15): the crest pin alone carries the seam's
# bending at LOAD_FACTOR, the splice strip carries it again as the tension flange.
PIN_D, PIN_HOLE, PIN_LEN = 4.0, 4.25, 60.0   # crest pin: carbon rod Ø4 mm, 30 mm each side
PIN2_D, PIN2_HOLE, PIN2_LEN = 3.0, 3.25, 30.0  # second (anti-twist) pin toward the trailing edge
PIN_WALL = 1.6                # minimum PETG around a pin hole
SPLICE_W, SPLICE_T = 18.0, 0.8   # glue-on strip under each seam (4 layers)
LOAD_FACTOR = 3.0             # flight loads = LOAD_FACTOR × steady autorotation
SKIN = 0.8                    # top / bottom solid skin of the infilled spine [mm]
INFILL = 0.15
PETG_YIELD, PETG_BEARING, GLUE_SHEAR = 45.0, 20.0, 3.0   # MPa: in-layer yield; allowable
#   bearing of a pin on printed PETG; allowable lap shear of CA / epoxy on PETG (all rough)


def set_print_scale(k):
    """species_kit's print constants for a k-times sycamore (veins scale with k)."""
    s = k / K_REF
    sk.T_MEM = MEM15
    sk.VEIN_GEN = [(1.3 * s, 0.40 * s), (1.05 * s, 0.32 * s), (0.9 * s, 0.24 * s)]
    sk.RIM = (1.2 * s, 0.20 * s)
    sk.DX_FIELD = 0.5
    sk.MESH_TOL = 0.05


def _rot_y_cyl(r, h, n=28):
    import manifold3d as m3
    return m3.Manifold.cylinder(h, r, r, n).rotate([0, 90, 0])     # along +x from x = 0


def build_x15(out=OUT / "x15"):
    import manifold3d as m3
    set_print_scale(K15)
    sp = sk.SPECIES[KEY]
    c_max = sk.calibrate(sp)
    part, info = sk.samara_part(sp, c_max, K15)
    X0, Y0, dx, Z = info["field"]
    V, F = pk._vf(part)
    lo, hi = V.min(0), V.max(0)
    usable = pk.BED[0] - 2 * GAP
    if hi[1] - lo[1] > usable:
        raise ValueError(f"15x is {hi[1] - lo[1]:.0f} mm wide, the bed takes {usable:.0f}")
    # pieces that carry a splice strip beside them must leave room for it on the bed
    with_strip = usable - SPLICE_W - 3.0
    n = int(np.ceil((hi[0] - lo[0] - usable) / with_strip)) + 1
    cuts = lo[0] + with_strip * np.arange(1, n)

    # pins: holes along the span through each cut, in the spine where it is thick enough
    x, yl, yt, c = (v * K15 for v in sk.edges(sp, c_max))
    gy = Y0 + dx * np.arange(Z.shape[1])
    holes, pins = [], []
    for xc in cuts:
        col = Z[int(round((xc - X0) / dx))]
        m = (gy <= np.interp(xc, x, yl)) & (gy >= np.interp(xc, x, yt))
        here = []
        # crest pin: the straight hole with the most spine over its whole length
        ia, ib = (int(round((xc + s * (PIN_LEN / 2 + 0.5) - X0) / dx)) for s in (-1, 1))
        cover = np.where(m, Z[ia:ib + 1].min(axis=0), 0.0)      # thinnest spine along the hole
        j = int(np.argmax(cover))
        if cover[j] >= PIN_HOLE + 2 * PIN_WALL:
            here.append((float(gy[j]), float(cover[j] / 2), PIN_D, PIN_HOLE, PIN_LEN, float(cover[j])))
            # second, shorter pin toward the trailing edge: stops the pieces twisting
            ia, ib = (int(round((xc + s * (PIN2_LEN / 2 + 0.5) - X0) / dx)) for s in (-1, 1))
            cov2 = np.where(m & (gy < gy[j] - 3 * PIN_HOLE), Z[ia:ib + 1].min(axis=0), 0.0)
            ok2 = np.flatnonzero(cov2 >= PIN2_HOLE + 2 * PIN_WALL)
            if ok2.size:
                j2 = ok2[0]                                     # the farthest back that fits
                here.append((float(gy[j2]), float(cov2[j2] / 2), PIN2_D, PIN2_HOLE, PIN2_LEN,
                             float(cov2[j2])))
        for y, zc, _, dh, ln, _ in here:
            holes.append(_rot_y_cyl(dh / 2, ln + 1).translate([xc - ln / 2 - 0.5, y, zc]))
        pins.append(here)
    for h in holes:
        part = part - h

    # pieces and splice strips
    xs = sk.outline_xs(sp, c_max, K15)
    edges_x = np.r_[lo[0] - 1, cuts, hi[0] + 1]
    pieces, strips = [], []
    for i in range(n):
        pieces.append(part ^ pk._box(edges_x[i], edges_x[i + 1], -1e3, 1e3, -1, 1e3))
    for xc in cuts:
        band = xs ^ sk._xs(np.array([[xc - SPLICE_W / 2, -1e3], [xc + SPLICE_W / 2, -1e3],
                                     [xc + SPLICE_W / 2, 1e3], [xc - SPLICE_W / 2, 1e3]]))
        strips.append(band.extrude(SPLICE_T))

    out.mkdir(parents=True, exist_ok=True)
    rows, plates = [], []
    for i, p in enumerate(pieces):
        Vp, Fp = pk._vf(p)
        rep = pk.mesh_report(Vp, Fp)
        name = f"piece{i + 1}"
        sw.write_binary_stl(out / f"{name}.stl", Vp, Fp, name=f"samara x15 {name} mm", units=1.0)
        objs = [(name, Vp, Fp)]
        if i < len(strips):                                     # the strip for the seam after it
            Vs, Fs = pk._vf(strips[i])
            sw.write_binary_stl(out / f"splice{i + 1}.stl", Vs, Fs, name="splice strip", units=1.0)
            objs.append((f"splice{i + 1}", Vs, Fs))
        plates.append(objs)
        rows.append(dict(name=name, ext=rep["extent_mm"], watertight=rep["watertight"],
                         vol=rep["volume_mm3"], area=rep["area_mm2"]))
    # mass: solid minus the infilled core (species_kit.part_props), PETG
    props = sk.part_props(part, info)
    mass = props["mass"] * RHO_PETG / sk.RHO_PLA
    for i, objs in enumerate(plates):
        placed = _place(objs)
        pk.write_3mf(out / f"plate{i + 1}.3mf", placed)
    _render_x15(sp, c_max, info, cuts, pins, out / "render_x15.png")
    flight = flight_x15(sp, c_max, info, mass, props["cen"][0] , cuts, pins)
    return dict(n=n, cuts=cuts, pins=pins, rows=rows, mass=mass, L=hi[0] - lo[0],
                W=hi[1] - lo[1], H=hi[2], pocket=info["pocket_mm3"], flight=flight)


def flight_x15(sp, c_max, info, m_print, x_print, cuts, pins):
    """Flight loads on the 15x print and what the spine and each seam can take.

    Ballast: enough in the nut to put the CG where the natural seed has it (sp.x_cg);
    that comes out lighter than the Froude-similar mass, so the descent is slower than
    similar. Steady state: V and spin from the natural seed by Froude scaling, corrected
    for the mass ratio (V, Ω ∝ √m). Lift: equal to the weight, spread ∝ chord × r²
    outboard of the spin axis (the CG). Seam loads at LOAD_FACTOR × steady (gusts, the
    wobble of the transition); no relief from coning is counted (conservative).
    Section: the spine as sliced (SKIN top and bottom, INFILL between, infill ignored)."""
    X0, Y0, dx, Z = info["field"]
    L = sp.L * K15
    x_nut = info["nut_c"][0]
    x_cg = sp.x_cg * L
    ballast = max(m_print * (x_print - x_cg) / (x_cg - x_nut), 0.0)
    m = m_print + ballast
    m_sim = sp.mass * 1e-3 * K15 ** 3
    f = np.sqrt(m / m_sim)
    V, Om = sp.Vd * np.sqrt(K15) * f, sp.rpm / np.sqrt(K15) * f * 2 * np.pi / 60
    inside = sk._inside_grid(sk.outline_xs(sp, c_max, K15), X0, Y0, dx, Z.shape)
    gx = X0 + dx * np.arange(Z.shape[0])
    Zi = np.where(inside, Z, 0.0)
    mu = np.where(Zi > 2 * SKIN, 2 * SKIN + INFILL * (Zi - 2 * SKIN), Zi).sum(1) * dx * RHO_PETG
    chord = inside.sum(1) * dx
    lift = chord * np.clip(gx - x_cg, 0, None) ** 2
    lift = lift / (lift.sum() * dx) * m * 1e-3 * 9.81              # N per mm of span
    seams = []
    for xc, ps in zip(cuts, pins):
        ob = gx >= xc
        T = Om ** 2 * (mu[ob] * 1e-3 * (gx[ob] - x_cg) * 1e-3).sum() * dx      # N, steady
        Mb = (lift[ob] * (gx[ob] - xc)).sum() * dx * LOAD_FACTOR                # N·mm
        Sh = lift[ob].sum() * dx * LOAD_FACTOR
        col = Zi[int(round((xc - X0) / dx))]
        zs = np.linspace(0, col.max(), 400)
        dz = zs[1] - zs[0]
        mat = (zs[None, :] <= col[:, None]) & ((zs[None, :] < SKIN) | (zs[None, :] > col[:, None] - SKIN))
        A = mat.sum() * dx * dz
        zb = (mat * zs[None, :]).sum() * dx * dz / A
        I = (mat * (zs[None, :] - zb) ** 2).sum() * dx * dz
        s_top = Mb * (col.max() - zb) / I                  # compression in the crest skin
        w = float((col > 0).sum() * dx)                    # seam length = chord there
        F_strip = Mb / max(col.max() - SKIN / 2, 1.0)      # strip as the tension flange
        s_strip = F_strip / (w * SPLICE_T)
        s_glue = F_strip / (w * SPLICE_W / 2)
        M_pin = 0.0
        if ps:                                             # crest pin, bearing on PETG
            _, _, d, _, ln, _ = ps[0]
            M_pin = PETG_BEARING * d * (ln / 2) ** 2 / 6
        seams.append(dict(x=float(xc), T=T, M=Mb / 1e3, shear=Sh, crest=float(col.max()),
                          s_top=s_top, sf_spine=PETG_YIELD / s_top, s_strip=s_strip,
                          sf_strip=PETG_YIELD / s_strip, s_glue=s_glue, sf_glue=GLUE_SHEAR / s_glue,
                          M_pin=M_pin / 1e3, sf_pin=M_pin / Mb if Mb else np.inf))
    return dict(ballast=ballast, m=m, m_sim=m_sim, x_cg=x_cg, V=V, rpm=Om * 60 / (2 * np.pi),
                tip=Om * (L - x_cg) * 1e-3, energy=0.5 * m * 1e-3 * V ** 2, seams=seams,
                drop_m=15.0 * K15 / 5.0)


def _place(objs):
    """Piece at the bed's lower left, its splice strip (long in y, like the seam) to its right."""
    name, V, F = objs[0]
    V = V - [V[:, 0].min() - GAP, V[:, 1].min() - GAP, 0.0]
    out = [(name, V, F)]
    xr = V[:, 0].max()
    for nm, Vs, Fs in objs[1:]:
        Vs = Vs - [Vs[:, 0].min() - xr - 3.0, Vs[:, 1].min() - GAP, 0.0]
        if Vs[:, 0].max() > pk.BED[0] - 1 or Vs[:, 1].max() > pk.BED[1] - 1:
            # no room beside it: lay it across the free corner instead
            Vs = Vs - [Vs[:, 0].min() - GAP, Vs[:, 1].min() - (V[:, 1].max() + 3.0), 0.0]
        out.append((nm, Vs, Fs))
        xr = Vs[:, 0].max()
    allV = np.vstack([v for _, v, _ in out])
    if allV[:, 0].max() > pk.BED[0] or allV[:, 1].max() > pk.BED[1]:
        raise ValueError(f"plate {name} does not fit: {allV.max(0)[:2].round(0)}")
    return out


def _render_x15(sp, c_max, info, cuts, pins, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    X0, Y0, dx, Z = info["field"]
    fig, ax = plt.subplots(figsize=(14, 6.2))
    tmp = path.with_name("_wing.png")
    sk.render_detail(sp, c_max, K15, info, tmp)
    img = plt.imread(tmp); tmp.unlink()
    ax.imshow(img); ax.axis("off")
    ax.set_title(f"Sycamore samara at 15x (PETG): {len(cuts) + 1} pieces, cuts at "
                 + ", ".join(f"{c:.0f}" for c in cuts) + " mm from the nut end; "
                 + f"{sum(map(len, pins))} Ø{PIN_D:g} mm carbon pins in the spine", fontsize=10)
    fig.tight_layout(); fig.savefig(path, dpi=110); plt.close(fig)
    # overlay the cuts on a plain plan view as well
    fig, ax = plt.subplots(figsize=(14, 5.4))
    gx = X0 + dx * np.arange(Z.shape[0]); gy = Y0 + dx * np.arange(Z.shape[1])
    xs = sk.outline_xs(sp, c_max, K15)
    for poly in xs.to_polygons():
        P = np.asarray(poly); ax.fill(P[:, 0], P[:, 1], color="#e8c98f")
    cs = ax.contour(gx, gy, Z.T, levels=[1.5, 3, 6, 10, 14], colors="#8a5a24", linewidths=0.6)
    ax.clabel(cs, fmt="%g mm", fontsize=6)
    for xc, ps in zip(cuts, pins):
        ax.axvline(xc, color="k", lw=1.2, ls="--")
        ax.axvspan(xc - SPLICE_W / 2, xc + SPLICE_W / 2, color="#4a7bb7", alpha=0.18)
        for y, _, d, _, ln, _ in ps:
            ax.plot([xc - ln / 2, xc + ln / 2], [y, y], color="#b22", lw=0.8 * d)
    ax.set_aspect("equal"); ax.set_xlabel("x [mm]"); ax.set_ylabel("y [mm]")
    ax.set_title("Cuts (dashed), splice strips under each seam (blue), pins (red), "
                 "spine thickness contours", fontsize=9)
    fig.tight_layout(); fig.savefig(path.with_name("cuts_x15.png"), dpi=110); plt.close(fig)


# ── 50x / 100x skeletons ───────────────────────────────────────────────────
# Rough material numbers (approximate catalogue values; check the parts you buy):
RHO_CF = 1.55e-3              # g/mm³, pultruded / roll-wrapped carbon
FABRIC_GSM = {"ripstop nylon, PU or silicone coated": 40.0,
              "polyester heat-shrink aircraft fabric": 100.0}
SKELETON = {   # per scale: spar wall, rib rod diameters by generation, edge rod, fairing/hub wall
    50.0: dict(spar_wall=1.5, rib_d=(6.0, 4.0, 3.0), rim_d=3.0, shell=1.6,
               pitch=120.0, ring=(8.0, 3.0)),
    100.0: dict(spar_wall=2.5, rib_d=(10.0, 6.0, 4.0), rim_d=5.0, shell=2.4,
                pitch=200.0, ring=(12.0, 4.0)),
}
SPAR_FRAC = 1 / PHI           # spar tube Ø = spine crest thickness / φ (fairing wraps it)


def _polyline_len(P):
    return float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())


def skeleton(k):
    """Lengths, counts, areas and weights for a k-times fabric-span sycamore."""
    sp = sk.SPECIES[KEY]
    c_max = sk.calibrate(sp)
    cfg = SKELETON[k]
    x, yl, yt, c = (v * k for v in sk.edges(sp, c_max))
    x0w, Lk = sp.wing_x0 * sp.L * k, sp.L * k
    xi = np.clip((x - x0w) / (Lk - x0w), 0, 1)
    T = sk.spine_t(sp, xi, k) / sk.SPINE_SCALE * 1.0
    wb = np.maximum(c / PHI ** 3, 1.2)
    crest = np.column_stack([x, yl - wb / PHI])
    crest = crest[x <= 0.95 * Lk]                 # the edge rod closes the tip
    spar_d = (T * SPAR_FRAC)[x <= 0.95 * Lk]
    spar_L = _polyline_len(crest)
    spar_g = float(np.sum(np.pi * spar_d[:-1] * cfg["spar_wall"] * RHO_CF
                          * np.linalg.norm(np.diff(crest, axis=0), axis=1)))
    # spine shape: printed golden-section formers (rings) threaded on the spar at a fixed
    # pitch, wrapped in the fabric. Each former spans the bulb, from the leading edge to
    # where the section has thinned to crest/φ² (u = 1/φ + 1 bulb widths); behind that the
    # slope is fabric over the rib roots.
    seg = 236.0
    st = np.arange(cfg["pitch"] / 2, spar_L, cfg["pitch"])
    xs_f = np.interp(st, np.r_[0, np.cumsum(np.linalg.norm(np.diff(crest, axis=0), axis=1))], crest[:, 0])
    f_chord = np.interp(xs_f, x, wb) * (1 / PHI + 1)
    f_T = np.interp(xs_f, x, T)
    f_perim = 2 * f_chord + 2 * f_T
    fair_g = float(np.sum(f_perim * cfg["ring"][0] * cfg["ring"][1])) * RHO_PETG
    fair_parts = int(np.sum(np.ceil(f_chord / seg)))
    n_formers = len(st)
    # ribs from species_kit's vein network
    ribs = {0: [], 1: [], 2: []}
    from matplotlib.path import Path
    outline = Path(np.asarray(max(sk.outline_xs(sp, c_max, k).to_polygons(), key=len)))
    for xiv, s, gen, side in sk.vein_network(sp):
        keep = xiv < 0.97
        if keep.sum() < 2:
            continue
        xv = x0w + xiv[keep] * (Lk - x0w)
        cv = np.interp(xv, x, c)
        yv = np.interp(xv, x, yl) - s[keep] * cv
        P = np.column_stack([xv, yv])
        if gen == 0:                              # a primary leaves the spar, blending in
            dy = np.interp(xv[0], crest[:, 0], crest[:, 1]) - yv[0]
            w = np.clip(1 - np.arange(len(P)) / (0.35 * len(P)), 0, 1) ** 2
            P = np.column_stack([xv, yv + dy * w])
        P = P[outline.contains_points(P) | (np.arange(len(P)) == 0)]   # stop at the edge
        if len(P) >= 2:
            ribs[gen].append(P)
    forks = (len(ribs[1]) + len(ribs[2])) // 2      # one Y-fitting per fork
    rib_len = {g: sum(map(_polyline_len, v)) for g, v in ribs.items()}
    rib_g = sum(rib_len[g] * np.pi * cfg["rib_d"][g] ** 2 / 4 * RHO_CF for g in ribs)
    n_rods = {g: len(v) for g, v in ribs.items()}
    # trailing edge (free edge) rod / cord, nut end to tip
    tip = x >= 0.95 * Lk                          # the rod also rounds the tip to the spar end
    te = np.vstack([np.column_stack([x, yt]), np.column_stack([x[tip], yl[tip]])[::-1]])
    rim_L = _polyline_len(te)
    rim_g = rim_L * np.pi * cfg["rim_d"] ** 2 / 4 * RHO_CF
    # fabric: the planform, both faces of the spine region wrapped; +15 % for hems and seams
    xs = sk.outline_xs(sp, c_max, k)
    plan = xs.area()
    fabric_m2 = plan * 1.15 * 1e-6
    fabric_g = {n: g * fabric_m2 for n, g in FABRIC_GSM.items()}
    # nut hub: printed dome shell (same size as the species nut), tiled on the A1
    a, b = 0.5 * sp.nut_len * sp.L * k, 0.5 * sp.nut_wid * sp.L * k
    h = sp.nut_t * sp.L * k
    p_ = 1.6075                                            # Knud Thomsen ellipsoid area
    ell = 4 * np.pi * (((a * b) ** p_ + (a * h) ** p_ + (b * h) ** p_) / 3) ** (1 / p_)
    hub_area = ell / 2 + np.pi * a * b                     # dome + flat base
    hub_g = hub_area * cfg["shell"] * RHO_PETG
    hub_plates = int(np.ceil(2 * a / seg) * np.ceil(2 * b / seg) * np.ceil(h / 250.0))
    node_parts = n_rods[0] + forks                          # rib sockets on the spar + Y-fittings
    total = {n: spar_g + fair_g + rib_g + rim_g + hub_g + fg for n, fg in fabric_g.items()}
    return dict(k=k, sp=sp, c_max=c_max, L=Lk, W=float(yl.max() - yt.min()),
                plan_m2=plan * 1e-6, spar_L=spar_L, spar_d=(float(spar_d[0]), float(spar_d.min())),
                spar_g=spar_g, fair_parts=fair_parts, fair_g=fair_g, n_formers=n_formers, T=(float(T[0]), float(T.min())),
                ribs=ribs, rib_len=rib_len, n_rods=n_rods, rib_g=rib_g, forks=forks,
                rim_L=rim_L, rim_g=rim_g, fabric_m2=fabric_m2, fabric_g=fabric_g,
                hub=(2 * a, 2 * b, h), hub_g=hub_g, hub_plates=hub_plates, node_parts=node_parts,
                crest=crest, te=te, total=total, cfg=cfg,
                printed_parts=fair_parts + hub_plates + node_parts)


def render_skeleton(S, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sp, k = S["sp"], S["k"]
    fig, ax = plt.subplots(figsize=(15, 6))
    xs = sk.outline_xs(sp, S["c_max"], k)
    for poly in xs.to_polygons():
        P = np.asarray(poly) / 1000
        ax.fill(P[:, 0], P[:, 1], color="#cfe0f0", alpha=0.7, lw=0, label="fabric")
    a, b, _ = S["hub"]
    nc = sk._nut_centre(sp) * k / 1000
    th = np.linspace(0, 2 * np.pi, 200)
    ax.fill(nc[0] + a / 2000 * np.cos(th), nc[1] + b / 2000 * np.sin(th), color="#b98a4a",
            label="printed nut hub")
    cr = S["crest"] / 1000
    ax.plot(cr[:, 0], cr[:, 1], color="#5a3a12", lw=5, solid_capstyle="round",
            label=f"spar Ø{S['spar_d'][0]:.0f}→{S['spar_d'][1]:.0f} mm in golden-section formers")
    cols = ["#7a4a12", "#b9772a", "#d9a441"]
    for g, polys in S["ribs"].items():
        for i, P in enumerate(polys):
            ax.plot(P[:, 0] / 1000, P[:, 1] / 1000, color=cols[g], lw=2.2 - 0.6 * g,
                    label=f"rib rods Ø{S['cfg']['rib_d'][g]:g} mm (gen {g})" if i == 0 else None)
            if g > 0:
                ax.plot(*P[0] / 1000, "o", color="#333", ms=3)
    te = S["te"] / 1000
    ax.plot(te[:, 0], te[:, 1], color="#355f8a", lw=1.5, label=f"edge rod Ø{S['cfg']['rim_d']:g} mm")
    ax.plot([], [], "o", color="#333", ms=3, label="printed Y-fittings")
    ax.set_aspect("equal"); ax.set_xlabel("m"); ax.set_ylabel("m")
    ax.legend(fontsize=7, loc="lower right", ncol=2)
    ax.set_title(f"Sycamore samara at {k:g}x: fabric-span skeleton, {S['L'] / 1000:.2f} m long, "
                 f"{S['plan_m2']:.2f} m² of wing", fontsize=10)
    fig.tight_layout(); fig.savefig(path, dpi=120); plt.close(fig)


def write_md(x15, skels, out=OUT):
    L = ["# Giant samaras (generated by `04_cad/giant_kit.py`)", "",
         "The sycamore samara (`species_kit.py`, \"Sycamore A\") far above drop-test size. "
         "Shape, spine section, vein layout and ragged edge are the species kit's; only "
         "the construction changes with scale.", ""]
    if x15:
        L += ["## 15x split print (PETG, Bambu Lab A1)", "",
              f"{x15['L']:.0f} × {x15['W']:.0f} mm, nut {x15['H']:.0f} mm tall, "
              f"{x15['n']} pieces (one per plate), estimated {x15['mass']:.0f} g PETG "
              f"(spine and nut at 15 % gyroid inside 2 walls, the rest solid). "
              f"Membrane {MEM15} mm (6 × 0.2 mm layers), veins and the edge rim scaled ×"
              f"{K15 / K_REF:.2f} from the small print.", "",
              "| file | footprint [mm] | watertight |", "|---|---|---|"]
        for r in x15["rows"]:
            L.append(f"| x15/{r['name']}.stl | {r['ext'][0]:.0f} × {r['ext'][1]:.0f} × "
                     f"{r['ext'][2]:.0f} | {r['watertight']} |")
        L += ["", f"Plates: `x15/plate1.3mf` … `plate{x15['n']}.3mf` (each piece with the splice "
              "strip for the seam after it). Print flat, no supports, 0.2 mm layers.", "",
              "**Joints.** At each cut " + "; ".join(
                  f"x = {c:.0f} mm: {len(p)} pin{'s' if len(p) != 1 else ''}"
                  for c, p in zip(x15["cuts"], x15["pins"])) +
              f". The crest pin is Ø{PIN_D:g} × {PIN_LEN:g} mm carbon rod (half in each piece) in a "
              f"Ø{PIN_HOLE:g} mm hole placed where the spine is thickest over the hole's whole "
              f"length; the second pin, Ø{PIN2_D:g} × {PIN2_LEN:g} mm toward the trailing edge, "
              "stops the pieces twisting. Glue the pins and the faces (2-part epoxy; CA is "
              f"brittle in a landing), then glue the {SPLICE_W:g} × {SPLICE_T:g} mm splice strip "
              "across the seam on the flat underside: in flight the underside is the tension "
              "side, so the strip is the seam's main load path, and the pin is its backup.", ""]
        L += flight_md(x15) + [
              "![15x](x15/render_x15.png)", "", "![cuts](x15/cuts_x15.png)", ""]
    L += ["## 50x and 100x fabric-span skeletons", "",
          "Spar: a tapered tube on the spine's crest line, Ø = crest thickness/φ. Spine: "
          "printed formers with the species kit's golden-section section, threaded on the spar "
          "at a fixed pitch and wrapped in the fabric (each spans the bulb, to where the "
          "section has thinned to crest/φ²; the slope behind it is fabric over the rib "
          "roots). Ribs: rods on "
          "the vein network; each Y-fork is a printed fitting, each primary rib sits in a "
          "socket on the spar. Edge: a rod (or a cord in a fabric hem) along the ragged "
          "trailing edge. Nut: a printed shell hub. Fabric over the whole planform. Weights "
          "use approximate catalogue densities; treat them as ±30 %.", "",
          "| | " + " | ".join(f"{S['k']:g}x" for S in skels) + " |",
          "|---|" + "---|" * len(skels)]
    rows = [
        ("length × width [m]", lambda S: f"{S['L'] / 1000:.2f} × {S['W'] / 1000:.2f}"),
        ("wing area [m²]", lambda S: f"{S['plan_m2']:.2f}"),
        ("spine crest thickness root → tip [mm]", lambda S: f"{S['T'][0]:.0f} → {S['T'][1]:.0f}"),
        ("spar: length [m], tube Ø root → tip [mm], wall [mm]",
         lambda S: f"{S['spar_L'] / 1000:.2f}, {S['spar_d'][0]:.0f} → {S['spar_d'][1]:.0f}, "
                   f"{S['cfg']['spar_wall']:g}"),
        ("spar mass, carbon [kg]", lambda S: f"{S['spar_g'] / 1000:.2f}"),
        ("spine formers: count (pitch [mm]), printed pieces, mass [kg]",
         lambda S: f"{S['n_formers']} ({S['cfg']['pitch']:g}), {S['fair_parts']}, {S['fair_g'] / 1000:.2f}"),
        ("rib rods gen 0 / 1 / 2: count", lambda S: " / ".join(str(S["n_rods"][g]) for g in range(3))),
        ("rib rods gen 0 / 1 / 2: Ø [mm], total length [m]",
         lambda S: " / ".join(f"Ø{S['cfg']['rib_d'][g]:g} {S['rib_len'][g] / 1000:.1f}" for g in range(3))),
        ("rib mass, carbon [kg]", lambda S: f"{S['rib_g'] / 1000:.2f}"),
        ("printed Y-fittings + spar sockets", lambda S: f"{S['forks']} + {S['n_rods'][0]}"),
        ("edge rod: length [m], Ø [mm], mass [kg]",
         lambda S: f"{S['rim_L'] / 1000:.2f}, {S['cfg']['rim_d']:g}, {S['rim_g'] / 1000:.2f}"),
        ("nut hub L × W × H [mm], A1 plates, mass [kg]",
         lambda S: f"{S['hub'][0]:.0f} × {S['hub'][1]:.0f} × {S['hub'][2]:.0f}, {S['hub_plates']}, "
                   f"{S['hub_g'] / 1000:.2f}"),
        ("fabric incl. 15 % hems [m²]", lambda S: f"{S['fabric_m2']:.2f}"),
    ]
    for n in FABRIC_GSM:
        rows.append((f"fabric mass, {n} ({FABRIC_GSM[n]:g} g/m²) [kg]",
                     lambda S, n=n: f"{S['fabric_g'][n] / 1000:.2f}"))
    for n in FABRIC_GSM:
        rows.append((f"**total, with {n.split(',')[0]}** [kg]",
                     lambda S, n=n: f"**{S['total'][n] / 1000:.1f}**"))
    rows.append(("printed parts (formers + hub + fittings)", lambda S: f"{S['printed_parts']}"))
    rows += [("flight: mass with ballast allowance (×1.4) [kg]", lambda S: f"{skeleton_flight(S)['m']:.1f}"),
             ("flight: descent speed from wing loading [m/s]", lambda S: f"{skeleton_flight(S)['V']:.1f}"),
             (f"flight: spar root bending at {LOAD_FACTOR:g} × lift [N·m], stress [MPa]",
              lambda S: f"{skeleton_flight(S)['M']:.0f}, {skeleton_flight(S)['sigma']:.0f}")]
    for lab, f in rows:
        L.append(f"| {lab} | " + " | ".join(f(S) for S in skels) + " |")
    L += ["", "Flight rows are rough: the ballast needed to bring the CG to 28 % is not computed "
          "for the skeletons (×1.4 is an allowance), and the spar stress uses a plain tube with "
          "the lift centred 0.3 L from the root. Pultruded carbon tube is good for several "
          "hundred MPa, so the spars as planned are not the weak point; the rib sockets, "
          "Y-fittings and the hub's spar socket are, and none of those is stress-checked yet."]
    L += ["", "Compare: a solid printed wing at these sizes would take about 35 (50x) and 140 "
          "(100x) A1 plates for the wing alone.", ""]
    L += [f"![{S['k']:g}x](skeleton_{S['k']:g}x.png)" for S in skels] + [""]
    (out / "SKELETON.md").write_text("\n".join(L) + "\n")


def flight_md(x15):
    fl = x15["flight"]
    st = fl["ballast"] / 4.6          # steel shot packs to about 4.6 g/cm³
    L = ["### Flight (the 15x is meant to fly)", "",
         f"- **Ballast {fl['ballast']:.0f} g in the nut** (about {st:.0f} cm³ of steel shot; the "
         f"pocket holds {x15['pocket'] / 1000:.0f} cm³; pack it so it cannot shift, e.g. in epoxy "
         f"or hot glue). That puts the CG at the natural {fl['x_cg'] / x15['L']:.0%} of the length, "
         f"{fl['x_cg']:.0f} mm from the nut end. Flying mass {fl['m']:.0f} g, "
         f"{fl['m'] / fl['m_sim']:.2f} × the Froude-similar {fl['m_sim']:.0f} g.",
         f"- **Predicted steady flight** (natural seed scaled by Froude similarity, corrected for "
         f"the lighter mass): descent {fl['V']:.1f} m/s, {fl['rpm']:.0f} rpm, tip speed "
         f"{fl['tip']:.0f} m/s. Not a measurement; the BEM model was validated at seed size only.",
         f"- **Loads** at {LOAD_FACTOR:g} × steady flight, lift spread ∝ chord × r², no relief from "
         "coning counted. Spin itself loads the seams very little; bending from lift sizes them.",
         "", "| seam at x [mm] | spin pull [N] | bending [N·m] | spine crest skin [MPa] (margin) | "
         "splice strip [MPa] (margin) | strip glue shear [MPa] (margin) | crest pin alone [N·m] (margin) |",
         "|---|---|---|---|---|---|---|"]
    for s in fl["seams"]:
        L.append(f"| {s['x']:.0f} | {s['T']:.0f} | {s['M']:.1f} | {s['s_top']:.0f} ({s['sf_spine']:.1f}×) | "
                 f"{s['s_strip']:.1f} ({s['sf_strip']:.0f}×) | {s['s_glue']:.2f} ({s['sf_glue']:.0f}×) | "
                 f"{s['M_pin']:.1f} ({s['sf_pin']:.1f}×) |")
    worst = min(s["sf_spine"] for s in fl["seams"])
    L += ["", f"Margins are against rough allowables (PETG {PETG_YIELD:g} MPa in the layer plane, "
          f"{PETG_BEARING:g} MPa pin bearing, glue {GLUE_SHEAR:g} MPa lap shear). The tightest is the "
          f"spine's {SKIN:g} mm top skin in compression at the first seam ({worst:.1f}×): print the "
          "spine with 3 walls and 5 top layers (1.0 mm) or 25 % infill if you want more.",
          f"- **Launch.** A samara needs height to spin up, and the distance grows with size. "
          f"Scaling the ~1 m a natural seed needs gives roughly {fl['drop_m'] / 3:.0f}–{fl['drop_m']:.0f} m "
          "from a dead drop (an estimate, not modelled at this size). A drone release, a high "
          "window over open ground, or a spinning hand launch shortens it.",
          f"- **Landing** is the hardest load: {fl['m']:.0f} g at {fl['V']:.1f} m/s is "
          f"{fl['energy']:.1f} J in steady flight and far more if it has not spun up. Fly over long "
          "grass or a net, and keep people out from under it: it is a "
          f"{fl['m'] / 1000:.1f} kg object with a {fl['tip']:.0f} m/s tip.", ""]
    return L


def skeleton_flight(S):
    """Rough flight numbers for a fabric skeleton: flying mass = build mass × 1.4 (CG
    ballast allowance, not computed), descent from wing loading against the natural seed,
    spar root bending at LOAD_FACTOR with the lift centred 0.3 L outboard of the root."""
    sp = sk.SPECIES[KEY]
    m = S["total"][next(iter(FABRIC_GSM))] * 1.4 / 1000                  # kg
    wl_nat = sp.mass * 1e-6 / (sp.area * 1e-6)
    V = sp.Vd * np.sqrt(m / S["plan_m2"] / wl_nat)
    Mb = m * 9.81 * 0.3 * S["L"] / 1000 * LOAD_FACTOR                    # N·m
    D, t = S["spar_d"][0], S["cfg"]["spar_wall"]
    I = np.pi / 64 * (D ** 4 - (D - 2 * t) ** 4)
    return dict(m=m, V=V, M=Mb, sigma=Mb * 1e3 * D / 2 / I)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--skip-print", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    skels = []
    for k in SKELETON:
        S = skeleton(k)
        render_skeleton(S, OUT / f"skeleton_{k:g}x.png")
        skels.append(S)
    x15 = None if a.skip_print else build_x15()
    write_md(x15, skels)
    print((OUT / "SKELETON.md").read_text())
    if x15 and not all(r["watertight"] for r in x15["rows"]):
        sys.exit(1)


if __name__ == "__main__":
    main()
