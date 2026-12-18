"""
Natural-shape samara drop models — Project Samara, 04_cad.

Wing structure (2026-12-18): the wing is a smooth heightfield, not stacked slabs: a
bulbous golden-section spine along the leading edge (midrib for ash / tulip tree) that
slopes in one streamlined run into a thin membrane, carried by branching veins and a
marginal vein along the ragged free edge. See wing_field() and SPECIES.md.
Later the same day: the maple spines are hollow, thin skins over a filleted, graded
lattice (spine_lattice.py; --solid-spine for the old solid spine), and the plates come
again as experimental Bambu Studio projects whose modifiers lay the membrane's print
lines along the veins (vein_infill.py, bambu3mf.py → species/3mf/vein/).

The drop kit (print_kit.py) and the hybrid prototypes (hybrid_kit.py) fly simplified
blades on a printed hub. This module prints whole samaras instead: one piece per seed,
outline, leading-edge vein, venation and seed nut taken from published measurements of
real species, enlarged so that a 0.4 mm nozzle can print the wing, and ballasted in the
nut so the print obeys the same similarity law as the natural seed.

Species (natural-size numbers and their sources are in SPECIES below and in
species/SPECIES.md):
  acer_pseudoplatanus       sycamore maple, single samara ("Sycamore A", the seed the
                            repo's BEM is validated on)                  autorotates
  acer_platanoides          Norway maple, single samara                   autorotates
  fraxinus_americana        white ash                                     rolls + precesses
  liriodendron_tulipifera   tulip tree                                    rolls + precesses
  acer_pseudoplatanus_pair  sycamore double samara, wings at 90°
  acer_platanoides_pair     Norway maple double samara, wings at 180°

Similarity. A samara enlarged k times with the same shape and the same density
distribution would weigh k³ times as much and fall √k times faster (Froude scaling;
the seed's descent is weight against dynamic pressure, V ∝ √(m g / ρ A)). The printed
wing cannot be k times as thick as the natural one, so instead: the wing prints as thin
as the printer allows (a 0.44 mm membrane, three layers at 0.12 mm Fine on a 0.2 mm
first layer), and the nut has an open pocket that takes ballast (lead shot, steel BBs,
tungsten putty) until the print weighs m_nat·k³. For the maples, k is chosen so that the
ballasted print also puts its centre of mass where the natural seed has it (≈28 % of the
length from the nut end, Nave et al. 2021), which sets the trim pitch the seed flies at.
For ash and tulip tree no centre-of-mass measurement was found; k is set by print size.

Predictions for each print:
  * similarity:  V = V_nat·√k·√(m/m_nat k³), RPM = RPM_nat/√k (the measured natural
                 values carried up by Froude scaling) — every species.
  * BEM:         the repo's blade-element model (samara_bem, validated on Sycamore A)
                 run on THIS outline's chord distribution — maples only. The rolling
                 samaras (ash, tulip tree) spin about their own span and the BEM rotor
                 model does not describe them.

What is faithful and what is not is listed in species/SPECIES.md (generated) and
04_cad/print/DROP_TEST.md.

Run:  python 04_cad/species_kit.py                 # all species, plates, renders
      python 04_cad/species_kit.py --no-predict    # geometry only
Out:  04_cad/species/stl/*.stl, 04_cad/species/3mf/*.3mf, 04_cad/species/SPECIES.md,
      04_cad/species/species.csv, 04_cad/species/render_<species>.png, lineup.png
Needs: numpy, scipy, matplotlib, manifold3d.
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import sys
from dataclasses import dataclass, field, replace

import numpy as np

import spine_lattice as sl
import vein_infill as vi

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import print_kit as pk                   # noqa: E402  (mesh helpers, 3MF, predictions)
import samara_wireframe as sw            # noqa: E402
import samara_bem as sb                  # noqa: E402

OUT = HERE / "species"

# ── print choices (Bambu Lab A1, 0.4 mm nozzle, "0.12 mm Fine": 0.2 mm first layer) ──
T_MEM = 0.44      # wing membrane: 0.20 + 2 × 0.12 mm (3 layers)
W_RIB = 0.9       # narrowest vein (two extrusion lines)
PHI = (1 + 5 ** 0.5) / 2   # golden ratio: sets the spine's cross-section (see spine_t)
SHELL = 1.6       # top + bottom solid shell; thicker parts of the wing get infill inside
DX_FIELD = 0.25   # heightfield grid [mm at print scale]
# veins (print scale, mm): (width, height above the membrane) by branching generation
VEIN_GEN = [(1.3, 0.40), (1.05, 0.32), (0.9, 0.24)]
RIM = (1.2, 0.20)  # trailing-edge marginal vein (width, height above the membrane)
SPINE_SCALE = 1.0  # multiplies every species' spine_t (--spine-scale: < 1 lighter, closer
                   # to similar mass; 1 = the bulbous spine of the reference photographs)
LATTICE = sl.DEFAULT  # hollow spine with a filleted, graded lattice (spine_lattice.py);
#                       None (--solid-spine) = the old solid shell + slicer infill
MESH_TOL = 0.02    # mesh simplification tolerance [mm] (keeps the STL files small)
NUT_WALL = 1.2    # nut wall around the ballast pocket
NUT_FLOOR = 0.8   # pocket floor
POCKET_FRAC = 0.6  # pocket half-axes ÷ nut half-axes
NUT_INFILL = 0.15  # nut infill (the kit's 15 % gyroid); the wing is all shell anyway
RHO_PLA = pk.RHO_PLA
# ballast packing densities [g/mm³] (loose fill in the pocket; weigh, don't trust these)
BALLAST = {"lead shot": 6.6e-3, "steel BBs": 4.6e-3, "tungsten putty": 10.0e-3}


# ── natural samaras: published numbers ─────────────────────────────────────
@dataclass
class Species:
    key: str
    name: str
    L: float                 # samara length, nut end to wing tip [mm]
    area: float              # projected area of the whole samara [mm²]
    mass: float              # [mg]
    Vd: float                # still-air descent speed [m/s]
    rpm: float               # natural spin (maples: about the vertical axis;
                             #               ash/tulip: roll about the span) [rev/min]
    mode: str                # "autorotation" | "rolling"
    refs: list
    x_cg: float | None = None    # centre of mass from the nut end, fraction of L
    # outline (fractions of L unless noted). These are the shape choices this module
    # makes to match the numbers above: see SPECIES.md for which are measured.
    nut_len: float = 0.22    # seed/nut length
    nut_wid: float = 0.16    # nut width (in plane)
    nut_t: float = 0.10      # nut thickness (out of plane)
    wing_x0: float = 0.15    # where the wing membrane begins
    neck: float = 0.40       # chord at wing_x0 ÷ max chord
    x_max: float = 0.70      # where the chord is largest (fraction of the wing length)
    tip_p: float = 2.0       # tip closure: 2 = round (elliptic), ~1.3 = acute
    le_frac: float = 0.0     # 0: straight leading edge on one side (maple); 0.5: symmetric
    le_bow: float = 0.015    # leading-edge bow [fraction of L]
    seed_body: bool = False  # ash/tulip: slender seed body on the centre line
    n_ribs: int = 13         # primary veins leaving the spine (each forks once or twice)
    spine_t: float = 1.10    # spine (leading-edge vein bundle / midrib) crest thickness at
                             # the wing root, natural size [mm]; φ² thinner at the tip
    vein_sweep: float = 0.24  # how far (fraction of wing length) a root vein runs toward
                             # the tip before it meets the trailing edge
    edge_amp: float = 0.014  # trailing-edge raggedness, RMS ÷ max chord
    n_nicks: int = 3         # small tears in the trailing edge
    k_choice: str = "cg"     # "cg": k from the centre-of-mass target; "size": from target_len
    target_len: float = 170.0
    pair_angle: float | None = None   # double samara: angle between the two wings [deg]
    notes: str = ""


REF = {
    "JR24": "Jung & Rezgui 2024, R. Soc. Open Sci. 11:240758, doi:10.1098/rsos.240758 "
            "(Table 1, sycamore A: R 4.47 cm, area 4.99 cm², 232 mg, V_d 0.97 m/s, 857 rpm, "
            "coning 19.4°)",
    "N21": "Nave et al. 2021, Biomimetics 6(2):23, doi:10.3390/biomimetics6020023 (Norway "
           "maple: length 5.65 cm, 102.4 mg, wing loading 2.09 N/m², CoM 28.5 % from the "
           "seed end, 81.4 rad/s, V_d 1.10 m/s)",
    "SD25": "Schaeffer & Dickerson 2025, J. R. Soc. Interface 22:20250391, "
            "doi:10.1098/rsif.2025.0391 (Table 1: rolling samaras, mass, area, thickness, "
            "V_d, roll rate; tulip-tree span 3.6 cm)",
    "AB17": "Atha & Boom 2017, Field Guide to the Ash Trees of Northeastern United States, "
            "NYBG (white ash samara 2.5–5 cm × 3–6 mm, plump cylindrical seed body, wing "
            "extending < 1/3 along it)",
    "WPp":  "Wikipedia, Acer pseudoplatanus (seeds 5–10 mm diameter, wing 20–40 mm, wings "
            "at about right angles)",
    "WPn":  "Wikipedia, Norway maple (wings 3–5 cm, approaching 180°, seeds disc-shaped "
            "10–15 mm across, 3 mm thick)",
    "IW":   "Illinois Wildflowers, tulip tree (samara about 1½ in, 1 seed at the bottom, "
            "long membranous wing above)",
    "S24":  "Schaeffer et al. 2024, Commun. Biol. 7:248, doi:10.1038/s42003-024-05913-3 "
            "(maple flight robust to shape perturbation; chord/span 0.25–0.34 across Acer)",
}

SPECIES = {
    "acer_pseudoplatanus": Species(
        "acer_pseudoplatanus", "Sycamore maple (Acer pseudoplatanus), 'Sycamore A'",
        L=44.7, area=499.0, mass=232.0, Vd=0.97, rpm=857.0, mode="autorotation",
        refs=["JR24", "WPp", "N21"], x_cg=0.28,
        nut_len=0.20, nut_wid=0.17, nut_t=0.13, wing_x0=0.12, neck=0.45, x_max=0.62,
        notes="x_cg = 28 % is the Norway-maple value (Nave 2021); no sycamore value found."),
    "acer_platanoides": Species(
        "acer_platanoides", "Norway maple (Acer platanoides)",
        L=56.5, area=102.4e-6 * 9.81 / 2.09 * 1e6, mass=102.4, Vd=1.10,
        rpm=81.4 * 60 / (2 * np.pi), mode="autorotation", refs=["N21", "WPn"], x_cg=0.285,
        nut_len=0.22, nut_wid=0.22, nut_t=0.053, wing_x0=0.14, neck=0.40, x_max=0.62,
        spine_t=0.75,
        notes="Area from Nave's wing loading (m g / A = 2.09 N/m²). Nut 12.5 mm disc, 3 mm thick."),
    "fraxinus_americana": Species(
        "fraxinus_americana", "White ash (Fraxinus americana)",
        L=35.0, area=186.7, mass=39.0, Vd=1.31, rpm=442.6 * 60 / (2 * np.pi), mode="rolling",
        refs=["SD25", "AB17"], nut_len=0.36, nut_wid=0.075, nut_t=0.07, wing_x0=0.24,
        neck=0.20, x_max=0.75, tip_p=2.0, le_frac=0.5, le_bow=0.0, seed_body=True, n_ribs=9,
        spine_t=0.55, vein_sweep=0.16, edge_amp=0.02,
        k_choice="size", target_len=170.0,
        notes="L = 35 mm chosen inside the guide's 25–50 mm so that area/L (5.3 mm) sits in its "
              "3–6 mm width range. Seed-body length 36 % of L is a shape choice."),
    "liriodendron_tulipifera": Species(
        "liriodendron_tulipifera", "Tulip tree (Liriodendron tulipifera)",
        L=36.0, area=214.1, mass=47.0, Vd=1.48, rpm=503.5 * 60 / (2 * np.pi), mode="rolling",
        refs=["SD25", "IW"], nut_len=0.33, nut_wid=0.09, nut_t=0.08, wing_x0=0.10,
        neck=0.20, x_max=0.55, tip_p=1.35, le_frac=0.5, le_bow=0.0, seed_body=True, n_ribs=9,
        spine_t=0.6, vein_sweep=0.20, edge_amp=0.016,
        k_choice="size", target_len=170.0,
        notes="Span 36 mm (Schaeffer & Dickerson). Lanceolate wing with an acute tip and the "
              "seed in the lower third are shape choices from the flora description."),
}
SPECIES["acer_pseudoplatanus_pair"] = replace(
    SPECIES["acer_pseudoplatanus"], key="acer_pseudoplatanus_pair",
    name="Sycamore maple double samara (wings at 90°)", mass=2 * 232.0, area=2 * 499.0,
    Vd=np.nan, rpm=np.nan, mode="pair", pair_angle=90.0, k_choice="fit",
    notes="Pairs usually split before they fall; no published descent data for an intact "
          "pair was found, so this print has no prediction.")
SPECIES["acer_platanoides_pair"] = replace(
    SPECIES["acer_platanoides"], key="acer_platanoides_pair",
    name="Norway maple double samara (wings at 180°)", mass=2 * 102.4,
    area=2 * SPECIES["acer_platanoides"].area, Vd=np.nan, rpm=np.nan, mode="pair",
    pair_angle=180.0, k_choice="fit",
    notes="Flies as a two-bladed rotor about the joined nuts; BEM only (2 blades, no cone), "
          "no natural data.")


# ── outline ────────────────────────────────────────────────────────────────
def chord_shape(xi, sp):
    """Chord ÷ max chord along the wing, xi = 0 at the wing start, 1 at the tip."""
    xi = np.clip(xi, 0.0, 1.0)
    up = sp.neck + (1 - sp.neck) * np.sin(0.5 * np.pi * np.clip(xi / sp.x_max, 0, 1)) ** 1.5
    u = np.clip((xi - sp.x_max) / (1 - sp.x_max), 0, 1)
    down = np.clip(1 - u ** sp.tip_p, 0, 1) ** (1 / sp.tip_p)
    return np.where(xi <= sp.x_max, up, down)


def _ragged(sp, xi, c_max):
    """Trailing-edge raggedness [natural mm] at xi (0 wing start … 1 tip): a 1/f-ish
    wobble plus a few small nicks, the same every run (seeded by the species name).
    Real samaras dry out and fray at the thin edge; the leading-edge vein stays smooth."""
    rng = np.random.default_rng(sum(map(ord, sp.key.replace("_pair", ""))))
    f = np.arange(3, 32)
    a = f ** -1.2 * rng.normal(1.0, 0.3, f.size)
    ph = rng.uniform(0, 2 * np.pi, f.size)
    w = (a[:, None] * np.sin(2 * np.pi * f[:, None] * xi[None] + ph[:, None])).sum(0)
    w /= np.sqrt((a ** 2).sum() / 2)                          # unit RMS
    for xn in rng.uniform(0.2, 0.85, sp.n_nicks):             # nicks: narrow dips
        w -= 1.8 * np.exp(-0.5 * ((xi - xn) / 0.008) ** 2)
    taper = np.sin(np.pi * np.clip(xi, 0, 1)) ** 0.5           # none at the root and tip
    return sp.edge_amp * c_max * taper * w


def edges(sp, c_max, n=400):
    """Leading and trailing edge y(x) of the wing, in natural-size mm (x from the nut end;
    the leading edge is +y). The trailing edge (both edges for ash / tulip tree) carries
    the small raggedness of _ragged; c is the smooth chord the veins are laid out on."""
    x0, L = sp.wing_x0 * sp.L, sp.L
    beta = np.linspace(0, np.pi, n)
    x = x0 + (L - x0) * 0.5 * (1 - np.cos(beta))          # cluster at both ends
    xi = (x - x0) / (L - x0)
    c = c_max * chord_shape(xi, sp)
    bow = sp.le_bow * L * np.sin(np.pi * xi)
    y_le = bow + sp.le_frac * c
    if sp.le_frac == 0.0:
        # maple: straight leading-edge vein to the widest point, then the tip rounds off
        # about the chord's mid-line (leading and trailing edge both curve in)
        y_le = bow - 0.5 * (c_max - c) * (xi > sp.x_max)
    y_te = y_le - c
    rag = _ragged(sp, xi, c_max)
    y_te = y_te - np.minimum(rag, 0.3 * c) if sp.edge_amp else y_te
    if sp.le_frac == 0.5 and sp.edge_amp:                   # symmetric wing: both edges fray
        y_le = y_le + 0.6 * np.minimum(np.roll(rag, n // 3), 0.3 * c)
    return x, y_le, y_te, c


def _nut_centre(sp):
    if sp.seed_body:
        return np.array([0.5 * sp.nut_len * sp.L, 0.0])
    # maple: nut on the leading-edge side, its outer edge level with the LE vein
    return np.array([0.5 * sp.nut_len * sp.L, -0.5 * sp.nut_wid * sp.L + 0.2])


def outline_xs(sp, c_max, k=1.0):
    """manifold3d CrossSection of the whole samara planform at scale k [mm]."""
    import manifold3d as m3
    x, yl, yt, _ = edges(sp, c_max)
    wing = np.vstack([np.column_stack([x, yl]), np.column_stack([x[::-1], yt[::-1]])]) * k
    nc = _nut_centre(sp) * k
    a, b = 0.5 * sp.nut_len * sp.L * k, 0.5 * sp.nut_wid * sp.L * k
    th = np.linspace(0, 2 * np.pi, 96, endpoint=False)
    nut = np.column_stack([nc[0] + a * np.cos(th), nc[1] + b * np.sin(th)])
    return _xs(wing) + _xs(nut)


def _xs(P):
    """CrossSection from one polygon of either winding (manifold fills CCW only)."""
    import manifold3d as m3
    P = np.asarray(P, float)
    return m3.CrossSection([P if _signed_area(P) > 0 else P[::-1]])


def _signed_area(P):
    x, y = P[:, 0], P[:, 1]
    return 0.5 * np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y)


def calibrate(sp):
    """Max chord [mm] that makes the planform area equal the published area."""
    from scipy.optimize import brentq
    A = sp.area / 2 if sp.pair_angle else sp.area          # a pair: each wing is the single
    return brentq(lambda c: outline_xs(sp, c).area() - A, 0.5, sp.L)


# ── solid ──────────────────────────────────────────────────────────────────
def _strip(P0, P1, w0, w1):
    """Quad strip of widths w0→w1 between two points (2-D)."""
    d = (P1 - P0) / np.linalg.norm(P1 - P0)
    nrm = np.array([-d[1], d[0]])
    return np.array([P0 + nrm * w0 / 2, P1 + nrm * w1 / 2, P1 - nrm * w1 / 2, P0 - nrm * w0 / 2])


def spine_t(sp, xi, k):
    """Spine crest thickness [mm, print] along the wing: sp.spine_t·k at the root, falling
    as (1 − xi)^φ to 1/φ² of that at the tip, never below 1.5 membranes."""
    T0 = sp.spine_t * k * SPINE_SCALE
    return np.maximum(T0 / PHI ** 2 + (T0 - T0 / PHI ** 2) * (1 - np.clip(xi, 0, 1)) ** PHI,
                      1.5 * T_MEM + 0.2)


def spine_profile(u, T, nose):
    """Thickness across the spine, u = distance from the edge (maple) or the centre line
    (ash, tulip) in bulb widths w_b. Golden-section shape:
      nose (maple only): a quarter-ellipse rising from T/φ² at the leading edge to the
        crest T at u = 1/φ (a round, blunt edge, not a knife);
      tail: from the crest the thickness falls by φ² per bulb width toward the membrane,
        faded smoothly to exactly the membrane at φ² bulb widths behind the crest, so the
        spine runs into the membrane in one long streamlined slope with no step."""
    up = 1 / PHI if nose else 0.0
    t_e = np.maximum(T / PHI ** 2, T_MEM + 0.2)
    q = np.clip((up - u) / max(up, 1e-9), 0, 1)
    t_nose = t_e + (T - t_e) * np.sqrt(1 - q ** 2)
    v = np.maximum(u - up, 0)
    fade = 0.5 * (1 + np.cos(np.pi * np.clip(v / PHI ** 2, 0, 1)))
    t_tail = T_MEM + (T - T_MEM) * PHI ** (-2 * v) * fade
    return np.where(u < up, t_nose, t_tail)


def vein_network(sp):
    """Branching veins in wing coordinates (xi along the wing, s = 0 at the spine … 1 at
    the free edge), from the USGS BIML macro photographs of Acer samaras (SPECIES.md
    § Reference photographs): veins leave the leading-edge bundle, sweep toward the tip,
    curve round to meet the trailing edge nearly square-on, and fork dichotomously
    (a vein ends in a Y, each arm may fork again) so the ends spread evenly along the
    trailing edge. Returns [(xi[], s[], generation, side)]; side −1 is the
    second half of a symmetric (ash / tulip) wing."""
    rng = np.random.default_rng(7 + sum(map(ord, sp.key.replace("_pair", ""))))
    tau = np.linspace(0, 1, 60)
    sides = (1, -1) if sp.seed_body else (1,)
    s0 = 0.18 if sp.seed_body else 0.24            # veins emerge out of the spine's slope
    out = []
    for side in sides:
        x_first = 0.02 if sp.seed_body else -0.08           # maple: the first veins leave the nut
        spacing = (0.84 - x_first) / max(sp.n_ribs - 1, 1)
        for xs in np.linspace(x_first, 0.84, sp.n_ribs) + rng.uniform(-0.1, 0.1, sp.n_ribs) * spacing:
            sweep = sp.vein_sweep * (1.1 - xs) * rng.uniform(0.9, 1.1)
            xi0 = xs + sweep * (1 - (1 - tau) ** 2)            # square to the edge at s = 1
            s = s0 + (1 - s0) * tau
            tf = rng.uniform(0.30, 0.55)                       # the vein forks (a Y) …
            out.append((xi0[tau <= tf + 0.02], s[tau <= tf + 0.02], 0, side))
            for sgn in (-1, 1):
                g = np.clip((tau - tf) / (1 - tf), 0, None) ** 0.6
                xi1 = xi0 + sgn * 0.25 * spacing * rng.uniform(0.8, 1.2) * g
                if rng.random() < 0.65:                        # … and each branch may fork again
                    tf2 = rng.uniform(tf + 0.15, 0.85)
                    m = (tau >= tf) & (tau <= tf2 + 0.02)
                    out.append((xi1[m], s[m], 1, side))
                    g2 = np.clip((tau - tf2) / (1 - tf2), 0, None) ** 0.6
                    for sg2 in (-1, 1):
                        m2 = tau >= tf2
                        xi2 = xi1 + sg2 * 0.11 * spacing * rng.uniform(0.8, 1.2) * g2
                        out.append((xi2[m2], s[m2], 2, side))
                else:
                    out.append((xi1[tau >= tf], s[tau >= tf], 1, side))
    return out


def _seg_ridge(Z, X0, Y0, dx, P, w, h, base):
    """Raise Z (heightfield on the grid X0 + i·dx, Y0 + j·dx) to a cos² ridge of width w
    and height h above base along polyline P."""
    r = w / 2
    for A, B in zip(P[:-1], P[1:]):
        lo, hi = np.minimum(A, B) - r, np.maximum(A, B) + r
        i0, i1 = int((lo[0] - X0) / dx), int((hi[0] - X0) / dx) + 2
        j0, j1 = int((lo[1] - Y0) / dx), int((hi[1] - Y0) / dx) + 2
        i0, j0 = max(i0, 0), max(j0, 0)
        i1, j1 = min(i1, Z.shape[0]), min(j1, Z.shape[1])
        if i1 <= i0 or j1 <= j0:
            continue
        gx = X0 + dx * np.arange(i0, i1)[:, None]
        gy = Y0 + dx * np.arange(j0, j1)[None, :]
        AB = B - A
        t = np.clip(((gx - A[0]) * AB[0] + (gy - A[1]) * AB[1]) / max(AB @ AB, 1e-12), 0, 1)
        d = np.hypot(gx - A[0] - t * AB[0], gy - A[1] - t * AB[1])
        ridge = np.where(d < r, base + h * np.cos(0.5 * np.pi * d / r) ** 2, 0.0)
        Z[i0:i1, j0:j1] = np.maximum(Z[i0:i1, j0:j1], ridge)


def wing_field(sp, c_max, k, dx=DX_FIELD):
    """Top-surface height of the printed wing [mm] on a grid (flat bottom on the bed):
    golden-section spine along the leading edge (maple) or the centre line (ash, tulip),
    thin membrane, branching veins and a marginal vein along the free edge.
    Returns (X0, Y0, dx, Z) with Z[i, j] at (X0 + i dx, Y0 + j dx)."""
    x, yl, yt, c = (v * k for v in edges(sp, c_max))
    x0w, Lk = sp.wing_x0 * sp.L * k, sp.L * k
    ncy, nb = _nut_centre(sp)[1] * k, 0.5 * sp.nut_wid * sp.L * k
    X0, Y0 = -1.0, min(yt.min(), ncy - nb) - 1.0
    X1, Y1 = Lk + 1.0, max(yl.max(), ncy + nb) + 1.0
    gx = np.arange(X0, X1 + dx, dx)
    gy = np.arange(Y0, Y1 + dx, dx)
    xi = np.clip((gx - x0w) / (Lk - x0w), 0, 1)
    yl_g, yt_g = np.interp(gx, x, yl), np.interp(gx, x, yt)
    c_g = np.interp(np.maximum(gx, x0w), x, c)            # the nut neck takes the root chord
    T = spine_t(sp, xi, k)[:, None]
    Y = gy[None, :]
    if sp.seed_body:
        yc = 0.0                                          # seed body on the centre line
        wb = np.maximum(0.5 * c_g / PHI ** 2, 1.0)[:, None]
        u = np.abs(Y - yc) / wb
        u0 = 1 / PHI ** 2                                 # round the crest (no ridge-line)
        Z = spine_profile(np.sqrt(u ** 2 + u0 ** 2) - u0, T, nose=False)
    else:
        wb = np.maximum(c_g / PHI ** 3, 1.2)[:, None]
        Z = spine_profile((yl_g[:, None] - Y) / wb, T, nose=True)
    # marginal vein along the free edge(s)
    rim_w, rim_h = RIM
    d_te = np.abs(Y - yt_g[:, None])
    if sp.seed_body:
        d_te = np.minimum(d_te, np.abs(yl_g[:, None] - Y))
    rim = np.where(d_te < rim_w, T_MEM + rim_h * np.cos(0.5 * np.pi * d_te / rim_w) ** 2, 0)
    Z = np.maximum(Z, rim * (xi[:, None] > 0.02))
    # branching veins
    for xiv, s, gen, side in vein_network(sp):
        keep = xiv < 0.97
        if keep.sum() < 2:
            continue
        xv = x0w + xiv[keep] * (Lk - x0w)
        cv = np.interp(xv, x, c)
        if sp.seed_body:
            yv = side * s[keep] * 0.5 * cv
        else:
            yv = np.interp(xv, x, yl) - s[keep] * cv
        w, h = VEIN_GEN[gen]
        taper = np.linspace(1.0, 0.8, keep.sum())[:, None]
        P = np.column_stack([xv, yv])
        _seg_ridge(Z, X0, Y0, dx, P, w, h * float(taper.mean()), T_MEM)
    return X0, Y0, dx, Z


def _inside_grid(xs, X0, Y0, dx, shape):
    """Bool grid: True inside the planform outline (CrossSection xs)."""
    from matplotlib.path import Path
    gx, gy = X0 + dx * np.arange(shape[0]), Y0 + dx * np.arange(shape[1])
    GX, GY = np.meshgrid(gx, gy, indexing="ij")
    pts = np.column_stack([GX.ravel(), GY.ravel()])
    inside = np.zeros(pts.shape[0], bool)
    for poly in xs.to_polygons():
        inside ^= Path(np.asarray(poly)).contains_points(pts)
    return inside.reshape(shape)


def vein_polylines(sp, c_max, k):
    """The vein network in print coordinates [mm] (the same curves wing_field raises)."""
    x, yl, yt, c = (v * k for v in edges(sp, c_max))
    x0w, Lk = sp.wing_x0 * sp.L * k, sp.L * k
    out = []
    for xiv, s, gen, side in vein_network(sp):
        keep = xiv < 0.97
        if keep.sum() < 2:
            continue
        xv = x0w + xiv[keep] * (Lk - x0w)
        cv = np.interp(xv, x, c)
        yv = side * s[keep] * 0.5 * cv if sp.seed_body else np.interp(xv, x, yl) - s[keep] * cv
        out.append(np.column_stack([xv, yv]))
    return out


def vein_zones(sp, c_max, k, info):
    """Membrane zones with the local vein direction: [(shapely polygon, angle_deg)]."""
    X0, Y0, dx, Z = info["field"]
    xs = outline_xs(sp, c_max, k)
    mask = _inside_grid(xs, X0, Y0, dx, Z.shape) & (Z <= T_MEM + vi.MEMBRANE_MAX)
    nc, a = info["nut_c"], 0.5 * sp.nut_len * sp.L * k
    gx = X0 + dx * np.arange(Z.shape[0])
    mask &= (gx > nc[0] + a)[:, None]                     # not under the nut
    th = vi.direction_field(vein_polylines(sp, c_max, k), X0, Y0, dx, Z.shape, mask)
    return vi.zones(th, X0, Y0, dx)


def heightfield_manifold(X0, Y0, dx, Z):
    """Closed solid between z = 0 and z = Z over the grid (top surface follows Z)."""
    import manifold3d as m3
    nx, ny = Z.shape
    gx = X0 + dx * np.arange(nx)
    gy = Y0 + dx * np.arange(ny)
    GX, GY = np.meshgrid(gx, gy, indexing="ij")
    top = np.column_stack([GX.ravel(), GY.ravel(), np.maximum(Z, 0.05).ravel()])
    bot = top.copy(); bot[:, 2] = 0.0
    V = np.vstack([top, bot]).astype(np.float32)
    idx = np.arange(nx * ny).reshape(nx, ny)
    a, b, c_, d = idx[:-1, :-1].ravel(), idx[1:, :-1].ravel(), idx[1:, 1:].ravel(), idx[:-1, 1:].ravel()
    Ft = np.vstack([np.column_stack([a, b, c_]), np.column_stack([a, c_, d])])
    Fb = (Ft + nx * ny)[:, ::-1]
    F = [Ft, Fb]
    # side walls: walk the grid boundary counter-clockwise (seen from +z)
    ring = np.r_[idx[:, 0], idx[-1, 1:], idx[-2::-1, -1], idx[0, -2:0:-1]]
    r1 = np.roll(ring, -1)
    off = nx * ny
    F += [np.column_stack([ring, ring + off, r1]), np.column_stack([r1, ring + off, r1 + off])]
    F = np.vstack(F).astype(np.uint32)
    man = m3.Manifold(m3.Mesh(vert_properties=V, tri_verts=F))
    if man.volume() < 0 or man.is_empty():
        raise RuntimeError("heightfield mesh is not a valid solid")
    return man


def samara_part(sp, c_max, k):
    """Printable one-piece samara at scale k (mm, flat on the bed, z up). Returns the
    manifold and a dict of geometry facts (pocket volume, nut centre, …)."""
    import manifold3d as m3
    xs = outline_xs(sp, c_max, k)
    X0, Y0, dx, Z = wing_field(sp, c_max, k)
    body = xs.extrude(float(Z.max()) + 1.0) ^ heightfield_manifold(X0, Y0, dx, Z).simplify(0.5 * MESH_TOL)
    nc = _nut_centre(sp) * k
    a, b = 0.5 * sp.nut_len * sp.L * k, 0.5 * sp.nut_wid * sp.L * k

    # hollow spine: cells cut out of the thick part of the wing, from just past the nut
    lat = None
    if LATTICE is not None:
        inside = _inside_grid(xs, X0, Y0, dx, Z.shape)
        cav, lat = sl.lattice_cavity(X0, Y0, dx, Z, inside, (nc[0] + a + 1.0, sp.L * k), LATTICE)
        if cav is not None:
            body = body - cav

    # nut / seed body: half-ellipsoid dome, flat bottom, ballast pocket open at the top
    h = max(sp.nut_t * sp.L * k, NUT_FLOOR + 2.0)
    dome = m3.Manifold.sphere(1.0, 96).scale([a, b, h]).translate([nc[0], nc[1], 0.0])
    dome = dome ^ pk._box(nc[0] - a - 1, nc[0] + a + 1, nc[1] - b - 1, nc[1] + b + 1, 0.0, h + 1)
    # pocket: a vertical-walled well, open at the top (no roof, so no supports and you can
    # fill it); POCKET_FRAC of the nut's half-axes, at least NUT_WALL of wall at the base
    pa = min(POCKET_FRAC * a, a - NUT_WALL)
    pb = min(POCKET_FRAC * b, b - NUT_WALL)
    pocket_vol = 0.0
    part = body + dome
    nut = dome
    if pa > 1.0 and pb > 1.0:
        th = np.linspace(0, 2 * np.pi, 72, endpoint=False)
        pxs = _xs(np.column_stack([nc[0] + pa * np.cos(th), nc[1] + pb * np.sin(th)]))
        cavity = pxs.extrude(h + 1.0).translate([0, 0, NUT_FLOOR])
        nut = dome - cavity
        part = part - cavity                       # the spine must not fill the pocket
        pocket_vol = (dome ^ cavity).volume()
    # infill core of the wing: where the wing is thicker than the top + bottom shells the
    # slicer fills the middle at NUT_INFILL (part_props takes it off the solid mass)
    wing = body - dome
    core = (wing ^ wing.translate([0, 0, -0.5 * SHELL])
            ^ pk._box(-5, sp.L * k + 5, -1e3, 1e3, 0.5 * SHELL, 100.0))
    if lat is not None and lat["n_cells"]:
        core = core - sl.zone_prism(X0, Y0, dx, lat["zone"])   # thin skins + webs: all solid
    part = part.simplify(MESH_TOL) ^ pk._box(-1e3, 1e3, -1e3, 1e3, 0.0, 1e3)   # keep z ≥ 0
    return part, dict(nut_c=nc, nut_h=h, pocket_mm3=pocket_vol, c_max_mm=c_max * k, nut=nut,
                      core=core, field=(X0, Y0, dx, Z), lattice=lat)


def pair_part(sp, c_max, k):
    """Double samara: two wings joined at the nuts, the angle between them sp.pair_angle.
    One wing is the single samara, the other its mirror image (as on the tree)."""
    one, info = samara_part(sp, c_max, k)
    nc = info["nut_c"]
    # put the joint (the nut's inner end, on the nut centre line) at the origin
    one = one.translate([-nc[0] + 0.5 * sp.nut_len * sp.L * k * 0.6, -nc[1], 0.0])
    half = 0.5 * (180.0 - sp.pair_angle)                  # each wing swings up by this
    a = one.rotate([0, 0, half])
    b = one.mirror([1, 0, 0]).rotate([0, 0, -half])
    nut = info["nut"].translate([-nc[0] + 0.5 * sp.nut_len * sp.L * k * 0.6, -nc[1], 0.0])
    sh = 0.3 * sp.nut_len * sp.L * k                      # each nut centre after the shift
    rz = lambda v, d: np.array([v[0] * np.cos(np.deg2rad(d)) - v[1] * np.sin(np.deg2rad(d)),  # noqa: E731
                                v[0] * np.sin(np.deg2rad(d)) + v[1] * np.cos(np.deg2rad(d))])
    core = info["core"].translate([-nc[0] + 0.5 * sp.nut_len * sp.L * k * 0.6, -nc[1], 0.0])
    info = dict(info, pocket_mm3=2 * info["pocket_mm3"],
                ball_xy=[rz((sh, 0.0), half), rz((-sh, 0.0), -half)],
                nut=nut.rotate([0, 0, half]) + nut.mirror([1, 0, 0]).rotate([0, 0, -half]),
                core=core.rotate([0, 0, half]) + core.mirror([1, 0, 0]).rotate([0, 0, -half]))
    return a + b, info


# ── mass, centre of mass, scale ────────────────────────────────────────────
def part_props(part, info):
    """Mass [g], centroid and second moments [g mm²] of the print as sliced: the thin wing
    is all shell (solid), the nut gets NUT_INFILL inside pk.WALL of shell."""
    V, F = pk._vf(part)
    p = sw.solid_props(V, F, RHO_PLA)
    Vn, Fn = pk._vf(info["nut"])
    pn = sw.solid_props(Vn, Fn, RHO_PLA)
    rep = pk.mesh_report(Vn, Fn)
    m_est = pk.est_mass_g(rep, NUT_INFILL)
    cut = 1.0 - m_est / pn["mass"]               # share of the solid nut that is not printed
    m = p["mass"] - cut * pn["mass"]
    mc = cut * pn["mass"] * pn["cen"]
    M = p["M"] - cut * pn["M"]
    core = info.get("core")
    if core is not None and not core.is_empty() and core.volume() > 1e-3:
        Vc, Fc = pk._vf(core)                    # the wing's infilled middle
        pc = sw.solid_props(Vc, Fc, RHO_PLA * (1.0 - NUT_INFILL))
        m -= pc["mass"]; mc = mc + pc["mass"] * pc["cen"]; M = M - pc["M"]
    cen = (p["mass"] * p["cen"] - mc) / m
    return dict(mass=m, cen=cen, M=M, vol=p["vol"], nut_g=m_est)


def mass_props(part, info, sp, k, ballast_g):
    V, F = pk._vf(part)
    p = part_props(part, info)
    m_pla = p["mass"]
    cen = p["cen"]
    if sp.pair_angle is None:
        nut_xy = info["nut_c"]
        pts = [np.array([nut_xy[0], nut_xy[1], NUT_FLOOR + 1.0])]
    else:
        pts = [np.array([x, y, NUT_FLOOR + 1.0]) for x, y in info["ball_xy"]]  # half in each nut
    ball = np.mean(pts, axis=0)
    m = m_pla + ballast_g
    cg = (m_pla * cen + ballast_g * ball) / m
    return dict(V=V, F=F, m_pla=m_pla, cen_pla=cen, ball=ball, ball_pts=pts, m=m, cg=cg,
                props=p)


def _cg_ballast(m_pla, x_pla, x_nut, x_target):
    """Ballast at the nut that moves the CG to x_target (all x in mm from the nut end)."""
    return max(m_pla * (x_pla - x_target) / (x_target - x_nut), 0.0)


def _fits(sp, ext, bed=pk.BED, gap=6.0):
    """Singles must lie straight on the bed (so two share a plate); pairs may go diagonal."""
    if sp.pair_angle:
        return pk.fits_bed(ext)
    return ext[0] <= bed[0] - 2 * gap and ext[1] <= bed[1] - 2 * gap


def choose_scale(sp, c_max):
    """Scale factor k and ballast (see module doc).

    Maples: k is the scale at which ballasting the print to the similar mass m_nat·k³
    also puts the CG where the natural seed has it, capped so the print fits the bed.
    Below that k the bare wing is relatively too heavy, so the ballast is set by the CG
    instead and the print ends up heavier than similar (reported as mass_ratio; the
    similarity prediction uses the real mass). Ash / tulip tree: k from target_len.
    Pairs: the largest k that fits (at most the single's), each nut ballasted as the
    single would be at that k."""
    def geom(k, s=sp):
        part, info = (pair_part if s.pair_angle else samara_part)(s, c_max, k)
        V, F = pk._vf(part)
        p = part_props(part, info)
        return part, info, p, V.max(0) - V.min(0)

    def x_cg_similar(k):                    # of the single wing (a pair is two of them)
        _, info, p, _ = geom(k, base)
        M = base.mass * 1e-3 * k ** 3
        ball = max(M - p["mass"], 0.0)
        return (p["mass"] * p["cen"][0] + ball * info["nut_c"][0]) / (p["mass"] + ball) / (base.L * k)

    base = SPECIES.get(sp.key.replace("_pair", ""), sp)
    k_fit = 6.0
    while k_fit > 1.0 and not _fits(sp, geom(k_fit)[3]):
        k_fit -= 0.25
    if base.k_choice == "cg":
        from scipy.optimize import brentq
        try:
            k_cg = brentq(lambda k: x_cg_similar(k) - base.x_cg, 2.0, 8.0, xtol=0.02)
            _, _, p0, _ = geom(k_cg, base)
            if p0["mass"] >= base.mass * 1e-3 * k_cg ** 3:   # no ballast at the root:
                k_cg = np.inf                                # similarity is out of reach
        except ValueError:
            k_cg = np.inf
        k_cg = round(k_cg * 4) / 4 if np.isfinite(k_cg) else np.inf
    else:
        k_cg = round(base.target_len / base.L * 4) / 4
    k_label = k_cg
    if sp.pair_angle:                       # never larger than the single it is made of
        single = choose_scale(base, c_max)
        k_cg, k_label = min(k_cg, single["k"]), single["k_similar"]
    k = min(k_cg, k_fit)
    part, info, p, ext = geom(k)
    M = sp.mass * 1e-3 * k ** 3
    ballast = max(M - p["mass"], 0.0)
    if base.x_cg:
        _, i1, p1, _ = geom(k, base)                        # one wing (the single)
        b1 = _cg_ballast(p1["mass"], p1["cen"][0], i1["nut_c"][0], base.x_cg * base.L * k)
        ballast = max(ballast, b1 * (2 if sp.pair_angle else 1))
    return dict(k=k, k_similar=k_label, k_fit=k_fit, M=M, m_pla=p["mass"], ballast=ballast,
                mass_ratio=(p["mass"] + ballast) / M, ext=ext, part=part, info=info)


# ── predictions ────────────────────────────────────────────────────────────
@dataclass
class OutlineConfig(sb.Config):
    """samara_bem Config whose chord follows a tabulated outline: r_tab = r/R stations,
    c_tab = chord/R. Everything else (pitch, cone, polar) as in sb.Config."""
    r_tab: tuple = field(default_factory=tuple)
    c_tab: tuple = field(default_factory=tuple)

    def grid(self):
        r_hub = self.hub_frac * self.R
        r = np.linspace(r_hub, self.R, self.n_elem)
        c = np.interp(r / self.R, self.r_tab, self.c_tab) * self.R
        th = np.deg2rad(self.theta_root_deg + (self.theta_tip_deg - self.theta_root_deg)
                        * (r - r_hub) / (self.R - r_hub))
        return r, np.maximum(c, 1e-4 * self.R), th


def bem_config(sp, c_max, k, rho=1.225):
    """BEM rotor for the maple outline at scale k. Convention as the repo's Sycamore A
    validation (samara_bem.validate_sycamore_A): radius = samara length measured from the
    nut end, root cutout = the nut, pitch −2.6°, cone 10°, polar cl_α 5.8, cd0 0.032."""
    x, yl, yt, c = edges(sp, c_max)
    keep = x >= sp.nut_len * sp.L
    r_tab = tuple(np.r_[sp.nut_len, x[keep] / sp.L])
    c_tab = tuple(np.r_[np.interp(sp.nut_len * sp.L, x, c), c[keep]] / sp.L)
    n = 2 if sp.pair_angle == 180.0 else 1
    return OutlineConfig(name=sp.name, R=sp.L * k * 1e-3, c_root=0, c_tip=0,
                         theta_root_deg=-2.6, theta_tip_deg=-2.6, hub_frac=sp.nut_len,
                         n_blades=n, blade_coning_deg=0.0 if n == 2 else 10.0,
                         cl_alpha=5.8, cd0=0.032, rho=rho, n_elem=60,
                         r_tab=r_tab, c_tab=c_tab)


def bem_ok(sp):
    return sp.mode == "autorotation" or sp.pair_angle == 180.0


RHO_REF = 1.225   # air density assumed for the published natural measurements (not reported)


def similarity(sp, k, m_g, rho=RHO_REF):
    """Natural measured V_d and spin, Froude-scaled to a print of scale k and mass m_g,
    in air of density rho (V ∝ √(m g / ρ A); the papers give no density, so RHO_REF)."""
    M = sp.mass * 1e-3 * k ** 3
    f = np.sqrt(m_g / M * RHO_REF / rho)   # spin ∝ V / length at a fixed tip-speed ratio
    return sp.Vd * np.sqrt(k) * f, sp.rpm / np.sqrt(k) * f


def spin_inertia(mp):
    """I about the vertical axis through the CG [kg m²] (print flat, ballast a point)."""
    p = mp["props"]
    I = p["M"][0, 0] + p["M"][1, 1]                                  # g·mm² about origin
    m_b = mp["m"] - mp["m_pla"]                    # shared equally between the nut wells
    I += sum(m_b / len(mp["ball_pts"]) * (b[0] ** 2 + b[1] ** 2) for b in mp["ball_pts"])
    r2 = mp["cg"][0] ** 2 + mp["cg"][1] ** 2
    return (I - mp["m"] * r2) * 1e-9                                  # g mm² → kg m²


_GEOM = {}


def print_geometry(key, k=None):
    """(Species, c_max, k, part, info) for a species print, cached. k=None: the kit's k."""
    sp = SPECIES[key]
    if (key, k) not in _GEOM:
        base = SPECIES.get(key.replace("_pair", ""), sp)
        c_max = calibrate(base if sp.pair_angle else sp)
        kk = choose_scale(sp, c_max)["k"] if k is None else k
        part, info = (pair_part if sp.pair_angle else samara_part)(sp, c_max, kk)
        _GEOM[(key, k)] = (sp, c_max, kk, part, info)
    return _GEOM[(key, k)]


def drop_model(key, k, print_g, m_g, rho=1.225):
    """What drop_analysis needs for a species print weighed at print_g (bare print) and
    m_g (with ballast): the BEM Config (None for the rolling samaras and the 90° pair),
    I_spin [kg m²], printed planform area [mm²], and the similarity V_d and RPM."""
    sp, c_max, k, part, info = print_geometry(key, k)
    mp = mass_props(part, info, sp, k, max(m_g - print_g, 0.0))
    f = print_g / mp["m_pla"]                     # the real print's density vs the estimate
    p = dict(mp["props"]); p["M"] = p["M"] * f
    mp = dict(mp, props=p, m_pla=print_g, m=m_g,
              cg=(print_g * mp["cen_pla"] + (m_g - print_g) * mp["ball"]) / m_g)
    cfg = bem_config(sp, c_max, k, rho=rho) if bem_ok(sp) else None
    V_sim, rpm_sim = similarity(sp, k, m_g, rho) if np.isfinite(sp.Vd) else (np.nan, np.nan)
    area = outline_xs(sp, c_max, k).area() * (2 if sp.pair_angle else 1)
    return dict(cfg=cfg, I=spin_inertia(mp), area_mm2=area, V_sim=V_sim, rpm_sim=rpm_sim,
                k=k, species=sp)


# ── renders ────────────────────────────────────────────────────────────────
def info_hmax(V, F):
    """Colour scale top for the planform render: the wing's spine, not the nut dome."""
    return float(np.percentile(V[:, 2], 90))


def render(sp, c_max, k, mp, path, pred, info=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    V, F = mp["V"], mp["F"]
    fig = plt.figure(figsize=(12, 7.2))
    gs = fig.add_gridspec(2, 2, height_ratios=[2.0, 1.0])
    a1 = fig.add_subplot(gs[0, 0])
    top = V[:, 2]
    tri = F
    # planform: draw faces that point up, coloured by height (vein, ribs, nut stand out)
    nrm = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    up = np.flatnonzero(nrm[:, 2] > 0)
    up = up[np.argsort(V[F[up]][:, :, 2].mean(1))]     # draw low faces first: the cell floors
    import matplotlib.tri as mtri                       # inside the spine stay hidden
    tr = mtri.Triangulation(V[:, 0], V[:, 1], tri[up])
    # raking light from the upper left so the spine's slope and the low veins read
    n1 = nrm[up] / (np.linalg.norm(nrm[up], axis=1, keepdims=True) + 1e-12)
    rake = np.array([-0.55, 0.45, 0.70]); rake /= np.linalg.norm(rake)
    zc = V[F[up]][:, :, 2].mean(1)
    val = 0.55 * np.clip(n1 @ rake, 0, 1) ** 3 + 0.45 * np.clip(zc / info_hmax(V, F), 0, 1)
    a1.tripcolor(tr, facecolors=val, cmap="copper", vmin=0.0, vmax=0.75, edgecolors="none")
    a1.plot(*mp["cg"][:2], "k+", ms=12, mew=2, label="CG with ballast")
    a1.set_aspect("equal"); a1.set_xlabel("x [mm]"); a1.set_ylabel("y [mm]")
    a1.set_title(f"{sp.name}\nprint at {k:g}× natural, top view", fontsize=9)
    a1.legend(fontsize=7, loc="lower right")
    a2 = fig.add_subplot(gs[0, 1], projection="3d")
    light = np.array([-0.4, -0.5, 0.75]); light /= np.linalg.norm(light)
    n2 = nrm / (np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12)
    shade = 0.35 + 0.65 * np.abs(n2 @ light)
    base = np.array(matplotlib.colors.to_rgb("#b98a4a"))
    a2.add_collection3d(Poly3DCollection(V[F], facecolor=np.clip(base[None] * shade[:, None], 0, 1),
                                         edgecolor="none"))
    lo, hi = V.min(0), V.max(0)
    mid, half = (lo + hi) / 2, (hi - lo)[:2].max() / 2
    a2.set_xlim(mid[0] - half, mid[0] + half); a2.set_ylim(mid[1] - half, mid[1] + half)
    a2.set_zlim(0, half / 2.5); a2.set_box_aspect((1, 1, 0.4)); a2.view_init(elev=32, azim=-62)
    txt = f"{mp['m_pla']:.1f} g PLA + {mp['m'] - mp['m_pla']:.1f} g ballast = {mp['m']:.1f} g"
    if np.isfinite(pred.get("V_sim", np.nan)):
        txt += f"\nsimilarity: {pred['V_sim']:.2f} m/s, {pred['rpm_sim']:.0f} rpm"
    if np.isfinite(pred.get("V_bem", np.nan)):
        txt += f"\nBEM: {pred['V_bem']:.2f} m/s, {pred['rpm_bem']:.0f} rpm"
    a2.set_title(txt, fontsize=8)
    if info is not None and "field" in info:
        # chordwise sections through the single wing, true scale (no exaggeration)
        X0, Y0, dx, Z = info["field"]
        a3 = fig.add_subplot(gs[1, :])
        x, yl, yt, _ = (v * k for v in edges(sp, c_max))
        gy = Y0 + dx * np.arange(Z.shape[1])
        for f, col in zip((0.30, 0.50, 0.70, 0.85), ("#7a4a12", "#b9772a", "#d9a441", "#8aa05a")):
            xv = f * sp.L * k
            i = int(round((xv - X0) / dx))
            yle, yte = np.interp(xv, x, yl), np.interp(xv, x, yt)
            m = (gy <= yle) & (gy >= yte)
            a3.fill_between(gy[m], 0, Z[i, m], color=col, alpha=0.55, lw=0)
            lat = info.get("lattice")
            if lat is not None and lat.get("n_cells"):
                cm = lat["cav"][i] & m
                a3.fill_between(gy, lat["floor"][i], lat["ceil"][i], where=cm, color="white",
                                lw=0, interpolate=False)
            a3.plot(gy[m], Z[i, m], color=col, lw=1.0, label=f"{f:.0%} of length")
        a3.set_aspect("equal"); a3.set_xlabel("chord [mm]" + ("" if sp.seed_body else "  (leading edge right)"))
        a3.set_ylabel("z [mm]"); a3.legend(fontsize=7, ncol=4, loc="upper left")
        a3.set_title("Sections across the wing, true scale: golden-section spine sloping into "
                     "the membrane; bumps are veins, the lip at the left the marginal vein",
                     fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)


def render_detail(sp, c_max, k, info, path):
    """High-resolution raking-light view of one wing's top surface (the heightfield the
    STL is cut from), for comparing with the reference photographs in SPECIES.md."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.path import Path
    X0, Y0, dx, Z = info["field"]
    nx, ny = Z.shape
    gx, gy = X0 + dx * np.arange(nx), Y0 + dx * np.arange(ny)
    GX, GY = np.meshgrid(gx, gy, indexing="ij")
    pts = np.column_stack([GX.ravel(), GY.ravel()])
    inside = np.zeros(nx * ny, bool)
    for poly in outline_xs(sp, c_max, k).to_polygons():
        inside |= Path(np.asarray(poly)).contains_points(pts)
    inside = inside.reshape(Z.shape)
    ls = matplotlib.colors.LightSource(azdeg=300, altdeg=30)
    tint = matplotlib.colors.LinearSegmentedColormap.from_list("samara", ["#e8c98f", "#8a5a24"])
    rgb = ls.shade(Z.T, cmap=tint, vert_exag=4, blend_mode="soft", vmin=T_MEM, vmax=Z.max(),
                   dx=dx, dy=dx)
    rgb[~inside.T] = (0.06, 0.06, 0.06, 1.0)
    fig, ax = plt.subplots(figsize=(14, 14 * (gy[-1] - gy[0]) / (gx[-1] - gx[0]) + 0.6))
    ax.imshow(rgb, origin="lower", extent=[gx[0], gx[-1], gy[0], gy[-1]], interpolation="bilinear")
    nc = info["nut_c"]
    a, b = 0.5 * sp.nut_len * sp.L * k, 0.5 * sp.nut_wid * sp.L * k
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(nc[0] + a * np.cos(th), nc[1] + b * np.sin(th), color="#c9a46a", lw=1)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"{sp.name}: wing surface at {k:g}× (raking light, relief ×4; nut outlined)",
                 fontsize=10, color="0.2")
    fig.tight_layout(); fig.savefig(path, dpi=160, facecolor="white"); plt.close(fig)


def render_spine(sp, c_max, k, info, zones, path):
    """The hollow spine's cells from above, sections through them, and the membrane's
    vein-direction zones (each zone's print direction drawn as a short line)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lat = info.get("lattice")
    X0, Y0, dx, Z = info["field"]
    nx, ny = Z.shape
    gx, gy = X0 + dx * np.arange(nx), Y0 + dx * np.arange(ny)
    fig = plt.figure(figsize=(13, 8.5))
    gs = fig.add_gridspec(3, 1, height_ratios=[1.5, 1.5, 0.8])
    a1, a2, a3 = fig.add_subplot(gs[0]), fig.add_subplot(gs[1]), fig.add_subplot(gs[2])
    inside = _inside_grid(outline_xs(sp, c_max, k), X0, Y0, dx, Z.shape)
    img = np.where(inside, 0.72, 1.0)
    if lat is not None and lat.get("n_cells"):
        img = np.where(lat["cav"], 0.12, img)
    a1.imshow(img.T, origin="lower", cmap="copper", vmin=0, vmax=1, extent=[gx[0], gx[-1], gy[0], gy[-1]])
    n = lat["n_cells"] if lat else 0
    a1.set_title(f"{sp.name} at {k:g}×: {n} cells in the spine (dark), webs and filleted feet "
                 "between them", fontsize=9)
    a1.set_aspect("equal"); a1.tick_params(labelsize=7)
    cmap = plt.cm.twilight
    a2.imshow(np.where(inside, 0.9, 1.0).T, origin="lower", cmap="gray", vmin=0, vmax=1,
              extent=[gx[0], gx[-1], gy[0], gy[-1]])
    for poly, ang in zones:
        for g in getattr(poly, "geoms", [poly]):
            X, Y = g.exterior.xy
            a2.fill(X, Y, color=cmap(ang / 180), alpha=0.55, lw=0.4, ec="k")
            p = g.representative_point()
            L = 4.0
            a2.plot([p.x - L * np.cos(np.radians(ang)), p.x + L * np.cos(np.radians(ang))],
                    [p.y - L * np.sin(np.radians(ang)), p.y + L * np.sin(np.radians(ang))], "k-", lw=1.2)
    for P in vein_polylines(sp, c_max, k):
        a2.plot(P[:, 0], P[:, 1], color="0.25", lw=0.4)
    a2.set_aspect("equal"); a2.tick_params(labelsize=7)
    a2.set_xlim(gx[0], gx[-1]); a2.set_ylim(gy[0], gy[-1])
    a2.set_title(f"membrane print direction: {len(zones)} zones following the veins "
                 "(bars = extrusion direction)", fontsize=9)
    x, yl, yt, _ = (v * k for v in edges(sp, c_max))
    for f, col in zip((0.30, 0.55, 0.80), ("#7a4a12", "#b9772a", "#8aa05a")):
        xv = f * sp.L * k
        i = int(round((xv - X0) / dx))
        yle, yte = np.interp(xv, x, yl), np.interp(xv, x, yt)
        m = (gy <= yle + 0.5) & (gy >= yte)
        a3.fill_between(gy[m], 0, Z[i, m], color=col, alpha=0.6, lw=0, label=f"{f:.0%} of length")
        if lat is not None and lat.get("n_cells"):
            a3.fill_between(gy, lat["floor"][i], lat["ceil"][i], where=lat["cav"][i] & m,
                            color="white", lw=0)
    a3.set_aspect("equal"); a3.legend(fontsize=7, loc="upper left"); a3.tick_params(labelsize=7)
    a3.set_title("sections across the spine, true scale (white = cell)", fontsize=8)
    fig.tight_layout(); fig.savefig(path, dpi=130); plt.close(fig)


def render_lineup(results, path):
    """All species at natural size, side by side, with a 10 mm bar."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, len(results), figsize=(2.4 * len(results), 4.2))
    for ax, (sp, c_max) in zip(axs, results):
        xs = outline_xs(sp, c_max)
        for poly in xs.to_polygons():
            P = np.asarray(poly)
            if sp.pair_angle:
                for s in (+1, -1):
                    Q = P.copy(); Q[:, 0] *= s
                    ang = np.deg2rad(s * 0.5 * (180 - sp.pair_angle))
                    R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]])
                    Q = Q @ R.T
                    ax.fill(Q[:, 1], Q[:, 0], color="#b98a4a", alpha=0.85)
            else:
                ax.fill(P[:, 1], P[:, 0], color="#b98a4a", alpha=0.85)
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(sp.name.replace(" (", "\n(").replace(", 'Sycamore A'", ""), fontsize=7)
        ax.set_ylim(-62, 62); ax.set_xlim(-30, 30)
        ax.plot([-25, -15], [-58, -58], "k-", lw=2); ax.text(-20, -55, "10 mm", ha="center", fontsize=6)
    fig.suptitle("Natural size (outlines calibrated to the published length and area)", fontsize=10)
    fig.tight_layout(); fig.savefig(path, dpi=150); plt.close(fig)


# ── build ──────────────────────────────────────────────────────────────────
def build(do_predict=True, do_render=True, out=OUT):
    (out / "stl").mkdir(parents=True, exist_ok=True)
    rows, parts, problems, lineup, zones = [], {}, [], [], {}
    for key, sp in SPECIES.items():
        c_max = calibrate(sp)
        s = choose_scale(sp, c_max)
        k, part, info = s["k"], s["part"], s["info"]
        ballast = s["ballast"]
        mp = mass_props(part, info, sp, k, ballast)
        V, F = mp["V"], mp["F"]
        rep = pk.mesh_report(V, F)
        sw.write_binary_stl(out / "stl" / f"{key}.stl", V, F, name=f"samara {key} mm", units=1.0)
        fits = _fits(sp, rep["extent_mm"])
        if not rep["watertight"] or abs(rep["min_z"]) > 1e-3 or not fits:
            problems.append(f"{key}: watertight={rep['watertight']} min_z={rep['min_z']:.3f} "
                            f"fits_bed={fits}")
        pocket_g = {b: info["pocket_mm3"] * d for b, d in BALLAST.items()}
        if ballast > pocket_g["tungsten putty"]:
            problems.append(f"{key}: needs {ballast:.1f} g ballast, the pocket holds "
                            f"{pocket_g['tungsten putty']:.1f} g of tungsten putty")
        pred = dict(V_sim=np.nan, rpm_sim=np.nan, V_bem=np.nan, rpm_bem=np.nan)
        if np.isfinite(sp.Vd):
            pred["V_sim"], pred["rpm_sim"] = similarity(sp, k, mp["m"])
        if do_predict and bem_ok(sp):
            Vd, Om = sb.solve(bem_config(sp, c_max, k), mp["m"] * 1e-3)
            pred["V_bem"], pred["rpm_bem"] = Vd, Om * 60 / (2 * np.pi) if np.isfinite(Om) else np.nan
        nat_bem = np.nan
        if do_predict and sp.mode == "autorotation":
            nat_bem = sb.solve(bem_config(sp, c_max, 1.0), sp.mass * 1e-6)[0]
        x_cg = mp["cg"][0] / (sp.L * k) if sp.pair_angle is None else np.nan
        rows.append(dict(species=key, name=sp.name, mode=sp.mode, k=k, L_nat_mm=sp.L,
                         L_print_mm=sp.L * k, area_nat_mm2=sp.area, c_max_nat_mm=c_max,
                         mass_nat_mg=sp.mass, Vd_nat=sp.Vd, rpm_nat=sp.rpm,
                         x_cg_nat=sp.x_cg if sp.x_cg else np.nan, x_cg_print=x_cg,
                         k_similar=s["k_similar"], mass_ratio=s["mass_ratio"],
                         m_pla_g=mp["m_pla"], ballast_g=ballast, total_g=mp["m"],
                         pocket_mm3=info["pocket_mm3"], pocket_lead_g=pocket_g["lead shot"],
                         extent=" × ".join(f"{e:.0f}" for e in rep["extent_mm"][:2]) +
                         f" × {rep['extent_mm'][2]:.1f}", watertight=rep["watertight"],
                         Vd_sim=pred["V_sim"], rpm_sim=pred["rpm_sim"], Vd_bem=pred["V_bem"],
                         rpm_bem=pred["rpm_bem"], Vd_bem_natural=nat_bem,
                         I_spin=spin_inertia(mp)))
        parts[key] = (V, F)
        zones[key] = part_zones(sp, c_max, k, info)
        if do_render and not sp.pair_angle:
            render_spine(sp, c_max, k, info, zones[key], out / f"spine_{key}.png")
        if do_render:
            render(sp, c_max, k, mp, out / f"render_{key}.png", pred, info)
            if not sp.pair_angle:
                render_detail(sp, c_max, k, info, out / f"wing_{key}.png")
        lineup.append((sp, c_max))
    if do_render:
        render_lineup(lineup, out / "lineup.png")
    return rows, parts, problems, zones


def part_zones(sp, c_max, k, info):
    """Vein-direction zones in the printed part's frame (a pair: both wings)."""
    from shapely import affinity
    base = SPECIES.get(sp.key.replace("_pair", ""), sp)
    if not sp.pair_angle:
        return vein_zones(sp, c_max, k, info)
    _, i1 = samara_part(base, c_max, k)
    z1 = vein_zones(base, c_max, k, i1)
    nc = i1["nut_c"]
    t = (-nc[0] + 0.5 * base.nut_len * base.L * k * 0.6, -nc[1])
    half = 0.5 * (180.0 - sp.pair_angle)
    out = []
    for poly, ang in z1:
        p = affinity.translate(poly, *t)
        out.append((affinity.rotate(p, half, origin=(0, 0)), (ang + half) % 180))
        pm = affinity.scale(p, -1, 1, origin=(0, 0))
        out.append((affinity.rotate(pm, -half, origin=(0, 0)), (180 - ang - half) % 180))
    return out


PLATES = {
    "plate_maples": ["acer_pseudoplatanus", "acer_platanoides"],
    "plate_rolling": ["fraxinus_americana", "liriodendron_tulipifera"],
    "plate_sycamore_pair": ["acer_pseudoplatanus_pair"],
    "plate_norway_pair": ["acer_platanoides_pair"],
}


def layout(objs, bed=pk.BED, gap=6.0, with_tf=False):
    """Stack parts along y (each rotated to lie along x); diagonal for a single long part.
    with_tf: also return each part's placement (angle [rad], shift) so that the placed
    vertices are Rz(angle)·V + shift."""
    placed, y = [], gap
    for name, V, F in objs:
        ext = V.max(0) - V.min(0)
        th = 0.0
        if ext[0] > bed[0] - 2 * gap:                       # too long: lay it on the diagonal
            th = np.arctan2(bed[1], bed[0])
            Rz = np.array([[np.cos(th), -np.sin(th), 0], [np.sin(th), np.cos(th), 0], [0, 0, 1]])
            V = V @ Rz.T
        sh = -np.array([V[:, 0].min(), V[:, 1].min(), 0.0]) + [gap, y, 0.0]
        V = V + sh
        placed.append((name, V, F, th, sh))
        y = V[:, 1].max() + gap
    allV = np.vstack([p[1] for p in placed])
    if allV[:, 0].max() > bed[0] or allV[:, 1].max() > bed[1]:
        raise ValueError(f"does not fit {bed}: {allV.max(0)[:2].round(0)}")
    off = np.r_[(np.array(bed) - (allV.max(0)[:2] + allV.min(0)[:2])) / 2, 0.0]
    if with_tf:
        return [(n, V + off, F, th, sh + off) for n, V, F, th, sh in placed]
    return [(n, V + off, F) for n, V, F, _, _ in placed]


def write_plates(parts, out=OUT, zones=None):
    """Plain plates (3mf/<plate>.3mf) and, given zones, Bambu Studio projects with the
    vein-aligned membrane modifiers (3mf/vein/<plate>_vein.3mf, experimental)."""
    import bambu3mf
    (out / "3mf").mkdir(parents=True, exist_ok=True)
    done, problems = {}, []
    for name, keys in PLATES.items():
        try:
            objs = layout([(k, *parts[k]) for k in keys], with_tf=True)
        except ValueError as e:
            problems.append(f"{name}: {e}")
            continue
        pk.write_3mf(out / "3mf" / f"{name}.3mf", [o[:3] for o in objs])
        done[name] = keys
        if zones:
            (out / "3mf" / "vein").mkdir(exist_ok=True)
            obs = []
            for key, V, F, th, sh in objs:
                mods = []
                for j, (poly, ang) in enumerate(zones[key]):
                    Vm, Fm = pk._vf(vi.prism(poly).rotate([0, 0, float(np.degrees(th))])
                                    .translate([float(sh[0]), float(sh[1]), 0.0]))
                    d = (ang + np.degrees(th)) % 180
                    mods.append((f"veins {d:.0f} deg", Vm, Fm,
                                 dict(vi.SETTINGS, infill_direction=f"{d:.0f}")))
                obs.append(dict(name=key, V=V, F=F, mods=mods))
            bambu3mf.write_project(out / "3mf" / "vein" / f"{name}_vein.3mf", obs,
                                   title=f"Project Samara {name} (vein-aligned membrane)")
    return done, problems


def spine_notes():
    """SPECIES.md lines on the spine's inside (hollow lattice or solid + infill)."""
    if LATTICE is None:
        return ["- Where the wing is thicker than the top + bottom shells (1.6 mm) the slicer "
                "fills it at 15 % gyroid; the mass and CG above count that (`--solid-spine`)."]
    q = LATTICE
    return ["", "### Hollow spine (`spine_lattice.py`)", "",
            f"From just past the nut, wherever the spine is at least {2 * q.skin + q.cav_min:.2f} mm "
            f"thick, it is hollow: {q.skin:g} mm top and bottom skins ({q.wall_side:g} mm side wall "
            f"in from the outline) over cells cut between vertical webs. Each web grows a "
            f"{q.fillet:g} mm quarter-round foot where it meets a skin, and the cells have rounded "
            "corners, so load passes from wall to web without a sharp corner (fillets cut the "
            "stress peak at a strut joint and move failure away from it in printed lattices). "
            "Three generations of web, each thinner: transverse webs "
            f"({q.web_w[0]:g} mm) at a pitch of φ² × the local cavity height ({q.pitch_min:g}–"
            f"{q.pitch_max:g} mm), so the cells shrink with the spine toward the tip and keep "
            f"one shape; diagonals between them ({q.web_w[1]:g} mm, triangulated cells); and a "
            f"crest web ({q.web_w[2]:g} mm) where the cavity is taller than {q.gen2_min_h:.2f} mm. "
            "Webs are vertical and the ceilings arch off the feet, so nothing needs support; "
            "the ceiling bridges at most one pitch.", "",
            "On these drop prints the hollow spine weighs about the same as the old solid "
            "skins with 15 % gyroid (the old spine was already mostly infill, and the membrane "
            "and nut carry most of the mass); what changes is that the inside is a designed, "
            "triangulated structure with thinner skins instead of the slicer's generic infill. "
            "Whether that is stiffer per gram in PLA is what the bending coupons "
            "(`04_cad/coupons/COUPONS.md`) are for. The ash and tulip-tree midribs are too thin "
            "for cells and stay solid. `spine_<species>.png` shows the cells and sections; "
            "`--solid-spine` builds the old spine."]


def vein_notes():
    return ["### Vein-aligned membrane (`vein_infill.py`, experimental)", "",
            "The membrane is solid layers, so the slicer's line direction is its grain. "
            "Natural samara wings set their fibre direction region by region, and spin does "
            "not tension the membrane across the chord (it pulls along the span), so the grain "
            "matters. The membrane is split into zones by the direction of the nearest vein "
            f"(smoothed over {vi.SMOOTH:g} mm, binned to {vi.BIN_DEG:g}°); "
            "`3mf/vein/<plate>_vein.3mf` carries one Bambu Studio modifier per zone that sets "
            "`infill_direction` to that angle with the aligned-rectilinear pattern (every layer "
            "the same way), so the lines run along the veins. These project files were written "
            "from Bambu Studio's file-format source and have not been opened in Bambu Studio "
            "yet. If one does not open, or the object list shows no \"veins … deg\" "
            "modifiers, print the plain plate in `3mf/` instead. The zones and their angles are "
            "drawn in `spine_<species>.png`."]


def write_outputs(rows, problems, plates, out=OUT):
    with open(out / "species.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.4g}" if isinstance(v, float) else v) for k, v in r.items()})
    f = lambda v, fmt="{:.2f}": fmt.format(v) if isinstance(v, (int, float)) and np.isfinite(v) else "–"  # noqa: E731
    L = ["# Natural-shape samara prints (generated by `04_cad/species_kit.py`)", "",
         "One-piece samaras, STL in millimetres, printed flat (no supports). Outlines are "
         "calibrated to the published length and area of each species; the nut has an open "
         "ballast pocket. Weigh every print, fill the pocket to the total below, and tape "
         "it shut. See `04_cad/print/DROP_TEST.md` § Natural-shape samaras for the protocol.", "",
         "## Natural seed (published) → print", "",
         "| species | flight | natural L [mm] | area [mm²] | mass [mg] | V_d [m/s] | spin [rpm] | "
         "scale k (similar k) | print L [mm] | footprint [mm] | PLA [g] | ballast [g] | total [g] | "
         "mass ÷ similar | CG natural → print |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['species']} | {r['mode']} | {r['L_nat_mm']:.1f} | {r['area_nat_mm2']:.0f} | "
                 f"{r['mass_nat_mg']:.1f} | {f(r['Vd_nat'])} | {f(r['rpm_nat'], '{:.0f}')} | "
                 f"{r['k']:g} ({r['k_similar']:g}) |".replace("(inf)", "(none)") + f" {r['L_print_mm']:.0f} | {r['extent']} | {r['m_pla_g']:.1f} | "
                 f"{r['ballast_g']:.1f} | {r['total_g']:.1f} | {r['mass_ratio']:.2f} | "
                 f"{f(r['x_cg_nat'] * 100, '{:.1f}')} → {f(r['x_cg_print'] * 100, '{:.1f}')} % |")
    L += ["", "Similar k is the scale at which a print ballasted to m_nat·k³ also has the "
          "natural CG (maples) or the target size (ash, tulip tree). Where the bed forces a "
          "smaller k, the bare wing is relatively too heavy, the nut is ballasted for the CG "
          "anyway, and the print is heavier than similar by 'mass ÷ similar': it should fall "
          "√(that) faster than the scaled-up natural seed, which the predictions include. "
          "'none': the bare print is already heavier than similar at any scale that fits "
          "(the Norway maple's wing is very light, 0.21 kg/m² for the whole seed), so the "
          "largest scale that fits is used, which comes closest.",
          "", "Spin is about the vertical axis for the maples and the roll rate about the "
          "samara's own span for ash and tulip tree (Schaeffer & Dickerson 2025).", "",
          "## What each print should do (still air)", "",
          "| species | total [g] | similarity V_d [m/s] | similarity spin [rpm] | BEM V_d [m/s] | "
          "BEM RPM | BEM on the natural seed [m/s] | pocket: lead shot holds [g] |",
          "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        L.append(f"| {r['species']} | {r['total_g']:.1f} | {f(r['Vd_sim'])} | "
                 f"{f(r['rpm_sim'], '{:.0f}')} | {f(r['Vd_bem'])} | {f(r['rpm_bem'], '{:.0f}')} | "
                 f"{f(r['Vd_bem_natural'])} | {r['pocket_lead_g']:.1f} |")
    L += ["", "Similarity = the measured natural V_d and spin carried to the print by Froude "
          "scaling (V ∝ √k at the k³ mass). BEM = the repo's blade-element model on this "
          "outline (maples only; rolling samaras are not rotors). The 'natural seed' column "
          "runs the same BEM at natural size and mass: compare it with the published V_d to "
          "see how well the model does on the real seed before trusting it on the print.", ""]
    if plates:
        L += ["## Ready-to-slice plates (Bambu Lab A1, 256 × 256 mm)", "",
              "| file | parts |", "|---|---|"]
        L += [f"| 3mf/{k}.3mf | {', '.join(v)} |" for k, v in plates.items()]
        L += [""]
    L += ["## Wing structure", "",
          "The wing is one heightfield over the outline, flat on the bed, so it prints with "
          "no supports and no stepped layers of its own (the slicer's 0.12 mm layers are the "
          "only steps):", "",
          f"- **Spine** (maples: the leading-edge vein bundle; ash, tulip tree: the midrib). "
          f"Crest thickness spine_t·k at the root (sycamore {SPECIES['acer_pseudoplatanus'].spine_t:g} mm "
          f"natural), φ² thinner at the tip. Across the chord it is a golden-section profile: "
          f"bulb width w = chord/φ³, a blunt quarter-ellipse nose rising from crest/φ² at the "
          f"edge to the crest at w/φ, then falling by φ² per bulb width into the membrane, "
          f"faded to exactly the membrane φ² bulb widths behind the crest. Spine scale for "
          f"this build: {SPINE_SCALE:g} (`--spine-scale`).",
          f"- **Membrane** {T_MEM} mm (3 layers), the thinnest a 0.4 mm nozzle prints well.",
          "- **Veins**: primaries leave the spine's slope all along the wing (maples: the "
          "first ones out of the nut), sweep toward the tip and turn to meet the free edge "
          "square-on; each ends in a Y and most arms fork again, so the vein ends spread "
          "evenly along the edge. Cos² ridges " + ", ".join(
              f"{w:g} mm wide × {h:g} mm high" for w, h in VEIN_GEN) + " by generation.",
          f"- **Marginal vein**: a {RIM[0]:g} mm × {RIM[1]:g} mm lip along the free edge, which "
          "carries the thin edge (it is what stops real samaras tearing further).",
          "- **Edge raggedness**: the free edge wobbles (≈1/f spectrum, RMS edge_amp × max "
          "chord) and has a few small nicks; the leading edge stays smooth. Seeded by the "
          "species name, so every build is identical.",
          ] + spine_notes() + [""] + vein_notes() + ["",
          "## Reference photographs", "",
          "Public-domain focus-stacked macro scans by the USGS Bee Inventory and Monitoring "
          "Lab (Eastern Ecological Science Center), silver maple (*Acer saccharinum*), "
          "5616 px wide. The vein layout, the Y-forks, the marginal vein and the ragged "
          "trailing edge above are read from these:", "",
          "- Whole samara, wing venation from nut to tip: "
          "https://www.usgs.gov/media/images/silver-maple-samara-whole-md-pg-county",
          "- Trailing edge close-up (forking veins, marginal vein, frayed edge): "
          "https://www.usgs.gov/media/images/silver-maple-samara-wing-prince-georges-county-md",
          "- Seed head (nut) and the vein bundle leaving it: "
          "https://www.usgs.gov/media/images/silver-maple-samara-head-pg-county-md", ""]
    L += ["## Sources", ""] + [f"- {v}" for v in REF.values()]
    L += ["", "## Notes per species", ""] + [f"- **{s.key}**: {s.notes}" for s in SPECIES.values()]
    L += ["", "## Checks", ""]
    L += [f"- PROBLEM: {p}" for p in problems] or [
        "- All prints watertight, flat on the bed, inside the 256 mm bed, ballast fits the pocket."]
    (out / "SPECIES.md").write_text("\n".join(L) + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--no-predict", action="store_true")
    ap.add_argument("--no-render", action="store_true")
    ap.add_argument("--spine-scale", type=float, default=1.0,
                    help="scale every spine's thickness (1 = bulbous, as photographed; "
                         "0.6 = lighter, nearer the similar mass)")
    ap.add_argument("--solid-spine", action="store_true",
                    help="the old solid spine (skins + slicer infill), no lattice cells")
    a = ap.parse_args()
    global SPINE_SCALE, LATTICE
    SPINE_SCALE = a.spine_scale
    if a.solid_spine:
        LATTICE = None
    rows, parts, problems, zones = build(not a.no_predict, not a.no_render)
    plates, p2 = write_plates(parts, zones=zones)
    problems += p2
    write_outputs(rows, problems, plates)
    print((OUT / "SPECIES.md").read_text())
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    main()
