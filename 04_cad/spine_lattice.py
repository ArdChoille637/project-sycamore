#!/usr/bin/env python3
"""Hollow samara spine: thin skins over a graded, filleted internal lattice.

Michael's proposal (2026-12-18): the spine need not be solid. A lattice inside lets the
walls be thinner if each strut thickens where it meets the wall, and the cavity can be
split into layered sub-cells of different sizes. The literature that bears on it is
summarised in project file wing_refinement/RESEARCH_lattice_spin.md; in short:

  * thin walls stretch-braced by triangulated (stretch-dominated) webs are stiffer per
    gram than bending-dominated cells (Lehman & Lakes 2013, doi:10.1557/jmr.2013.154);
  * a fillet where a strut meets a wall or node lowers the stress concentration and
    moves failure away from the joint (Park et al. 2023, doi:10.3390/ma16072870 — best
    at r_fillet ≈ 0.75 r_strut; Nazir et al. 2021, doi:10.3390/ma14092194), but at the
    same mass fillets can lose if the struts are thinned to pay for them (Doutre et al.
    2024) — so compare coupons by stiffness per gram (coupon_analysis.py);
  * nothing tested FDM PLA in bending, hence the coupon plate built by this module.

How the cavity is made. The wing is a heightfield (flat bottom on the bed, top z = Z).
Inside the spine, wherever the wing is at least 2·skin + cav_min thick and at least
wall_side in from the outline, material is removed between a floor and a ceiling:

    floor   = skin + b(s)              ceiling = Z − skin − b(s)

s is the distance to the nearest web (or to the cavity's own edge) less half the web's
width, and b(s) is a quarter-circle fillet of radius `fillet`: every web grows a rounded
foot where it meets the top and bottom skins, and every cell has rounded corners.

The webs come in three generations, each thinner (WEB_W):
  0  transverse webs across the spine, pitch = φ² × the local cavity height, so cells
     shrink with the spine toward the tip and every cell keeps the same shape (self-
     similar, the "fractal-like layered" grading);
  1  diagonals zig-zagging between them (a Warren truss in plan: triangulated cells);
  2  a spanwise web under the crest where the cavity is tall, which splits each triangle
     again and halves the span the ceiling has to bridge.
All webs are vertical, so the cells print without supports; the ceiling is an arch that
starts from the filleted feet.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

PHI = (1 + 5 ** 0.5) / 2


@dataclass(frozen=True)
class LatticeSpec:
    skin: float = 0.48         # top and bottom skin over the cells [mm] (4 layers at 0.12;
    #                            the solid spine had 0.8 mm + 15 % gyroid inside)
    wall_side: float = 1.0     # wall between the cells and the outline, in plan [mm]
    cav_min: float = 1.2       # no cells where the cavity would be lower than this [mm]
    fillet: float = 0.9        # foot radius where a web meets a skin, cell corner radius
    web_w: tuple = (0.84, 0.6, 0.45)  # web widths by generation (2 lines … 1 line)
    gens: int = 2              # highest web generation built (0, 1 or 2)
    pitch_k: float = PHI ** 2  # transverse-web pitch = pitch_k × local cavity height …
    pitch_min: float = 4.0     # … clamped to these [mm]; the ceiling bridges at most a
    pitch_max: float = 12.0    #     pitch, ≤ 12 mm prints cleanly on an A1
    gen2_min_h: float = PHI ** 2   # crest web only where the cavity is taller [mm]


DEFAULT = LatticeSpec()
MIN_CELL = 4.0     # smaller cells are left solid [mm² in plan]


def fillet_bump(s, r):
    """Extra skin thickness at distance s from a web face: a quarter circle of radius r
    (r = 0 gives sharp corners). s ≤ 0 is inside a web (returns inf)."""
    s = np.asarray(s, float)
    out = np.zeros_like(s)
    out[s <= 0] = np.inf
    if r > 0:
        m = (s > 0) & (s < r)
        out[m] = r - np.sqrt(np.maximum(r ** 2 - (r - s[m]) ** 2, 0.0))
    return out


def _seg_clearance(S, X0, Y0, dx, A, B, w, reach):
    """S = min(S, distance to segment AB − w/2) on the grid, within `reach` of AB."""
    r = w / 2 + reach
    lo, hi = np.minimum(A, B) - r, np.maximum(A, B) + r
    i0, i1 = max(int((lo[0] - X0) / dx), 0), min(int((hi[0] - X0) / dx) + 2, S.shape[0])
    j0, j1 = max(int((lo[1] - Y0) / dx), 0), min(int((hi[1] - Y0) / dx) + 2, S.shape[1])
    if i1 <= i0 or j1 <= j0:
        return
    gx = X0 + dx * np.arange(i0, i1)[:, None]
    gy = Y0 + dx * np.arange(j0, j1)[None, :]
    AB = B - A
    t = np.clip(((gx - A[0]) * AB[0] + (gy - A[1]) * AB[1]) / max(AB @ AB, 1e-12), 0, 1)
    d = np.hypot(gx - A[0] - t * AB[0], gy - A[1] - t * AB[1]) - w / 2
    S[i0:i1, j0:j1] = np.minimum(S[i0:i1, j0:j1], d)


def heightfield(X0, Y0, dx, Ztop, zbot):
    """Closed solid between z = zbot and z = Ztop over the grid."""
    import manifold3d as m3
    nx, ny = Ztop.shape
    gx = X0 + dx * np.arange(nx)
    gy = Y0 + dx * np.arange(ny)
    GX, GY = np.meshgrid(gx, gy, indexing="ij")
    top = np.column_stack([GX.ravel(), GY.ravel(), np.maximum(Ztop, zbot + 0.02).ravel()])
    bot = top.copy(); bot[:, 2] = zbot
    V = np.vstack([top, bot]).astype(np.float32)
    idx = np.arange(nx * ny).reshape(nx, ny)
    a, b, c, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
    Ft = np.vstack([np.column_stack([a, b, c]), np.column_stack([a, c, d])])
    F = [Ft, (Ft + nx * ny)[:, ::-1]]
    ring = np.r_[idx[:, 0], idx[-1, 1:], idx[-2::-1, -1], idx[0, -2:0:-1]]
    r1 = np.roll(ring, -1)
    off = nx * ny
    F += [np.column_stack([ring, ring + off, r1]), np.column_stack([r1, ring + off, r1 + off])]
    man = m3.Manifold(m3.Mesh(vert_properties=V, tri_verts=np.vstack(F).astype(np.uint32)))
    if man.is_empty() or man.volume() <= 0:
        raise RuntimeError("heightfield mesh is not a valid solid")
    return man


def webs_for(X0, Y0, dx, Z, R, spec=DEFAULT):
    """Web segments [(A, B, gen)] for the cell region R (bool grid) of heightfield Z."""
    gx = X0 + dx * np.arange(Z.shape[0])
    gy = Y0 + dx * np.arange(Z.shape[1])
    h = np.where(R, Z - 2 * spec.skin, 0.0)
    cols = np.flatnonzero(R.any(axis=1))
    if cols.size == 0:
        return []
    ylo = np.full(Z.shape[0], np.nan); yhi = ylo.copy(); hmax = np.zeros(Z.shape[0])
    ycr = ylo.copy()
    for i in cols:
        jj = np.flatnonzero(R[i])
        ylo[i], yhi[i] = gy[jj[0]], gy[jj[-1]]
        hmax[i] = h[i].max()
        zr = np.where(R[i], Z[i], -np.inf)
        ycr[i] = gy[zr >= zr.max() - 0.05].mean()          # middle of the crest
    at = lambda arr, x: float(np.interp(x, gx[cols], arr[cols]))   # noqa: E731
    x0, x1 = gx[cols[0]], gx[cols[-1]]
    xs, x = [], x0
    while True:
        p = np.clip(spec.pitch_k * at(hmax, x), spec.pitch_min, spec.pitch_max)
        x = x + p
        if x > x1 - 0.5 * spec.pitch_min:
            break
        xs.append(x)
    if len(xs) >= 2 and x1 - xs[-1] < 0.6 * (xs[-1] - xs[-2]):
        xs.pop()                                        # no sliver bay at the end
    segs = []
    pad = 2.0
    for x in xs:                                        # generation 0: transverse
        segs.append((np.array([x, at(ylo, x) - pad]), np.array([x, at(yhi, x) + pad]), 0))
    if spec.gens >= 1:                                  # generation 1: Warren diagonals
        stations = [x0] + xs + [x1]
        for n, (a, b) in enumerate(zip(stations[:-1], stations[1:])):
            if n % 2 == 0:
                A, B = np.array([a, at(yhi, a)]), np.array([b, at(ylo, b)])
            else:
                A, B = np.array([a, at(ylo, a)]), np.array([b, at(yhi, b)])
            segs.append((A, B, 1))
    if spec.gens >= 2:                                  # generation 2: crest web
        tall = hmax >= spec.gen2_min_h
        run = []
        for i in range(Z.shape[0]):
            if tall[i] and R[i].any():
                run.append(np.array([gx[i], ycr[i]]))
            elif run:
                if len(run) > 4:
                    P = np.array(run)[:: max(1, int(1.0 / dx))]
                    segs += [(P[k], P[k + 1], 2) for k in range(len(P) - 1)]
                run = []
        if len(run) > 4:
            P = np.array(run)[:: max(1, int(1.0 / dx))]
            segs += [(P[k], P[k + 1], 2) for k in range(len(P) - 1)]
    return segs


def cell_region(X0, Y0, dx, Z, inside, x_range, spec=DEFAULT):
    """Grid points that may hold cells: inside the outline by wall_side, thick enough,
    and within x_range."""
    from scipy.ndimage import distance_transform_edt
    gx = X0 + dx * np.arange(Z.shape[0])
    d_in = distance_transform_edt(inside) * dx
    R = inside & (d_in >= spec.wall_side) & (Z - 2 * spec.skin >= spec.cav_min)
    R &= ((gx >= x_range[0]) & (gx <= x_range[1]))[:, None]
    return R


def lattice_cavity(X0, Y0, dx, Z, inside, x_range, spec=DEFAULT):
    """Cavity solid to subtract from the wing, plus facts for mass, plots and the docs.
    inside: bool grid, True inside the planform outline."""
    from scipy.ndimage import distance_transform_edt, binary_dilation
    R = cell_region(X0, Y0, dx, Z, inside, x_range, spec)
    if not R.any():
        return None, dict(R=R, cav=R, segs=[], n_cells=0, zone=R)
    segs = webs_for(X0, Y0, dx, Z, R, spec)
    S = distance_transform_edt(R) * dx - 0.5 * dx           # clearance to the region edge
    reach = spec.fillet + 2 * dx
    for A, B, g in segs:
        _seg_clearance(S, X0, Y0, dx, A, B, spec.web_w[g], reach)
    S[~R] = -1.0
    b = fillet_bump(S, spec.fillet)
    floor = spec.skin + b
    ceil = Z - spec.skin - b
    cav = R & (S > 0) & (ceil - floor > 0.15)
    from scipy.ndimage import label
    lab, n = label(cav)                                 # drop pinholes: cells < MIN_CELL mm²
    if n:
        area = np.bincount(lab.ravel(), minlength=n + 1) * dx * dx
        cav &= (area >= MIN_CELL)[lab]
    if not cav.any():
        return None, dict(R=R, cav=cav, segs=segs, n_cells=0, zone=np.zeros_like(R))
    ceil_v = np.where(cav, ceil, 0.3)
    floor_v = np.where(cav, floor, 0.5)
    hc = heightfield(X0, Y0, dx, ceil_v, -1.0)
    hf = heightfield(X0, Y0, dx, floor_v, -2.0)
    cavity = (hc - hf).simplify(0.01)
    n_cells = int(label(cav)[1])
    zone = binary_dilation(R, iterations=max(1, int(1.0 / dx)))
    return cavity, dict(R=R, cav=cav, segs=segs, n_cells=n_cells, zone=zone,
                        floor=floor_v, ceil=ceil_v)


def zone_prism(X0, Y0, dx, zone, z_top=100.0):
    """Tall prism over the lattice zone (used to drop slicer infill there from the mass
    estimate: the skins, webs and fillets are all thin enough to print solid)."""
    return heightfield(X0, Y0, dx, np.where(zone, z_top, -0.5), -1.0)


# ── bending coupons ─────────────────────────────────────────────────────────
COUPON_L, COUPON_W, COUPON_H = 100.0, 14.0, 5.0     # ≈ the sycamore spine near the root
COUPONS = {
    # id: (label, spec or None for the plain slicer-infill reference, notches)
    "A": ("solid skin + 15 % gyroid (today's spine)", None, 1),
    "B": ("lattice, sharp corners", replace(DEFAULT, fillet=0.0, gens=1), 2),
    "C": ("lattice, filleted feet", replace(DEFAULT, gens=1), 3),
    "D": ("lattice, filleted + crest web (3 generations)", DEFAULT, 4),
    "E": ("thinner skin 0.36 mm, filleted, 3 generations", replace(DEFAULT, skin=0.36), 5),
}


def coupon_field(dx=0.2):
    """Heightfield of a straight spine-like beam: flat bottom, flat top, top long edges
    rounded (radius 1.5 mm) so it prints and handles like the wing's spine."""
    gx = np.arange(-1.0, COUPON_L + 1.0 + dx, dx)
    gy = np.arange(-1.0, COUPON_W + 1.0 + dx, dx)
    X0, Y0 = gx[0], gy[0]
    rr = 1.5
    e = np.minimum(gy, COUPON_W - gy)                      # distance in from a long edge
    zy = np.where(e >= rr, COUPON_H,
                  COUPON_H - rr + np.sqrt(np.maximum(rr ** 2 - (rr - np.clip(e, 0, rr)) ** 2, 0)))
    Z = np.tile(zy, (gx.size, 1))
    inside = ((gx >= 0) & (gx <= COUPON_L))[:, None] & ((gy >= 0) & (gy <= COUPON_W))[None, :]
    Z = np.where(inside, Z, 0.0)
    return X0, Y0, dx, Z, inside


def coupon_part(cid, dx=0.2):
    """One coupon (mm, flat on the bed) and its facts. Notches on the x = 0 end face
    identify it (A = 1 … E = 5)."""
    import manifold3d as m3
    label, spec, notches = COUPONS[cid]
    X0, Y0, dx, Z, inside = coupon_field(dx)
    hf = heightfield(X0, Y0, dx, np.where(inside, Z, 0.0), 0.0)
    body = hf ^ m3.Manifold.cube([COUPON_L, COUPON_W, COUPON_H + 1])
    info = dict(id=cid, label=label, n_cells=0, spec=spec)
    if spec is not None:
        cav, li = lattice_cavity(X0, Y0, dx, Z, inside, (0.0, COUPON_L), spec)
        body = body - cav
        info.update(n_cells=li["n_cells"], segs=li["segs"], cav=li["cav"], floor=li["floor"],
                    ceil=li["ceil"])
    info["field"] = (X0, Y0, dx, Z)
    for n in range(notches):                               # ID notches, 1 mm wide, 1 mm deep
        y = COUPON_W / 2 + (n - (notches - 1) / 2) * 2.2
        body = body - m3.Manifold.cube([1.0, 1.0, COUPON_H + 2]).translate([-0.01, y - 0.5, -1])
    return body, info


def coupon_mass(part, spec, rho, infill=0.15, shell=0.8, wall=0.84):
    """Printed mass [g]: lattice coupons print solid (every section is thin); the plain
    reference gets `shell` top/bottom, `wall` sides and `infill` inside."""
    import manifold3d as m3
    v = part.volume()
    if spec is not None:
        return v * rho
    core = part ^ m3.Manifold.cube([COUPON_L - 2 * wall, COUPON_W - 2 * wall,
                                    COUPON_H - 2 * shell]).translate([wall, wall, shell])
    return (v - (1 - infill) * core.volume()) * rho


def skins_EI(spec, E=3.0e3):
    """Lower-bound flexural rigidity [N·mm²] of a lattice coupon from its two skins alone
    (sandwich, webs ignored); E of printed PLA ≈ 3 GPa = 3000 N/mm²."""
    t = spec.skin if spec else 0.8
    b, H = COUPON_W, COUPON_H
    return E * b * (H ** 3 - (H - 2 * t) ** 3) / 12
