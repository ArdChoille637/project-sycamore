"""
Blade-coning designs: built-in (fixed) cone vs free hinge vs flexing blade —
Project Sycamore.

`samara_bem.Config.blade_coning_deg` (β) has so far been a fixed input (10°).
Physically there are two ways a wing gets its cone:

  fixed   the printed part has β built in (a rigid dihedral); β does not change
          with speed, mass or spin.
  hinged  the blade is attached through a flap hinge at the hub and FINDS its
          own β, where the flap moments about the hinge balance:
              aero thrust moment  ∫ r·dT              (lifts the blade)
            = centrifugal         Ω²·sinβ·cosβ·∫ r² dm (flattens it)
            + gravity             g·cosβ·∫ r dm        (pulls it down)
            + spring              k·β                  (k = 0 for a free hinge)
  flex    the same balance with k > 0: a solid blade that bends instead of
          hinging, represented by an equivalent root spring
          k = 2·E·I_root / L  (a cantilever with its load resultant near the tip;
          I_root from the 04_cad section thickness, E for printed PLA).

The hinge is at the hub axis (r = 0) and r is measured along the blade, the
same geometry samara_mass uses for the coned wing (x = r·cosβ, z = r·sinβ).
The aero solve uses β only through cosβ on the through-flow (samara_bem), so the
loop is: guess β → solve (V_d, Ω) → re-solve β from the moment balance at that
state → repeat until β settles (a few passes).

Outputs per design, through samara_morphology.evaluate (descent, RPM, pendulum
margin vs the thrust centre, transition settle/alt lost, Jacobian, 1/rev),
plus the hinged/flex β as mass and payload change (a fixed cone cannot adapt).

Tier: Indicative. Quasi-static flap balance (no flap dynamics, no lead-lag);
the flex spring is an order-of-magnitude stand-in for a distributed beam.

Run:  ~/ds/bin/python samara_coning.py          (≈3 min)
Out:  output/morphology/coning.md, coning.csv, coning.png
"""

import csv
import os
from dataclasses import replace
from multiprocessing import Pool

import numpy as np
from scipy.optimize import brentq

import samara_bem as sb
import samara_morphology as smo

G = sb.G

# ── [Indicative] flex-blade inputs (match 04_cad/samara_wireframe section) ──
E_PLA = 3.5e9            # Pa, printed PLA (layer-dependent: 2–3.5 GPa)
T_LE_FULL, T_TE_FULL = 0.0030, 0.0010   # 04_cad section thickness LE → TE [m]


def section_I(c):
    """Second moment of area of the 04_cad thin-plate section about its chord
    line [m⁴]: ∫ t(s)³/12 · c ds, t = T_TE + (T_LE − T_TE)(1 − s)²."""
    s = np.linspace(0, 1, 2001)
    t = T_TE_FULL + (T_LE_FULL - T_TE_FULL) * (1 - s) ** 2
    return float(np.trapezoid(t ** 3 / 12.0, s) * c)


def flex_stiffness(cfg, E=E_PLA):
    """Equivalent root flap spring for a solid printed blade [N·m/rad]."""
    L = cfg.R * (1 - cfg.hub_frac)
    return 2.0 * E * section_I(cfg.c_root) / L


def _wing_dm(cfg, m_wing_blade):
    r, c, _ = cfg.grid()
    dr = r[1] - r[0]
    return r, m_wing_blade * (c * dr) / np.sum(c * dr)


def flap_moments(cfg, Vd, Om, beta, m_wing_blade):
    """Flap moments about the hub hinge for ONE blade at state (V_d, Ω)."""
    c2 = replace(cfg, blade_coning_deg=np.rad2deg(beta))
    r, c, th = c2.grid()
    dr = r[1] - r[0]
    _, _, phi, al, U2, cl, cd, _ = sb._state(Vd, Om, c2, r, c, th)
    q = 0.5 * c2.rho * U2[0] * c
    dT = sb.element_thrust(q, cl[0], cd[0], phi[0], 1)       # per blade
    M_aero = float(np.sum(r * dT * dr))
    rr, dm = _wing_dm(cfg, m_wing_blade)
    M_cf = Om ** 2 * np.sin(beta) * np.cos(beta) * float(np.sum(rr ** 2 * dm))
    M_g = G * np.cos(beta) * float(np.sum(rr * dm))
    return M_aero, M_cf, M_g


def equilibrium_coning(cfg, m_total, m_wing_total, k=0.0, beta0_deg=10.0, n_pass=6, tol=0.05):
    """Self-consistent β for a hinged (k=0) or flexing (k>0) blade."""
    mwb = m_wing_total / cfg.n_blades
    beta = np.deg2rad(beta0_deg)
    hist = []
    for _ in range(n_pass):
        c2 = replace(cfg, blade_coning_deg=np.rad2deg(beta))
        Vd, Om = sb.solve(c2, m_total)
        if np.isnan(Vd):
            return np.nan, hist

        def bal(b):
            Ma, Mc, Mg = flap_moments(cfg, Vd, Om, b, mwb)
            return Ma - Mg - Mc - k * b
        b_new = brentq(bal, np.deg2rad(-30), np.deg2rad(60), xtol=1e-6)
        hist.append(np.rad2deg(b_new))
        if abs(np.rad2deg(b_new - beta)) < tol:
            beta = b_new
            break
        beta = b_new        # β barely feeds back on (V_d, Ω): plain iteration converges
    return float(np.rad2deg(beta)), hist


# ── comparison matrix ──────────────────────────────────────────────────────
DESIGNS = ('flat (β=0, reference)', 'fixed 10° cone', 'free hinge', 'flex (solid PLA)')


def _wing_mass(cfg, payload, mode):
    return smo.all_up_mass(cfg, payload, mode) - (payload if mode == 'coupled' else smo.PAYLOAD0)


def resolve_beta(args):
    design, cfg, payload, mode = args
    m = smo.all_up_mass(cfg, payload, mode)
    mw = (m - payload) if mode == 'coupled' else smo.M_WING0
    if design.startswith('flat'):
        return 0.0, np.nan
    if design.startswith('fixed'):
        return 10.0, np.nan
    k = 0.0 if design == 'free hinge' else flex_stiffness(cfg)
    b, _ = equilibrium_coning(cfg, m, mw, k=k)
    return b, k


def jobs(mode='coupled'):
    J = []
    for d in DESIGNS:
        J.append((d, 'baseline', replace(smo.B, name=d), smo.PAYLOAD0, mode))
    for d in DESIGNS[1:]:                       # does the tilt design matter for 3 blades?
        J.append((d, 'tri', replace(smo.B, name=d + ' ·3 blades', n_blades=3), smo.PAYLOAD0, mode))
    for p in (0.020, 0.080):                    # adaptivity: hinge/flex vs fixed as payload changes
        for d in DESIGNS[1:]:
            J.append((d, f'payload {p*1e3:.0f} g',
                      replace(smo.B, name=f'{d} ·payload {p*1e3:.0f} g'), p, mode))
    return J


def run_one(j):
    d, group, cfg, payload, mode = j
    beta, k = resolve_beta((d, cfg, payload, mode))
    if np.isnan(beta):
        return dict(design=d, group=group, beta=np.nan, k=k, autorotates=False)
    c2 = replace(cfg, blade_coning_deg=beta)
    row = smo.evaluate((group, d, c2, payload, mode))
    row.update(design=d, group=group, beta=beta, k=k)
    return row


def write(rows, stem):
    cols = ['group', 'design', 'beta', 'k', 'mass_g', 'Vd', 'rpm', 'z_cg_cm', 'z_thrust_cm',
            'pendulum_margin_cm', 'pendulum_stable', 'I_spin_e4', 't_settle', 'alt_lost',
            'eig_slow', 'orbit_g', 't_aloft_s']
    with open(stem + '.csv', 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore'); w.writeheader()
        for r in rows:
            w.writerow({k: (f'{v:.6g}' if isinstance(v, float) else v) for k, v in r.items()})
    f = smo._f
    out = ["# Coning designs: fixed cone vs free hinge vs flexing blade\n\n",
           "Generated by `01_aero/samara_coning.py` (mass mode coupled). β is the "
           "in-flight cone angle: set for flat/fixed, solved from the flap-moment balance "
           "for hinge/flex. Pendulum margin = thrust-centre height − CG height "
           "(> 0 stable). Tier: Indicative.\n\n"]
    for g in dict.fromkeys(r['group'] for r in rows):
        out += [f"## {g}\n\n",
                "| design | β [°] | k [N·m/rad] | m [g] | V_d [m/s] | RPM | z_cg [cm] | z_T [cm] | "
                "pend. margin [cm] | settle [s] | alt lost [m] | slow eig [1/s] |\n",
                "|---|---|---|---|---|---|---|---|---|---|---|---|\n"]
        for r in rows:
            if r['group'] != g:
                continue
            out.append(f"| {r['design']} | {f(r['beta'], '.1f')} | {f(r['k'], '.2f')} | "
                       f"{f(r.get('mass_g'), '.1f')} | {f(r.get('Vd'), '.2f')} | {f(r.get('rpm'), '.0f')} | "
                       f"{f(r.get('z_cg_cm'), '+.2f')} | {f(r.get('z_thrust_cm'), '+.2f')} | "
                       f"{f(r.get('pendulum_margin_cm'), '+.2f')} | {f(r.get('t_settle'), '.1f')} | "
                       f"{f(r.get('alt_lost'), '.1f')} | {f(r.get('eig_slow'), '.3f')} |\n")
        out.append("\n")
    with open(stem + '.md', 'w') as fh:
        fh.write(''.join(out))


def figure(rows, path):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    base = [r for r in rows if r['group'] == 'baseline']
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
    names = [r['design'] for r in base]
    x = np.arange(len(base))
    ax[0].bar(x, [r['beta'] for r in base], color='tab:green')
    ax[0].set_xticks(x, names, rotation=15, fontsize=8); ax[0].set_ylabel('in-flight cone β [deg]')
    ax[0].set_title('cone angle (baseline wing, 75 g)')
    ax[1].bar(x - 0.2, [r['z_cg_cm'] for r in base], 0.4, label='CG height z_cg')
    ax[1].bar(x + 0.2, [r['z_thrust_cm'] for r in base], 0.4, label='thrust centre z_T')
    ax[1].axhline(0, color='k', lw=0.8)
    ax[1].set_xticks(x, names, rotation=15, fontsize=8); ax[1].set_ylabel('height above hub plane [cm]')
    ax[1].set_title('pendulum: stable when z_T > z_cg'); ax[1].legend(fontsize=8)
    for d, mk in zip(DESIGNS[1:], ('s', 'o', '^')):
        rr = [r for r in rows if r['design'] == d and r['group'] in ('payload 20 g', 'baseline', 'payload 80 g')]
        rr.sort(key=lambda r: r['mass_g'])
        ax[2].plot([r['mass_g'] for r in rr], [r['beta'] for r in rr], mk + '-', label=d)
    ax[2].set(xlabel='all-up mass [g]', ylabel='β [deg]', title='does the cone adapt to load?')
    ax[2].legend(fontsize=8); ax[2].grid(alpha=0.3)
    plt.tight_layout(); plt.savefig(path, dpi=130, bbox_inches='tight'); plt.close(fig)


if __name__ == '__main__':
    os.makedirs('output/morphology', exist_ok=True)
    k = flex_stiffness(smo.B)
    print(f"flex-blade equivalent root spring k = {k:.3f} N·m/rad "
          f"(PLA E={E_PLA/1e9:.1f} GPa, root I={section_I(smo.B.c_root):.3e} m⁴)")
    J = jobs()
    print(f'Evaluating {len(J)} coning cases…')
    with Pool(os.cpu_count()) as pool:
        rows = pool.map(run_one, J, chunksize=1)
    write(rows, 'output/morphology/coning')
    figure(rows, 'output/morphology/coning.png')
    for r in rows:
        print(f"  {r['group']:<14} {r['design']:<22} β={smo._f(r['beta'], '5.1f')}°  "
              f"V_d={smo._f(r.get('Vd'), '.2f')}  margin={smo._f(r.get('pendulum_margin_cm'), '+.2f')} cm  "
              f"settle={smo._f(r.get('t_settle'), '.1f')} s")
    print('Saved: output/morphology/coning.md / .csv / .png')
