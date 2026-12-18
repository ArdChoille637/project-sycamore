# Scale drop tests: print, weigh, drop, compare

This kit checks the simulation against real hardware. Print the parts in `stl/`,
weigh them, drop them from a known height on slow-motion video, log what you see in
`drop_log_template.csv`, and run `04_cad/drop_analysis.py`. The script re-runs the
model for each print at its weighed mass and that day's air, so every drop gets its own
prediction.

The question the tests answer first: **how heavy is a printed wing, and does the model
get descent speed and spin right at that weight?** The morphology sweep found that once
the wing is solid printed plastic, every shape descends at about 3 m/s at full size,
so the wing's areal density σ (grams per square metre of wing) decides whether the
multi-blade and wide-chord designs are worth building. Weighing the blades measures σ
directly; the drops check the aerodynamics.

Parts, estimated masses and predictions per design are in [`kit.md`](kit.md)
(regenerate with `python 04_cad/print_kit.py`, or `--scale 0.4` for a smaller printer).

## 1. What to print

Default scale is 0.5 (rotor radius 150 mm). All STL and 3MF files are in millimetres.
The parts and plates are sized for a Bambu Lab A1 (256 × 256 mm); the blades also fit a
220 mm bed.

| design | blades | hub | what it tests |
|---|---|---|---|
| baseline | 1 × `blade_baseline` | `hub_1blade` | the headline design |
| twin / tri / quad | 2 / 3 / 4 × `blade_baseline` | `hub_2blade` … `hub_4blade` | blade count (the sweep's biggest aero lever) |
| sycamoreA | 1 × `blade_sycamoreA` | `hub_1blade` | the natural seed's planform |
| optimum | 1 × `blade_optimum` | `hub_1blade` | the wide-chord superseded optimum |

Minimum set: plate 1 (4 baseline blades and the 1-blade and 3-blade hubs). That covers the
baseline and the tri rotor, the most informative pair. Print one or two spare blades,
because blades break on landing.

**Bambu Lab A1 / A1 Combo (0.4 mm nozzle), Bambu Studio:**

Open `3mf/plate1_baseline_set.3mf` and `3mf/plate2_variants.3mf`. Each is one 256 mm
plate with the parts already laid out and flat on the bed; if Bambu Studio asks, load
it as geometry only. Plate 1 has four baseline blades and the 1- and 3-blade hubs.
Plate 2 has the Sycamore A and optimum blades, a spare baseline blade, and the 2- and
4-blade hubs. Five baseline blades in all, enough for the quad plus a spare. The single
STLs in `stl/` are there if you want your own layout.

| setting | value | why |
|---|---|---|
| printer / plate | Bambu Lab A1 0.4 nozzle, Textured PEI | stock plate; PLA grips it without glue |
| filament | Bambu PLA Basic (any PLA) | the mass estimates assume PLA at 1.24 g/cm³ |
| process preset | 0.12 mm Fine @BBL A1 | the blade thins from 1.6 to 0.8 mm; finer layers give 7–13 steps instead of 4–8 |
| wall loops | 2 | the hub mass estimate assumes 2 walls |
| sparse infill | 15 % gyroid | sets the hub mass (about 3 g). Blades come out solid at any infill, because 0.8–1.6 mm is all top and bottom shell. |
| supports | off | nothing overhangs; the hub sockets bridge 3.3 mm |
| brim | auto (or 3 mm outer brim on blades) | keeps the thin blade tips from lifting |
| orientation | as loaded: blades flat side down, tab up; hubs flat bottom down | don't let auto-orient flip them |

After slicing, compare Bambu Studio's per-plate filament weight with the 28 g estimate
per plate in [`kit.md`](kit.md). A big difference means the settings differ from the
ones above.

**Lighter wings (optional, the key experiment).** Wing mass per area decides whether
multi-blade designs pay off. If you want to test it, print a second set of baseline
blades in a foaming lightweight PLA (for example Bambu PLA Aero) and fly them against
the PLA Basic set. Weigh them as usual; `drop_analysis.py` works out σ from the
weights, so no settings need to change in the scripts. Foamed parts this thin can be
fragile, so print a spare.

**AMS lite (optional).** To get the spin marker without a pen, use Bambu Studio's
color painting tool to paint the last 15 mm of one blade's tip in a contrasting
filament. A black or white band on a light/dark blade is easiest to count on video.

The hub's sockets set the 10° cone and the −2.6° pitch, so the blades print flat. (The
optimum was designed at −2.5°; it is printed, and modelled, at the hubs' −2.6°.) The
tab should push in snugly. If it is tight, sand the tab, not the socket. Once it fits,
fix it with a drop of CA glue so the blade can't rotate in its socket.

Mark the tip of one blade with a dark marker or tape on both faces, so you can count
its revolutions on video.

## 2. Weigh everything

Use a pocket scale with 0.01 g resolution (a 0.1 g kitchen scale is too coarse at
these masses: a blade is about 5 g).

1. Weigh each blade before assembly. Log them in `blade_g`, separated by `;`.
2. Weigh the hub (`hub_g`) and the ballast (`ballast_g`).
3. Weigh the assembled print as it will drop (`total_g`). Glue and tape add mass, and
   the script flags a total that differs from the sum of parts by more than 0.3 g.

The script turns blade mass into σ and reports what the full-size craft would weigh and
how fast it would fall with a wing that dense. The sweep assumed 2.4 kg/m²; the printed
plate is expected at about 1.4 kg/m².

## 3. Ballast

The hub has a 6.6 mm through-bore that takes an M6 or 1/4" bolt, or a 6 mm wooden dowel.
Ballast hangs below the rotor plane, which keeps the print pendulum-stable.

`kit.md` lists three levels per design:
- **similar**: hub + ballast = the full-size payload scaled by scale³ (5.2 g at half
  scale), so the print is a geometrically similar model. For the baseline that is about
  1 g of ballast: a 3–4 cm stub of 6 mm dowel.
- **+5 g** and **+10 g**: M6 nuts and washers on a short bolt, or a longer dowel with
  blu-tack. These test how descent speed grows with mass; the model expects V_d to grow
  roughly with √m.

## 4. Site and markers

- **Still air is essential.** Indoors: a stairwell, atrium, gym balcony or warehouse
  mezzanine. Outdoors only in wind under about 1 m/s, because a 2 m/s descent drifts a
  metre per metre of wind.
- **Height:** at least 4 m; 6 m or more is better. See section 5 on why.
- **Markers:** hang a plumb line (string with a weight) next to the drop line, with tape
  flags at known heights above the floor, for example 5.0, 3.0, 2.0 and 0.5 m. Measure
  them with a tape. The flags must be in the same plane as the drop line (within about
  30 cm) or parallax will distort the times.
- **Camera:** a phone in slow motion (240 fps if available, 120 fps at minimum), on a
  tripod at least 4 m away, square to the drop line, framing the markers. Light it well;
  slow motion needs light. A second phone at the release point is useful for the
  release spin rate but optional.
- Measure the air temperature, and note the elevation (or the station pressure from a
  phone barometer app). The script converts these to air density.

## 5. Release

The model predicts that a print **released from rest spins up slowly**: after 6 m it is
falling at about 3.4 m/s and spinning at only 16–31 % of its steady rate, depending on
the design (the "spin at 6 m" column in `kit.md`). Real seeds may start faster; that is one of the things to find
out. Use two release methods:

- **A. From rest** (`release = rest`): hold the hub between finger and thumb, blade
  level, and let go without pushing. This tests the spin-up model. Leave `release_rpm`
  empty.
- **B. Spun** (`release = spun`): fit a dowel axle through the bore (it counts as
  ballast, so weigh it), spin it between your palms like a bamboo-copter, and let go at
  the release height. This starts the print near its steady state, so the lower markers
  test the steady descent speed and RPM. Count the release RPM from the top of the video
  (or the second phone) and log it in `release_rpm`. The model starts from that spin.

Do at least 5 drops per design and mass level per method. Mix up the order, and check
after each landing that the blades are still seated.

## 6. What to log for each drop

One row per drop in a copy of `drop_log_template.csv`:

| column | what |
|---|---|
| `date`, `drop_id` | anything unique |
| `design` | one of `baseline`, `twin`, `tri`, `quad`, `sycamoreA`, `optimum`; a hybrid (`tymbal`, …); or a natural-shape samara (`acer_pseudoplatanus`, … see section 8) |
| `scale` | 0.5 unless you regenerated the kit |
| `blade_g`, `hub_g`, `ballast_g`, `total_g` | from section 2 (`total_g` may be left empty) |
| `temp_C`, `elevation_m`, `pressure_hPa` | air; pressure is optional and wins over elevation |
| `release_height_m` | height of the hub above the floor at release |
| `release`, `release_rpm` | `rest` or `spun`; RPM only for spun |
| `fps`, `release_frame` | video frame rate and the frame where your hand opens |
| `markers_m` | marker heights above the floor, `;`-separated, e.g. `5;3;2;0.5` |
| `marker_frames` | the frame where the hub crosses each marker, same order |
| `marker_times_s` | instead of frames: seconds since release, if you timed it another way |
| `spin_frame_start`, `spin_frame_end`, `spin_revs` | a window low in the drop: two frames and the turns of the marked tip between them. Make the window as long as you can (it may span the two lowest segments) and count to the nearest quarter turn (`2.25` is fine). Spun drops give 5–10 turns; rest drops may give only 1–3, so their RPM is rougher. |
| `stability` | 5 clean coning spin · 4 slight wobble · 3 visible precession or orbit but steady · 2 intermittent tumbling · 1 never autorotated |
| `landing` | e.g. flat, tip-first, hub-first, broke blade |
| `notes` | drift, wobble, anything odd |

To step through frames, any video player with frame stepping works. The free
*Tracker* app (Open Source Physics) can track the hub automatically and export times.

Example row: a 6 m drop of the baseline from rest at 240 fps. The frame numbers are
made up from the model's own trajectory, only to show the format.

```
2026-12-20,baseline,7,0.5,5.38,4.07,1.02,10.52,19,250,,6.0,rest,,240,112,5;3;2;0.5,234;373;441;545,,453,527,1,4,flat,slight drift
```

## 7. Analyse

```bash
python 04_cad/drop_analysis.py my_drops.csv      # writes my_drops_results/
python 04_cad/drop_analysis.py --selftest        # checks the maths on synthetic drops
```

Outputs:
- `drops.csv`: per drop, measured vs model descent speed over the lowest marker pair, RPM
  in your spin window, the model's steady values, σ, and the full-size projection.
- `summary.md`: per design and mass, mean ± spread and the measured/model ratios.
- `compare.png`: measured vs model, with a ±10 % band.
- `trajectories.png`: marker crossings against the model's height-vs-time curve.

How to read it:
- **Ratios near 1.0** on spun drops mean the steady BEM is right at this scale.
- **Rest drops faster to spin up than the model** (measured RPM well above the model in
  the lowest segment) mean the 2-DOF transient underestimates spin-up torque. That
  matters for the full-size engine-cut transition (`samara_transient.py`).
- **σ and the full-size projection** say whether a printed wing is light enough for the
  multi-blade designs to pay off. If σ comes in near 1.4 kg/m², the full-size baseline
  would weigh about 63 g and descend at about 2.65 m/s.

## 8. Natural-shape samaras (`04_cad/species/`)

`python 04_cad/species_kit.py` prints whole samaras instead of blades on a hub: one
piece per seed, with the outline, a bulbous leading-edge spine that slopes smoothly into
the thin membrane, branching (Y-forked) veins, a marginal vein along a slightly ragged
trailing edge and the seed nut of a real species, enlarged k times (wing structure and
the reference photographs it follows: SPECIES.md § Wing structure). Parts, masses and predictions are in
[`../species/SPECIES.md`](../species/SPECIES.md); the natural numbers and their sources
are listed there too.

| print | species | flight | file | plate |
|---|---|---|---|---|
| `acer_pseudoplatanus` | sycamore maple ("Sycamore A", the seed the BEM is validated on) | autorotation | `stl/acer_pseudoplatanus.stl` | `3mf/plate_maples.3mf` |
| `acer_platanoides` | Norway maple | autorotation | `stl/acer_platanoides.stl` | `3mf/plate_maples.3mf` |
| `fraxinus_americana` | white ash | rolls about its span and precesses | `stl/fraxinus_americana.stl` | `3mf/plate_rolling.3mf` |
| `liriodendron_tulipifera` | tulip tree | rolls and precesses | `stl/liriodendron_tulipifera.stl` | `3mf/plate_rolling.3mf` |
| `acer_pseudoplatanus_pair` | sycamore double samara, wings at 90° | unknown | `stl/acer_pseudoplatanus_pair.stl` | `3mf/plate_sycamore_pair.3mf` |
| `acer_platanoides_pair` | Norway double samara, wings at 180° | two-bladed rotor | `stl/acer_platanoides_pair.stl` | `3mf/plate_norway_pair.3mf` |

**Print** flat, no supports, with the kit's A1 settings (0.12 mm Fine, 2 walls, 15 %
gyroid). The membrane is 0.44 mm, which is exactly the 0.2 mm first layer plus two
0.12 mm layers: don't change the first-layer height or the wing loses or gains a layer.
Use a textured or glue-sticked plate and peel the wing off slowly; it is thin enough to
crease.

**Ballast** goes in the open well on top of the nut. Weigh the bare print (log it as
`blade_g`, with `hub_g = 0`), then add lead shot, steel BBs or tungsten putty until the
print weighs the `total` in SPECIES.md, cover the well with a strip of tape and weigh
again (log the difference as `ballast_g`). For the maples that total also puts the
centre of mass where the natural seed has it, about 28 % of the length from the nut end
(Nave et al. 2021). Check it: the print should balance on a pencil laid across it at the
`+` in its render. If it balances further out, add ballast; if closer to the nut, the
print is nut-heavy and you should log it as it is.

**Why that mass.** A real seed enlarged k times would weigh k³ times as much and fall √k
times faster. The printed wing cannot be k times as thick as a real one, so the print
gets the k³ mass from a thin wing plus ballast in the nut. For sycamore maple this works
only if the wing is very thin. With the bulbous spine (2026-12-18) the bare sycamore print
is heavy for its size, so it prints at the largest k that fits the bed (5.25; similar would
be k = 7) and ends up 1.23 times similar; ash and tulip tree are about 1.4 times. The
Norway maple seed is so light (0.21 kg/m² for the whole samara) that no printed wing
reaches similar mass: its print is 2.3 times similar and the 180° pair 2.8 times.
`python 04_cad/species_kit.py --spine-scale 0.6` builds a lighter spine that comes closer
to similar mass, at the cost of the thick edge. The predictions use the weighed mass, so the comparison is still fair; just
expect those prints to fall faster than the scaled-up seed.

**Release.** Hold the print by the wing tip, nut down, and let go without pushing, as a
seed leaves the tree (`release = rest`). Natural maple seeds start turning within the
first metre or so. The BEM transient predicts a slower spin-up, as it does for the kit
blades, so the maples' lower markers test that again. The ash and tulip-tree prints roll
about their own long axis while the whole seed slowly precesses (Schaeffer & Dickerson
2025). For `spin_revs` count the **roll** turns of a marked wing tip, not the precession.

**Analysis** works as in section 7: `design` is the print name, `scale` can stay empty
(it means the kit's k). For each drop, `drop_analysis.py` gives:
- maples and the 180° pair: the BEM release transient on that print's own outline, at its
  weighed mass and the day's air;
- ash, tulip tree: the published natural descent speed and roll rate carried up to the
  print's scale and mass by the same similarity law (no rotor model applies to rolling
  samaras);
- every species: the natural descent speed **implied** by the drop (measured speed
  scaled back down by √k·√(m/m_nat k³)) in the full-size columns. If the print is a good
  model of the seed, that number matches the published V_d in SPECIES.md. This is the
  test of whether the printed shape is faithful enough.
- the 90° pair has no prediction (no published data for intact pairs, which usually split
  before they fall). Its drops are still worth logging; the analysis skips them.

**What is faithful and what is not.**
- Faithful: length and projected area of each species, from the cited papers; whole-seed
  mass scaled by k³; centre of mass for the maples; the nut on the leading-edge side
  (maple) or on the centre line (ash, tulip tree); a thick, rounded leading-edge spine
  tapering into a thin membrane; the angle between the wings of a pair.
- Calibrated, not measured: the outline curves. No digitised outline was available, so
  each is a smooth curve (narrow neck, widest point, round or pointed tip) scaled until
  its area matches the published area. The spine's golden-section profile and the vein
  layout follow the reference photographs but are not measured sections.
- Simplified: the wing is flat (natural wings are slightly cambered and, in European
  ash, slightly twisted); the nut is a dome with a flat bottom; the membrane is a uniform
  0.44 mm (the printer's minimum) between the veins; the printed section is
  flat-bottomed, so all the relief is on the top face. The spine is denser than the
  natural fibre bundle (PLA, 15 % gyroid inside), which is why the prints are heavier
  than similar.
- Model check before trusting it: the BEM reproduces the sycamore seed (0.97 m/s at
  232 mg, as published) but gives 0.59 m/s for the Norway maple seed where Nave et al.
  measured 1.10 m/s. For Norway maple, trust the similarity number; the drops will say
  which is right.

### 8.x Hollow spine and coupons (2026-12-18)

The maple prints now have a hollow, lattice-filled spine (see `species/SPECIES.md`,
"Hollow spine"). Before trusting it, print the spine bending coupons
(`04_cad/coupons/3mf/plate_coupons.3mf`) and run the three-point bend in
`04_cad/coupons/COUPONS.md`; `python 04_cad/coupon_kit.py analyze log.csv` turns the
readings into stiffness per gram against the old solid-plus-gyroid spine (coupon A).
If the lattice coupons do not beat A, rebuild the species with `--solid-spine`.

## Caveats

- The print is a half-scale model at lower Reynolds number (tip Re roughly 0.35× full
  size). The LEV lift model was validated on a natural seed at even lower Re, so this is
  inside its range, but it is a model-scale check, not a full-size one.
- The printed section is flat-bottomed (it has to print flat); the CAD and the BEM use a
  symmetric thin plate. At 1–2 mm thick this is a small difference.
- The plate's root strip between the hub and the aero cutout carries some load that the
  BEM ignores; the full-size model makes the same assumption.
- Printed masses in `kit.md` are estimates (±15 %). The analysis only ever uses weighed
  masses.
