"""
Export the parametric Sycamore airframe (04_cad) as OBJ files Unreal can import.

Unreal's Interchange importer reads OBJ, glTF and FBX but not STL, so this is
the bridge from 04_cad to the Unreal project. One OBJ per part, in Unreal units
(cm, left-handed, Z up) via unreal_frame.to_unreal().

Run:  ~/sycamore-cad-env/bin/python 06_unreal/export_airframe.py
Out:  06_unreal/output/airframe/sycamore_baseline_<part>.obj
"""
from __future__ import annotations

import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "04_cad"))
import samara_wireframe as sw   # noqa: E402  (also puts 01_aero on sys.path)
import unreal_frame as uf       # noqa: E402

OUT = HERE / "output" / "airframe"
PARTS = ("blade", "root", "boss", "pod", "core")


def convert(V, F):
    """Repo-frame mesh → Unreal-frame mesh, keeping triangles facing outward.
    This is where the part must END UP inside Unreal (used for the expected bounds)."""
    Vu = uf.to_unreal(V)
    Fu = F[:, ::-1].copy() if uf.handedness_flips() else F.copy()
    return Vu, Fu


def obj_geometry(V, F):
    """What goes INTO the OBJ file. Unreal's Interchange OBJ importer treats OBJ as
    right-handed and negates Y on import (verified 2026-12-05: a blade written at
    y[-6,2] cm arrived at y[-2,6]). So the OBJ carries the right-handed repo frame,
    in cm, and the importer's own flip lands it on uf.to_unreal()."""
    return np.asarray(V, float) * uf.M_TO_CM, F.copy()


def write_obj(path, V, F, name):
    with open(path, "w", encoding="ascii") as fh:
        fh.write(f"# Project Sycamore airframe part '{name}' - cm, right-handed, Z up "
                 f"(Unreal's OBJ importer negates Y on import)\n")
        fh.write(f"o {name}\n")
        for x, y, z in V:
            fh.write(f"v {x:.5f} {y:.5f} {z:.5f}\n")
        for a, b, c in F + 1:                      # OBJ indices are 1-based
            fh.write(f"f {a} {b} {c}\n")


def main():
    uf.check()
    parts = sw.build_airframe(sw.sb.SAMARA)
    OUT.mkdir(parents=True, exist_ok=True)
    expected = {}
    for name in PARTS:
        V, F = parts[name]
        Vu, Fu = convert(V, F)
        # the conversion must keep the solid closed and outward-facing
        vol_m3 = sw._signed_volume(V, F)
        vol_cm3 = sw._signed_volume(Vu, Fu)
        ok = vol_cm3 > 0 and np.isclose(vol_cm3, vol_m3 * 1e6, rtol=1e-9)
        Vo, Fo = obj_geometry(V, F)
        ok = ok and sw._signed_volume(Vo, Fo) > 0
        path = OUT / f"sycamore_baseline_{name}.obj"
        write_obj(path, Vo, Fo, name)
        lo, hi = Vu.min(axis=0), Vu.max(axis=0)
        expected[name] = {"min": [round(float(v), 2) for v in lo], "max": [round(float(v), 2) for v in hi]}
        print(f"{name:6s} {len(Fu):5d} tris  volume {vol_cm3:8.3f} cm³  "
              f"bounds cm x[{lo[0]:.1f},{hi[0]:.1f}] y[{lo[1]:.1f},{hi[1]:.1f}] z[{lo[2]:.1f},{hi[2]:.1f}]  "
              f"{'OK' if ok else 'FAIL: winding or scale wrong'}")
        if not ok:
            raise SystemExit(1)
    # where each part must land inside Unreal; the editor import script checks against this
    (OUT / "expected_bounds_cm.json").write_text(json.dumps(expected, indent=2))
    print(f"OBJ → {OUT}  (+ expected_bounds_cm.json)")


if __name__ == "__main__":
    main()
