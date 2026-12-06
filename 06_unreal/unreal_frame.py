"""
The one coordinate conversion from this repo's metric frame to Unreal Engine's frame.

Repo frame handed to to_unreal(): right-handed, Z up, metres.
  * 04_cad airframe:      x = span, y = chord, z = up (spin axis)
  * 03_swarm dispersal:   reordered by the exporter to x = East, y = North, z = up
Unreal Engine:            left-handed, Z up, centimetres (1 Unreal unit = 1 cm)

Every exporter in 06_unreal calls to_unreal(); nothing else converts coordinates.
Triangle winding is fixed automatically from handedness_flips(), so to_unreal()
only has to map points.
"""
from __future__ import annotations

import numpy as np

M_TO_CM = 100.0


def to_unreal(p_m):
    """Map points (..., 3) in the repo frame (right-handed, Z up, m) to Unreal (cm).

    Must return an array of the same shape. The mapping has to be a pure axis
    permutation/sign change times M_TO_CM, keep +Z as up, and mirror space once
    (right-handed → left-handed). check() enforces all of that.
    """
    p = np.asarray(p_m, dtype=float)
    # Cesium for Unreal convention: East = +X, North = −Y, Up = +Z. Negating one
    # axis is the single mirror that turns right-handed into left-handed.
    return p * np.array([1.0, -1.0, 1.0]) * M_TO_CM


def handedness_flips() -> bool:
    """True if to_unreal mirrors space (det < 0): triangle winding must then be reversed."""
    J = to_unreal(np.eye(3)) - to_unreal(np.zeros(3))
    return bool(np.linalg.det(J) < 0)


def check() -> bool:
    """Self-checks any valid mapping must pass. Raises AssertionError otherwise."""
    o = to_unreal(np.zeros(3))
    assert np.allclose(o, 0.0), "origin must map to origin (no offsets here)"
    up = to_unreal(np.array([0.0, 0.0, 1.0]))
    assert np.allclose(up, [0.0, 0.0, M_TO_CM]), "+Z up must stay +Z up, scaled m→cm"
    J = to_unreal(np.eye(3))
    assert np.allclose(np.abs(J).sum(axis=1), M_TO_CM) and np.allclose(np.abs(J).sum(axis=0), M_TO_CM), \
        "each axis must map to exactly one Unreal axis, scaled ×100 (permutation/sign only)"
    assert handedness_flips(), "Unreal is left-handed: the mapping must mirror space exactly once"
    pts = np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]])
    assert to_unreal(pts).shape == pts.shape, "must preserve array shape"
    return True


if __name__ == "__main__":
    check()
    print("unreal_frame: mapping OK")
    for name, v in (("+x", [1, 0, 0]), ("+y", [0, 1, 0]), ("+z", [0, 0, 1])):
        print(f"  repo {name} (1 m) → Unreal {to_unreal(np.array(v, float))} cm")
