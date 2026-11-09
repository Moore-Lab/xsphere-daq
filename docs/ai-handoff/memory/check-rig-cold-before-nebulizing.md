---
name: check-rig-cold-before-nebulizing
description: "Before talking about a nebulizer burst, read the live state and reason physically; a warm cube means no liquid xenon at the nebulizer"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 99e4d0ba-860d-4213-abd8-2d50330f96d4
  modified: 2026-10-25T04:16:27.106Z
---

Before proposing, planning or asking the operator to arm a nebulizer burst, read rig_status and judge physically whether a burst can make mist at all. The nebulizer only works with liquid xenon on it. That needs a cold cube: walls near the dew point and P near 1 bar. With walls near 300 K (or P ~200 mbar, dew point ~142 K) there is no liquid, and a burst would only drive the transducer dry. In that case don't ask for an arm. Say the rig isn't cold.

**Why:** on 2026-10-22 the operator pushed back ("Do you really think there is liquid on the nebulizer?"). The session's brief came from a week-old cold state and still framed a burst as possible, though the slow-control data showed walls at 300 K.

**How to apply:** treat any brief's rig numbers as stale until rig_status confirms them. Lead with whether the physics permits the action; arming and limits come second. The opposite mistake matters too. In a cold cube near the dew point, a coldest-wall superheat of +1-2 K does not mean dry, because the RTDs read high. See [[rtd-superheat-not-proof-of-no-liquid]]. Related: [[ai-runs-human-approval]].
