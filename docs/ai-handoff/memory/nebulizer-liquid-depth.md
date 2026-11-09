---
name: nebulizer-liquid-depth
description: "What a nebulizer burst says about the liquid depth - submerged gives drum modes and no mist, a thin layer gives mist, none gives nothing"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-10-25T20:58:19.236Z
---

The operator (2026-10-25): if the nebulizer is completely covered by liquid xenon, turning it on only shakes the liquid in drum modes. The camera sees surface flicker over the disc during the pulse and no mist. The nebulizer makes mist with a thin layer, and even with a trace barely visible at the bottom: a little liquid held at the edges by surface tension, not a puddle covering the window, is enough.

**Why:** at 16:54 a 1 s burst showed flicker over the central disc and no mist, and the AI wrongly read that as "the layer is too thin to make mist". It meant the opposite: too much liquid.

**How to apply:**
- Drum modes with no mist = deep puddle covering the nebulizer.
- Mist = a thin layer or just a trace at the edges (last night's puddle). A pulse is therefore a sensitive test for small amounts of liquid, more sensitive than the camera's "clear window".
- Nothing = no liquid on it (or frozen).
- Use a short pulse to tell a deep puddle from a thin one and from solid. The central ringed disc seen top-down is where the liquid sits over the nebulizer.

Related: [[check-rig-cold-before-nebulizing]], [[ai-runs-human-approval]], [[read-pressure-for-where-xenon-is]].
