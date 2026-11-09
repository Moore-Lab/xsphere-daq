---
name: observe-live-glance-and-decide
description: "Watch an experiment the way the operator does: glance every few seconds, decide, stop when the event is over; snapshot every ~20 s on long runs; short, deliberate videos"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 2d3b610c-7345-4182-9225-14fb7b398854
  modified: 2026-10-25T06:47:48.081Z
---

On 2026-10-25 I timed a trapped droplet with a fixed 60 s capture. It evaporated 17.5 s after off, and I only looked once the minute was over. The operator: "What if the recording you set up was 1 h? It would have taken you 1 h to realize that the droplet evaporated in the first few seconds. If I was doing the experiment, I would have looked, saw that it was gone, then prepared the new experiment."

**Why:** at the bench, attention follows the event. A fixed-length capture read only afterwards wastes rig time (the liquid and LN2 windows are short) and misses the moment to act.

**How to apply:**
- **Glance every few seconds** while something is happening, decide whether it needs more attention or less, and end the capture as soon as the event is over.
- Treat any capture length as a maximum, not a commitment.
- **On runs of minutes or more**, take short snapshot bursts of every camera about every 20 s, enough to monitor, rather than one continuous recording read at the end.
- **Be deliberate with videos.** Record only what is worth keeping, and end the video and start a new one every few minutes.
- Before any capture longer than about 15 s, ask whether short chained looks would answer the question sooner.
- **Sample faster as a predicted event nears.** On 2026-10-25 I predicted the melt for 02:40-02:45, then let a threshold wake me only at its end (02:44), and missed watching it. The operator: "You should be looking more frequently when you think something is about to happen, and if you see it happening watch more closely, take a video." Estimate time-to-event from the trend. Within about 10 min, look at least every minute and speed up the camera snapshots. Within a few minutes, or once you see it start, record video in short chunks and keep looking until it is over. A wake-on-threshold alone is not watching.

Related: [[ai-runs-human-approval]], [[rtd-superheat-not-proof-of-no-liquid]].
