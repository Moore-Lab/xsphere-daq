# The trap model (`xsphere_daq.trapmodel`, page `/trap`)

The magnetic trap's dipole model, running inside the DAQ panel for people and for the bench AI. Built 21 December 2026.

The calculation is [magnetism-suite](https://github.com/eldarro/magnetism-suite)'s (the private submodule `magnetism-suite/`, package `magsuite`): field sums, field maps, the drop, the 3D page and a finite-element solver, none of it about this trap. Here is what is ours: the fitted dipoles and corrections, the size from frequencies, the API and pages. Something another trap could use belongs in the suite. Without the submodule, `/trap` answers with the command that fetches it and the rest of the panel runs.

## What it is

- **1,940 point dipoles** in the four iron tips, their moments fitted (20 Dec) to the field simulation of the xenon runs (`runs/trapfield_20261217`, long map z = −700 to +1300 µm; `runs/dipoletrap_20261220`, preset "Our trap: the four iron tips"). It follows that simulation to 0.1 % in x and y, 0.3 % in z and 0.1 µm in depth.
- **A drop of finite size:** its energy per unit mass is K ⟨B²⟩ averaged over its whole volume, plus gravity; the slot leans 2.49° (+z end lower); K is the 17 Dec fit's xenon value.
- **Speed:** the panel builds a small field map from the dipoles once, in the background on one thread (2–3 s with numba, which releases the GIL; about a minute without). Then a drop's rest place and frequencies take 0.01–0.2 s, and a size fit about 5 s.
- **Data:** `xsphere_daq/trapmodel/data/` (dipoles 57 KB, depth and free-drop tables, `model.json` with every number's source).

## What it answers

| Question | API | Agent tool |
|---|---|---|
| Where a drop of diameter d rests, its f_x, f_y, f_z, \|B\| over it, and (free drop) the depth of the trap | `GET /trap/api/predict?d=65[&z=48][&lean=2.49][&measured=1]` | `trap_predict` |
| The diameter that fits measured frequencies | `POST /trap/api/size {fx?, fy?, fz?, z?}` | `trap_size` |
| Everything against diameter | `GET /trap/api/curve[?z=..][&step=5]` | – |
| What the model is, its sources and limits | `GET /trap/api/info` | – |
| What happens when a tip is moved, turned or switched off (3D, calculated in the browser) | `/trap/builder` | – |

- `z` holds the drop at a measured place along the slot, as the laser does (the push is taken as constant along z). Without it the drop is free.
- Sizes and places are camera values: the 17 Dec fit's corrections (−0.6 µm − 0.6 % in size, +0.8 µm in place) are applied. `measured=0` takes model values.
- Frequencies are f_trap. Raw spectra in the ~1.08 bar vapour read 0.5–4 % lower (mean 1.1 %).
- Depth comes from the field simulation's flood of the whole map (tables at leans 2.3, 2.49 and 3.0°), not from the dipoles at run time.

## How good

- **Frequencies against the 415 xenon spectra**, at the places the lab's drops sat (5 µm bins): measured / model − 1 = +0.7 / +0.8 / +2.6 % (x / y / z).
- **Size from frequencies:** the model's mean offset is taken out first and the errors are its scatter (0.5 / 0.5 / 2.5 %). Against real spectra one frequency gives the camera size to 4–8 µm rms from f_z for drops below 80 µm and from f_x, 7–16 µm otherwise; the camera size lies inside the returned range in 73–93 % of cases. f_x and f_y hardly change with size below ~80 µm. The camera is better: this is a cross-check.
- **Limits:** xenon geometry only (the krypton runs had the bottom gap ~7 µm narrower; a krypton refit would be needed). The trap shifts between cool-downs (after the 5 Dec warm-up, y rose 1.4–1.9 Hz). Nothing above ~168 µm is held.

## Files

`xsphere_daq/trapmodel/` (`model.py`, `builder.py`, `web.py`, `__main__.py`, `data/`), mounted in `panel.py` (`_trap_app`, `/trap`), tools in `agent_mcp.py` (`trap_predict`, `trap_size`, and a paragraph in the instructions), tests `tests/test_trapmodel.py`. On its own: `python -m xsphere_daq.trapmodel serve --port 8022` (launch config `trapmodel`), then `XSPHERE_TRAP_URL=http://127.0.0.1:8022` for the agent.
