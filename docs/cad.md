# cad: the cryostat as built

Started 2026-12-21. Lucas asked for a session that maintains the CAD, beginning with `000Assembly` as the
thermal simulations use it. Code: `xsphere_daq/cad/`. Tests: `tests/test_cad.py`. The built files are in
`Desktop\CAD\asbuilt\` (about 80 MB, not in git).

## Why there is an as-built

The design lives in Fusion. Its export, `Desktop\000Assembly.step`, is not the rig:

- **It has not changed since 30 October.** The 12-20 export is geometrically identical to the 10-30 one in
  `Desktop\CAD\`: the same 166 solids in the same places with the same volumes. Only the names differ (the 10-30
  export writes `name.f3d :1`).
- **It lacks the trap, the nozzle clamp and the clamp's braids.** The trap is a separate STEP
  (`Magnetic Trap Assembly V3.step`, its own frame, no placement) and so is the clamp (`nozzle_clamp.step`).

`xsphere_daq/cad/asbuilt.json` lists every difference between the export and the rig, each with who said so and
when. `build` applies them to the export and writes the as-built. Change the rig's description there, not in the
built files. When Fusion catches up with a change, set `"in_fusion": true` on it and the builder skips it.

## The changes (12-21)

| change | what | how sure |
|---|---|---|
| `trap-bottom-flange` | The trap stands on the cube's **bottom** flange. Its CF blank replaces the bottom viewport, the post rises along +z, the upper pole pair sits above the lower one, and the tips are on the cube's axis 1.8 mm below its centre. | The flange is confirmed (Lucas 12-21). The slot running left-right (along y) is inferred from the bolt patterns (below). The facing is confirmed (Lucas 12-21): the trap's front, with the pole clamps, faces the front window (−x), and its back, with the post (the holder), faces the tree (+x). The first build had it the other way round. Lucas's photos of 12-21 show both: through the front window, the pole clamps (photo 2); through a side window, the tips end-on (photo 1). |
| `nozzle-clamp` | The copper clamp (HTR3) sits behind the Xe feedthrough's CF flange, centred on the tube's axis (y −12.337, z 420.547, read off the tube; it is the cube's centre line). Its round 2.75" edge then touches the tree's top plate along a line. | The part is confirmed (Lucas 12-20). The placement is the thermal session's, on the measured axis (the 12-20 placement used z 420.5 and showed a 0.05 mm gap). Whether it touches on the rig is not known; the thermal fit prefers contact (0.06 W/K). |
| `nozzle-braids` | Four 6 AWG braids (McMaster 2196K51, lugs 6926K346) in two pairs, one each side of the tube axis. Each pair hangs from one screw in the underside of the tree's root (the top of the tree), just behind the clamp, and ends on one screw in the clamp's back face. Drawn: root screws 9 mm behind the clamp and 25.4 mm to each side; clamp ends on its lower ¼-20 tapped holes; each braid loops back behind the clamp, 125 mm lug to lug. | Parts and length confirmed (Lucas 12-20). The tree end is confirmed (Lucas 12-21, with photos). The 12-20 note and the first drawing (to the bottom plate's underside) were wrong. The clamp end (lower tapped holes; the upper two look empty) is read from the photos, not confirmed. The loop's shape is drawn, not measured. |
| `cube-screwed-plates` | The cold fingers are screwed to the cube. Four brass ¼-20 screws go through each plate into tapped holes in the cube's top and bottom faces, on a 2.25" (57.15 mm) square on the cube's axis: button heads on the top plate, socket heads under the bottom one. The four brass threaded rods are gone (ids 105-108 removed), and so are the plates' front ears that held the front two. The plates now end flush with the cube's front face. They keep the export's 82.55 mm waist beside the cube and step out to 101.6 mm behind it. | The rods are confirmed gone and the cube tapped (Lucas 12-21: "we dont have the threaded rods anymore. The cube is tapped and there are through holes on the clamps now"). Read from his photos, not confirmed: the screws' places (27.7-28.1 mm from the axis in x and y, photos 2 and 9), their heads (photos 2-4, 8, 9), and the plates' width (82-83 mm) and flush front (within about 2 mm, photo 2). Guessed: the screws' size and length (¼-20 × ¾", 6.35 mm into the cube). Unknown: whether the plates still have the back rods' two holes (left as drawn). |

**Why the slot runs along y.** The blank's six bolt holes sit at 0°, ±60°, ±120° and 180° from the slot. The cube's
bottom bolts sit at ±30°, ±90° and ±150° from x. So the screws pass only if the trap is turned by 30° + k·60°. Of
those turns, only 90° or 270° (−90°) puts the slot along a pair of side windows, which the cameras need: one looks
along the slot and one across it. `build` refuses a turn whose holes miss the cube's by more than 0.3 mm. The two
differ in which way the trap faces. Lucas (12-21): its front faces the front window and its back, with the holder,
the tree, so the build turns it by −90°.

**What the trap's placement changes downstream.** There is no bottom window. The liquid xenon pools on the trap's
blank around the post. The trap's heat path is through the bottom flange, which the bottom cold finger (HTR1) clamps.
The thermal model of 12-20 had the trap on the −y flange with the post horizontal and kept a bottom viewport with
glass. The thermal session moved it on 12-21: its cadmesh.py reads the trap's 4×4 from `placements.json`
(`changes["trap-bottom-flange"]["matrix"]`), drops part 68 and draws braids 0901-0904.brep from here, so keep those
paths and that key stable. Its refit on the hold logs (as it reported) took the steady χ² from 92 to 74.

**What the screwed plates change downstream.** The thermal model of 12-21 still has the four brass rods: a path of
their own between the top and bottom cold fingers, outside the cube, with nuts on both plates (`model.py`, "brass
rods"), and the cold finger's mesh has ports at the rod holes. On the rig the fingers are joined only through the
cube, each pressed onto its face by four brass screws. The plates are also 16 cm³ lighter each without the front
ears.
The thermal session took this in at 22:24. Its `geometry.py` reads the parts this change touched from the built
folder (`ASBUILT_CHANGES`), but copies the screws' places into `SCREW_XY`: if the screws move, change that too or
tell the thermal session.

## Commands

```
python -m xsphere_daq.cad changes              # the change list with its status
python -m xsphere_daq.cad build                # export + changes -> Desktop\CAD\asbuilt (about 1 min)
python -m xsphere_daq.cad check                # gaps and overlaps between the cold parts (about 5 min)
python -m xsphere_daq.cad diff OLD.step NEW.step   # after a new Fusion export: what moved
```

Outputs of `build`:
- `parts/<id>.brep`: every solid in the assembly frame (mm, z up).
- `parts.json`: for each solid, its id, name, `path` (the thermal package's spelling), source, change, warm or
  cold, a material guess, volume, area, centroid, tight box and file.
- `placements.json`: the frames used (cube centre and faces, the feedthrough's back face, the trap's 4×4).
- `000Assembly_asbuilt.step`: the same solids, named and grouped by top-level assembly.

Ids are the export's solid index (0-165 for the 12-20 export), so they match the thermal package's `cad_parts`.
Removed solids keep their ids with `removed: true`: the bottom viewport (68) and the threaded rods (105-108). Added
solids are numbered 200-214 (the trap), 900 (the clamp), 901-904 (the braids) and 910-917 (the plates' screws: 910-913
button heads on top, 914-917 socket heads below). A changed solid keeps its id and gets the change's id in `change`:
the cube (65) and the cold fingers (70, 71) since `cube-screwed-plates`. Frame: the cube centre is (−115.17, −12.34, 420.55); its bottom face is
at z 385.62. The front window is at −x, the Xe tee at +x, the side windows at ±y.

## What the export gets wrong (12-21 check)

These are gaps between parts that are bolted or clamped together, and overlaps. They come from `check` on the
as-built; the full lists are in `Desktop\CAD\asbuilt\check.md`. The model assumes touching joints regardless, so
they matter for drawings and meshes, not for the network's fit. Each is still to be fixed, in Fusion or here.

- The tree root clears the LN2 vessel's bottom blank by 1.56 mm (they are bolted together).
- The tree's top and bottom plates clear the Xe feedthrough flange by 1.69 mm.
- The cold fingers clear the viewports they surround by 0.13 mm, and the trap's blank by 0.51 mm.
- The two side plates of the tree sit 0.6 mm apart in height.
- The strap clamps on the fingers (ids 127, 162) are loose parts at the top level, a few tenths of a mm off.
- The bottom cold finger runs into the tee's side-port fitting (id 104) by 0.8 cm³.
- Two of the vessel's hanger spacers (118, 119) overlap by 5.6 cm³, and a G10 rod (117) runs 0.4 cm³ into one of them.
- The cold fingers have 7 rigid strap placeholders each. The system model says 14 braids per finger.
- The Xe tube is a solid rod, about 3.6 times the real tube's mass.
- In the trap's own STEP: the post and the upper mount overlap by 85 mm³. The CF gasket sits 0.3 mm into the cube's
  face (127 mm³): a CF joint drawn uncompressed, which is expected.
- Not drawn at all: the heater cartridges, the RTD pills, the washers under the trap's post, wiring and MLI.

## The chamber photos of 12-21

Lucas sent nine photos of the cube in the chamber, and three of the nozzle braids. `asbuilt_photo_views.png` (in the
built folder) draws the as-built from the same viewpoints as photos 2 and 9.

- **Agree:** the trap on the bottom flange, its front (pole clamps) at the front window, the slot along y; face clamps
  on the two side windows only, their ears screwed to the big plate; a top window inside the top plate; the tee's
  1.33" side port with a blank (photo 5); the nozzle braids from the root to the clamp; the cold fingers screwed to
  the tapped cube with no threaded rods, their fronts flush with the cube (drawn since the evening of 12-21).
- **Differ:** face clamps black in one photo (question 7).
- **Not drawn:** an orange cylinder inside the cube (question 8); the RTDs and heater leads taped to the cube (photos 3,
  4, 7), which need Lucas's names before they can be placed (question 4).

## Open questions

1. Answered 12-21 (Lucas): the trap's front faces the front window, its back with the holder the tree.
2. Is face clamp v4 (designed 10-31, Notion "Face clamp v4") installed, or are the cube's face clamps still the v3
   printed ones the export has?
3. How many braids per cold finger, and on the nozzle clamp? The export has 7 per finger and Lucas said 4 on the
   clamp (12-20); the system model says 14 per finger, and that the clamp's were doubled on 6/25/2026.
4. Where are the cartridge heaters and the RTD pills? The thermal model's positions are assumed (REPORT.md question 2).
   Since the screws, this matters more: the model's RTD2 pill (front face, lower −y corner) sits 6.5 mm from a
   tapped hole, and the trap − RTD2 offset moved from 0.64 to 0.50 K with it.
5. Answered 12-21 (Lucas, photos): the nozzle braids run from the underside of the root (the top of the tree) to the
   clamp. Still to confirm: that the clamp end is the lower tapped hole on each side, both lugs of a pair on one screw.
6. Answered 12-21 (Lucas): no threaded rods; the cube is tapped and the plates have through holes (change
   `cube-screwed-plates`). An earlier reading of photo 2 (plates 76-80 mm wide, screws about 24 mm either side of the
   centre) used one scale for every depth; with the perspective taken into account the plates are the export's
   82.55 mm and the screws sit about 28 mm out. Still to confirm: the screws' size and length.
7. Which face clamps are on now: the grey printed ones (photo 1, the v3 the export has) or the black ones (photo 9)?
8. What is the orange, textured cylinder seen through a window in photo 4? Nothing like it is in the CAD.
