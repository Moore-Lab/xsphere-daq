# The Optics page (`xsphere_daq.optics`, page `/optics`)

The laser table as a drawing with the rig's readings on it, and a model of the light: how much IR and green reach the droplet, what both QPDs should read, how far the IR pushes a droplet and how it moves when driven. Built 26 December 2026, in the style of [Gas handling](gasnet.md) and [Thermal](thermal.md).

The core is [optics-suite](https://github.com/eldarro/optics-suite) (submodule `optics-suite/`, package `opticnet`): it reads the netlist, walks the light through it, has the physics of a sphere in a beam, and draws the table. Here is only what is this rig's: its netlist, its measured numbers, the live readings and the page. **Something another experiment could use goes into optics-suite first, and is imported here.**

The droplet is held by the magnetic trap. The IR (1064 nm) only pushes it, the green (532 nm) only images it.

## The two modes

- **Read states:** the laser current, waveplate, tip-tilt mirror, chopper, lens stage and both QPDs as they read now, beside what those settings gave in the 4 December alignment. Dashed beams mean the settings give light but that colour's QPD sees none. The checks say in words what does not fit. Clicking a part shows its details; a camera shows its picture.
- **Demo:** the model on its own. Presets, or your own settings (laser current, waveplate, chopper, mirror, droplet size and place, beam radii), with a drive on the laser current, one mirror axis or the chopper. It shows the scope's traces, the droplet's motion and the motion against frequency. "Use the rig's settings" copies the live ones.

The page reads only. It cannot move, set or switch anything.

## The netlist

`xsphere_daq/optics/rig/xsphere-optics.osch`, in the format of [optics-suite](https://github.com/eldarro/optics-suite), 30 parts. None of the netlists in that repo is this rig, so this one was put together on 26 December from the session log, the Notion pages and the panel's settings, **and has not been checked against the bench.** Each part says how it is known: `log` (in the records), `netlist` (taken over from `cpt_2color`, whose laser is the same kind), `assumed` (has to be there, nobody wrote it down). A `?` in a part's comment is something to check; the page lists them all.

Open questions, the ones that matter most:

- focal lengths and distances of every lens, and which lens the Z stage carries;
- whether the chopper is before or after the waveplate;
- whether the tube lens and the whole-field splitter are still there after the November rebuilds;
- the pick-off's and splitters' ratios.

To change it: edit the `.osch` file and restart the panel. From `optics-suite/`, with `PYTHONPATH=src`: `python -m opticnet.cli check ../xsphere_daq/optics/rig/xsphere.opro` checks it, and `layout` in place of `check` places new parts. The symbols come from `optics-suite/lib`. `also=532` marks a beam that both colours share; the tools read it, but it is not yet in optics-suite's format document.

## The model

Every measured number is in `rig/params.json` with its source; the page shows them under "Where the numbers come from". What each part passes on is in the netlist (`sim.*`), or is the typical value of its type in optics-suite.

| Quantity | From |
|---|---|
| IR and green against laser current | six z drives of 3 and 4 Dec, the trap empty; they agree within 0.01 |
| IR against waveplate angle | six angles on 4 Dec, fitted within 0.06 V |
| IR at the droplet, 100 mW at 2 A and 75° | Lucas's ~50 mW at 65° after the 4 Dec realignment, times two |
| Pick-off QPD against the mirror | six x and y drives of 5 Dec |
| IR radius 50 µm, push 0.83 of Mie theory | fitted to the push in 29 z sweeps at 50 mW, 4 Dec. Indirect: nobody scanned the beam |
| Green radius 61 µm | the light droplets block against their size, 28 Nov |
| Droplet frequencies, rest place, Q | the [trap model](trapmodel.md); Q from the December spectra |

**Checked:** at 50 mW the model moves 45, 60, 80 and 95 µm droplets by 18.3, 11.1, 5.1 and 2.9 µm along z; the rig gave 18.7, 12.6, 5.4 and 2.6 µm (the same data the radius was fitted to).

**Not checked, or rough:**

- how far the mirror drives move a droplet in x and y: the sideways push is ray optics, and the scope's G and H went through an amplifier, so the volts cannot be compared;
- the IR spot's motion per piezo volt at the trap, measured on 18 Nov in an older layout (a lower bound);
- the powers between parts: they use typical losses (the cube passes 95 % and reflects 99 %, so the IR before it reads up to 5 % higher than in the page's first version). The powers at the droplet and on the QPDs do not depend on them;
- the push is linear in the droplet's place: no losing a droplet, no evaporation, no Mie ripple (averaged out).

**The waveplate's angle:** its controller counts from 0 again after each power-up. Until it is homed, the page adds up the logged moves since the last homing (25 November), which gives 75.0° today.

**What the panel cannot see:** whether the laser itself is on, where the chopper's blade stands, and any mirror or lens moved by hand.

## Files

`xsphere_daq/optics/`: `model.py` (the rig's numbers on optics-suite's walk and physics), `live.py` (readings against the model), `web.py`, `page/` (the page; the drawing itself is optics-suite's `bench.js`), `rig/`. Mounted in `panel.py` (`_optics_app`), tab in `static/shell.js`, tests in `tests/test_optics.py`.

```
python -m xsphere_daq.optics serve                              # the page on port 8023, reading the panel on 8000
python -m xsphere_daq.optics solve laser_a=2 plate_deg=75 drop_um=65
python -m xsphere_daq.optics live                               # the readings and checks as text
```
