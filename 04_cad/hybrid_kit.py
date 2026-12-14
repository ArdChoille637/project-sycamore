"""
Cicada × samara hybrid prototypes, full size — Project Sycamore, 04_cad.

The drop-test kit (print_kit.py) flies thin flat plates (0.8–1.6 mm): right for
checking the BEM, but with no room inside for anything. These prototypes trade
that for VOLUME: thick, hollow, cambered wings (a box section with a spar web, a
6 mm spar and two bays) on a cicada-like body with a real electronics bay, and a
printed MECHANISM that switches each airframe between two flight modes.

Concepts (full size, R ≈ 30 cm, every part fits the Bambu Lab A1 256³ mm volume):

  nymph   1 wing on a seed-pod body ("nymph shell"). PITCH SWITCH: the wing turns on
          an M6 axle through the pod and an M3 lock screw picks the detent:
          spin    θ = −2.6°  autorotating descent (the samara mode)
          fast    θ = −8°    autorotates, spins and sinks faster (dash down)
          feather θ = +12°   past the autorotation window (BEM: none from 0° up):
                             the wing stops driving the spin, so the nose prop can
                             fly it without fighting the rotor.
  tymbal  2 wings on a cicada body. CONE HINGE: each wing swings up about a chordwise
          M3 pivot in a clevis on the body side ("tymbal" boss); an M3 lock screw
          picks the detent:
          spin  β = 10°   autorotating descent (the coned build from samara_coning)
          steep β = 35°   smaller disk, faster spinning descent (dash down / steer)
          stow  β = 90°   wings folded up over the back: compact dart for powered
                           flight or tube launch, no autorotation.
  tegmen  4 wings on a round thorax, same cone hinge. The stow detent is the largest
          fold angle at which the four folded wings do not collide (checked on the
          meshes).

Every part is checked watertight; every assembly and detent is checked for part
collisions; each design is run through the 01_aero models: the BEM equilibrium
(descent rate, RPM, dQ/dΩ), the coned pendulum margin (CG vs thrust centre, as
samara_mass), the release-from-rest drop prediction and the hover-cut transition
(samara_transient), with I_spin and CG from the meshes plus placed electronics.

Mass. The hollow wing is printed with 2 perimeters (0.84 mm skins), no sparse
infill: its areal density is set by the skin, not the thickness, so a 14 mm deep
wing costs ≈ 1.4× the mass of the thin plate it replaces. The report sweeps the
skin/material choices (1 perimeter, LW-PLA) and the payload, because mass decides
the descent rate.

Tiering: geometry is exact; printed masses are estimates (weigh the parts); the BEM
uses the project's thin-plate LEV section model, so thick cambered sections are run
at two drag levels (cd0 0.025 and 0.040) to bracket the effect. [Indicative]

Run:  python 04_cad/hybrid_kit.py                  # everything (≈ 2–4 min)
      python 04_cad/hybrid_kit.py --no-predict     # geometry, masses, renders only
Out:  04_cad/hybrid/stl/*.stl, 04_cad/hybrid/3mf/*.3mf, 04_cad/hybrid/HYBRID_KIT.md,
      04_cad/hybrid/hybrid.csv, 04_cad/hybrid/render_*.png
Needs: numpy, scipy, matplotlib, manifold3d.
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import sys
from dataclasses import dataclass, field, replace

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import samara_wireframe as sw            # noqa: E402  (puts 01_aero on sys.path)
import samara_bem as sb                  # noqa: E402
import samara_mass as sm                 # noqa: E402
import print_kit as pk                   # noqa: E402  (3MF writer, STL helpers, predict)

import manifold3d as m3                  # noqa: E402

OUT = HERE / "hybrid"
G = sb.G
B = sb.SAMARA

# ── print / material choices [Indicative] ─────────────────────────────────
RHO_PLA = 1.24e-3            # g/mm³
RHO_LWPLA = 0.70e-3          # g/mm³, LW-PLA foamed at ~230 °C (0.5–0.8 typical)
W_SKIN = 0.84                # wing skin = 2 perimeters of 0.42 mm
W_BODY = 0.84                # body shell = 2 perimeters (45° chamfered hull, stiff enough)
BED = (256.0, 256.0)
Z_MAX = 250.0                # A1 build height is 256 mm; keep 6 mm margin
CLEAR = 0.2                  # sliding clearance per side

# wing panel (all concepts share it)
PANEL_L = 240.0              # panel span (printed standing on its root face)
C_ROOT, C_TIP = 100.0, 45.0  # chord [mm]
TC_ROOT, TC_TIP = 0.16, 0.12  # thickness/chord
CAMBER, CAMBER_POS = 0.03, 0.35
TE_ABS = 0.8                 # trailing-edge thickness [mm]
SPAR_D = 6.2                 # 6 mm spar: hardwood dowel or 6×4 carbon tube
SPAR_R_BOSS = 3.95           # spar boss radius (2 perimeters round the hole)
TIP_CAP = 1.6
N_SEC = 36                   # points per airfoil side
N_PANEL = 28                 # spanwise stations

# fittings and mechanisms
RIB_T = 9.0                  # root rib thickness (fitting side)
M3, M6_PILOT, M6_CLEAR = 3.3, 5.0, 6.5
G_TONGUE = 6.0               # tongue thickness (along chord) in the clevis
LUG_T = 4.5                  # each clevis cheek
TONGUE_H = 14.0              # tongue depth (along wing thickness)
PIVOT_IN = 22.0              # pivot distance inboard of the rib's inner face
RHO_LOCK = 10.0              # lock-screw radius about the pivot
Y_TONGUE = 10.0              # tongue chord position (wing frame, 0 = quarter chord)
FLANGE_R, FLANGE_T = 13.0, 10.0   # nymph pitch flange
NECK_L = 8.0                 # flange → rib neck (keeps the neck's flare printable)
LOCK_R = 9.0                 # nymph lock holes: radius about the pitch axis, and one
LOCK_PHI = (0.0, 120.0, 240.0)   # angle per detent, so detents a few degrees apart
                                 # never share a hole

# hardware masses [g]
M_M3 = 1.3                   # M3×20 screw + nyloc nut
M_M6 = 5.0                   # M6×25 screw
SPAR_G_PER_MM = 0.020        # 6 mm hardwood dowel (≈ 6×4 carbon tube, 0.024)

# electronics placed for the sim (the project's full-size budget, samara_mass)
_MM0 = sm.MassModel(cfg=B)
M_PROP_G = _MM0.m_prop * 1e3        # 15.0 g nose prop + motor, on the top pad
M_CORE_G = _MM0.m_core * 1e3        # 22.5 g battery + FC + sensors, floor of the bay

N_DET = 9                    # sweep steps when cutting the hinge slot


# ═════════════════════════ mesh utilities ═══════════════════════════════════
def _ear_clip(P):
    """Triangulate a simple polygon P (n,2), either winding. Returns (n-2, 3)."""
    n = len(P)
    idx = list(range(n))
    area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    sgn = 1.0 if area > 0 else -1.0
    tris = []

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    guard = 0
    while len(idx) > 3 and guard < 10 * n * n:
        guard += 1
        m = len(idx)
        for k in range(m):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % m]
            a, b, c = P[i0], P[i1], P[i2]
            if sgn * cross(a, b, c) <= 1e-12:
                continue
            ok = True
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                p = P[j]
                if (sgn * cross(a, b, p) >= 0 and sgn * cross(b, c, p) >= 0
                        and sgn * cross(c, a, p) >= 0):
                    ok = False
                    break
            if ok:
                tris.append((i0, i1, i2))
                idx.pop(k)
                break
        else:
            raise ValueError("ear clipping failed (polygon not simple?)")
    tris.append(tuple(idx))
    return np.array(tris, np.int64)


def loft_rings(rings, drop=(0, 2)):
    """Closed solid through planar rings (list of (n,3), same n, same winding sense).
    `drop` names the two coordinates to project the end caps onto (the ring plane
    is perpendicular to the remaining axis)."""
    M, n = len(rings), len(rings[0])
    V = np.vstack(rings)
    F = []
    for i in range(M - 1):
        for j in range(n):
            a, a1 = i * n + j, i * n + (j + 1) % n
            b, b1 = a + n, a1 + n
            F += [(a, a1, b1), (a, b1, b)]
    for i in (0, M - 1):
        P = rings[i][:, list(drop)]
        for t in _ear_clip(P):
            F.append(tuple(int(i * n + k) for k in t))
    V, F = sw._orient(V, np.array(F, np.int64))
    return _mf((V, F))


def _mf(VF):
    V, F = VF
    man = m3.Manifold(m3.Mesh(vert_properties=np.asarray(V, np.float32),
                              tri_verts=np.asarray(F, np.uint32)))
    if man.status() != m3.Error.NoError or man.is_empty():
        raise ValueError(f"mesh is not a valid manifold: {man.status()}")
    return man


def _vf(man):
    return pk._vf(man)


def box(x0, x1, y0, y1, z0, z1):
    return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl(r, p0, p1, n=48):
    """Cylinder radius r from point p0 to p1."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    d = p1 - p0
    L = float(np.linalg.norm(d))
    c = m3.Manifold.cylinder(L, r, r, n)              # along +z from the origin
    z = d / L
    a = np.cross([0, 0, 1.0], z)
    if np.linalg.norm(a) < 1e-9:
        R = np.eye(3) if z[2] > 0 else np.diag([1.0, -1.0, -1.0])
    else:
        a /= np.linalg.norm(a)
        ang = np.arccos(np.clip(z[2], -1, 1))
        K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
        R = np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * K @ K
    return c.transform(np.column_stack([R, p0]))


def Rx(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def Ry_cone(b):              # tips up for +x (as samara_wireframe.cone)
    c, s = np.cos(b), np.sin(b)
    return np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])


def Rz(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def affine(R, t=(0, 0, 0)):
    return np.column_stack([R, np.asarray(t, float)])


def compose(A, Bm):
    """A∘B for 3×4 affines."""
    return np.column_stack([A[:, :3] @ Bm[:, :3], A[:, :3] @ Bm[:, 3] + A[:, 3]])


def report(man):
    V, F = _vf(man)
    rep = pk.mesh_report(V, F)
    rep["genus"] = man.genus()
    return rep


def est_mass(man, walls, infill, rho=RHO_PLA):
    """Printed mass: a shell `walls` thick at every surface, `infill` inside."""
    vol, area = man.volume(), man.surface_area()
    shell = min(vol, area * walls)
    return rho * (shell + infill * (vol - shell))


# ═════════════════════════ wing panel ═══════════════════════════════════════
def section(c, tc, n=N_SEC):
    """Cambered section at chord c [mm], NACA-4 thickness, flat-ish samara-like
    lower surface. Returns s (n+1,), Zu, Zl in mm (Y = (s − ¼)·c)."""
    beta = np.linspace(0.0, np.pi, n + 1)
    s = 0.5 * (1.0 - np.cos(beta))
    yt = 5 * tc * (0.2969 * np.sqrt(s) - 0.1260 * s - 0.3516 * s**2 + 0.2843 * s**3
                   - 0.1036 * s**4) + TE_ABS / (2 * c) * s
    p, mcam = CAMBER_POS, CAMBER
    yc = np.where(s < p, mcam / p**2 * (2 * p * s - s**2),
                  mcam / (1 - p)**2 * (1 - 2 * p + 2 * p * s - s**2))
    return s, c * (yc + yt), c * (yc - yt)


def _surf(c, tc):
    """Dense callables for the upper/lower surfaces (mm, as functions of s)."""
    s, zu, zl = section(c, tc, 400)
    return (lambda q: np.interp(q, s, zu)), (lambda q: np.interp(q, s, zl))


def outer_ring(x, c, tc):
    s, zu, zl = section(c, tc)
    Y = (s - 0.25) * c
    up = np.column_stack([np.full_like(s, x), Y, zu])
    lo = np.column_stack([np.full_like(s, x), Y, zl])[::-1][:-1]   # TE→LE, LE once
    return np.vstack([up, lo[1:] if np.allclose(lo[0], up[-1]) else lo])


def bay_ring(x, c, tc, s0, s1, n=24, gap_min=0.8):
    """Inner cavity between s0 and s1 (chord fractions), skins W_SKIN thick
    (measured normal to the surface). s0/s1 are pulled in until the cavity is at
    least gap_min deep."""
    fu, fl = _surf(c, tc)
    q = np.linspace(0, 1, 2001)
    du = np.gradient(fu(q), q * c)
    dl = np.gradient(fl(q), q * c)
    zu_in = fu(q) - W_SKIN * np.sqrt(1 + du**2)
    zl_in = fl(q) + W_SKIN * np.sqrt(1 + dl**2)
    ok = (zu_in - zl_in >= gap_min) & (q >= s0) & (q <= s1)
    if not ok.any():
        return None
    qs = q[ok]
    a, b = qs.min(), qs.max()
    t = 0.5 * (1 - np.cos(np.linspace(0, np.pi, n)))
    ss = a + (b - a) * t
    zu = np.interp(ss, q, zu_in)
    zl = np.interp(ss, q, zl_in)
    Y = (ss - 0.25) * c
    up = np.column_stack([np.full(n, x), Y, zu])
    lo = np.column_stack([np.full(n, x), Y, zl])[::-1]
    return np.vstack([up, lo])


def panel_stations(n=N_PANEL):
    x = np.linspace(0.0, PANEL_L, n)
    f = x / PANEL_L
    return x, C_ROOT + (C_TIP - C_ROOT) * f, TC_ROOT + (TC_TIP - TC_ROOT) * f


def spar_extent():
    """Spar runs from the root while the section is deep enough to wrap it."""
    x, c, tc = panel_stations(200)
    depth = []
    for ci, ti in zip(c, tc):
        fu, fl = _surf(ci, ti)
        depth.append(fu(0.27) - fl(0.27))
    depth = np.array(depth)
    good = depth >= SPAR_D + 2 * W_SKIN + 0.6
    return float(x[good].max()) if good.any() else 0.0


def spar_axis_z(c, tc):
    fu, fl = _surf(c, tc)
    return 0.5 * (fu(0.25) + fl(0.25))


def wing_panel():
    """Hollow cambered panel in the WING frame: span +x from the root face (x = 0)
    to the tip, chord y (quarter chord at y = 0, LE at −¼c), thickness z.
    Front bay (LE → web) is open at the root (ballast / battery / wiring); the aft
    bay is sealed. A 6 mm spar runs along the quarter-chord web."""
    x, c, tc = panel_stations()
    outer = loft_rings([outer_ring(xi, ci, ti) for xi, ci, ti in zip(x, c, tc)], drop=(1, 2))
    web = 0.42 / 1.0                                    # half web thickness [mm]
    xb = np.linspace(0.0, PANEL_L - TIP_CAP, N_PANEL)
    cb = C_ROOT + (C_TIP - C_ROOT) * xb / PANEL_L
    tb = TC_ROOT + (TC_TIP - TC_ROOT) * xb / PANEL_L
    front = [bay_ring(xi, ci, ti, 0.0, 0.25 - web / ci) for xi, ci, ti in zip(xb, cb, tb)]
    aft = [bay_ring(xi, ci, ti, 0.25 + web / ci, 1.0) for xi, ci, ti in zip(xb, cb, tb)]
    front[0][:, 0] = -1.0                              # open at the root face
    aft_rings = aft
    aft_rings[0][:, 0] = W_SKIN                        # sealed root floor
    cav = loft_rings(front, drop=(1, 2)) + loft_rings(aft_rings, drop=(1, 2))
    panel = outer - cav
    # spar boss + hole along the web
    x_sp = spar_extent()
    z0 = spar_axis_z(C_ROOT, TC_ROOT)
    z1 = spar_axis_z(C_ROOT + (C_TIP - C_ROOT) * x_sp / PANEL_L,
                     TC_ROOT + (TC_TIP - TC_ROOT) * x_sp / PANEL_L)
    boss = cyl(SPAR_R_BOSS, [0, 0, z0], [x_sp + 4, 0, z1])
    panel = panel + (boss ^ outer)
    panel = panel - cyl(SPAR_D / 2, [-1, 0, z0], [x_sp, 0, z1])
    # anti-rotation pin: a short boss in the aft bay with a Ø3 blind hole from the root
    py, pz = _pin_yz()
    panel = panel + (cyl(PIN_D / 2 + W_SKIN, [0, py, pz], [9.0, py, pz], 32) ^ outer)
    panel = panel - cyl(PIN_D / 2, [-1, py, pz], [8.0, py, pz], 24)
    return panel, dict(spar_len=x_sp, cav_vol=cav.volume(), z_spar=(z0, z1))


PIN_Y = 0.55                 # anti-rotation pin position (fraction of root chord from the LE)
PIN_D = 3.2                  # Ø3 pin (M3 screw shank or 3 mm rod), 14 mm long


def root_rib(x0, x1):
    """Root rib = the panel's root section extruded from x0 to x1 (x1 = 0 mates the
    panel). The 6 mm spar runs through it, and a Ø3 pin hole in the aft part matches the
    panel's, so the glued joint cannot twist. The rib closes the panel's open front bay
    (a wire hole is cut by the fitting)."""
    rib = loft_rings([outer_ring(x0, C_ROOT, TC_ROOT), outer_ring(x1, C_ROOT, TC_ROOT)], drop=(1, 2))
    z0 = spar_axis_z(C_ROOT, TC_ROOT)
    rib = rib - cyl(SPAR_D / 2, [x0 + 1.5, 0, z0], [x1 + 1, 0, z0])
    rib = rib - cyl(PIN_D / 2, [x0 + 1.5, _pin_yz()[0], _pin_yz()[1]], [x1 + 1, *_pin_yz()])
    return rib


def _pin_yz():
    fu, fl = _surf(C_ROOT, TC_ROOT)
    return (PIN_Y - 0.25) * C_ROOT, 0.5 * (fu(PIN_Y) + fl(PIN_Y))


# ═════════════════════════ fittings ═════════════════════════════════════════
def hinge_fitting(theta_deg):
    """Cone-hinge fitting in the WING frame. The rib's outer face mates the panel at
    x = 0. A tongue (normal along the chord) runs inboard to the pivot at
    x = −RIB_T − PIVOT_IN, with the M3 pivot hole and one M3 lock hole RHO_LOCK
    outboard of it. The tongue is built in the HINGE frame (no pitch) and carried
    into the wing frame, so the pitch θ is set by the fitting."""
    rib = root_rib(-RIB_T, 0.0)
    xp = -RIB_T - PIVOT_IN
    Ht = TONGUE_H / 2
    tongue = box(xp - 6.0, -RIB_T + 2.0, Y_TONGUE - G_TONGUE / 2, Y_TONGUE + G_TONGUE / 2, -Ht, Ht)
    tongue = tongue - cyl(M3 / 2, [xp, Y_TONGUE - 10, 0], [xp, Y_TONGUE + 10, 0], 32)
    tongue = tongue - cyl(M3 / 2, [xp + RHO_LOCK, Y_TONGUE - 10, 0],
                          [xp + RHO_LOCK, Y_TONGUE + 10, 0], 32)
    # round the inner end so it swings inside the clevis
    end = cyl(Ht, [xp, Y_TONGUE - G_TONGUE / 2, 0], [xp, Y_TONGUE + G_TONGUE / 2, 0], 48)
    tongue = (tongue ^ box(xp, 1e3, -1e3, 1e3, -1e3, 1e3)) + (end - cyl(M3 / 2, [xp, -50, 0], [xp, 50, 0], 32))
    # hinge frame → wing frame: wing = Rx(−θ)·hinge (the wing frame carries the pitch)
    tongue = tongue.transform(affine(Rx(np.deg2rad(-theta_deg))))
    fit = rib + tongue
    # wire pass from the front bay through the rib
    fit = fit - cyl(2.5, [-RIB_T - 1, -12, spar_axis_z(C_ROOT, TC_ROOT)],
                    [1.0, -12, spar_axis_z(C_ROOT, TC_ROOT)], 24)
    return fit, xp


def pitch_fitting(cone_deg):
    """Pitch-switch fitting (nymph) in the FLANGE frame: the pitch axis is +x through
    the origin; the flange (x ∈ [0, FLANGE_T]) bears on the pod face at x = 0. The
    rib is coned by β about the flange's outer face and a hull neck joins them.
    Holes: M6 pilot on the axis (self-tapped by the axle screw), and one M3 lock hole
    per detent at radius LOCK_R, angles LOCK_PHI."""
    flange = cyl(FLANGE_R, [0, 0, 0], [FLANGE_T, 0, 0], 64)
    zs = spar_axis_z(C_ROOT, TC_ROOT)
    # wing frame → flange frame: pitch axis passes through the rib's quarter chord
    Mw = affine(Ry_cone(np.deg2rad(cone_deg)), [FLANGE_T + NECK_L, 0, 0])
    Mw = compose(Mw, affine(np.eye(3), [RIB_T, 0, -zs]))
    rib = root_rib(-RIB_T, 0.0).transform(Mw)
    face = loft_rings([outer_ring(-RIB_T, C_ROOT, TC_ROOT), outer_ring(-RIB_T + 0.5, C_ROOT, TC_ROOT)],
                      drop=(1, 2)).transform(Mw)
    neck = m3.Manifold.batch_hull([flange, face])
    fit = flange + neck + rib
    fit = fit - cyl(M6_PILOT / 2, [-1, 0, 0], [FLANGE_T + 6.0, 0, 0], 32)
    for phi in LOCK_PHI:
        q = LOCK_R * np.array([np.cos(np.deg2rad(phi)), np.sin(np.deg2rad(phi))])
        fit = fit - cyl(M3 / 2, [-1, *q], [FLANGE_T + 2.0, *q], 32)
    # wire pass (between two lock holes)
    fit = fit - cyl(2.2, [-1, -LOCK_R, 0], [FLANGE_T + NECK_L + 2.0, -LOCK_R, 0], 24)
    return fit, Mw


# ═════════════════════════ bodies ═══════════════════════════════════════════
@dataclass
class BodySpec:
    name: str
    t: np.ndarray            # stations along the body axis (y) [mm]
    W: np.ndarray            # half-width at z = 0
    Ht: np.ndarray           # top deck height (≤ const where the deck is flat)
    Hb: np.ndarray           # bottom keel depth
    deck_t: float = 6.0      # min half-width of the flat top deck
    deck_b: float = 8.0      # min half-width of the flat keel


def chamfer_ring(y, W, Ht, Hb, dt, db):
    """Octagon-ish section: widest at z = 0, sides rise/fall at ≤ 45° to flat decks,
    so both halves print deck-down with no supports."""
    xt = max(min(W - Ht, W), min(dt, W))       # deck half-width (45° side, or steeper)
    xb = max(min(W - Hb, W), min(db, W))
    pts = [(W, 0.0), (xt, Ht), (-xt, Ht), (-W, 0.0), (-xb, -Hb), (xb, -Hb)]
    pts = np.array(pts)
    return np.column_stack([pts[:, 0], np.full(len(pts), y), pts[:, 1]])


def body_shell(spec: BodySpec, wall=W_BODY):
    rings = [chamfer_ring(y, w, ht, hb, spec.deck_t, spec.deck_b)
             for y, w, ht, hb in zip(spec.t, spec.W, spec.Ht, spec.Hb)]
    outer = loft_rings(rings, drop=(0, 2))
    inner_r = []
    for y, w, ht, hb in zip(spec.t, spec.W, spec.Ht, spec.Hb):
        if min(w, ht, hb) - wall * 1.42 < 2.0:
            continue
        inner_r.append(chamfer_ring(y, w - wall * 1.42, ht - wall, hb - wall,
                                    spec.deck_t - wall * 0.41, spec.deck_b - wall * 0.41))
    # end walls: pull the first/last inner station in by the wall
    inner_r[0][:, 1] += wall
    inner_r[-1][:, 1] -= wall
    cav = loft_rings(inner_r, drop=(0, 2))
    return outer, cav


K_OVH = 1.2                  # end and boss chamfers rise 1.2 mm per mm (50° from horizontal)


def end_taper(t, H0, frac=0.4):
    """Deck height that drops to frac·H0 at the body ends along a 50° chamfer, so
    every downward-facing surface of the deck-down halves is ≥ 45° from horizontal."""
    d = np.minimum(t - t.min(), t.max() - t)
    return np.minimum(H0, frac * H0 + K_OVH * d)


def profile(t, W0, Ht0, Hb0, neck=0.15):
    """Cicada body plan: head lobe, waist, thorax, tapering abdomen; heights chamfered
    at the ends (end_taper)."""
    L = t.max() - t.min()
    u = (t - t.min()) / L                     # 0 head → 1 tail
    W = W0 * np.sqrt(np.clip(1 - ((u - 0.42) / 0.6) ** 2, 0.08, 1))
    W *= 1 - neck * np.exp(-((u - 0.16) / 0.05) ** 2)
    return W, end_taper(t, Ht0), end_taper(t, Hb0)


def chamfer_under(man, x_edge, z_edge):
    """Cut the underside of a boss that sticks out at x ≤ x_edge into a 50° ramp that
    falls inboard from (x_edge, z_edge): printable keel-down without supports."""
    n = np.array([-K_OVH, 0.0, 1.0]) / np.hypot(K_OVH, 1.0)
    return man.trim_by_plane(list(n), float(n @ np.array([x_edge, 0.0, z_edge])))


def motor_pad(z_top, r=12.0):
    """Top pad for the nose motor: 12×12 mm and 16 mm M2 patterns, Ø7 shaft relief.
    A cone underneath (45°) so the pad prints from the deck without supports."""
    pad = cyl(r, [0, 0, z_top - 3.0], [0, 0, z_top + 0.01], 64)
    holes = cyl(3.5, [0, 0, z_top - 20], [0, 0, z_top + 5], 32)
    for k in range(4):
        a = np.pi / 4 + k * np.pi / 2
        holes = holes + cyl(1.1, [6 * np.sqrt(2) * np.cos(a), 6 * np.sqrt(2) * np.sin(a), z_top - 20],
                            [6 * np.sqrt(2) * np.cos(a), 6 * np.sqrt(2) * np.sin(a), z_top + 5], 16)
        b = k * np.pi / 2
        holes = holes + cyl(1.1, [8 * np.cos(b), 8 * np.sin(b), z_top - 20],
                            [8 * np.cos(b), 8 * np.sin(b), z_top + 5], 16)
    return pad, holes


def column(xy, z0, z1, r=4.2):
    return cyl(r, [xy[0], xy[1], z0], [xy[0], xy[1], z1], 32), \
        cyl(M3 / 2, [xy[0], xy[1], z0 - 5], [xy[0], xy[1], z1 + 5], 24)


# ═════════════════════════ concepts ═════════════════════════════════════════
@dataclass
class Concept:
    name: str
    kind: str                    # 'hinge' | 'pitch'
    n: int
    body: BodySpec
    detents: dict                # mode → angle [deg] (cone β for hinge, pitch θ for pitch)
    spin_mode: str = "spin"
    theta: float = -2.6          # wing pitch (hinge concepts)
    cone: float = 10.0           # cone (pitch concept)
    azimuths: tuple = ()
    r_pivot: float = 0.0         # hinge pivot radius (hinge) / pod face radius (pitch)
    blurb: str = ""
    extra: dict = field(default_factory=dict)


def _tymbal_body():
    t = np.linspace(-58, 58, 25)
    W, Ht, Hb = profile(t, 22.0, 13.0, 20.0)
    return BodySpec("tymbal", t, W, Ht, Hb)


def _tegmen_body():
    t = np.linspace(-34, 34, 19)
    u = t / 34
    W = 34.0 * np.sqrt(np.clip(1 - u**2, 0.12, 1))
    return BodySpec("tegmen", t, W, end_taper(t, 14.0), end_taper(t, 24.0))


def _nymph_body():
    t = np.linspace(-44, 44, 21)          # along the pod's long axis (becomes x)
    u = t / 44
    W = 22.0 * np.sqrt(np.clip(1 - u**2, 0.10, 1))
    return BodySpec("nymph", t, W, end_taper(t, 14.0), end_taper(t, 22.0))


def concepts():
    return {
        "nymph": Concept("nymph", "pitch", 1, _nymph_body(),
                         detents={"spin": -2.6, "fast": -8.0, "feather": 12.0},
                         r_pivot=44.0,
                         blurb="mono wing on a seed-pod body; pitch switch on an M6 axle"),
        "tymbal": Concept("tymbal", "hinge", 2, _tymbal_body(),
                          detents={"spin": 10.0, "steep": 35.0, "stow": 90.0},
                          azimuths=(0.0, 180.0),
                          blurb="twin wings on a cicada body; cone hinge spin / steep / stow"),
        "tegmen": Concept("tegmen", "hinge", 4, _tegmen_body(),
                          detents={"spin": 10.0, "steep": 35.0, "stow": 90.0},
                          azimuths=(0.0, 90.0, 180.0, 270.0),
                          blurb="four wings on a round thorax; cone hinge spin / steep / stow"),
    }


# ── hinge bodies ───────────────────────────────────────────────────────────
def _body_halfwidth_at(spec, y):
    return float(np.interp(y, spec.t, spec.W))


def hinge_mount_geometry(cp: Concept):
    """Pivot radius per wing so the rib clears the body at every detent."""
    spec = cp.body
    r = []
    for psi in cp.azimuths:
        # the clevis sits on the body side along the wing's azimuth
        if abs(np.sin(np.deg2rad(psi))) < 0.5:
            r.append(_body_halfwidth_at(spec, Y_TONGUE * np.cos(np.deg2rad(psi))) + 5.0)
        else:
            r.append(max(abs(spec.t[0]), abs(spec.t[-1])) + 1.0)
    return max(r)


def hinge_body(cp: Concept):
    spec = cp.body
    outer, cav = body_shell(spec)
    body = outer - cav
    ztop = float(spec.Ht.max())
    zbot = -float(spec.Hb.max())
    rp = cp.r_pivot
    adds, cuts = [], []
    for psi in cp.azimuths:
        Mz = affine(Rz(np.deg2rad(psi)))
        yl0, yl1 = Y_TONGUE - G_TONGUE / 2 - LUG_T, Y_TONGUE + G_TONGUE / 2 + LUG_T
        bossv = chamfer_under(box(rp - 18.0, rp + 7.0, yl0, yl1, zbot, ztop), rp + 7.0, -9.0)
        adds.append(bossv.transform(Mz))
        # tongue slot: the tongue swept through every detent ±3°
        lo, hi = min(cp.detents.values()) - 4.0, max(cp.detents.values()) + 4.0
        sl = None
        for b in np.linspace(lo, hi, N_DET * 3):
            tb = box(-TONGUE_H / 2 - 1.0, PIVOT_IN + 12.0, Y_TONGUE - G_TONGUE / 2 - CLEAR,
                     Y_TONGUE + G_TONGUE / 2 + CLEAR, -TONGUE_H / 2 - CLEAR, TONGUE_H / 2 + CLEAR)
            tb = tb.transform(affine(Ry_cone(np.deg2rad(b)), [rp, 0, 0]))
            sl = tb if sl is None else sl + tb
        # swing clearance for the rounded inner end
        sl = sl + cyl(TONGUE_H / 2 + 1.0, [rp, Y_TONGUE - G_TONGUE / 2 - CLEAR, 0],
                      [rp, Y_TONGUE + G_TONGUE / 2 + CLEAR, 0], 48)
        holes = cyl(M3 / 2, [rp, yl0 - 2, 0], [rp, yl1 + 2, 0], 32)
        for b in cp.detents.values():
            p = Ry_cone(np.deg2rad(b)) @ np.array([RHO_LOCK, 0, 0]) + [rp, 0, 0]
            holes = holes + cyl(M3 / 2, [p[0], yl0 - 2, p[2]], [p[0], yl1 + 2, p[2]], 32)
        cuts.append((sl + holes).transform(Mz))
    pad, padholes = motor_pad(ztop)
    # columns for the two M3 through-bolts that clamp the halves
    yc = 0.55 * spec.t.max() if cp.n == 2 else 0.0
    xc = 0.0 if cp.n == 2 else 0.55 * spec.W.max()
    cols = []
    for s in (-1, 1):
        c, h = column((s * xc, s * yc), zbot, ztop)
        cols.append((c ^ outer, h))
    body = body + pad + sum((c for c, _ in cols[1:]), cols[0][0])
    for a in adds:
        body = body + a
    for c in cuts:
        body = body - c
    body = body - padholes
    for _, h in cols:
        body = body - h
    return body, dict(cavity_cm3=cav.volume() / 1e3, z_top=ztop, z_bot=zbot, outer=outer)


def pitch_body(cp: Concept):
    """Seed pod along x. The pitch boss on the +x end takes the M6 axle on the pitch
    axis (z = 0) and the lock holes at each pitch detent."""
    spec = cp.body
    outer, cav = body_shell(spec)
    swap = affine(np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]]))   # y-axis → x-axis
    outer, cav = outer.transform(swap), cav.transform(swap)
    body = outer - cav
    ztop, zbot = float(spec.Ht.max()), -float(spec.Hb.max())
    xf = float(spec.t.max())                       # pod face (x)
    boss = chamfer_under(box(xf - 16.0, xf, -FLANGE_R, FLANGE_R, zbot, ztop),
                         xf, -FLANGE_R + 2)
    body = body + boss
    # trim the pod nose flat at the face (flange bears here)
    body = body ^ box(-1e3, xf, -1e3, 1e3, -1e3, 1e3)
    holes = cyl(M6_CLEAR / 2, [xf - 30, 0, 0], [xf + 1, 0, 0], 32)
    for th, phi in zip(cp.detents.values(), LOCK_PHI):
        a = np.deg2rad(phi + th)                 # flange hole k sits at φ_k when θ = 0
        p = np.array([0, LOCK_R * np.cos(a), LOCK_R * np.sin(a)])
        holes = holes + cyl(M3 / 2, [xf - 30, p[1], p[2]], [xf + 1, p[1], p[2]], 24)
    pad, padholes = motor_pad(ztop)
    c1, h1 = column((-0.55 * xf, 0), zbot, ztop)
    body = body + pad + (c1 ^ outer)
    body = body - holes - padholes - h1
    return body, dict(cavity_cm3=cav.volume() / 1e3, z_top=ztop, z_bot=zbot, outer=outer, x_face=xf)


def split_halves(body):
    """Top half printed deck-down (rotated 180° about x), bottom half keel-down."""
    top = body ^ box(-1e3, 1e3, -1e3, 1e3, 0.0, 1e3)
    bot = body ^ box(-1e3, 1e3, -1e3, 1e3, -1e3, 0.0)
    top_p = top.transform(affine(np.diag([1.0, -1.0, -1.0])))
    return top, bot, _to_bed(top_p), _to_bed(bot)


def _to_bed(man):
    lo = np.asarray(man.bounding_box()[:3])
    return man.translate([0, 0, -lo[2]])


# ═════════════════════════ assembly ═════════════════════════════════════════
def wing_frame_to_flight_hinge(cp: Concept, psi, beta, xp):
    """Wing-frame point → flight frame for a hinge wing at azimuth psi, cone beta.
    The pivot (wing-frame x = xp) lands at radius r_pivot."""
    M_pitch = affine(Rx(np.deg2rad(cp.theta)), [-xp, 0, 0])        # pitch, pivot → origin
    M_cone = affine(Ry_cone(np.deg2rad(beta)), [cp.r_pivot, 0, 0])
    return compose(affine(Rz(np.deg2rad(psi))), compose(M_cone, M_pitch))


def flange_frame_to_flight(cp: Concept, theta, xf):
    """Flange frame → flight frame for the nymph at pitch θ (about +x)."""
    return affine(Rx(np.deg2rad(theta)), [xf, 0, 0])     # the fitting is drawn at θ = 0


def build_concept(cp: Concept):
    """All printable parts (print frame) and the assembled meshes for each detent."""
    panel, pinfo = wing_panel()
    parts, asm = {}, {}
    if cp.kind == "hinge":
        cp.r_pivot = hinge_mount_geometry(cp)
        fit, xp = hinge_fitting(cp.theta)
        body, binfo = hinge_body(cp)
        top, bot, top_p, bot_p = split_halves(body)
        # fitting prints rib-face down, tongue up: wing frame x → −z
        fit_p = _to_bed(fit.transform(affine(np.array([[0, 0, 1.0], [0, 1.0, 0], [-1.0, 0, 0]]))))
        parts.update({f"{cp.name}_body_top": top_p, f"{cp.name}_body_bottom": bot_p,
                      f"{cp.name}_fitting": fit_p})
        for mode, beta in cp.detents.items():
            wings = []
            for psi in cp.azimuths:
                M = wing_frame_to_flight_hinge(cp, psi, beta, xp)
                wings.append((panel.transform(M), fit.transform(M)))
            asm[mode] = dict(body=(top, bot), wings=wings)
        geo = dict(R=cp.r_pivot + (-xp) * np.cos(np.deg2rad(cp.detents["spin"]))
                   + PANEL_L * np.cos(np.deg2rad(cp.detents["spin"])),
                   r_root=cp.r_pivot + (-xp) * np.cos(np.deg2rad(cp.detents["spin"])),
                   apex=cp.r_pivot, xp=xp)
    else:
        body, binfo = pitch_body(cp)
        xf = binfo["x_face"]
        cp.r_pivot = xf
        fit, Mw = pitch_fitting(cp.cone)
        top, bot, top_p, bot_p = split_halves(body)
        # fitting prints rib-face down: the rib's outer face plane in the flange frame
        n_out = Mw[:, :3] @ np.array([1.0, 0, 0])          # rib outward normal (coned)
        Rp = _rot_to(n_out, np.array([0, 0, -1.0]))
        fit_p = _to_bed(fit.transform(affine(Rp)))
        parts.update({f"{cp.name}_body_top": top_p, f"{cp.name}_body_bottom": bot_p,
                      f"{cp.name}_fitting": fit_p})
        for mode, th in cp.detents.items():
            Mf = flange_frame_to_flight(cp, th, xf)
            wings = [(panel.transform(compose(Mf, Mw)), fit.transform(Mf))]
            asm[mode] = dict(body=(top, bot), wings=wings)
        b = np.deg2rad(cp.cone)
        r_root = xf + FLANGE_T + NECK_L
        geo = dict(R=r_root + (RIB_T + PANEL_L) * np.cos(b), r_root=r_root + RIB_T * np.cos(b),
                   apex=r_root, xp=0.0)
    # panel prints standing on its root face: wing x → print z
    panel_p = _to_bed(panel.transform(affine(np.array([[0, 1.0, 0], [0, 0, 1.0], [1.0, 0, 0]]))))
    parts[f"{cp.name}_wing_panel"] = panel_p
    return dict(parts=parts, asm=asm, geo=geo, pinfo=pinfo, binfo=binfo, panel=panel, fit=fit)


def _rot_to(a, b):
    """Rotation taking unit vector a onto b."""
    a, b = a / np.linalg.norm(a), b / np.linalg.norm(b)
    v, c = np.cross(a, b), float(a @ b)
    if np.linalg.norm(v) < 1e-12:
        return np.eye(3) if c > 0 else np.diag([1.0, -1.0, -1.0])
    K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
    return np.eye(3) + K + K @ K * (1 / (1 + c))


def clashes(asm_mode, tol_mm3=5.0):
    """Interference volumes between parts that are not joined by design."""
    top, bot = asm_mode["body"]
    bodyU = top + bot
    out = []
    W = asm_mode["wings"]
    for i, (pn, ft) in enumerate(W):
        v = (pn ^ bodyU).volume()
        if v > tol_mm3:
            out.append((f"wing{i+1} panel × body", v))
        for j in range(i + 1, len(W)):
            for a, b, lab in ((pn, W[j][0], "panel×panel"), (pn, W[j][1], "panel×fitting"),
                              (ft, W[j][0], "fitting×panel")):
                v = (a ^ b).volume()
                if v > tol_mm3:
                    out.append((f"wing{i+1}×wing{j+1} {lab}", v))
    return out


def fitting_body_clash(asm_mode):
    """Fitting vs body: the tongue lives in the slot, so only a real overlap counts."""
    top, bot = asm_mode["body"]
    bodyU = top + bot
    return sum((ft ^ bodyU).volume() for _, ft in asm_mode["wings"])


# ═════════════════════════ masses and mass properties ═══════════════════════
def part_masses(built, rho_wing=RHO_PLA, w_wing=W_SKIN):
    P = built["parts"]
    name = next(iter(P)).split("_")[0]
    panel = P[f"{name}_wing_panel"]
    # the panel is modelled hollow: everything printed is skin/web/boss
    m_panel = rho_wing * panel.volume() * (w_wing / W_SKIN if w_wing != W_SKIN else 1.0)
    return dict(
        panel=m_panel,
        fitting=est_mass(P[f"{name}_fitting"], 1.26, 0.25),
        body_top=est_mass(P[f"{name}_body_top"], W_BODY, 0.15),
        body_bottom=est_mass(P[f"{name}_body_bottom"], W_BODY, 0.15),
    )


def _props(man, mass_g):
    V, F = _vf(man)
    p = sw.solid_props(V * 1e-3, F, 1.0)
    rho = mass_g * 1e-3 / p["vol"]
    return mass_g * 1e-3, p["cen"], p["M"] * rho


def mass_properties(cp, built, mode, masses, payload_g=0.0, hw_g=None):
    """CG and I about the CG (kg, m) of the assembled craft in a detent, with the
    electronics placed: motor+prop on the top pad, core on the bay floor."""
    A = built["asm"][mode]
    top, bot = A["body"]
    items = [_props(top, masses["body_top"]), _props(bot, masses["body_bottom"])]
    for pn, ft in A["wings"]:
        items.append(_props(pn, masses["panel"] + built["pinfo"]["spar_len"] * SPAR_G_PER_MM))
        items.append(_props(ft, masses["fitting"]))
    zt, zb = built["binfo"]["z_top"], built["binfo"]["z_bot"]
    x0 = 0.0 if cp.kind == "hinge" else -0.2 * built["binfo"]["x_face"]
    pts = [(M_PROP_G + 0.0, [0, 0, (zt + 12.0)]),                       # motor + prop above
           (M_CORE_G + payload_g, [x0, 0, (zb + W_BODY + 7.0)])]         # core on the bay floor
    hw = hw_g if hw_g is not None else hardware_g(cp)
    pts.append((hw, [0.0, 0.0, 0.0]))
    m = sum(i[0] for i in items) + sum(p[0] for p in pts) * 1e-3
    first = sum(i[0] * i[1] for i in items) + sum(p[0] * 1e-3 * np.array(p[1]) * 1e-3 for p in pts)
    cg = first / m
    S = sum(i[2] for i in items)                                        # ∫ρ x x^T about origin
    for mg, pos in pts:
        q = np.array(pos) * 1e-3
        S = S + mg * 1e-3 * np.outer(q, q)
    S = S - m * np.outer(cg, cg)                                        # about the CG
    I = np.trace(S) * np.eye(3) - S
    return dict(m=m, cg=cg, I=I, I_spin=float(I[2, 2]), r_cg=float(np.hypot(cg[0], cg[1])))


def hardware_g(cp):
    if cp.kind == "hinge":
        return cp.n * 2 * M_M3 + 2 * M_M3            # pivot + lock per wing, 2 clamp bolts
    return M_M6 + M_M3 + M_M3                         # axle, lock, 1 clamp bolt


# ═════════════════════════ aero ═════════════════════════════════════════════
def aero_cfg(cp, built, mode, cd0=0.025):
    g = built["geo"]
    if cp.kind == "hinge":
        beta = cp.detents[mode]
        R = g["apex"] + (-g["xp"] + PANEL_L) * np.cos(np.deg2rad(beta))
        r_root = g["apex"] + (-g["xp"]) * np.cos(np.deg2rad(beta))
        th = cp.theta
    else:
        beta, th = cp.cone, cp.detents[mode]
        R, r_root = g["R"], g["r_root"]
    # a radius r along the blade in the BEM is r·cos β in the disk
    cb = np.cos(np.deg2rad(beta))
    return replace(B, name=f"{cp.name} {mode}", R=R / 1e3 / cb, c_root=C_ROOT / 1e3, c_tip=C_TIP / 1e3,
                   hub_frac=(r_root / cb) / (R / cb), n_blades=cp.n, blade_coning_deg=beta,
                   theta_root_deg=th, theta_tip_deg=th, cd0=cd0)


def thrust_centre(cfg, Vd, Om, apex_m):
    """Height of the coned rotor's thrust centre with the cone apex at apex_m."""
    r, c, theta = cfg.grid()
    _, _, phi, al, U2, cl, cd, _ = sb._state(Vd, Om, cfg, r, c, theta)
    q = 0.5 * cfg.rho * U2[0] * c
    dT = sb.element_thrust(q, cl[0], cd[0], phi[0], cfg.n_blades)
    b = np.deg2rad(cfg.blade_coning_deg)
    z = np.clip(r - apex_m / np.cos(b), 0, None) * np.sin(b)
    return float(np.sum(z * dT) / np.sum(dT))


def ballistic_speed(m_kg, area_m2, cd=1.0, rho=B.rho):
    return float(np.sqrt(2 * m_kg * G / (rho * cd * area_m2)))


def plan_area(asm_mode):
    """Projected plan area (m²) of the assembly, for the non-spinning detents."""
    top, bot = asm_mode["body"]
    allp = top + bot
    for pn, ft in asm_mode["wings"]:
        allp = allp + pn + ft
    cs = allp.project()
    return cs.area() * 1e-6


def evaluate(cp, built, masses, cd0=0.025, payload_g=0.0, do_transient=True):
    rows = []
    for mode in cp.detents:
        mp = mass_properties(cp, built, mode, masses, payload_g)
        cfg = aero_cfg(cp, built, mode, cd0)
        Vd, Om, info = sb.solve(cfg, mp["m"], return_info=True)
        row = dict(concept=cp.name, mode=mode, detent=cp.detents[mode], cd0=cd0,
                   payload_extra_g=payload_g, mass_g=mp["m"] * 1e3, R_mm=cfg.R * 1e3 * np.cos(np.deg2rad(cfg.blade_coning_deg)),
                   I_spin=mp["I_spin"], r_cg_mm=mp["r_cg"] * 1e3, z_cg_mm=mp["cg"][2] * 1e3,
                   disk_loading=mp["m"] * G / (np.pi * (cfg.R * np.cos(np.deg2rad(cfg.blade_coning_deg)))**2))
        if np.isfinite(Vd):
            zT = thrust_centre(cfg, Vd, Om, built["geo"]["apex"] * 1e-3)
            row.update(autorotates=True, Vd=Vd, rpm=Om * 60 / (2 * np.pi),
                       dQ_dOmega=info["dQ_dOmega"], well_posed=info["well_posed"],
                       z_thrust_mm=zT * 1e3, pendulum_margin_mm=(zT - mp["cg"][2]) * 1e3)
            if do_transient and mode == cp.spin_mode:
                p = pk.predict(cfg, mp["m"], I_spin=mp["I_spin"], drops=(3.0, 6.0, 10.0))
                row.update(t_fall_6m=p.get("t_fall_6m"), t_fall_10m=p.get("t_fall_10m"),
                           v_last_m_10=None, spin_frac_6m=p.get("spin_frac_bottom"))
                tr = _hover_cut(cfg, mp, Vd, Om)
                row.update(cut_t_settle=tr["t_settle"], cut_alt_lost=tr["alt_lost"])
        else:
            A = plan_area(built["asm"][mode])
            row.update(autorotates=False, Vd=ballistic_speed(mp["m"], A), rpm=np.nan,
                       plan_area_cm2=A * 1e4)
        rows.append(row)
    return rows


def _hover_cut(cfg, mp, Vd, Om):
    import samara_transient as st
    tr = st.transition(cfg, pk._Mass(mp["m"], mp["I_spin"]), 0.0, Om, eq=(Vd, Om), t_max=30.0)
    return tr


def pitch_scan(cp, built, masses, thetas=np.arange(-8, 31, 2.0), cd0=0.025):
    """V_d vs wing pitch for the nymph: where does autorotation stop?"""
    out = []
    mp = mass_properties(cp, built, "spin", masses)
    for th in thetas:
        cfg = replace(aero_cfg(cp, built, "spin", cd0), theta_root_deg=th, theta_tip_deg=th)
        Vd, Om = sb.solve(cfg, mp["m"])
        out.append((float(th), Vd, Om * 60 / (2 * np.pi) if np.isfinite(Om) else np.nan))
    return out


def cone_scan(cp, built, masses, betas=(5, 10, 15, 20, 25, 30, 35, 40, 50, 60), cd0=0.025):
    out = []
    mp = mass_properties(cp, built, "spin", masses)
    for b in betas:
        cp2 = replace(cp, detents={**cp.detents, "spin": float(b)})
        cfg = aero_cfg(cp2, built, "spin", cd0)
        Vd, Om = sb.solve(cfg, mp["m"])
        out.append((float(b), Vd, Om * 60 / (2 * np.pi) if np.isfinite(Om) else np.nan))
    return out


def mass_tradeoff(cp, built, base_masses):
    """Mass vs volume: wing skin options and payload, V_d at the spin detent."""
    opts = [
        ("PLA, 2 perimeters (as built)", RHO_PLA, 1.0),
        ("PLA, 1 perimeter (0.42 mm)", RHO_PLA, 0.5),
        ("LW-PLA foamed, 2 perimeters", RHO_LWPLA, 1.0),
        ("LW-PLA foamed, 1 perimeter", RHO_LWPLA, 0.5),
    ]
    rows = []
    for lab, rho, k in opts:
        m = dict(base_masses)
        m["panel"] = base_masses["panel"] * k * rho / RHO_PLA
        f = rho / RHO_PLA
        m["body_top"] *= f
        m["body_bottom"] *= f
        mp = mass_properties(cp, built, "spin", m)
        cfg = aero_cfg(cp, built, "spin")
        Vd, Om = sb.solve(cfg, mp["m"])
        rows.append(dict(concept=cp.name, option=lab, panel_g=m["panel"], mass_g=mp["m"] * 1e3, Vd=Vd))
    return rows


def wing_centroid(panel):
    """Panel mass centroid: spanwise [mm from root] and chordwise [fraction of the
    local chord from the LE]. A samara keeps it near the LE (pitch stability)."""
    V, F = _vf(panel)
    p = sw.solid_props(V, F, 1.0)
    x, y = p["cen"][0], p["cen"][1]
    c = C_ROOT + (C_TIP - C_ROOT) * x / PANEL_L
    return dict(x_mm=float(x), chord_frac=float(0.25 + y / c))


def thin_plate_reference(cp, built):
    """The same planform as the drop kit's thin solid plate (1.6→0.8 mm) at full
    size, same body/electronics: what the thick wing costs."""
    x, c, _ = panel_stations(200)
    area = float(np.trapezoid(c, x))                     # mm²
    plate_g = RHO_PLA * area * 0.5 * (pk.T_LE + pk.T_TE) * 0.9   # mean thickness
    return area, plate_g



# ═════════════════════════ drop-test hook (drop_analysis.py) ════════════════
_BUILT = {}


def drop_model(design, blade_g=None, body_g=None, total_g=None, rho=None):
    """Model inputs for a weighed hybrid prototype in a drop log. `design` is
    'tymbal', 'tymbal:steep', 'nymph:spin', ... blade_g = ONE wing as flown
    (panel + spar + fitting), body_g = both body halves; whatever else the craft
    weighs (electronics, ballast, screws) goes on the bay floor. Returns
    (cfg, m_kg, I_spin, wing_area_mm2)."""
    name, _, mode = design.partition(":")
    mode = mode or "spin"
    if name not in _BUILT:
        cp = concepts()[name]
        _BUILT[name] = (cp, build_concept(cp))
    cp, built = _BUILT[name]
    if mode not in cp.detents:
        raise ValueError(f"{name} has no detent {mode!r} (one of {', '.join(cp.detents)})")
    if mode in ("stow", "feather"):
        raise ValueError(f"{design}: a non-spinning detent; drop analysis compares autorotation "
                         "only (use a spinning detent: spin, fast or steep)")
    ms = dict(part_masses(built))
    spar = built["pinfo"]["spar_len"] * SPAR_G_PER_MM
    if blade_g and np.isfinite(blade_g):
        k = (blade_g - spar) / (ms["panel"] + ms["fitting"])
        ms["panel"] *= k
        ms["fitting"] *= k
    if body_g and np.isfinite(body_g):
        k = body_g / (ms["body_top"] + ms["body_bottom"])
        ms["body_top"] *= k
        ms["body_bottom"] *= k
    base = mass_properties(cp, built, mode, ms, payload_g=0.0, hw_g=0.0)
    m_kg = total_g * 1e-3 if total_g else base["m"]
    # electronics are not fitted for a drop: everything beyond wings + body sits on the floor
    extra = m_kg * 1e3 - (base["m"] * 1e3 - M_PROP_G - M_CORE_G)
    mp = mass_properties(cp, built, mode, ms, payload_g=extra - M_PROP_G - M_CORE_G, hw_g=0.0)
    cfg = aero_cfg(cp, built, mode)
    if rho is not None:
        cfg = replace(cfg, rho=rho)
    x, c, _ = panel_stations(200)
    return cfg, mp["m"], mp["I_spin"], float(np.trapezoid(c, x))


# ═════════════════════════ render ═══════════════════════════════════════════
COLORS = dict(body="#6b5a3e", wing="#4f9a72", fit="#c9a227")


def _raster(groups, view_R, W=900, H=900, light=(-0.35, -0.45, 0.82), bg=1.0, margin=0.06):
    """Tiny z-buffer renderer (numpy): flat-shaded triangles, orthographic view.
    groups = [(V, F, rgb)], view_R = 3×3 rotation into camera (x right, y up, z to eye)."""
    light = np.asarray(light) / np.linalg.norm(light)
    allP = np.vstack([V[np.unique(F)] @ view_R.T for V, F, _ in groups])
    lo, hi = allP[:, :2].min(0), allP[:, :2].max(0)
    span = (hi - lo).max() * (1 + 2 * margin)
    mid = (lo + hi) / 2
    sc = min(W, H) / span
    img = np.full((H, W, 3), bg)
    zb = np.full((H, W), -np.inf)
    for V, F, rgb in groups:
        P = V @ view_R.T
        X = (P[:, 0] - mid[0]) * sc + W / 2
        Y = H / 2 - (P[:, 1] - mid[1]) * sc
        Z = P[:, 2]
        n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
        n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        n[n[:, 2] < 0] *= -1                                   # two-sided
        sh = 0.30 + 0.62 * np.clip(n @ light, 0, 1) + 0.12 * n[:, 2] ** 8
        for f, s_ in zip(F, sh):
            x, y, z = X[f], Y[f], Z[f]
            x0, x1 = int(max(np.floor(x.min()), 0)), int(min(np.ceil(x.max()), W - 1))
            y0, y1 = int(max(np.floor(y.min()), 0)), int(min(np.ceil(y.max()), H - 1))
            if x1 < x0 or y1 < y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if abs(d) < 1e-12:
                continue
            l0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
            l1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
            l2 = 1 - l0 - l1
            ins = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6)
            if not ins.any():
                continue
            zz = l0 * z[0] + l1 * z[1] + l2 * z[2]
            sub = zb[y0:y1 + 1, x0:x1 + 1]
            upd = ins & (zz > sub)
            sub[upd] = zz[upd]
            img[y0:y1 + 1, x0:x1 + 1][upd] = np.clip(np.asarray(rgb) * s_, 0, 1)
    # thin dark outline where depth jumps (silhouettes and part edges)
    zf = np.where(np.isfinite(zb), zb, zb[np.isfinite(zb)].min() - 50 if np.isfinite(zb).any() else 0)
    gy_, gx_ = np.gradient(zf)
    edge = (np.hypot(gx_, gy_) > 2.0 / sc * 6) | (np.isfinite(zb) ^ np.roll(np.isfinite(zb), 1, 0)) \
        | (np.isfinite(zb) ^ np.roll(np.isfinite(zb), 1, 1))
    img[edge] *= 0.35
    return img


def _view(elev, azim):
    a, e = np.deg2rad(azim), np.deg2rad(elev)
    eye = np.array([np.cos(e) * np.cos(a), np.cos(e) * np.sin(a), np.sin(e)])
    zc = eye
    xc = np.cross([0, 0, 1.0], zc); xc /= np.linalg.norm(xc)
    yc = np.cross(zc, xc)
    return np.vstack([xc, yc, zc])


def _groups_for(built, mode):
    import matplotlib.colors as mc
    A = built["asm"][mode]
    top, bot = A["body"]
    g = [(top + bot, COLORS["body"])]
    for pn, ft in A["wings"]:
        g += [(pn, COLORS["wing"]), (ft, COLORS["fit"])]
    out = []
    for man, col in g:
        V, F = _vf(man)
        out.append((V, F, np.array(mc.to_rgb(col))))
    return out


def render_concept(cp, built, path, modes=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    modes = modes or list(cp.detents)
    fig, axs = plt.subplots(1, len(modes), figsize=(5.0 * len(modes), 5.2))
    axs = np.atleast_1d(axs)
    for ax, mode in zip(axs, modes):
        ax.imshow(_raster(_groups_for(built, mode), _view(24, -58), 760, 760))
        ax.set_axis_off()
        lab = "cone β" if cp.kind == "hinge" else "pitch θ"
        ax.set_title(f"{cp.name} · {mode}  ({lab} = {cp.detents[mode]:g}°)", fontsize=12)
    fig.suptitle(f"{cp.name}: {cp.blurb}  (R ≈ {built['geo']['R']:.0f} mm)", fontsize=12)
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def render_closeup(cp, built, path):
    """Body and wing roots, spin detent, from above and from the side."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    g = _groups_for(built, cp.spin_mode)
    clip = 80.0 if cp.kind == "hinge" else 120.0
    cx = 0.0 if cp.kind == "hinge" else built["binfo"]["x_face"] * 0.4
    gg = []
    for V, F, c in g:
        keep = np.all(np.abs(V[F][:, :, 0] - cx) < clip, axis=1) & np.all(np.abs(V[F][:, :, 1]) < clip, axis=1)
        if keep.any():
            gg.append((V, F[keep], c))
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.4))
    axs[0].imshow(_raster(gg, _view(38, -50), 800, 800)); axs[0].set_title("roots and body (spin detent)")
    axs[1].imshow(_raster(gg, _view(-28, -120), 800, 800)); axs[1].set_title("from below: keel bay and clamp bolts")
    for a in axs:
        a.set_axis_off()
    fig.tight_layout()
    fig.savefig(path, dpi=100)
    plt.close(fig)


def render_section(path):
    """Wing section at root and tip: skins, web, spar, bays."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    panel, info = wing_panel()
    fig, axs = plt.subplots(2, 1, figsize=(9, 4.4))
    from matplotlib.path import Path
    from matplotlib.patches import PathPatch
    for ax, x in zip(axs, (6.0, PANEL_L * 0.75)):
        sl = panel.transform(affine(np.array([[0, 1.0, 0], [0, 0, 1.0], [1.0, 0, 0]]))).slice(x)
        verts, codes = [], []
        for poly in sl.to_polygons():
            P = np.asarray(poly)
            verts += list(P) + [P[0]]
            codes += [Path.MOVETO] + [Path.LINETO] * (len(P) - 1) + [Path.CLOSEPOLY]
            ax.plot(np.r_[P[:, 0], P[0, 0]], np.r_[P[:, 1], P[0, 1]], color="k", lw=0.5)
        ax.add_patch(PathPatch(Path(np.array(verts), codes), facecolor="#4f9a72", lw=0))
        ax.set_aspect("equal")
        ax.autoscale_view()
        ax.set_title(f"wing section {x:.0f} mm from the root: 0.84 mm skins, web at ¼ chord, "
                     f"6 mm spar; front bay open at the root, aft bay sealed (mm)", fontsize=9)
    fig.tight_layout()
    fig.savefig(path, dpi=130)
    plt.close(fig)


# ═════════════════════════ plates ═══════════════════════════════════════════
def plate_objects(parts_list, bed=BED, gap=8.0):
    """Shelf-pack parts (print frame) on the bed. Raises if they do not fit."""
    placed, x, y, row_h = [], gap, gap, 0.0
    for name, man in parts_list:
        V, F = _vf(man)
        lo, hi = V.min(0), V.max(0)
        w, h = (hi - lo)[0], (hi - lo)[1]
        if x + w > bed[0] - gap:
            x, y, row_h = gap, y + row_h + gap, 0.0
        if y + h > bed[1] - gap:
            raise ValueError(f"{name} does not fit the plate")
        placed.append((name, V - [lo[0], lo[1], lo[2]] + [x, y, 0.0], F))
        x += w + gap
        row_h = max(row_h, h)
    return placed


# ═════════════════════════ main build ═══════════════════════════════════════
OVH_DEG = 40.0               # a downward face flatter than this (from horizontal) needs support
OVH_MAX = 150.0              # mm²: allowance for bridges (hole roofs, the wing tip cap)


def overhang_area(man):
    """Area [mm²] of downward faces flatter than OVH_DEG that are not on the bed, in the
    part's print orientation. Bridges over holes and bays make up the small remainder."""
    V, F = _vf(man)
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    a = 0.5 * np.linalg.norm(n, axis=1)
    nz = n[:, 2] / (2 * a + 1e-12)
    off_bed = V[F][:, :, 2].min(1) > 0.3
    return float(a[(nz < -np.cos(np.deg2rad(OVH_DEG))) & off_bed].sum())


def checks_for(built):
    probs = []
    for nm, man in built["parts"].items():
        rep = report(man)
        if overhang_area(man) > OVH_MAX:
            probs.append(f"{nm}: {overhang_area(man):.0f} mm² of unsupported overhang")
        e = rep["extent_mm"]
        if not rep["watertight"]:
            probs.append(f"{nm}: not watertight")
        if e[2] > Z_MAX or not pk.fits_bed(e) or max(e[:2]) > BED[0]:
            probs.append(f"{nm}: {e.round(0)} mm exceeds the A1 build volume")
    return probs


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--no-predict", action="store_true")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--only", default=None, help="comma list of concepts")
    a = ap.parse_args()
    run(not a.no_predict, not a.no_render, a.only.split(",") if a.only else None)


def run(do_predict=True, do_render=True, only=None, out=OUT):
    (out / "stl").mkdir(parents=True, exist_ok=True)
    (out / "3mf").mkdir(parents=True, exist_ok=True)
    CP = concepts()
    names = only or list(CP)
    results = dict(rows=[], trade=[], scans={}, parts={}, problems=[], clash={}, info={})
    panel_written = False
    for name in names:
        cp = CP[name]
        built = build_concept(cp)
        masses = part_masses(built)
        if cp.kind == "pitch" and do_predict:
            results["scans"][f"{name}_pitch"] = pitch_scan(cp, built, masses)
        if cp.kind == "hinge":
            # largest clash-free stow angle (quad wings meet when folded straight up)
            stow = cp.detents["stow"]
            while clashes(built["asm"]["stow"]) and stow > 40:
                stow -= 5.0
                cp.detents["stow"] = stow
                built = build_concept(cp)
            masses = part_masses(built)
            if do_predict:
                results["scans"][f"{name}_cone"] = cone_scan(cp, built, masses)
        results["problems"] += checks_for(built)
        for mode in cp.detents:
            c = clashes(built["asm"][mode])
            fb = fitting_body_clash(built["asm"][mode])
            results["clash"][f"{name}/{mode}"] = (c, fb)
            if c:
                results["problems"].append(f"{name}/{mode}: {c}")
        for nm, man in built["parts"].items():
            if nm.endswith("wing_panel"):
                if panel_written:
                    continue
                nm = "wing_panel"
                panel_written = True
            V, F = _vf(man)
            sw.write_binary_stl(out / "stl" / f"{nm}.stl", V, F, name=f"sycamore hybrid {nm} mm", units=1.0)
            results["parts"][nm] = dict(rep=report(man), ovh=overhang_area(man))
        results["info"][name] = dict(masses=masses, geo=built["geo"], pinfo=built["pinfo"],
                                     cavity_cm3=built["binfo"]["cavity_cm3"],
                                     wing_cav_cm3=built["pinfo"]["cav_vol"] / 1e3,
                                     hw_g=hardware_g(cp), detents=dict(cp.detents), n=cp.n,
                                     blurb=cp.blurb, kind=cp.kind, r_pivot=cp.r_pivot,
                                     wing_cg=wing_centroid(built["panel"]))
        # plates: body halves + fittings; wings on their own plate (they stand 240 mm tall)
        P = built["parts"]
        plate = [(f"{name}_body_top", P[f"{name}_body_top"]), (f"{name}_body_bottom", P[f"{name}_body_bottom"])]
        plate += [(f"{name}_fitting_{i+1}", P[f"{name}_fitting"]) for i in range(cp.n)]
        try:
            pk.write_3mf(out / "3mf" / f"{name}_body_fittings.3mf", plate_objects(plate))
        except ValueError as e:
            results["problems"].append(f"{name} plate: {e}")
        try:
            pk.write_3mf(out / "3mf" / f"{name}_wings.3mf",
                         plate_objects([(f"wing_panel_{i+1}", P[f"{name}_wing_panel"]) for i in range(min(cp.n, 4))]))
        except ValueError as e:
            results["problems"].append(f"{name} wings plate: {e}")
        if do_predict:
            for cd0 in (0.025, 0.040):
                results["rows"] += evaluate(cp, built, masses, cd0=cd0, do_transient=(cd0 == 0.025))
            for extra in (10.0, 25.0, 50.0):
                results["rows"] += [r for r in evaluate(cp, built, masses, payload_g=extra, do_transient=False)
                                    if r["mode"] == cp.spin_mode]
            results["trade"] += mass_tradeoff(cp, built, masses)
            area, plate_g = thin_plate_reference(cp, built)
            m2 = dict(masses); m2["panel"] = plate_g
            mp = mass_properties(cp, built, "spin", m2)
            Vd, _ = sb.solve(aero_cfg(cp, built, "spin"), mp["m"])
            results["trade"].append(dict(concept=name, option="reference: thin solid plate 1.6→0.8 mm (no volume)",
                                         panel_g=plate_g, mass_g=mp["m"] * 1e3, Vd=Vd))
        if do_render:
            render_concept(cp, built, out / f"render_{name}.png")
            render_closeup(cp, built, out / f"render_{name}_closeup.png")
        print(f"[{name}] done", flush=True)
    if do_render:
        render_section(out / "render_wing_section.png")
    write_report(results, out)
    print((out / "HYBRID_KIT.md").read_text())
    return results


# ═════════════════════════ report ═══════════════════════════════════════════
def _f(v, fmt="{:.2f}"):
    try:
        return fmt.format(v) if v is not None and np.isfinite(v) else "–"
    except (TypeError, ValueError):
        return str(v)


def write_report(res, out):
    rows = res["rows"]
    if rows:
        cols = sorted({k for r in rows for k in r})
        with open(out / "hybrid.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            for r in rows:
                w.writerow({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in r.items()})
    L = ["# Cicada × samara hybrid prototypes — full size (generated by `04_cad/hybrid_kit.py`)", "",
         "All STL in millimetres, PLA unless noted. Masses are estimates: weigh the parts. "
         "Design notes, print settings and the drop-test plan are in `HYBRID.md`.", "",
         "## Concepts", "",
         "| concept | wings | mechanism | detents | span R [mm] | body bay [cm³] | wing bays [cm³ per wing] | wing CG [% chord] |",
         "|---|---|---|---|---|---|---|---|"]
    for nm, I in res["info"].items():
        det = ", ".join(f"{k} {v:g}°" for k, v in I["detents"].items())
        L.append(f"| {nm} | {I['n']} | {I['blurb']} | {det} | {I['geo']['R']:.0f} | "
                 f"{I['cavity_cm3']:.0f} | {I['wing_cav_cm3']:.0f} | {100 * I['wing_cg']['chord_frac']:.0f} |")
    L += ["", "## Parts", "", f"Overhang: downward faces flatter than {OVH_DEG:.0f}° off the bed, in the print "
          "orientation of the STL (what is left is bridging over holes and the wing tip cap).", "",
          "| file | watertight | size x × y × z [mm] | overhang [mm²] | print |", "|---|---|---|---|---|"]
    for nm, p in res["parts"].items():
        e = p["rep"]["extent_mm"]
        how = ("standing on its root face, 2 walls, 0 % infill, brim" if nm == "wing_panel" else
               "deck down, 2 walls, 15 % gyroid" if "body" in nm else "rib face down, 3 walls, 25 % gyroid")
        L.append(f"| stl/{nm}.stl | {'yes' if p['rep']['watertight'] else 'NO'} | "
                 f"{e[0]:.0f} × {e[1]:.0f} × {e[2]:.0f} | {p['ovh']:.0f} | {how} |")
    L += ["", "## Mass budget (as built: PLA, 2-perimeter wing skins)", "",
          "| concept | panel [g] ×n | spar [g] ×n | fitting [g] ×n | body [g] | hardware [g] | "
          "electronics [g] | total [g] |", "|---|---|---|---|---|---|---|---|"]
    for nm, I in res["info"].items():
        ms, n = I["masses"], I["n"]
        sp = I["pinfo"]["spar_len"] * SPAR_G_PER_MM
        body = ms["body_top"] + ms["body_bottom"]
        tot = n * (ms["panel"] + sp + ms["fitting"]) + body + I["hw_g"] + M_PROP_G + M_CORE_G
        L.append(f"| {nm} | {ms['panel']:.1f} ×{n} | {sp:.1f} ×{n} | {ms['fitting']:.1f} ×{n} | {body:.1f} | "
                 f"{I['hw_g']:.1f} | {M_PROP_G + M_CORE_G:.1f} | {tot:.0f} |")
    if rows:
        L += ["", "## Flight check per detent (01_aero BEM, coned pendulum, transients)", "",
              "cd0 0.025 is the project's thin-plate LEV section; 0.040 brackets the extra drag of a "
              "thick section. Non-spinning detents show a ballistic estimate (C_D 1.0 on the plan area). "
              "Pendulum margin > 0 means the CG hangs below the thrust centre (stable).", "",
              "| concept | mode | detent | cd0 | mass [g] | V_d [m/s] | RPM | pendulum margin [mm] | "
              "dQ/dΩ | hover-cut settle [s] / alt lost [m] | 6 m drop from rest [s] |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            if r.get("payload_extra_g", 0) > 0:
                continue
            vd = _f(r["Vd"]) + ("" if r.get("autorotates") else " (ballistic, no spin)")
            L.append(f"| {r['concept']} | {r['mode']} | {r['detent']:g}° | {r['cd0']:.3f} | {r['mass_g']:.0f} | "
                     f"{vd} | {_f(r.get('rpm'), '{:.0f}')} | {_f(r.get('pendulum_margin_mm'), '{:+.1f}')} | "
                     f"{_f(r.get('dQ_dOmega'), '{:.2e}')} | "
                     f"{_f(r.get('cut_t_settle'), '{:.1f}')} / {_f(r.get('cut_alt_lost'), '{:.1f}')} | "
                     f"{_f(r.get('t_fall_6m'))} |")
        L += ["", "### Payload capacity (spin detent, cd0 0.025)", "",
              "| concept | extra payload [g] | mass [g] | V_d [m/s] | RPM |", "|---|---|---|---|---|"]
        for r in rows:
            if r.get("payload_extra_g", 0) > 0:
                L.append(f"| {r['concept']} | +{r['payload_extra_g']:.0f} | {r['mass_g']:.0f} | "
                         f"{_f(r['Vd'])} | {_f(r.get('rpm'), '{:.0f}')} |")
    if res["trade"]:
        L += ["", "## Mass vs volume: what the thick wing costs, and how to win it back", "",
              "Spin detent, same body and electronics; only the wing skin / material changes.", "",
              "| concept | wing option | panel [g] | craft [g] | V_d [m/s] |", "|---|---|---|---|---|"]
        for t in res["trade"]:
            L.append(f"| {t['concept']} | {t['option']} | {t['panel_g']:.1f} | {t['mass_g']:.0f} | {_f(t['Vd'])} |")
    for key, scan in res["scans"].items():
        lab = "pitch θ" if key.endswith("pitch") else "cone β"
        L += ["", f"### {key.split('_')[0]}: V_d vs {lab} (as-built mass)", "",
              f"| {lab} [°] | V_d [m/s] | RPM |", "|---|---|---|"]
        for a, vd, rpm in scan:
            L.append(f"| {a:g} | {_f(vd)} | {_f(rpm, '{:.0f}')} |")
    L += ["", "## Checks", ""]
    for k, (c, fb) in res["clash"].items():
        L.append(f"- {k}: part collisions {'none' if not c else c}; fitting inside body "
                 f"{fb:.1f} mm³ (tongue in its slot)")
    L += [f"- PROBLEM: {p}" for p in res["problems"]] or ["- All parts watertight, inside the A1 build volume, "
                                                         "and printable without supports in their STL orientation."]
    (out / "HYBRID_KIT.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
