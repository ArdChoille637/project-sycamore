# Presentation book: where each picture comes from

Build: `python book/build_book.py` → `book/Project_Samara_presentation_book.pdf` (48 pages = 24 sleeves, double-sided).
Pages 1–36 and 47–48 are in `pages.html` and `cover.html`; pages 37–46 are `04_cad/workbench/WORKBENCH_KIT.md`.

## Charts drawn for the book (`book/figs/`)

Drawn with matplotlib from the simulation logs kept in the project files (not in this repository). Values quoted in
captions are the ones those logs and reports print.

| file | source | pages |
|---|---|---|
| `flight_timeline.png`, `flight_track.png` | `flight_20261212_220536.csv`; events from `flight_summary.txt` | 11–12 |
| `swarm_reference_setups.png`, `swarm_by_wind.png`, `swarm_random_search.png` | `data.csv` (13,312 runs; 159 fires ≥ 5 ha at hour 7); means match `report.txt` | 20–21 |
| `swarm_confirm.png` | parsed from `confirm_report.txt` | 22 |
| `swarm_nights_finals.png` | parsed from `nights_summary.txt` and `finals_summary.txt` | 22 |
| `swarm_rules.png` | parsed from `swarm_report.txt` | 23 |
| `swarm_limits.png` | parsed from `swarm_limits.txt` | 23 |
| `swarm_altitude.png`, `swarm_snapshots.png` | `swarm.csv` in `swarm_log.zip` (40 units, 1 Hz, 1 h) | 24–25 |

## Figures written by the simulation modules

`01_aero/output/` (pages 6–10), `02_fire/output/` (14–18), `03_swarm/output/` (24–25), `05_cfd/output/` (28–31).
CAD renders: `04_cad/print/`, `04_cad/species/`, `04_cad/hybrid/` (33–36).

## Unity stills (`book/stills/`)

1600 × 900 renders of simulation output from the project files, saved as JPEG: `airframe_closeup`, `heat_column`,
`one_drone`, `rule_swarm`, `site_Fuel`, `site_fire_h30`, `swarm_t051_5s`. Tagged RENDER in the book: illustrations, not measurements.
