"""
Airframe-morphology variety sweep — Project Sycamore.

Tests how the samara airframe's SHAPE changes its passive (autorotating)
performance, using the existing Phase-1 physics unchanged:
  - samara_bem   : autorotation equilibrium V_d*, Ω* (BEM + LEV polar)
  - samara_transient : engine-cut transition (hover IC from samara_prop logic)
  - samara_mass  : CG / inertia conventions (generalised here to n blades)
No solver is modified; this module only builds Configs and reads results.

Test matrix
-----------
Named designs (whole-airframe morphologies):
  baseline        SAMARA headline (R 30 cm, c 8→3 cm, θ −2.6°, 1 wing)
  optimum         samara_optimize's superseded wider-chord optimum (chord ×1.8, θ −2.5°)
  sycamoreA_x     the validated natural Sycamore A planform scaled to R = 30 cm
                  (uniform chord, R/c̄ 3.89, hub 12 %)
  twin / tri / quad   baseline blade, 2/3/4 blades on a common hub (a balanced rotor)

One-factor-at-a-time families around the baseline:
  n_blades, chord scale (aspect ratio), span R, taper c_tip/c_root at fixed c̄,
  collective pitch θ, linear twist, blade coning β, hub cutout, payload mass.
plus a 2-D map: blade count × chord scale (the main morphology interaction).

Mass coupling (default, `--mass coupled`)
-----------------------------------------
Shape changes cost mass, so all-up mass is NOT held at 75 g by default:
  m = payload + σ·A_wing,  σ = (baseline wing mass) / (baseline wing area)
with the baseline split from samara_mass.MassModel (wing 45 % of 75 g → 33.75 g,
payload = prop 20 % + core 30 % + struct 5 % → 41.25 g). The baseline therefore
stays exactly 75 g. `--mass fixed` holds 75 g for every design (the convention
samara_optimize used) — run both to separate aero from weight effects.

Metrics per design
------------------
  aero      V_d, RPM, tip Mach, μ, tip Re, disk loading, well-posed flag
  geometry  R/c̄ (aspect ratio, what the code gates on) and R_g/c̄ (radius of
            gyration of the wing area over mean chord, the convention the LEV
            threshold is defined on — see STATUS "geometry decision"; the window
            itself is still a soft, citation-pending value, so it is REPORTED, not
            gated), max c/r (strip-theory slenderness: chord vs local radius)
            (flagged above 1.5× the baseline's own 1.78)
  stability pendulum margin (thrust-centre height z_T − z_cg, coned wing), spin-axis principal ordering (rigid-body), dQ/dΩ,
            2×2 Jacobian eigenvalues of (V_z, Ω) at equilibrium, settle time and
            altitude lost after an engine cut from hover (V_z0 = 0, Ω0 = Ω*)
  1/rev     hub orbit acceleration Ω²·r_cg (zero for a balanced n ≥ 2 rotor)
  mission   time aloft and wind drift (wind·H/V_d) from a 600 m release in 5 m/s

Tier: Indicative — inherits the BEM tier. Trends and orderings are the
deliverable; absolute numbers for designs far from the validated anchor
(e.g. very low aspect ratio, large c/r) are flagged, not trusted.

Run:  ~/ds/bin/python samara_morphology.py              # full sweep (≈2–4 min, parallel)
      ~/ds/bin/python samara_morphology.py --mass fixed
      ~/ds/bin/python samara_morphology.py --validate   # self-checks only
Out:  output/morphology/morphology_<mass>.csv, morphology_<mass>.png, morphology_<mass>.md
"""

import argparse
import csv
import os
from dataclasses import replace
from multiprocessing import Pool

import numpy as np

import samara_bem as sb
import samara_mass as sm
import samara_transient as st

G = sb.G

# ── baseline mass split (single source: samara_mass.MassModel defaults) ──
_MM0 = sm.MassModel(cfg=sb.SAMARA)
M0 = _MM0.m_total
M_WING0 = _MM0.m_wing
M_PROP0, M_CORE0, M_STRUCT0 = _MM0.m_prop, _MM0.m_core, _MM0.m_struct
Z_PROP, Z_CORE = _MM0.z_prop, _MM0.z_core
PAYLOAD0 = M_PROP0 + M_CORE0 + M_STRUCT0

# strip-theory slenderness flag: root chord / hub radius more than 1.5× the
# baseline's own (1.78) — the baseline is already non-slender at the root, so
# flag designs that are markedly MORE so rather than an absolute textbook limit.
CR_FLAG = 1.5 * (0.08 / (0.15 * 0.30))

RELEASE_ALT = 600.0      # m, matches the swarm study's common release height
WIND = 5.0               # m/s


# ── geometry helpers ─────────────────────────────────────────────────────
def wing_area(cfg):
    """Planform area of ONE blade [m²] (linear taper, hub cutout excluded)."""
    span = cfg.R * (1 - cfg.hub_frac)
    return 0.5 * (cfg.c_root + cfg.c_tip) * span


def mean_chord(cfg):
    return 0.5 * (cfg.c_root + cfg.c_tip)


def r_gyration(cfg, n=4001):
    """Radius of gyration of the blade AREA about the spin axis:
    R_g = sqrt(∫c r² dr / ∫c dr) over [r_hub, R]."""
    r_hub = cfg.hub_frac * cfg.R
    r = np.linspace(r_hub, cfg.R, n)
    c = cfg.c_root + (cfg.c_tip - cfg.c_root) * (r - r_hub) / (cfg.R - r_hub)
    return float(np.sqrt(np.trapezoid(c * r**2, r) / np.trapezoid(c, r)))


SIGMA = M_WING0 / wing_area(sb.SAMARA)          # wing areal density [kg/m²]


def all_up_mass(cfg, payload=PAYLOAD0, mode='coupled'):
    if mode == 'fixed':
        return M0
    return payload + SIGMA * wing_area(cfg) * cfg.n_blades


# ── n-blade mass properties (generalises samara_mass to a hub with n wings) ─
def mass_props(cfg, m_total, payload=PAYLOAD0, mode='coupled'):
    """Point-mass cloud: n identical wings (mass ∝ chord along each blade line,
    evenly spaced in azimuth, coned at blade_coning_deg like samara_mass), prop above / core below /
    structure in-plane on the spin axis. Payload parts keep the baseline ratios.
    Returns CG, I_spin about the vertical CG axis, principal ordering."""
    m_wing_tot = m_total - payload if mode == 'coupled' else M_WING0
    pay = payload if mode == 'coupled' else PAYLOAD0
    fp, fc, fs = M_PROP0 / PAYLOAD0, M_CORE0 / PAYLOAD0, M_STRUCT0 / PAYLOAD0
    r, c, _ = cfg.grid()
    dr = r[1] - r[0]
    beta = np.deg2rad(cfg.blade_coning_deg)
    dm1 = (m_wing_tot / cfg.n_blades) * (c * dr) / np.sum(c * dr)
    xs, ys, zs, ms = [], [], [], []
    for k in range(cfg.n_blades):
        a = 2 * np.pi * k / cfg.n_blades
        rr = r * np.cos(beta)                      # coned blade: radius r·cosβ,
        xs.append(rr * np.cos(a)); ys.append(rr * np.sin(a))
        zs.append(r * np.sin(beta)); ms.append(dm1)  # height r·sinβ (as samara_mass)
    xs.append([0, 0, 0]); ys.append([0, 0, 0]); zs.append([Z_PROP, -Z_CORE, 0.0])
    ms.append([fp * pay, fc * pay, fs * pay])
    x, y, z, m = (np.concatenate([np.asarray(v, float) for v in q]) for q in (xs, ys, zs, ms))
    M = m.sum()
    cg = np.array([(m * x).sum(), (m * y).sum(), (m * z).sum()]) / M
    P = np.stack([x - cg[0], y - cg[1], z - cg[2]], 1)
    I = np.sum(m[:, None, None] * ((P**2).sum(1)[:, None, None] * np.eye(3)
                                   - P[:, :, None] * P[:, None, :]), 0)
    I_spin = float(I[2, 2])
    ev = np.sort(np.linalg.eigvalsh(I))
    tol = 1e-9 * ev[-1]
    if I_spin >= ev[-1] - tol:
        axis = 'max'
    elif I_spin <= ev[0] + tol:
        axis = 'min'
    else:
        axis = 'intermediate'
    return dict(m=M, r_cg=float(np.hypot(cg[0], cg[1])), z_cg=float(cg[2]),
                I_spin=I_spin, principal=ev, spin_axis=axis)


class _Mass:
    """Duck-typed stand-in for samara_mass.MassModel (what samara_transient reads)."""
    def __init__(self, m_total, I_spin):
        self.m_total = m_total
        self._I = I_spin

    def properties(self):
        return {'I_spin': self._I}


# ── one design → all metrics ──────────────────────────────────────────────
def evaluate(job):
    family, value, cfg, payload, mode = job
    m = all_up_mass(cfg, payload, mode)
    rg = r_gyration(cfg)
    cbar = mean_chord(cfg)
    r_hub = cfg.hub_frac * cfg.R
    row = dict(family=family, value=value, name=cfg.name, n_blades=cfg.n_blades,
               R_cm=cfg.R * 100, c_root_cm=cfg.c_root * 100, c_tip_cm=cfg.c_tip * 100,
               theta_root=cfg.theta_root_deg, theta_tip=cfg.theta_tip_deg,
               coning=cfg.blade_coning_deg, hub_frac=cfg.hub_frac,
               mass_g=m * 1e3, wing_area_cm2=wing_area(cfg) * cfg.n_blades * 1e4,
               R_over_c=cfg.R / cbar, Rg_over_c=rg / cbar,
               max_c_over_r=float(cfg.c_root / r_hub) if r_hub > 0 else np.inf,
               disk_loading=m * G / (np.pi * cfg.R**2))
    Vd, Om, info = sb.solve(cfg, m, return_info=True)
    mp = mass_props(cfg, m, payload, mode)
    row.update(r_cg_cm=mp['r_cg'] * 100, z_cg_cm=mp['z_cg'] * 100,
               I_spin_e4=mp['I_spin'] * 1e4, spin_axis=mp['spin_axis'])
    # pendulum: CG below the height the coned rotor's thrust acts at (samara_mass)
    z_T = sm.thrust_center_height(cfg, Vd, Om)
    row.update(z_thrust_cm=z_T * 100, pendulum_margin_cm=(z_T - mp['z_cg']) * 100,
               pendulum_stable=bool(z_T - mp['z_cg'] > 0))
    if np.isnan(Vd):
        row.update(autorotates=False, well_posed=False)
        return row
    grid = cfg.grid()
    rpm = Om * 60 / (2 * np.pi)
    Utip = np.hypot(Vd, Om * cfg.R)
    row.update(autorotates=True, well_posed=info['well_posed'], Vd=Vd, rpm=rpm,
               tip_mach=Om * cfg.R / 340, mu=Vd / (Om * cfg.R),
               Re_tip=Utip * cfg.c_tip / sb.NU_AIR, dQ_dOmega=info['dQ_dOmega'])

    # Jacobian of (dV_z/dt, dΩ/dt) at the equilibrium (same stencil as samara_transient)
    def f(vz, om):
        T, Q = sb.forces(vz, om, cfg, grid)
        return np.array([G - T[0] / m, Q[0] / mp['I_spin']])
    ev_, eo_ = 2e-3, 2e-2
    J = np.column_stack([(f(Vd + ev_, Om) - f(Vd - ev_, Om)) / (2 * ev_),
                         (f(Vd, Om + eo_) - f(Vd, Om - eo_)) / (2 * eo_)])
    eig = np.linalg.eigvals(J)
    row.update(eig_slow=float(np.max(eig.real)), eig_fast=float(np.min(eig.real)),
               attractor_stable=bool(np.all(eig.real < 0)))

    # engine cut from hover: V_z0 = 0, Ω0 = Ω* (samara_prop.hover_cut_ic convention)
    tr = st.transition(cfg, _Mass(m, mp['I_spin']), 0.0, Om, eq=(Vd, Om), t_max=30.0)
    row.update(t_settle=tr['t_settle'], alt_lost=tr['alt_lost'],
               peak_aoa=tr['peak_aoa_deg'], converged=tr['converged'])

    # 1/rev hub orbit and mission proxies
    row.update(orbit_g=Om**2 * mp['r_cg'] / G,
               t_aloft_s=RELEASE_ALT / Vd, drift_m=WIND * RELEASE_ALT / Vd)
    return row


# ── test matrix ───────────────────────────────────────────────────────────
B = sb.SAMARA


def _cfg(name, **kw):
    return replace(B, name=name, **kw)


def _chord(s):
    return dict(c_root=B.c_root * s, c_tip=B.c_tip * s)


def _taper(lam):
    cbar = mean_chord(B)
    cr = 2 * cbar / (1 + lam)
    return dict(c_root=cr, c_tip=lam * cr)


def matrix(mode):
    P = PAYLOAD0
    J = []
    # named whole-airframe morphologies
    ca = 0.30 / (4.47 / 1.15)                        # Sycamore A chord at R = 30 cm
    named = [
        _cfg('baseline'),
        _cfg('optimum (superseded)', theta_root_deg=-2.5, theta_tip_deg=-2.5, **_chord(1.8)),
        _cfg('Sycamore A ×6.7', c_root=ca, c_tip=ca, hub_frac=0.12),
        _cfg('twin (2 blades)', n_blades=2),
        _cfg('tri (3 blades)', n_blades=3),
        _cfg('quad (4 blades)', n_blades=4),
    ]
    J += [('named', c.name, c, P, mode) for c in named]
    # one-factor-at-a-time families
    J += [('n_blades', n, _cfg(f'n={n}', n_blades=n), P, mode) for n in (1, 2, 3, 4)]
    J += [('chord_scale', s, _cfg(f'chord×{s}', **_chord(s)), P, mode)
          for s in (0.6, 0.8, 1.0, 1.2, 1.4, 1.6, 1.8, 2.0)]
    J += [('span_R_cm', R * 100, _cfg(f'R={R*100:.0f}cm', R=R), P, mode)
          for R in (0.20, 0.25, 0.30, 0.35, 0.40)]
    J += [('taper', lam, _cfg(f'taper={lam}', **_taper(lam)), P, mode)
          for lam in (0.25, 0.375, 0.6, 1.0, 1.5)]
    J += [('pitch_deg', th, _cfg(f'θ={th}', theta_root_deg=th, theta_tip_deg=th), P, mode)
          for th in (-1.0, -2.0, -2.6, -4.0, -6.0, -8.0)]
    J += [('twist_deg', tw, _cfg(f'twist={tw:+}', theta_root_deg=-2.6 - tw / 2,
                                 theta_tip_deg=-2.6 + tw / 2), P, mode)
          for tw in (-4.0, -2.0, 0.0, 2.0, 4.0)]
    J += [('coning_deg', b, _cfg(f'β={b}', blade_coning_deg=b), P, mode)
          for b in (0.0, 5.0, 10.0, 15.0, 20.0)]
    J += [('hub_frac', h, _cfg(f'hub={h}', hub_frac=h), P, mode)
          for h in (0.08, 0.15, 0.22, 0.30)]
    if mode == 'coupled':
        J += [('payload_g', p * 1e3, _cfg(f'payload={p*1e3:.0f}g'), p, mode)
              for p in (0.020, 0.030, PAYLOAD0, 0.060, 0.080, 0.110)]
    # 2-D: blade count × chord scale
    J += [('map', f'{n}|{s}', _cfg(f'n={n},chord×{s}', n_blades=n, **_chord(s)), P, mode)
          for n in (1, 2, 3, 4) for s in (0.6, 1.0, 1.4, 1.8)]
    return J


# ── outputs ───────────────────────────────────────────────────────────────
COLS = ['family', 'value', 'name', 'n_blades', 'R_cm', 'c_root_cm', 'c_tip_cm',
        'theta_root', 'theta_tip', 'coning', 'hub_frac', 'mass_g', 'wing_area_cm2',
        'R_over_c', 'Rg_over_c', 'max_c_over_r', 'disk_loading', 'autorotates',
        'well_posed', 'Vd', 'rpm', 'tip_mach', 'mu', 'Re_tip', 'dQ_dOmega',
        'eig_slow', 'eig_fast', 'attractor_stable', 't_settle', 'alt_lost',
        'peak_aoa', 'converged', 'r_cg_cm', 'z_cg_cm', 'I_spin_e4', 'spin_axis',
        'z_thrust_cm', 'pendulum_margin_cm', 'pendulum_stable', 'orbit_g', 't_aloft_s', 'drift_m']


def write_csv(rows, path):
    with open(path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({k: (f'{v:.6g}' if isinstance(v, float) else v)
                        for k, v in r.items()})


def _f(v, fmt):
    return '—' if v is None or (isinstance(v, float) and np.isnan(v)) else format(v, fmt)


def _flags(r):
    fl = []
    if not r.get('autorotates'):
        return 'no autorotation'
    if not r.get('well_posed'):
        fl.append('ill-posed')
    if r['Rg_over_c'] > 4.0:
        fl.append('R_g/c̄>4')
    if r['max_c_over_r'] > CR_FLAG:
        fl.append(f'root c/r>{CR_FLAG:.1f}')
    if not r.get('attractor_stable'):
        fl.append('unstable eq.')
    if not r.get('pendulum_stable'):
        fl.append('pendulum unstable')
    return ', '.join(fl) or 'ok'


def markdown(rows, mode, path):
    hdr = ('| design | m [g] | R/c̄ | R_g/c̄ | V_d [m/s] | RPM | settle [s] | '
           'alt lost [m] | 1/rev [g] | pend. margin [cm] | spin axis | aloft @600 m [s] | flags |\n'
           '|---|---|---|---|---|---|---|---|---|---|---|---|---|\n')
    base = next(r for r in rows if r['name'] == 'baseline')

    def line(r, label):
        dv = ''
        if r.get('autorotates') and base.get('autorotates'):
            dv = f" ({(r['Vd']/base['Vd']-1)*100:+.0f}%)"
        return (f"| {label} | {r['mass_g']:.1f} | {r['R_over_c']:.2f} | {r['Rg_over_c']:.2f} | "
                f"{_f(r.get('Vd'), '.2f')}{dv} | {_f(r.get('rpm'), '.0f')} | "
                f"{_f(r.get('t_settle'), '.1f')} | {_f(r.get('alt_lost'), '.1f')} | "
                f"{_f(r.get('orbit_g'), '.1f')} | {_f(r.get('pendulum_margin_cm'), '+.1f')} | "
                f"{r['spin_axis']} | "
                f"{_f(r.get('t_aloft_s'), '.0f')} | {_flags(r)} |\n")

    out = [f"# Morphology sweep — mass mode `{mode}`\n\n",
           "Generated by `01_aero/samara_morphology.py`. Tier: Indicative (BEM). "
           "V_d change is relative to the baseline.\n\n## Named designs\n\n", hdr]
    out += [line(r, r['name']) for r in rows if r['family'] == 'named']
    fams = [f for f in dict.fromkeys(r['family'] for r in rows) if f not in ('named', 'map')]
    for fam in fams:
        out += [f"\n## {fam}\n\n", hdr]
        out += [line(r, f"{fam} = {r['value']}") for r in rows if r['family'] == fam]
    out += ["\n## Blade count × chord scale (V_d [m/s])\n\n",
            "| n \\ chord× | 0.6 | 1.0 | 1.4 | 1.8 |\n|---|---|---|---|---|\n"]
    for n in (1, 2, 3, 4):
        cells = []
        for s in (0.6, 1.0, 1.4, 1.8):
            r = next(r for r in rows if r['family'] == 'map' and r['value'] == f'{n}|{s}')
            cells.append(_f(r.get('Vd'), '.2f') + ('' if _flags(r) == 'ok' else '*'))
        out.append(f"| {n} | " + ' | '.join(cells) + ' |\n')
    out.append("\n`*` = flagged (see the family tables for which flag).\n")
    with open(path, 'w') as fh:
        fh.write(''.join(out))


def figure(rows, mode, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fams = [('n_blades', 'blade count'), ('chord_scale', 'chord scale (×baseline)'),
            ('span_R_cm', 'span R [cm]'), ('taper', 'taper c_tip/c_root'),
            ('pitch_deg', 'pitch θ [deg]'), ('twist_deg', 'twist tip−root [deg]'),
            ('coning_deg', 'coning β [deg]'), ('hub_frac', 'hub cutout r_hub/R'),
            ('payload_g', 'payload [g]')]
    fams = [f for f in fams if any(r['family'] == f[0] for r in rows)]
    fig, axs = plt.subplots(3, 4, figsize=(17, 11.5))
    axs = axs.ravel()
    base = next(r for r in rows if r['name'] == 'baseline')
    for ax, (fam, lab) in zip(axs, fams):
        rr = [r for r in rows if r['family'] == fam]
        x = np.array([float(r['value']) for r in rr])
        vd = np.array([r.get('Vd', np.nan) for r in rr], float)
        rpm = np.array([r.get('rpm', np.nan) for r in rr], float)
        ok = np.array([_flags(r) == 'ok' for r in rr])
        ax.plot(x, vd, '-', color='steelblue', lw=1.8)
        ax.plot(x[ok], vd[ok], 'o', color='steelblue', ms=6)
        ax.plot(x[~ok], vd[~ok], 'x', color='crimson', ms=9, mew=2)
        ax.axhline(base['Vd'], color='gray', ls=':', lw=1)
        ax.set_xlabel(lab); ax.set_ylabel('V_d [m/s]', color='steelblue'); ax.grid(alpha=0.3)
        a2 = ax.twinx()
        a2.plot(x, rpm, '--', color='darkorange', lw=1.2)
        a2.set_ylabel('RPM', color='darkorange')
    k = len(fams)
    # blade count × chord map
    ax = axs[k]
    for n, col in zip((1, 2, 3, 4), ('k', 'tab:blue', 'tab:green', 'tab:purple')):
        rr = [r for r in rows if r['family'] == 'map' and r['value'].startswith(f'{n}|')]
        ax.plot([float(r['value'].split('|')[1]) for r in rr],
                [r.get('Vd', np.nan) for r in rr], 'o-', color=col, label=f'{n} blade(s)')
    ax.set(xlabel='chord scale', ylabel='V_d [m/s]', title='blade count × chord')
    ax.legend(fontsize=8); ax.grid(alpha=0.3)
    # named designs: V_d vs settle-time, marker = blade count
    ax = axs[k + 1]
    for r in rows:
        if r['family'] != 'named' or not r.get('autorotates'):
            continue
        ax.scatter(r['t_aloft_s'], r['orbit_g'], s=60)
        ax.annotate(r['name'], (r['t_aloft_s'], r['orbit_g']), fontsize=8,
                    xytext=(4, 4), textcoords='offset points')
    ax.set(xlabel='time aloft from 600 m [s]', ylabel='1/rev hub vibration [g]',
           title='named designs: loiter vs vibration'); ax.grid(alpha=0.3)
    # planform gallery
    ax = axs[k + 2]
    for i, r in enumerate([r for r in rows if r['family'] == 'named']):
        R, cr, ct, h = r['R_cm'], r['c_root_cm'], r['c_tip_cm'], r['hub_frac'] * r['R_cm']
        for b in range(r['n_blades']):
            a = 2 * np.pi * b / r['n_blades']
            xs = np.array([h, R, R, h, h]); ys = np.array([0, 0, ct, cr, 0]) - cr / 2
            ox, oy = (i % 3) * 75, -(i // 3) * 75
            X = xs * np.cos(a) - ys * np.sin(a) + ox; Y = xs * np.sin(a) + ys * np.cos(a) + oy
            ax.fill(X, Y, alpha=0.5, color='tab:green', ec='k', lw=0.6)
        ax.text((i % 3) * 75, -(i // 3) * 75 - 36, r['name'], ha='center', fontsize=7)
    ax.set_aspect('equal'); ax.axis('off'); ax.set_title('named planforms (cm, to scale)')
    for ax in axs[k + 3:]:
        ax.axis('off')
    fig.suptitle(f'Sycamore airframe-morphology sweep (mass {mode}) — V_d (blue, x = flagged), '
                 f'RPM (orange); dotted = baseline', fontsize=12)
    plt.tight_layout()
    plt.savefig(path, dpi=120, bbox_inches='tight')
    plt.close(fig)


# ── self-checks ───────────────────────────────────────────────────────────
def validate():
    ok = True
    # 1) baseline reproduces the Phase-1 hub numbers at exactly 75 g
    m = all_up_mass(B)
    p1 = abs(m - M0) < 1e-12
    print(f"  [{'PASS' if p1 else 'FAIL'}] baseline coupled mass = {m*1e3:.2f} g (75.00)")
    # 2) n=1 mass properties match samara_mass.MassModel
    mp = mass_props(B, M0); ref = _MM0.properties()
    p2 = (abs(mp['I_spin'] - ref['I_spin']) / ref['I_spin'] < 1e-9
          and abs(mp['r_cg'] - ref['r_cg']) < 1e-12 and abs(mp['z_cg'] - ref['z_cg']) < 1e-12)
    print(f"  [{'PASS' if p2 else 'FAIL'}] n=1 I_spin {mp['I_spin']*1e4:.3f}e-4 vs samara_mass "
          f"{ref['I_spin']*1e4:.3f}e-4, spin axis {mp['spin_axis']}")
    # 3) balanced rotor: r_cg = 0, spin axis is the max principal axis
    mp2 = mass_props(replace(B, n_blades=3), all_up_mass(replace(B, n_blades=3)))
    p3 = mp2['r_cg'] < 1e-12 and mp2['spin_axis'] == 'max'
    print(f"  [{'PASS' if p3 else 'FAIL'}] n=3 r_cg={mp2['r_cg']:.1e} m, spin axis {mp2['spin_axis']}")
    # 4) R_g/c̄ reproduces STATUS: baseline 3.07, Sycamore A 2.39, optimum 1.71
    A = replace(B, R=0.0447, c_root=0.0115, c_tip=0.0115, hub_frac=0.12)
    O = replace(B, **_chord(1.8))
    vals = [r_gyration(c) / mean_chord(c) for c in (B, A, O)]
    p4 = all(abs(v - t) < 0.01 for v, t in zip(vals, (3.07, 2.39, 1.71)))
    print(f"  [{'PASS' if p4 else 'FAIL'}] R_g/c̄ baseline {vals[0]:.2f}, Sycamore A {vals[1]:.2f}, "
          f"optimum {vals[2]:.2f} (STATUS: 3.07 / 2.39 / 1.71)")
    ok = p1 and p2 and p3 and p4
    return ok


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[1])
    ap.add_argument('--mass', choices=['coupled', 'fixed'], default='coupled')
    ap.add_argument('--validate', action='store_true')
    ap.add_argument('--procs', type=int, default=os.cpu_count())
    a = ap.parse_args()
    print('[validate]')
    if not validate():
        raise SystemExit('self-checks failed')
    if a.validate:
        raise SystemExit(0)
    os.makedirs('output/morphology', exist_ok=True)
    jobs = matrix(a.mass)
    print(f'\nEvaluating {len(jobs)} designs (mass {a.mass}) on {a.procs} processes…')
    with Pool(a.procs) as pool:
        rows = pool.map(evaluate, jobs, chunksize=1)
    stem = f'output/morphology/morphology_{a.mass}'
    write_csv(rows, stem + '.csv')
    markdown(rows, a.mass, stem + '.md')
    figure(rows, a.mass, stem + '.png')
    for r in rows:
        if r['family'] == 'named':
            print(f"  {r['name']:<22} m={r['mass_g']:5.1f} g  V_d={_f(r.get('Vd'), '.2f')} m/s  "
                  f"{_f(r.get('rpm'), '.0f')} RPM  R_g/c̄={r['Rg_over_c']:.2f}  [{_flags(r)}]")
    print(f'\nSaved: {stem}.csv / .md / .png')
