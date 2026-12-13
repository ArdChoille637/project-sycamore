"""
Animated render of the baseline Sycamore samara in autorotation — Project Sycamore, 04_cad.

Geometry comes from the parametric airframe (samara_wireframe.build_airframe). The
descent speed and spin rate come from the validated BEM equilibrium
(samara_bem.solve), so the picture is only as good as those solver numbers.

Timing (stated on the frame):
  * altitude counts down at the real descent speed V_d (1 video second = 1 s)
  * the rotor is drawn at a slowed spin so the rotation is visible at 30 fps;
    the real spin is Ω* (≈650 RPM), the displayed spin is Ω*/SPIN_SLOW

Honest scope: the rotor is drawn turning about the hub axis, which is the aero
solver's convention. The real device turns about its own CG axis (CG is offset
outboard by r_cg, see samara_mass); that wobble is NOT rendered here. No wind,
no transient (see samara_transient for the active→passive transition).

Run:  ~/sycamore-cad-env/bin/python 04_cad/render_sim.py
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.animation as animation  # noqa: E402
import matplotlib.pyplot as plt           # noqa: E402
import numpy as np                        # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

import samara_wireframe as sw            # noqa: E402

FPS = 30
DURATION_S = 10.0          # real seconds of descent shown
H0 = 40.0                  # illustrative start altitude [m AGL]
SPIN_SLOW = 11.0           # display spin = real spin / SPIN_SLOW
PARTS_COLOUR = {"blade": "#2b8a5f", "root": "#8d9aa3", "boss": "#aab4bb",
                "pod": "#c0572b", "core": "#3b6fb6"}


def rz(a):
    c, s = np.cos(a), np.sin(a)
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])


def main():
    cfg = sw.sb.SAMARA
    Vd, Om, _info = sw.sb.solve(cfg, 0.075, return_info=True)
    rpm = Om * 60 / (2 * np.pi)
    mm = sw.sm.MassModel(cfg)
    s = mm.stability()
    print(f"V_d = {Vd:.2f} m/s, Ω* = {rpm:.1f} RPM, CG r={s['r_cg']*100:.1f} cm z={s['z_cg']*100:+.1f} cm")

    parts = sw.build_airframe(cfg)
    names = list(PARTS_COLOUR)
    base = {n: (parts[n][0], parts[n][1]) for n in names}

    step = (Om / SPIN_SLOW) / FPS          # rad per frame (displayed)
    n_frames = int(DURATION_S * FPS)

    fig = plt.figure(figsize=(8, 7), dpi=110)
    ax = fig.add_subplot(111, projection="3d", computed_zorder=False)
    ax.set_position([-0.05, -0.02, 1.1, 1.04])   # fill the frame; text overlays stay readable
    ax.set_proj_type("ortho")
    ax.set_xlim(-0.33, 0.33); ax.set_ylim(-0.33, 0.33); ax.set_zlim(-0.10, 0.10)
    ax.set_box_aspect((1, 1, 0.45))
    ax.set_axis_off()
    ax.view_init(elev=24, azim=-62)

    colls = {}
    for n in names:
        V, F = base[n]
        polys = [V[f] for f in F]
        c = Poly3DCollection(polys, facecolor=PARTS_COLOUR[n], edgecolor="none", alpha=0.95)
        ax.add_collection3d(c)
        colls[n] = c
    cg_pt = ax.scatter([], [], [], s=40, color="#111", depthshade=False)
    hdr = fig.text(0.03, 0.95, "", fontsize=11, family="monospace", color="#1d2a24")
    foot = fig.text(0.03, 0.03,
                    f"Baseline samara · descent at real V_d = {Vd:.2f} m/s · "
                    f"spin shown at 1/{SPIN_SLOW:.0f} of Ω* = {rpm:.0f} RPM\n"
                    "Rotor turns about the hub axis (aero convention); CG wobble not drawn.",
                    fontsize=8, color="#56655d")

    cg_base = np.array([s["r_cg"], 0.0, s["z_cg"]])

    def update(k):
        a = k * step
        R = rz(a)
        for n in names:
            V, F = base[n]
            Vr = V @ R.T
            colls[n].set_verts([Vr[f] for f in F])
        cg = R @ cg_base
        cg_pt._offsets3d = ([cg[0]], [cg[1]], [cg[2]])
        t = k / FPS
        alt = max(H0 - Vd * t, 0.0)
        hdr.set_text(f"t = {t:5.2f} s   altitude {alt:5.1f} m   "
                     f"spin {rpm:.0f} RPM (display 1/{SPIN_SLOW:.0f})")
        return list(colls.values())

    anim = animation.FuncAnimation(fig, update, frames=n_frames, blit=False)
    out = sw.OUT / "sim_baseline_autorotation.mp4"
    out.parent.mkdir(exist_ok=True)
    writer = animation.FFMpegWriter(fps=FPS, bitrate=4000,
                                    extra_args=["-pix_fmt", "yuv420p"])
    anim.save(out, writer=writer)
    print(f"wrote {out}  ({out.stat().st_size/1e6:.1f} MB, {n_frames} frames)")
    # one still for a quick check
    update(0)
    fig.savefig(sw.OUT / "sim_baseline_still.png", dpi=110)


if __name__ == "__main__":
    main()
