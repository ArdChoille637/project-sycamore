#!/usr/bin/env python3
"""Vein-aligned print direction for the samara membrane.

A real samara's paper-thin wing is not isotropic: in the Tipuana tipu samara the fibre
arrays change direction across the wing, and each region resists the deformation it
meets in flight (Braunshtein et al. 2026, Acta Biomater., doi:10.1016/j.actbio.2026.01.042;
Ezra et al. 2023, doi:10.1016/j.actbio.2022.12.040). Spin does not make up for it: the
centrifugal pull is radial, so it tightens the wing along its span and hardly across
the chord (project file wing_refinement/RESEARCH_lattice_spin.md).

The printed equivalent of fibre direction is extrusion direction. The membrane is three
solid layers, so the slicer's solid-infill angle decides which way every line runs.
This module splits the membrane into zones by the local direction of the nearest vein
(binned to BIN_DEG) and gives each zone a Bambu Studio modifier that sets
infill_direction to that angle with the aligned-rectilinear pattern (every layer the
same way), so the lines follow the veins the way the natural fibres do.
"""
from __future__ import annotations

import numpy as np

BIN_DEG = 15.0        # direction bins
MIN_AREA = 20.0       # drop zones smaller than this [mm²] (they keep the default)
MEMBRANE_MAX = 0.5    # a grid point is membrane if Z ≤ T_MEM + this (veins included)
SMOOTH = 3.0         # smoothing of the direction field [mm]
MOD_H = 3.0           # modifier prism height [mm]: covers the membrane and the veins
SETTINGS = {          # per-zone Bambu Studio settings (infill_direction added per zone)
    "internal_solid_infill_pattern": "alignedrectilinear",
    "top_surface_pattern": "alignedrectilinear",
    "bottom_surface_pattern": "alignedrectilinear",
}


def direction_field(polylines, X0, Y0, dx, shape, mask, smooth=SMOOTH):
    """Angle [deg, 0–180] of the nearest vein segment at each masked grid point."""
    from scipy.spatial import cKDTree
    mids, ang = [], []
    for P in polylines:
        P = np.asarray(P)
        if len(P) < 2:
            continue
        # resample every ~0.5 mm so nearest-midpoint ≈ nearest-segment
        seg = np.diff(P, axis=0)
        L = np.hypot(*seg.T)
        for A, d, l in zip(P[:-1], seg, L):
            n = max(1, int(l / 0.5))
            t = (np.arange(n) + 0.5) / n
            mids.append(A + t[:, None] * d)
            ang.append(np.full(n, np.degrees(np.arctan2(d[1], d[0])) % 180.0))
    mids, ang = np.vstack(mids), np.concatenate(ang)
    gx, gy = X0 + dx * np.arange(shape[0]), Y0 + dx * np.arange(shape[1])
    GX, GY = np.meshgrid(gx, gy, indexing="ij")
    out = np.full(shape, np.nan)
    _, idx = cKDTree(mids).query(np.column_stack([GX[mask], GY[mask]]))
    out[mask] = ang[idx]
    if smooth > 0:                       # circular (doubled-angle) smoothing: coherent bands
        from scipy.ndimage import gaussian_filter
        sg = smooth / dx
        w = gaussian_filter(mask.astype(float), sg) + 1e-12
        c = gaussian_filter(np.where(mask, np.cos(np.radians(2 * out)), 0), sg) / w
        s = gaussian_filter(np.where(mask, np.sin(np.radians(2 * out)), 0), sg) / w
        out = np.where(mask, np.degrees(np.arctan2(s, c)) / 2 % 180.0, np.nan)
    return out


def zones(theta, X0, Y0, dx, bin_deg=BIN_DEG, min_area=MIN_AREA):
    """[(shapely polygon, angle_deg)] — connected regions of equal binned direction."""
    from scipy.ndimage import label
    from shapely.geometry import box
    from shapely.ops import unary_union
    ok = np.isfinite(theta)
    b = np.full(theta.shape, -1)
    b[ok] = np.round(theta[ok] / bin_deg).astype(int) % int(round(180 / bin_deg))
    out = []
    for k in np.unique(b[ok]):
        lab, n = label(b == k)
        for r in range(1, n + 1):
            m = lab == r
            if m.sum() * dx * dx < min_area:
                continue
            rects = []
            for i in np.flatnonzero(m.any(axis=1)):          # column runs → boxes
                col = np.r_[False, m[i], False].astype(int)
                st = np.flatnonzero(np.diff(col) == 1)
                en = np.flatnonzero(np.diff(col) == -1)
                x = X0 + dx * i
                rects += [box(x - dx / 2, Y0 + dx * (s - 0.5), x + dx / 2, Y0 + dx * (e - 0.5))
                          for s, e in zip(st, en)]
            poly = unary_union(rects).simplify(0.25 * dx * 2)
            if not poly.is_empty:
                out.append((poly, float(k * bin_deg)))
    return out


def prism(poly, h=MOD_H):
    """Manifold prism (z 0 … h) over a shapely (Multi)Polygon."""
    import manifold3d as m3
    from shapely.geometry.polygon import orient
    geoms = getattr(poly, "geoms", [poly])
    loops = []
    for g in geoms:
        if g.is_empty or g.area < 1e-3:
            continue
        g = orient(g, 1.0)                    # outer loop CCW, holes CW (positive fill)
        loops.append(np.asarray(g.exterior.coords)[:-1])
        loops += [np.asarray(r.coords)[:-1] for r in g.interiors]
    xs = m3.CrossSection([L for L in loops])
    return xs.extrude(h).translate([0, 0, -0.5])
