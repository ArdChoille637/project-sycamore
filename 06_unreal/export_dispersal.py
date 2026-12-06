"""
Export a swarm-dispersal run (03_swarm/dispersal.py) as a trajectory table for Unreal.

Unreal plays this back (Sequencer keys or instanced meshes); it does not
simulate anything itself. Positions go through unreal_frame.to_unreal().

Columns (one row per agent per time step):
  agent, t_s, x_cm, y_cm, z_cm, spin_deg, mode
  * spin_deg — accumulated rotor angle at the REAL spin rate (no display slowdown)
  * mode     — 'spinup' during the release transient, 'autorotation' after
A JSON sidecar records units, frame, solver numbers and the run settings.

Run:  ~/sycamore-cad-env/bin/python 06_unreal/export_dispersal.py [n_t]
Out:  06_unreal/output/dispersal/dispersal_baseline.csv + .json
"""
from __future__ import annotations

import csv
import json
import pathlib
import subprocess
import sys
from dataclasses import asdict

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "03_swarm"))
import dispersal as dp          # noqa: E402  (puts 01_aero and 02_fire on sys.path)
import unreal_frame as uf       # noqa: E402

OUT = HERE / "output" / "dispersal"


def spin_angle_deg(t, rpm, t_spinup):
    """Accumulated rotor angle. Spin-up is modelled as a LINEAR ramp from 0 to Ω*
    over the transient [Indicative: samara_transient gives time/height, not the
    ramp shape]; constant Ω* afterwards."""
    om = rpm * 2 * np.pi / 60.0
    t = np.asarray(t, float)
    ramp = om * t ** 2 / (2 * t_spinup)
    steady = om * t_spinup / 2 + om * (t - t_spinup)
    return np.rad2deg(np.where(t <= t_spinup, ramp, steady))


def git_commit():
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE,
                              capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return "unknown"


def main(n_t=120):
    uf.check()
    rel = dp.Release()
    res = dp.simulate(rel, n_t=n_t)
    t, traj = res["t"], res["traj"]                    # traj: (n_t, M, 3) as x=East, y=alt, z=North
    enu = traj[:, :, [0, 2, 1]].astype(float)          # → x=East, y=North, z=up (right-handed)
    ue = uf.to_unreal(enu)
    su = dp.SPINUP[rel.spinup]
    spin = spin_angle_deg(t, rel.rpm, su["t"])
    mode = np.where(t <= su["t"], "spinup", "autorotation")

    OUT.mkdir(parents=True, exist_ok=True)
    csv_path = OUT / "dispersal_baseline.csv"
    with open(csv_path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["agent", "t_s", "x_cm", "y_cm", "z_cm", "spin_deg", "mode"])
        for k in range(len(t)):
            for i in range(rel.M):
                x, y, z = ue[k, i]
                w.writerow([i, f"{t[k]:.4f}", f"{x:.2f}", f"{y:.2f}", f"{z:.2f}",
                            f"{spin[k]:.2f}", mode[k]])

    meta = dict(
        source="03_swarm/dispersal.py simulate()",
        git_commit=git_commit(),
        frame="Unreal: left-handed, Z up, centimetres; mapped from East/North/Up metres by 06_unreal/unreal_frame.to_unreal",
        origin="fire centre at ground level",
        n_agents=rel.M, n_steps=int(len(t)), duration_s=float(res["T"]),
        descent_speed_ms=float(rel.Vd), spin_rpm=float(rel.rpm),
        spinup=dict(bracket=rel.spinup, **su, ramp="linear [Indicative]"),
        wind=dict(speed_ms=rel.wind_ms, from_deg=rel.wind_from, turb_i=rel.turb_i),
        release={k: v for k, v in asdict(rel).items() if k != "cfg"} | {"cfg": rel.cfg.name},
        columns=["agent", "t_s", "x_cm", "y_cm", "z_cm", "spin_deg", "mode"],
    )
    (OUT / "dispersal_baseline.json").write_text(json.dumps(meta, indent=2, default=float))

    land = ue[-1]
    print(f"{rel.M} agents × {len(t)} steps over {res['T']:.1f} s  "
          f"(V_d {rel.Vd:.2f} m/s, {rel.rpm:.0f} RPM, spin-up '{rel.spinup}' {su['t']} s)")
    print(f"release z {ue[0, :, 2].mean():.0f} cm, landing z {land[:, 2].max():.1f} cm max; "
          f"landing x [{land[:, 0].min():.0f},{land[:, 0].max():.0f}] y [{land[:, 1].min():.0f},{land[:, 1].max():.0f}] cm")
    print(f"CSV → {csv_path}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 120)
