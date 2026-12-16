"""
Drop-test analysis — compare measured scale drops with the Samara simulation.

Reads a drop log (template: 04_cad/print/drop_log_template.csv, protocol:
04_cad/print/DROP_TEST.md), and for every drop:
  * measures the descent speed between each pair of height markers and the spin
    rate from the slow-motion frame count;
  * re-runs the model for THAT print: the BEM equilibrium at the weighed mass and the
    day's air density, and the 2-DOF release transient (samara_transient) from the
    measured release state, so a drop that has not finished spinning up is compared
    with the model's own trajectory, not only with the steady value;
  * turns the weighed blades into a wing areal density σ and projects what the
    full-size craft would weigh and how fast it would descend with a wing that
    dense. That is the number the morphology sweep said decides everything.

Run:  python 04_cad/drop_analysis.py my_drops.csv            # → my_drops_results/
      python 04_cad/drop_analysis.py --selftest              # synthetic drops, checks the maths
Out:  <log>_results/drops.csv (per drop), summary.md (per design and mass),
      compare.png (measured vs predicted), trajectories.png (height vs time)
"""
from __future__ import annotations

import argparse
import csv
import pathlib
import sys
import tempfile
from dataclasses import replace

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import print_kit as pk                   # noqa: E402  (designs, geometry, predictions)
import samara_bem as sb                  # noqa: E402

HYBRIDS = ("nymph", "tymbal", "tegmen")      # full-size prototypes from hybrid_kit.py


def is_hybrid(design):
    return design.partition(":")[0] in HYBRIDS


def is_species(design):
    """Natural-shape samara prints from species_kit.py (e.g. acer_pseudoplatanus)."""
    import species_kit as sk
    return design in sk.SPECIES


def known(design):
    return design in pk.DESIGNS or is_hybrid(design) or is_species(design)

TEMPLATE_COLS = [
    "date", "design", "drop_id", "scale", "blade_g", "hub_g", "ballast_g", "total_g",
    "temp_C", "elevation_m", "pressure_hPa", "release_height_m", "release", "release_rpm",
    "fps", "release_frame", "markers_m", "marker_frames", "marker_times_s",
    "spin_frame_start", "spin_frame_end", "spin_revs", "stability", "landing", "notes",
]


def _num(v, default=np.nan):
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


def _list(v):
    return [float(x) for x in str(v or "").replace(",", ";").split(";") if x.strip()]


# ── one drop ────────────────────────────────────────────────────────────────
def measure(row):
    """Measured quantities from one log row (no model)."""
    fps = _num(row.get("fps"))
    H0 = _num(row.get("release_height_m"))
    marks = _list(row.get("markers_m"))
    if not H0 == H0:
        raise ValueError("release_height_m is empty")
    if not _list(row.get("blade_g")) or not str(row.get("hub_g", "")).strip():
        raise ValueError("weigh the parts: blade_g and hub_g are required")
    if row.get("marker_frames"):
        if not (fps == fps and str(row.get("release_frame", "")).strip()):
            raise ValueError("marker_frames need fps and release_frame")
        fr = _list(row["marker_frames"])
        t = [(f - _num(row["release_frame"])) / fps for f in fr]
    else:
        t = _list(row.get("marker_times_s"))
    if len(marks) != len(t) or len(marks) < 2:
        raise ValueError("need ≥2 markers, each with a frame or a time")
    if np.any(np.asarray(t) <= 0):
        raise ValueError("a marker is crossed at or before release (check release_frame)")
    order = np.argsort(marks)[::-1]                      # top → bottom
    h = H0 - np.asarray(marks)[order]                    # fallen height at each marker
    t = np.asarray(t)[order]
    seg_v = np.diff(h) / np.diff(t)
    rpm = np.nan
    if str(row.get("spin_revs", "")).strip() and fps == fps:
        n_fr = _num(row["spin_frame_end"]) - _num(row["spin_frame_start"])
        rpm = _num(row["spin_revs"]) / (n_fr / fps) * 60.0
        t_spin = (0.5 * (_num(row["spin_frame_end"]) + _num(row["spin_frame_start"]))
                  - _num(row.get("release_frame"))) / fps
    else:
        t_spin = np.nan
    blades = _list(row.get("blade_g"))
    parts = sum(blades) + _num(row.get("hub_g"), 0.0) + _num(row.get("ballast_g"), 0.0)
    m = _num(row.get("total_g"), parts) if str(row.get("total_g", "")).strip() else parts
    return dict(h=h, t=t, seg_v=seg_v, v_bottom=float(seg_v[-1]), rpm=rpm, t_spin=t_spin,
                m_g=m, blade_g=float(np.mean(blades)) if blades else np.nan,
                mass_gap_g=(m - parts) if blades else np.nan)


_BLADE_CACHE = {}


def _blade_mesh(key, scale):
    if (key, scale) not in _BLADE_CACHE:
        cfg_s = pk.scaled_cfg(pk.DESIGNS[key]["cfg"], scale)
        r, c = pk.blade_stations(cfg_s)
        _BLADE_CACHE[(key, scale)] = (pk._vf(pk.blade_part(cfg_s)), float(np.trapezoid(c, r)))
    return _BLADE_CACHE[(key, scale)]


def model(row, meas):
    """Model prediction for this print, this mass, this air, this release."""
    if is_hybrid(row["design"]):
        return model_hybrid(row, meas)
    if is_species(row["design"]):
        return model_species(row, meas)
    d = pk.DESIGNS[row["design"]]
    scale = _num(row.get("scale"), 0.5)
    cfg_s = pk.scaled_cfg(d["cfg"], scale)
    rho = pk.rho_air(_num(row.get("temp_C"), 20.0), _num(row.get("elevation_m"), 200.0),
                     _num(row.get("pressure_hPa"), None) if row.get("pressure_hPa") else None)
    cfg_s = replace(cfg_s, rho=rho)
    m = meas["m_g"] * 1e-3
    VF, plate_mm2 = _blade_mesh(d["blade"], scale)
    n = cfg_s.n_blades
    m_blade = meas["blade_g"]
    m_hub = _num(row.get("hub_g"))
    I, _ = pk.spin_inertia(VF, n, cfg_s.blade_coning_deg, cfg_s.theta_root_deg,
                           m_blade, m_hub, max(meas["m_g"] - n * m_blade - m_hub, 0.0))
    Om0 = _num(row.get("release_rpm"), 0.0) * 2 * np.pi / 60 if row.get("release_rpm") else 0.0
    t_max = max(8.0, 3 * meas["t"][-1])
    tr = pk.drop_trajectory(cfg_s, m, I, Om0=Om0, t_max=t_max)
    while tr["h"][-1] < meas["h"][-1] and t_max < 120:       # model must reach the floor
        t_max *= 2
        tr = pk.drop_trajectory(cfg_s, m, I, Om0=Om0, t_max=t_max)
    if not np.isfinite(tr["Vd"]):
        raise ValueError(f"the model finds no autorotation for this print at {meas['m_g']:.1f} g")
    if tr["h"][-1] < meas["h"][-1]:
        raise ValueError("the model trajectory does not reach the lowest marker")
    t_pred = np.interp(meas["h"], tr["h"], tr["t"])
    seg_pred = np.diff(meas["h"]) / np.diff(t_pred)
    rpm_at = (np.interp(meas["t_spin"], tr["t"], tr["Om"]) * 60 / (2 * np.pi)
              if meas["t_spin"] == meas["t_spin"] else np.nan)
    sigma = m_blade / plate_mm2 * 1e3                    # kg/m² (g/mm² × 1e3)
    return dict(rho=rho, Vd=tr["Vd"], scale=scale, rpm_steady=tr["Om_eq"] * 60 / (2 * np.pi),
                t_pred=t_pred, seg_pred=seg_pred, v_bottom_pred=float(seg_pred[-1]),
                rpm_pred=rpm_at, I_spin=I, sigma=sigma, traj=tr,
                plate_full_m2=plate_mm2 * 1e-6 / scale ** 2)


def model_hybrid(row, meas):
    """Same comparison for a full-size hybrid prototype (hybrid_kit.py). blade_g is one
    wing as flown (panel + spar + fitting), hub_g both body halves."""
    import hybrid_kit as hk
    rho = pk.rho_air(_num(row.get("temp_C"), 20.0), _num(row.get("elevation_m"), 200.0),
                     _num(row.get("pressure_hPa"), None) if row.get("pressure_hPa") else None)
    cfg, m, I, area_mm2 = hk.drop_model(row["design"], meas["blade_g"], _num(row.get("hub_g")),
                                        meas["m_g"], rho=rho)
    Om0 = _num(row.get("release_rpm"), 0.0) * 2 * np.pi / 60 if row.get("release_rpm") else 0.0
    t_max = max(8.0, 3 * meas["t"][-1])
    tr = pk.drop_trajectory(cfg, m, I, Om0=Om0, t_max=t_max)
    while tr["h"][-1] < meas["h"][-1] and t_max < 120:
        t_max *= 2
        tr = pk.drop_trajectory(cfg, m, I, Om0=Om0, t_max=t_max)
    if not np.isfinite(tr["Vd"]):
        raise ValueError(f"the model finds no autorotation for {row['design']} at {meas['m_g']:.1f} g "
                         "(drop analysis covers the spinning detents only: not nymph:feather or "
                         "tymbal/tegmen:stow)")
    if tr["h"][-1] < meas["h"][-1]:
        raise ValueError("the model trajectory does not reach the lowest marker")
    t_pred = np.interp(meas["h"], tr["h"], tr["t"])
    seg_pred = np.diff(meas["h"]) / np.diff(t_pred)
    rpm_at = (np.interp(meas["t_spin"], tr["t"], tr["Om"]) * 60 / (2 * np.pi)
              if meas["t_spin"] == meas["t_spin"] else np.nan)
    return dict(rho=rho, Vd=tr["Vd"], scale=1.0, rpm_steady=tr["Om_eq"] * 60 / (2 * np.pi),
                t_pred=t_pred, seg_pred=seg_pred, v_bottom_pred=float(seg_pred[-1]),
                rpm_pred=rpm_at, I_spin=I, sigma=meas["blade_g"] / area_mm2 * 1e3, traj=tr,
                plate_full_m2=area_mm2 * 1e-6)


def model_species(row, meas):
    """A natural-shape samara print (species_kit.py). blade_g is the bare print, hub_g 0,
    ballast_g what went in the nut pocket; scale is the print's k (blank: the kit's k).
    Maples (and the 180° Norway pair) get the BEM release transient on their own outline;
    the rolling samaras (ash, tulip tree) and the 90° pair are compared with the natural
    seed's measured descent speed Froude-scaled to this print (constant speed: they
    reach it within a few tens of centimetres)."""
    import species_kit as sk
    rho = pk.rho_air(_num(row.get("temp_C"), 20.0), _num(row.get("elevation_m"), 200.0),
                     _num(row.get("pressure_hPa"), None) if row.get("pressure_hPa") else None)
    k = _num(row.get("scale"))
    dm = sk.drop_model(row["design"], k if k == k else None, meas["blade_g"], meas["m_g"], rho=rho)
    m = meas["m_g"] * 1e-3
    if dm["cfg"] is not None:
        Om0 = _num(row.get("release_rpm"), 0.0) * 2 * np.pi / 60 if row.get("release_rpm") else 0.0
        t_max = max(8.0, 3 * meas["t"][-1])
        tr = pk.drop_trajectory(dm["cfg"], m, dm["I"], Om0=Om0, t_max=t_max)
        while tr["h"][-1] < meas["h"][-1] and t_max < 120:
            t_max *= 2
            tr = pk.drop_trajectory(dm["cfg"], m, dm["I"], Om0=Om0, t_max=t_max)
        if not np.isfinite(tr["Vd"]):
            raise ValueError(f"the model finds no autorotation for {row['design']} at "
                             f"{meas['m_g']:.1f} g")
        if tr["h"][-1] < meas["h"][-1]:
            raise ValueError("the model trajectory does not reach the lowest marker")
        Vd, rpm_ss = tr["Vd"], tr["Om_eq"] * 60 / (2 * np.pi)
    else:
        if not np.isfinite(dm["V_sim"]):
            raise ValueError(f"{row['design']}: no natural data and no model; log it for the "
                             "record, nothing to compare with")
        Vd, rpm_ss = dm["V_sim"], dm["rpm_sim"]
        t = np.linspace(0.0, (meas["h"][-1] + 1.0) / Vd, 400)
        tr = dict(t=t, h=Vd * t, Vz=np.full_like(t, Vd),
                  Om=np.full_like(t, rpm_ss * 2 * np.pi / 60), Vd=Vd, Om_eq=rpm_ss * 2 * np.pi / 60)
    t_pred = np.interp(meas["h"], tr["h"], tr["t"])
    seg_pred = np.diff(meas["h"]) / np.diff(t_pred)
    rpm_at = (np.interp(meas["t_spin"], tr["t"], tr["Om"]) * 60 / (2 * np.pi)
              if meas["t_spin"] == meas["t_spin"] else np.nan)
    return dict(rho=rho, Vd=Vd, scale=dm["k"], rpm_steady=rpm_ss, t_pred=t_pred,
                seg_pred=seg_pred, v_bottom_pred=float(seg_pred[-1]), rpm_pred=rpm_at,
                I_spin=dm["I"], sigma=meas["blade_g"] / dm["area_mm2"] * 1e3, traj=tr,
                plate_full_m2=dm["area_mm2"] * 1e-6, V_sim=dm["V_sim"], species=dm["species"])


def natural_projection(sp, k, m_g, v_meas, rho):
    """What a species print says about the natural seed: its measured speed carried back
    down by the same similarity law (V ∝ √k √(m / m_nat k³) √(ρ_ref / ρ)). Compare with sp.Vd."""
    import species_kit as sk
    M = sp.mass * 1e-3 * k ** 3
    return sp.mass * 1e-6, v_meas / np.sqrt(k) / np.sqrt(m_g / M * sk.RHO_REF / rho)


_FULL_CACHE = {}


def full_size_projection(design, sigma, scale):
    """Full-size craft with a wing of areal density σ: m = payload + σ·A·n, V_d from
    the BEM (the morphology sweep's coupled mode, with the measured σ). A is the
    printed plate scaled up (root strip included), the same shape σ was measured on."""
    key = (design, round(sigma, 2), scale)
    if key not in _FULL_CACHE:
        cfg = pk.DESIGNS[design]["cfg"]
        r, c = pk.blade_stations(cfg, r0=pk.PLATE_R0 / scale)
        m = pk.PAYLOAD_FULL + sigma * float(np.trapezoid(c, r)) * 1e-6 * cfg.n_blades
        _FULL_CACHE[key] = (m, sb.solve(cfg, m)[0])
    return _FULL_CACHE[key]


# ── whole log ───────────────────────────────────────────────────────────────
def analyse(log_path, out_dir=None, plots=True):
    log_path = pathlib.Path(log_path)
    out = pathlib.Path(out_dir) if out_dir else log_path.with_name(log_path.stem + "_results")
    out.mkdir(parents=True, exist_ok=True)
    with open(log_path, newline="") as fh:
        rows = [r for r in csv.DictReader(fh) if r.get("design", "").strip()
                and not r["design"].startswith("#")]
    res = []
    for row in rows:
        if not known(row["design"]):
            import species_kit as sk
            print(f"skip drop {row.get('drop_id')}: unknown design {row['design']!r} "
                  f"(one of {', '.join(pk.DESIGNS)}, {', '.join(HYBRIDS)}, "
                  f"{', '.join(sk.SPECIES)})")
            continue
        try:
            me = measure(row)
            mo = model(row, me)
        except (ValueError, KeyError, ZeroDivisionError) as e:
            print(f"skip drop {row.get('drop_id', '?')}: {e}")
            continue
        if is_hybrid(row["design"]):                      # already full size
            m_full, vd_full = me["m_g"] * 1e-3, mo["Vd"]
        elif is_species(row["design"]):                   # back to the natural seed
            m_full, vd_full = natural_projection(mo["species"], mo["scale"], me["m_g"],
                                                 me["v_bottom"], mo["rho"])
        else:
            m_full, vd_full = full_size_projection(row["design"], mo["sigma"], mo["scale"])
        res.append(dict(row=row, me=me, mo=mo, m_full=m_full, vd_full=vd_full))
        print(f"{row['design']:>9s} #{row.get('drop_id', '?'):>3s}  {me['m_g']:5.1f} g  "
              f"v_bottom {me['v_bottom']:.2f} (model {mo['v_bottom_pred']:.2f}, steady "
              f"{mo['Vd']:.2f}) m/s   RPM {me['rpm']:.0f} (model {mo['rpm_pred']:.0f}, steady "
              f"{mo['rpm_steady']:.0f})")

    cols = ["design", "drop_id", "mass_g", "rho", "sigma_kg_m2", "v_bottom_meas", "v_bottom_model",
            "v_ratio", "Vd_steady_model", "rpm_meas", "rpm_model", "rpm_ratio", "rpm_steady_model",
            "t_bottom_meas", "t_bottom_model", "full_size_mass_g", "full_size_Vd",
            "stability", "landing", "mass_gap_g"]
    with open(out / "drops.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in res:
            me, mo, row = r["me"], r["mo"], r["row"]
            w.writerow([row["design"], row.get("drop_id", ""), f"{me['m_g']:.2f}", f"{mo['rho']:.4f}",
                        f"{mo['sigma']:.3f}", f"{me['v_bottom']:.3f}", f"{mo['v_bottom_pred']:.3f}",
                        f"{me['v_bottom']/mo['v_bottom_pred']:.3f}", f"{mo['Vd']:.3f}",
                        f"{me['rpm']:.0f}", f"{mo['rpm_pred']:.0f}",
                        f"{me['rpm']/mo['rpm_pred']:.3f}" if mo['rpm_pred'] == mo['rpm_pred'] else "",
                        f"{mo['rpm_steady']:.0f}", f"{me['t'][-1]:.3f}", f"{mo['t_pred'][-1]:.3f}",
                        f"{r['m_full']*1e3:.1f}", f"{r['vd_full']:.2f}",
                        row.get("stability", ""), row.get("landing", ""),
                        f"{me['mass_gap_g']:.2f}" if me['mass_gap_g'] == me['mass_gap_g'] else ""])
    write_summary(res, out)
    if plots and res:
        make_plots(res, out)
    return res, out


def _groups(res, gap_g=1.0):
    """Repeat drops of one configuration: same design, scale and release method, and
    masses that chain together within gap_g (so 10.49 g and 10.51 g stay together)."""
    by = {}
    for r in res:
        row = r["row"]
        key = (row["design"], r["mo"]["scale"], (row.get("release") or "rest").strip())
        by.setdefault(key, []).append(r)
    out = []
    for key, rs in sorted(by.items()):
        rs = sorted(rs, key=lambda r: r["me"]["m_g"])
        cur = [rs[0]]
        for r in rs[1:]:
            if r["me"]["m_g"] - cur[-1]["me"]["m_g"] > gap_g:
                out.append((key, cur)); cur = []
            cur.append(r)
        out.append((key, cur))
    return out


def write_summary(res, out):
    L = ["# Drop-test results vs model", "",
         "v_bottom is the measured speed over the lowest marker pair; 'model' is the "
         "transient model's speed over the same heights for this release, and 'steady' is "
         "the autorotation equilibrium. Ratios are measured ÷ model (1.00 = exact). "
         "Spread is the sample standard deviation over repeat drops.", "",
         "| design | scale | release | mass [g] | drops | v_bottom [m/s] | model | steady V_d | "
         "v ratio | RPM | model RPM | RPM ratio | σ [kg/m²] | full-size mass [g] | "
         "full-size V_d [m/s] |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for (d, sc, rel), rs in _groups(res):
        mg = np.mean([r["me"]["m_g"] for r in rs])
        vb = np.array([r["me"]["v_bottom"] for r in rs])
        vp = np.array([r["mo"]["v_bottom_pred"] for r in rs])
        rp = np.array([r["me"]["rpm"] for r in rs])
        rpp = np.array([r["mo"]["rpm_pred"] for r in rs])
        sd = (lambda a: f" ± {np.nanstd(a, ddof=1):.2f}" if np.sum(np.isfinite(a)) > 1 else "")
        sdr = (lambda a: f" ± {np.nanstd(a, ddof=1):.0f}" if np.sum(np.isfinite(a)) > 1 else "")
        L.append(f"| {d} | {sc:g} | {rel} | {mg:.1f} | {len(rs)} | {np.mean(vb):.2f}{sd(vb)} | {np.mean(vp):.2f} | "
                 f"{np.mean([r['mo']['Vd'] for r in rs]):.2f} | {np.mean(vb/vp):.2f} | "
                 f"{np.nanmean(rp):.0f}{sdr(rp)} | {np.nanmean(rpp):.0f} | "
                 f"{np.nanmean(rp/rpp):.2f} | {np.mean([r['mo']['sigma'] for r in rs]):.2f} | "
                 f"{np.mean([r['m_full'] for r in rs])*1e3:.0f} | "
                 f"{np.mean([r['vd_full'] for r in rs]):.2f} |")
    L += ["", "Full-size columns: the full-size design with a wing as dense as the printed one "
          "(σ above), on the baseline 41.25 g payload. The morphology sweep assumed "
          f"σ = 2.4 kg/m²; the printed half-scale plate is ≈1.4 kg/m² (tab included).",
          "", "Natural-shape samaras (species_kit.py): 'model' is the BEM transient for the "
          "maples and the Froude-scaled natural descent speed for ash, tulip tree and the "
          "90° pair; the full-size columns instead give the natural seed's mass [mg as g÷1000] "
          "and the natural V_d this drop implies (measured speed scaled back down by "
          "√k·√(m/m_nat k³)). Compare that with the published V_d in species/SPECIES.md."]
    gaps = [r for r in res if r["me"]["mass_gap_g"] == r["me"]["mass_gap_g"]
            and abs(r["me"]["mass_gap_g"]) > 0.3]
    if gaps:
        L += ["", "Check: total_g differs from the sum of parts by more than 0.3 g on drops "
              + ", ".join(str(r["row"].get("drop_id")) for r in gaps) + " (tape or glue?)."]
    (out / "summary.md").write_text("\n".join(L) + "\n")


def make_plots(res, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    designs = sorted({r["row"]["design"] for r in res})
    cmap = plt.get_cmap("tab10")
    col = {d: cmap(i % 10) for i, d in enumerate(designs)}

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.8))
    for r in res:
        c = col[r["row"]["design"]]
        a1.plot(r["mo"]["v_bottom_pred"], r["me"]["v_bottom"], "o", color=c)
        if r["me"]["rpm"] == r["me"]["rpm"]:
            a2.plot(r["mo"]["rpm_pred"], r["me"]["rpm"], "o", color=c)
    for a, lab in ((a1, "descent speed, lowest segment [m/s]"), (a2, "spin rate [RPM]")):
        lo, hi = a.get_xlim()[0], a.get_xlim()[1]
        lo2, hi2 = min(lo, a.get_ylim()[0]), max(hi, a.get_ylim()[1])
        xx = np.array([lo2, hi2])
        a.plot(xx, xx, "k-", lw=0.8)
        a.fill_between(xx, 0.9 * xx, 1.1 * xx, color="0.85", zorder=0, label="±10 %")
        a.set_xlabel(f"model {lab}"); a.set_ylabel(f"measured {lab}")
        a.set_xlim(lo2, hi2); a.set_ylim(lo2, hi2)
    for d in designs:
        a1.plot([], [], "o", color=col[d], label=d)
    a1.legend(fontsize=8)
    fig.suptitle("Scale drop tests: measured vs model (same mass, air and release)")
    fig.tight_layout(); fig.savefig(out / "compare.png", dpi=140); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7, 5))
    for r in res:
        c = col[r["row"]["design"]]
        tr = r["mo"]["traj"]
        k = tr["t"] <= r["me"]["t"][-1] * 1.1
        ax.plot(tr["t"][k], tr["h"][k], "-", color=c, lw=0.8, alpha=0.7)
        ax.plot(r["me"]["t"], r["me"]["h"], "o", color=c, ms=4)
    for d in designs:
        ax.plot([], [], "o-", color=col[d], label=d)
    ax.invert_yaxis(); ax.set_xlabel("time since release [s]"); ax.set_ylabel("height fallen [m]")
    ax.set_title("Marker crossings (dots) vs model trajectory (lines)")
    ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(out / "trajectories.png", dpi=140); plt.close(fig)


# ── self-test: drops generated by the model must come back at ratio 1 ──────
def selftest():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="drop_selftest_"))
    log = tmp / "synthetic.csv"
    fps, H0, marks = 240.0, 6.0, [5.0, 3.0, 2.0, 0.5]
    rows = []
    for design, blades, hub, ballast in (("baseline", [5.4], 4.1, 1.0),
                                         ("tri", [5.4, 5.5, 5.3], 4.3, 1.0)):
        scale = 0.5
        cfg_s = pk.scaled_cfg(pk.DESIGNS[design]["cfg"], scale)
        rho = pk.rho_air(20.0, 200.0)
        m_g = sum(blades) + hub + ballast
        VF, _ = _blade_mesh(pk.DESIGNS[design]["blade"], scale)
        I, _ = pk.spin_inertia(VF, cfg_s.n_blades, 10.0, -2.6, float(np.mean(blades)), hub, ballast)
        tr = pk.drop_trajectory(replace(cfg_s, rho=rho), m_g * 1e-3, I, t_max=20.0)
        t_m = np.interp(H0 - np.array(marks), tr["h"], tr["t"])
        ts = t_m[-2] + 0.05
        om = np.interp(ts, tr["t"], tr["Om"])
        n_fr = 48
        revs = om / (2 * np.pi) * n_fr / fps
        rows.append(dict(date="selftest", design=design, drop_id=f"S{len(rows)+1}", scale=scale,
                         blade_g=";".join(map(str, blades)), hub_g=hub, ballast_g=ballast,
                         total_g="", temp_C=20, elevation_m=200, pressure_hPa="",
                         release_height_m=H0, release="rest", release_rpm="", fps=fps,
                         release_frame=100, markers_m=";".join(map(str, marks)),
                         marker_frames=";".join(f"{100 + t * fps:.3f}" for t in t_m),
                         marker_times_s="", spin_frame_start=f"{100 + ts*fps - n_fr/2:.3f}",
                         spin_frame_end=f"{100 + ts*fps + n_fr/2:.3f}", spin_revs=f"{revs:.4f}",
                         stability=5, landing="flat", notes="synthetic"))
    import species_kit as sk
    for key, extra_g in (("acer_pseudoplatanus", 0.3), ("fraxinus_americana", 0.4)):
        sp, c_max, k, part, info = sk.print_geometry(key)
        V, F = pk._vf(part)
        p_g = float(pk.mesh_report(V, F)["volume_mm3"] * sk.RHO_PLA)
        m_g = sp.mass * 1e-3 * k ** 3 + extra_g
        ballast = m_g - p_g
        rho = pk.rho_air(20.0, 200.0)
        dm = sk.drop_model(key, None, p_g, m_g, rho=rho)
        if dm["cfg"] is not None:
            tr = pk.drop_trajectory(dm["cfg"], m_g * 1e-3, dm["I"], t_max=30.0)
        else:
            t = np.linspace(0, 10, 2001)
            tr = dict(t=t, h=dm["V_sim"] * t, Om=np.full_like(t, dm["rpm_sim"] * 2 * np.pi / 60))
        t_m = np.interp(H0 - np.array(marks), tr["h"], tr["t"])
        ts = t_m[-2] + 0.05
        om = np.interp(ts, tr["t"], tr["Om"])
        n_fr = 48
        rows.append(dict(date="selftest", design=key, drop_id=f"S{len(rows)+1}", scale="",
                         blade_g=f"{p_g:.4f}", hub_g=0, ballast_g=f"{ballast:.4f}", total_g="",
                         temp_C=20, elevation_m=200, pressure_hPa="", release_height_m=H0,
                         release="rest", release_rpm="", fps=fps, release_frame=100,
                         markers_m=";".join(map(str, marks)),
                         marker_frames=";".join(f"{100 + t * fps:.3f}" for t in t_m),
                         marker_times_s="", spin_frame_start=f"{100 + ts*fps - n_fr/2:.3f}",
                         spin_frame_end=f"{100 + ts*fps + n_fr/2:.3f}",
                         spin_revs=f"{om / (2 * np.pi) * n_fr / fps:.4f}",
                         stability=5, landing="flat", notes="synthetic"))
    with open(log, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=TEMPLATE_COLS)
        w.writeheader(); w.writerows(rows)
    res, out = analyse(log, plots=True)
    ok = True
    for r in res:
        rv = r["me"]["v_bottom"] / r["mo"]["v_bottom_pred"]
        rr = r["me"]["rpm"] / r["mo"]["rpm_pred"]
        good = abs(rv - 1) < 0.01 and abs(rr - 1) < 0.02
        ok &= good
        if is_species(r["row"]["design"]):              # natural V_d must come back
            sp = r["mo"]["species"]
            if r["mo"]["V_sim"] == r["mo"]["V_sim"] and r["mo"].get("species").mode == "rolling":
                good &= abs(r["vd_full"] / sp.Vd - 1) < 0.01
            ok &= good
        print(f"selftest {r['row']['design']}: v ratio {rv:.4f}, rpm ratio {rr:.4f}, "
              f"σ {r['mo']['sigma']:.2f} kg/m², "
              + (f"natural seed {r['m_full']*1e6:.0f} mg → " if is_species(r['row']['design'])
                 else f"full-size {r['m_full']*1e3:.0f} g → ")
              + f"{r['vd_full']:.2f} m/s  {'PASS' if good else 'FAIL'}")
    print(f"selftest {'PASS' if ok else 'FAIL'}  (outputs in {out})")
    return ok


def main():
    ap = argparse.ArgumentParser(description="Compare drop-test logs with the model.")
    ap.add_argument("log", nargs="?", help="drop log CSV (see print/drop_log_template.csv)")
    ap.add_argument("--out", help="output folder (default: <log>_results)")
    ap.add_argument("--no-plots", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        sys.exit(0 if selftest() else 1)
    if not a.log:
        ap.error("give a drop log CSV, or --selftest")
    analyse(a.log, a.out, plots=not a.no_plots)


if __name__ == "__main__":
    main()
