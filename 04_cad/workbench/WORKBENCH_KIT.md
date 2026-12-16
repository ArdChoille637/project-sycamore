<div class="cover" markdown="1">

# Project Samara: printed test kit

**Workbench reference for every printed test model.** One printout covering what to print, what it weighs,
how to slice it on a Bambu Lab A1 Combo, how to ballast and assemble each model, how to drop it, what to write down,
and what the models predict.

Project Samara is an independent research project: a samara-shaped, autorotating drone studied in simulation and
checked against printed models. Built from the repository's `main` branch on 2026-12-16; every number in this document
is copied from the generated kit reports in `04_cad/` (`print/kit.md`, `species/SPECIES.md`, `hybrid/HYBRID_KIT.md`).
Nothing here has been measured on a real drop yet.

</div>

<div class="legend" markdown="1">

**How to read the numbers.** Every predicted or estimated value carries a tag:

<span class="tag sim">SIM</span> computed by the project's models (blade-element model, release transient, pendulum check).
<span class="tag pub">PUB</span> published measurement of a natural seed, or that measurement scaled to the print by similarity.
<span class="tag est">EST</span> estimate from the CAD geometry (masses, filament). Weigh the real part.
<span class="tag none">NOT MEASURED</span> no drop data yet. Filling that gap is what this kit is for.

</div>

## Contents

| § | section | page |
|---|---|---|
| 1 | The three families at a glance | 1 |
| 2 | Parts list: every printed model | 2 |
| 3 | Plates, slicer settings and filament | 3–4 |
| 4 | Bill of materials, per model | 4–5 |
| 5 | Assembly and ballast, model by model | 5–7 |
| 6 | Drop-test protocol (workbench version) | 7 |
| 7 | What each model should do | 8 |
| 8 | Drop log sheet and column key | 9–10 |
| 9 | Safety and housekeeping | 10 |

## 1. The three families at a glance

| family | folder | scale | what it is | what it tests |
|---|---|---|---|---|
| **A. Drop-test rotors** | `04_cad/print/` | 0.5 (R = 150 mm) | flat printed blades that push into a hub with 1–4 sockets; the hub sets a 10° cone and −2.6° pitch | descent speed and spin of the baseline, blade count (twin/tri/quad), the Sycamore A planform and the wide-chord optimum; wing areal density σ |
| **B. Natural-shape samaras** | `04_cad/species/` | k = 2.75–4.75 × a real seed | one-piece seeds with outline, veins and a ballast well in the nut | whether the model reproduces real seeds: sycamore maple, Norway maple, white ash, tulip tree, and two maple pairs |
| **C. Hybrid prototypes** | `04_cad/hybrid/` | full size (R ≈ 300 mm) | thick hollow wings on a cicada-style body with a mode-switch mechanism: Nymph (1 wing), Tymbal (2), Tegmen (4) | spin-mode descent of a craft with room inside for electronics, and the steep / fast modes |


<div class="pb"></div>

## 2. Parts list: every printed model

All STL and 3MF files are in millimetres. Sizes are x × y × z as the part sits on the bed. Masses are <span class="tag est">EST</span> for PLA at 1.24 g/cm³ (±15 %).

### A. Drop-test rotors (`04_cad/print/stl/`)

| file | size [mm] | est. mass [g] | prints | on plate |
|---|---|---|---|---|
| `blade_baseline.stl` | 143 × 40 × 3.0 | 5.4 | flat, 100 % solid; plate 38 cm² | 1 (×4), 2 (×1 spare) |
| `blade_sycamoreA.stl` | 143 × 39 × 3.0 | 7.2 | flat, 100 % solid; plate 52 cm² | 2 |
| `blade_optimum.stl` | 143 × 72 × 3.0 | 9.4 | flat, 100 % solid; plate 69 cm² | 2 |
| `hub_1blade.stl` | 28 × 28 × 8.5 | 2.9 | upright, 15 % infill | 1 |
| `hub_2blade.stl` | 28 × 28 × 8.5 | 3.0 | upright, 15 % infill | 2 |
| `hub_3blade.stl` | 28 × 28 × 8.5 | 3.1 | upright, 15 % infill | 1 |
| `hub_4blade.stl` | 28 × 28 × 8.5 | 3.3 | upright, 15 % infill | 2 |

Rotors you can build from these: **baseline** (1 baseline blade, 1-socket hub), **twin / tri / quad** (2 / 3 / 4 baseline blades), **sycamoreA** and **optimum** (1 blade each, 1-socket hub). The hubs are shared, so build one rotor at a time.

### B. Natural-shape samaras (`04_cad/species/stl/`)

| file | seed | scale k | size [mm] | est. PLA [g] | flight | on plate |
|---|---|---|---|---|---|---|
| `acer_pseudoplatanus.stl` | sycamore maple ("Sycamore A") | 3.25 | 145 × 50 × 15.1 | 6.0 | autorotation | maples |
| `acer_platanoides.stl` | Norway maple | 4.25 | 240 × 56 × 10.2 | 11.3 | autorotation | maples |
| `fraxinus_americana.stl` | white ash | 4.75 | 166 × 44 × 9.3 | 4.8 | rolls and precesses | rolling |
| `liriodendron_tulipifera.stl` | tulip tree | 4.75 | 171 × 46 × 10.9 | 5.6 | rolls and precesses | rolling |
| `acer_pseudoplatanus_pair.stl` | sycamore pair, wings at 90° | 3.25 | 224 × 101 × 15.1 | 11.1 | unknown | sycamore pair |
| `acer_platanoides_pair.stl` | Norway pair, wings at 180° | 2.75 | 297 × 36 × 6.6 | 8.2 | two-bladed rotor | Norway pair |

### C. Hybrid prototypes (`04_cad/hybrid/stl/`)

| file | size [mm] | print orientation | used by |
|---|---|---|---|
| `wing_panel.stl` | 100 × 16 × 240 | standing on its root face | all three (Nymph ×1, Tymbal ×2, Tegmen ×4) |
| `nymph_body_top.stl` / `_bottom.stl` | 88 × 44 × 14 / 88 × 44 × 22 | deck down | Nymph |
| `nymph_fitting.stl` | 27 × 100 × 29 | rib face down | Nymph ×1 |
| `tymbal_body_top.stl` / `_bottom.stl` | 68 × 116 × 13 / 68 × 116 × 20 | deck down | Tymbal |
| `tymbal_fitting.stl` | 18 × 100 × 38 | rib face down | Tymbal ×2 |
| `tegmen_body_top.stl` / `_bottom.stl` | 89 × 89 × 14 / 89 × 89 × 24 | deck down | Tegmen |
| `tegmen_fitting.stl` | 18 × 100 × 38 | rib face down | Tegmen ×4 |

<span class="tag est">EST</span> mass budget per printed part: wing panel 42.6 g (PLA, 2 perimeters), Nymph fitting 18.0 g, Tymbal/Tegmen fitting 10.3 g each, bodies (both halves) 24.9 g Nymph, 37.3 g Tymbal, 42.5 g Tegmen.


## 3. Plates, slicer settings and filament

### Ready-to-slice plates (Bambu Lab A1, 256 × 256 mm)

| family | 3MF file | what is on it | est. filament [g] |
|---|---|---|---|
| A | `print/3mf/plate1_baseline_set.3mf` | 4 × baseline blade, 1-blade hub, 3-blade hub | 28 |
| A | `print/3mf/plate2_variants.3mf` | Sycamore A blade, optimum blade, spare baseline blade, 2-blade hub, 4-blade hub | 28 |
| B | `species/3mf/plate_maples.3mf` | sycamore maple, Norway maple | 17.4 |
| B | `species/3mf/plate_rolling.3mf` | white ash, tulip tree | 10.3 |
| B | `species/3mf/plate_sycamore_pair.3mf` | sycamore pair (90°) | 11.1 |
| B | `species/3mf/plate_norway_pair.3mf` | Norway pair (180°) | 8.2 |
| C | `hybrid/3mf/nymph_body_fittings.3mf` | Nymph body top + bottom, 1 fitting | 42.9 |
| C | `hybrid/3mf/nymph_wings.3mf` | 1 wing panel | 42.6 |
| C | `hybrid/3mf/tymbal_body_fittings.3mf` | Tymbal body top + bottom, 2 fittings | 57.9 |
| C | `hybrid/3mf/tymbal_wings.3mf` | 2 wing panels | 85.2 |
| C | `hybrid/3mf/tegmen_body_fittings.3mf` | Tegmen body top + bottom, 4 fittings | 83.7 |
| C | `hybrid/3mf/tegmen_wings.3mf` | 4 wing panels | 170.4 |

<span class="tag est">EST</span> **Filament totals:** family A 56 g, family B 47 g, family C 483 g (Nymph 85.5, Tymbal 143.1, Tegmen 254.1). **Everything once: about 586 g of PLA**, less than one 1 kg spool, before brims, AMS purge and spares. Family A/B figures are the kit's own per-plate estimates; family C is the sum of its mass budget for printed parts (the 6 mm spars are dowel or carbon, not printed). After slicing, compare Bambu Studio's filament weight per plate with this column: a big difference means the settings differ from the ones below.

Open each 3MF in Bambu Studio; if it asks, load as geometry only. Every part is already in its print orientation: **don't let auto-orient flip anything.**

### Bambu Studio settings: Bambu Lab A1 Combo, 0.4 mm nozzle

These are the defaults for families A and B. Family C uses the same machine and filament with the per-part changes in the second table.

| setting | value | why |
|---|---|---|
| printer / plate | Bambu Lab A1 0.4 nozzle, Textured PEI | PLA grips it without glue |
| filament | Bambu PLA Basic (any PLA) | mass estimates assume PLA at 1.24 g/cm³ |
| process preset | **0.12 mm Fine @BBL A1** (first layer 0.2 mm) | blades thin from 1.6 to 0.8 mm; finer layers give 7–13 steps instead of 4–8 |
| wall loops | **2** | the hub mass estimate assumes 2 walls |
| sparse infill | **15 % gyroid** | sets hub mass (about 3 g); blades and seed wings come out solid anyway |
| supports | **off** | nothing needs them; hub sockets bridge 3.3 mm |
| brim | auto (or 3 mm outer brim on blades) | keeps thin tips from lifting |

**Family B, don't change the first layer.** The seed membrane is 0.44 mm: exactly the 0.2 mm first layer plus two 0.12 mm layers. Use a textured or glue-sticked plate and peel the wing off slowly; it creases.

**Family C, per-part overrides** (from `HYBRID.md`; no supports on any part, the generator checked overhangs):

| part | layer | walls | infill | other |
|---|---|---|---|---|
| `wing_panel` (standing, 240 mm tall) | 0.2 mm | 2 (0.84 mm skin) | **0 %** (bays are modelled) | 4 top/bottom layers, 5 mm brim, outer wall first |
| `*_body_top` / `*_body_bottom` | preset | 2 | 15 % gyroid | 45° chamfered sides, no supports |
| `*_fitting` | preset | **3** | **25 % gyroid** | tongue or flange prints upright |

**Optional variants.** *Lighter wings* (the key experiment for σ): print a second set of baseline blades, or hybrid wing panels, in a foaming lightweight PLA such as Bambu PLA Aero, and fly them against PLA Basic. For hybrid LW-PLA, foam at about 230–250 °C and print 1 wall for the lightest option. Print a spare: foamed parts this thin are fragile. *Spin marker via AMS lite:* paint the last 15 mm of one blade tip in a contrasting colour with Bambu Studio's colour painting tool.


## 4. Bill of materials, per model

Printed parts are the STLs from §2; masses are <span class="tag est">EST</span>. Weigh the real parts.

### A. Drop-test rotors (hubs are shared: build one rotor at a time)

| model | printed parts | ballast and hardware | flying mass at similar |
|---|---|---|---|
| baseline | 1 × `blade_baseline`, 1 × `hub_1blade` | similar ≈ 2.3 g (6 mm dowel stub); CA glue | 10.5 g |
| twin | 2 × `blade_baseline`, 1 × `hub_2blade` | similar ≈ 2.1 g; CA glue | 15.9 g |
| tri | 3 × `blade_baseline`, 1 × `hub_3blade` | similar ≈ 2.0 g; CA glue | 21.3 g |
| quad | 4 × `blade_baseline`, 1 × `hub_4blade` | similar ≈ 1.9 g; CA glue | 26.7 g |
| sycamoreA | 1 × `blade_sycamoreA`, 1 × `hub_1blade` | similar ≈ 2.3 g; CA glue | 12.4 g |
| optimum | 1 × `blade_optimum`, 1 × `hub_1blade` | similar ≈ 2.3 g; CA glue | 14.6 g |

Every rotor, for the +5 g / +10 g levels: an M6 (or ¼") bolt with M6 nuts and washers, or a longer 6 mm dowel with blu-tack. For spun releases: a 6 mm dowel axle through the bore (it counts as ballast). Plates 1 and 2 print 5 baseline blades, enough for the quad plus a spare.

### B. Natural-shape samaras (one print each)

| model | printed part | ballast to add | other | flying mass |
|---|---|---|---|---|
| sycamore maple | `acer_pseudoplatanus` | 1.9 g lead shot, BBs or tungsten putty in the nut well | tape strip over the well | 8.0 g |
| Norway maple | `acer_platanoides` | none | – | 11.3 g |
| white ash | `fraxinus_americana` | none | – | 4.8 g |
| tulip tree | `liriodendron_tulipifera` | none | – | 5.6 g |
| sycamore pair (90°) | `acer_pseudoplatanus_pair` | 4.8 g, split between both nuts | tape strips | 15.9 g |
| Norway pair (180°) | `acer_platanoides_pair` | 0.5 g, split between both nuts | tape strips | 8.7 g |

### C. Hybrid prototypes

| item | Nymph | Tymbal | Tegmen |
|---|---|---|---|
| `wing_panel` (printed) | 1 | 2 | 4 |
| body top + bottom (printed) | `nymph_body_*` | `tymbal_body_*` | `tegmen_body_*` |
| fitting (printed) | 1 × `nymph_fitting` | 2 × `tymbal_fitting` | 4 × `tegmen_fitting` |
| 6 mm spar, about 163 mm (hardwood dowel or 6 × 4 carbon tube) | 1 | 2 | 4 |
| Ø3 × 14 mm anti-twist pin | 1 | 2 | 4 |
| M6 × 25 axle screw (self-taps the flange) | 1 | – | – |
| M3 × 20 pivot screw + nyloc nut | – | 2 | 4 |
| M3 lock screw + nyloc nut (M3 × 20 in the mass model) | 1 | 2 | 4 |
| M3 clamp bolt + nyloc nut, through the body columns (halves stack 36 / 33 / 38 mm) | 1 | 2 | 2 |
| dummy electronics: 15 g on the top pad + 22.5 g on the bay floor | 1 set | 1 set | 1 set |
| glue for spar, fitting and pin (CA or epoxy) | ✓ | ✓ | ✓ |
| est. hardware mass | 7.6 g | 7.8 g | 13.0 g |
| est. as-built mass | 134 g | 195 g | 317 g |

All three hybrids together: 7 spars, 7 pins, 1 M6 × 25, 6 M3 pivots, 7 M3 lock screws, 5 M3 clamp bolts, 18 M3 nyloc nuts.

### Tools and drop-site kit

| for | item |
|---|---|
| bench | pocket scale with **0.01 g** resolution (a 0.1 g kitchen scale is too coarse); CA glue; dark marker or tape for a tip mark; fine sandpaper; a pencil for the seed balance check |
| drop site | plumb line (string + weight), tape flags, tape measure, phone with 240 fps slow motion (120 fps minimum) on a tripod, thermometer; optional second phone at the release point |

## 5. Assembly and ballast, model by model

### A. Drop-test rotors

1. **Fit the blades.** The tab should push into the hub socket snugly. If it is tight, sand the **tab, not the socket**. Once it fits, fix it with a drop of CA glue so the blade can't turn. The socket sets the 10° cone and −2.6° pitch (the optimum was designed at −2.5° and is printed and modelled at −2.6°).
2. **Mark** the tip of one blade with a dark marker or tape on **both faces**, for counting turns on video.
3. **Weigh** each blade before assembly, the hub, and the ballast; then weigh the assembled rotor as it will drop.
4. **Ballast** goes through the 6.6 mm hub bore (M6 / ¼" bolt, or 6 mm dowel) and hangs below the rotor plane, which keeps the print pendulum-stable. Three levels:

| level | hub + ballast | baseline | twin | tri | quad | sycamoreA | optimum |
|---|---|---|---|---|---|---|---|
| **similar** | 5.2 g (full-size payload × 0.5³) | 2.3 g | 2.1 g | 2.0 g | 1.9 g | 2.3 g | 2.3 g |
| **+5 g** | similar + 5 g | 7.3 g | 7.1 g | 7.0 g | 6.9 g | 7.3 g | 7.3 g |
| **+10 g** | similar + 10 g | 12.3 g | 12.1 g | 12.0 g | 11.9 g | 12.3 g | 12.3 g |
| total at similar | | 10.5 g | 15.9 g | 21.3 g | 26.7 g | 12.4 g | 14.6 g |

<span class="tag est">EST</span> Ballast figures assume the hub's estimated mass. **Rule at the bench: similar ballast = 5.2 g minus your weighed hub.** For a heavier-than-estimated hub that can be as little as about 1 g, a 3–4 cm stub of 6 mm dowel. For +5 g and +10 g use M6 nuts and washers on a short bolt, or a longer dowel with blu-tack. For spun releases the dowel axle counts as ballast: weigh it.

<div class="figrow small" markdown="1">

![Natural-shape seeds (family B) at natural size](../species/lineup.png)

</div>

### B. Natural-shape samaras

1. **Weigh the bare print.** Log it as `blade_g`, with `hub_g = 0`.
2. **Fill the well** on top of the nut with lead shot, BBs or tungsten putty until the print weighs the target total, then cover the well with tape and weigh again. Log the difference as `ballast_g`.
3. **Balance check (maples):** the print should balance on a pencil laid across it at the `+` in its render (`species/render_*.png`), about 28 % of the length from the nut end. Balances further out: add ballast. Closer to the nut: it is nut-heavy; log it as it is.

| print | bare PLA <span class="tag est">EST</span> | ballast | target total | note |
|---|---|---|---|---|
| sycamore maple | 6.0 g | 1.9 g | **8.0 g** | exactly similar at k = 3.25 |
| Norway maple | 11.3 g | 0 | **11.3 g** | bare wing already 1.44 × similar; no ballast |
| white ash | 4.8 g | 0 | **4.8 g** | 1.14 × similar |
| tulip tree | 5.6 g | 0 | **5.6 g** | 1.10 × similar |
| sycamore pair (90°) | 11.1 g | 4.8 g | **15.9 g** | split the ballast between both nuts |
| Norway pair (180°) | 8.2 g | 0.5 g | **8.7 g** | 2.05 × similar; split between both nuts |

Prints heavier than similar fall faster than the scaled-up seed; the analysis uses the weighed mass, so the comparison is still fair.


### C. Hybrid prototypes

<div class="figrow small" markdown="1">

![Tymbal (family C) in its spin, steep and stow detents](../hybrid/render_tymbal.png)

</div>

1. **Load the wing's front bay first.** The bay is open at the root; ballast or a battery cell goes in before the fitting is glued on. The rib closes the bay and has a wire hole into it. The aft bay is sealed.
2. **Spar and pin.** Glue the 6 mm spar through the fitting rib into the panel, and fit the Ø3 × 14 mm pin in the aft hole so the joint can't twist.
3. **Hinge.** Tymbal and Tegmen: each wing swings on an M3 × 20 pivot in a body clevis; an M3 × 20 lock screw with nyloc nut sets the detent (spin β 10°, steep 35°, stow 90°). Nymph: the M6 × 25 axle screw goes from inside the pod through the boss and self-taps into the 5 mm pilot in the flange; one M3 lock screw sets the pitch (spin −2.6°, fast −8°, feather +12°). Nymph's lock holes are 120° apart, one per detent.
4. **Body.** Clamp the two halves with M3 through-bolts in the columns.
5. **Changing modes:** remove the lock screw, swing or turn the wing to the next hole, refit the screw.

**Ballast to match the predictions.** The as-built masses (Nymph 134 g, Tymbal 195 g, Tegmen 317 g) include 37.5 g of electronics: motor and prop 15 g on the top pad, core 22.5 g on the bay floor. For drop tests without electronics, put dummy masses of 15 g on the top pad and 22.5 g on the bay floor. Log one wing as flown (panel + spar + fitting + pin) as `blade_g` (or one value per wing, `;`-separated), both body halves as `hub_g`, and everything else (screws, dummy masses, ballast) as `ballast_g`.

Only the spinning detents can be analysed. Feather (Nymph +12°) and stow (90°) don't autorotate: they fall at 10–27 m/s by a rough ballistic estimate. **Don't drop them indoors.**

## 6. Drop-test protocol (workbench version)

**Site.** Still air is essential: stairwell, atrium, gym balcony, warehouse mezzanine. Outdoors only in wind under about 1 m/s. Height at least 4 m, 6 m or more is better (hybrids: 10 m+ if you can).

**Markers.** Hang a plumb line next to the drop line with tape flags at measured heights, for example **5.0, 3.0, 2.0 and 0.5 m**. Flags in the same plane as the drop line (within about 30 cm), or parallax distorts the times.

**Camera.** Slow motion at 240 fps (120 minimum), tripod at least 4 m away, square to the drop line, all markers in frame, plenty of light. Note air temperature and elevation (or station pressure from a phone barometer).

**Two release methods; do both.** The models predict slow spin-up from rest, so a short drop from rest mostly measures the spin-up.

| | **A. Rest** (`release = rest`) | **B. Spun** (`release = spun`) |
|---|---|---|
| how | hold the hub (seeds: the wing tip, nut down) between finger and thumb, wing level, open without pushing | dowel axle through the bore, spin between the palms like a bamboo-copter, let go at release height |
| tests | the spin-up (transient) model | steady descent speed and RPM in the lower markers |
| log | leave `release_rpm` empty | count release RPM from the top of the video (or second phone) |
| applies to | all families | rotors (A) and hybrids (C); seeds are rest only |

**Per design, mass level and method: at least 5 drops.** Mix up the order. After each landing check the blades are still seated.

**From the video, for each drop:** the frame where your hand opens (`release_frame`); the frame where the hub crosses each marker (`marker_frames`, same order as `markers_m`); a spin window low in the drop: two frames and the turns of the marked tip between them, to the nearest quarter turn (`spin_frame_start`, `spin_frame_end`, `spin_revs`). Make the window as long as you can. For ash and tulip tree count the **roll** turns of a marked wing tip, not the slow precession. Any frame-stepping video player works; the free *Tracker* app (Open Source Physics) can track the hub automatically.

**Stability score:** 5 clean coning spin · 4 slight wobble · 3 visible precession or orbit but steady · 2 intermittent tumbling · 1 never autorotated.

**Analyse.** Type the sheet into a copy of `04_cad/print/drop_log_template.csv`, then:

```
python 04_cad/drop_analysis.py my_drops.csv     # writes my_drops_results/
python 04_cad/drop_analysis.py --selftest       # checks the maths on synthetic drops
```

It re-runs the model for each drop at the weighed mass and that day's air. Ratios near 1.0 on spun drops mean the steady model is right at this scale. The 90° sycamore pair has no prediction; log it anyway, the analysis skips it.

<div class="pb"></div>

<div class="tight" markdown="1">

## 7. What each model should do

Still air, sea-level standard air unless noted. `drop_analysis.py` recomputes every prediction at your weighed mass and measured air; use this page to spot a drop that is far off at the bench.

### A. Drop-test rotors, scale 0.5 <span class="tag sim">SIM</span> <span class="tag none">NOT MEASURED</span>

Steady V_d and RPM from the blade-element model. Drop columns are the release transient from rest with no spin: fall time from 3 m and 6 m, mean speed over the last metre of a 6 m drop, and spin at the floor as a share of steady.

| design | blades | total [g] | V_d [m/s] | RPM | frames/rev @240 | t 3 m [s] | t 6 m [s] | v last m [m/s] | spin at 6 m | +5 g: V_d / RPM | +10 g: V_d / RPM |
|---|---|---|---|---|---|---|---|---|---|---|---|
| baseline | 1 | 10.5 | 2.17 | 975 | 14.8 | 1.08 | 1.95 | 3.39 | 29 % | 2.64 / 1184 | 3.03 / 1361 |
| twin | 2 | 15.9 | 2.23 | 861 | 16.7 | 1.12 | 2.01 | 3.35 | 18 % | 2.55 / 987 | 2.84 / 1099 |
| tri | 3 | 21.3 | 2.34 | 810 | 17.8 | 1.11 | 1.99 | 3.40 | 17 % | 2.60 / 901 | 2.83 / 983 |
| quad | 4 | 26.7 | 2.41 | 779 | 18.5 | 1.09 | 1.95 | 3.49 | 16 % | 2.63 / 848 | 2.83 / 913 |
| sycamoreA | 1 | 12.4 | 2.16 | 791 | 18.2 | 1.11 | 2.03 | 3.22 | 31 % | 2.56 / 937 | 2.90 / 1063 |
| optimum | 1 | 14.6 | 2.26 | 862 | 16.7 | 1.10 | 1.99 | 3.30 | 30 % | 2.62 / 999 | 2.93 / 1119 |

<span class="tag est">EST</span> Printed blade areal density σ ≈ 1.4 kg/m² (the morphology sweep assumed 2.4). If the weighed blades confirm about 1.4, the full-size baseline would weigh about 63 g and descend at about 2.65 m/s <span class="tag sim">SIM</span>.

### B. Natural-shape samaras <span class="tag pub">PUB</span> <span class="tag sim">SIM</span> <span class="tag none">NOT MEASURED</span>

"Published seed" is the natural seed as measured. "Similarity" carries that measurement up to the print's scale and target mass (V ∝ √k at k³ mass). "BEM" is the project's model on the print's outline, and "BEM on seed" is the same model at natural size, to show how well it does on the real seed.

| print | total [g] | published seed V_d / spin <span class="tag pub">PUB</span> | similarity V_d / spin <span class="tag pub">PUB</span> scaled | BEM V_d / RPM <span class="tag sim">SIM</span> | BEM on seed <span class="tag sim">SIM</span> |
|---|---|---|---|---|---|
| sycamore maple | 8.0 | 0.97 m/s / 857 rpm | 1.75 / 475 | 1.75 / 599 | 0.97 (matches) |
| Norway maple | 11.3 | 1.10 / 777 | 2.72 / 453 | 1.47 / 366 | 0.59 (vs 1.10) |
| white ash | 4.8 | 1.31 / 4227 (roll) | 3.05 / 2069 (roll) | – | – |
| tulip tree | 5.6 | 1.48 / 4808 (roll) | 3.39 / 2317 (roll) | – | – |
| sycamore pair 90° | 15.9 | – | – | – | – |
| Norway pair 180° | 8.7 | – | – | 1.61 / 544 | – |

For Norway maple the model is off on the real seed (0.59 vs 1.10 m/s measured), so trust the similarity number until the drops say otherwise. The 90° pair has no published or model prediction. Sources: Jung & Rezgui 2024 (sycamore), Nave et al. 2021 (Norway maple), Schaeffer & Dickerson 2025 (ash, tulip tree); full list in `species/SPECIES.md`.

### C. Hybrid prototypes, full size <span class="tag sim">SIM</span> <span class="tag none">NOT MEASURED</span>

Thick-section drag is bracketed by two drag levels (cd0 0.025 / 0.040), so treat V_d as ±0.3 m/s.

| concept | detent | mass [g] <span class="tag est">EST</span> | V_d [m/s] cd0 0.025 / 0.040 | RPM cd0 0.025 / 0.040 | pendulum margin | 6 m from rest | 10 m from rest | spin at 6 m |
|---|---|---|---|---|---|---|---|---|
| Nymph | spin −2.6° | 134 | 3.57 / 3.85 | 706 / 553 | +17 mm | 1.42 s | 2.12 s | 22 % |
| Nymph | fast −8° | 134 | 5.15 / 4.86 | 1118 / 907 | +12 mm | – | – | – |
| Tymbal | spin 10° | 195 | 3.76 / 3.98 | 648 / 510 | +16 mm | 1.46 s | 2.18 s | 14 % |
| Tymbal | steep 35° | 195 | 4.21 / 4.45 | 633 / 496 | +55 mm | – | – | – |
| Tegmen | spin 10° | 317 | 3.83 / 4.20 | 548 / 434 | +13 mm | 1.44 s | 2.15 s | 13 % |
| Tegmen | steep 35° | 317 | 4.41 / 4.74 | 534 / 423 | +44 mm | – | – | – |

Positive pendulum margin means the CG hangs below the thrust centre (stable). Hover-cut transition <span class="tag sim">SIM</span>: the craft settles into autorotation in about 3–4 s and loses 10–13 m doing it.

</div>


<div class="landscape" markdown="1">

## 8. Drop log sheet

<table class="hdr">
<tr><td>date</td><td></td><td>site</td><td></td><td>temp_C</td><td></td><td>elevation_m</td><td></td><td>pressure_hPa</td><td></td></tr>
<tr><td>fps</td><td></td><td>scale</td><td></td><td>markers_m (top → bottom)</td><td colspan="3">____ ; ____ ; ____ ; ____</td><td>camera dist. [m]</td><td></td></tr>
</table>

<table class="log">
<thead>
<tr><th rowspan="2">drop_id</th><th rowspan="2" class="des">design</th><th rowspan="2">release<br>rest / spun</th><th rowspan="2">release_<br>rpm</th><th rowspan="2">release_<br>height_m</th><th colspan="4">weights [g]</th><th rowspan="2">release_<br>frame</th><th colspan="4">marker_frames (same order as markers_m)</th><th colspan="3">spin window</th><th rowspan="2">stab.<br>1–5</th><th rowspan="2">landing</th><th rowspan="2" class="notes">notes</th></tr>
<tr><th>blade_g</th><th>hub_g</th><th>ballast_g</th><th>total_g</th><th>m1</th><th>m2</th><th>m3</th><th>m4</th><th>start</th><th>end</th><th>revs</th></tr>
</thead>
<tbody>
<tr class="ex"><td>7</td><td>baseline</td><td>rest</td><td></td><td>6.0</td><td>5.38</td><td>4.07</td><td>1.02</td><td>10.52</td><td>112</td><td>234</td><td>373</td><td>441</td><td>545</td><td>453</td><td>527</td><td>1</td><td>4</td><td>flat</td><td>example only</td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
<tr><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>
</tbody>
</table>

<p class="foot">The shaded row is an example in the format of <code>DROP_TEST.md</code>: its frame numbers were made from the model's own trajectory, not a real drop. Stability: 5 clean coning spin · 4 slight wobble · 3 precession/orbit but steady · 2 intermittent tumbling · 1 never autorotated. Copy this page as many times as you need.</p>

</div>


### Column key: sheet → `drop_log_template.csv`

The CSV has one row per drop with these columns, in this order: `date, design, drop_id, scale, blade_g, hub_g, ballast_g, total_g, temp_C, elevation_m, pressure_hPa, release_height_m, release, release_rpm, fps, release_frame, markers_m, marker_frames, marker_times_s, spin_frame_start, spin_frame_end, spin_revs, stability, landing, notes`.

| on the sheet | CSV column | how to type it |
|---|---|---|
| header: date, temp_C, elevation_m, pressure_hPa, fps, scale | same names | repeat on every row of the session. Pressure is optional and wins over elevation. `scale`: 0.5 for family A, 1 for hybrids, empty for seeds (means the kit's k) |
| header: markers_m | `markers_m` | `;`-separated, top to bottom, e.g. `5;3;2;0.5` |
| design | `design` | A: `baseline`, `twin`, `tri`, `quad`, `sycamoreA`, `optimum`. B: `acer_pseudoplatanus`, `acer_platanoides`, `fraxinus_americana`, `liriodendron_tulipifera`, `acer_pseudoplatanus_pair`, `acer_platanoides_pair`. C: `nymph`, `tymbal`, `tegmen`, optionally with a detent: `tymbal:steep`, `nymph:fast` (default `spin`) |
| weights | `blade_g`, `hub_g`, `ballast_g`, `total_g` | several blades: `;`-separated. Seeds: bare print in `blade_g`, `hub_g` = 0. `total_g` may be empty; the script flags a total more than 0.3 g off the sum of parts |
| m1–m4 | `marker_frames` | `;`-separated, same order as `markers_m`. If you timed it another way, put seconds since release in `marker_times_s` instead |
| spin window start / end / revs | `spin_frame_start`, `spin_frame_end`, `spin_revs` | revs to the nearest quarter (`2.25`). Seeds that roll: roll turns |
| stab. | `stability` | 1–5 |

## 9. Safety and housekeeping

- **Drop zone.** Clear and cordon the landing area; nobody under the drop line, and nobody leaning over a railing to release. Hybrids weigh 134–317 g and arrive at 3.5–5 m/s: treat them like a dropped tool. Never drop the stow or feather detents (10–27 m/s) indoors.
- **Eyes.** Wear safety glasses when spinning rotors by hand and near blades that may shatter on landing; printed blade tips are sharp when broken.
- **Lead.** If you use lead shot, handle it over a tray, wash your hands afterwards, and keep it away from children and food. Steel BBs or tungsten putty avoid this.
- **CA glue.** Ventilate, keep it off skin and eyes; let joints cure before dropping.
- **Printer.** The nozzle and bed are hot; let the plate cool before peeling thin wings, and peel slowly.
- **Housekeeping.** Label each print (design, date, which plate) with a fine marker on the hub or nut; keep a spare blade per design; check every joint after each landing and re-glue rather than drop a loose blade; keep weighed parts in labelled bags so the logged mass stays true; back up the slow-motion videos with their drop_id in the file name.

<p class="foot">Regenerate the source reports with <code>python 04_cad/print_kit.py</code>, <code>species_kit.py</code> and <code>hybrid_kit.py</code>; rebuild this document with <code>python 04_cad/workbench/build_pdf.py</code>. Full protocol and caveats: <code>04_cad/print/DROP_TEST.md</code>, <code>04_cad/hybrid/HYBRID.md</code>, <code>04_cad/species/SPECIES.md</code>.</p>
