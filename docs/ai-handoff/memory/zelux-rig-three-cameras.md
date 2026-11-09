---
name: zelux-rig-three-cameras
description: "The rig has three Zelux CS165MU cameras (serials 32943, 29559, 35969); one shared TLCameraSDK drives all three concurrently with no measurable lock cost"
metadata: 
  node_type: memory
  type: project
  originSessionId: 8a60a7cc-050d-4ec5-b50f-7b6630d4dce7
  modified: 2026-08-03T05:21:47.412Z
---

Measured directly on the rig, 2026-08-03, with all three cameras attached.

**The cameras.** Three Thorlabs Zelux CS165MU, 1440x1080, 10-bit:
`32943`, `29559`, `35969`. The owner wants operator labels for them
(e.g. "trapping beam"), with the **serial as the stable identity**.

**"One Zelux per process" was never an SDK limit** — it was how
`camera_dock/drivers/zelux.py` was written (each `ZeluxCamera.connect()`
built its own `TLCameraSDK()`, which is a per-process singleton). One
shared SDK opens and streams all three simultaneously. `dualcam_fast.py`
in the dock's `reference/` is the proven pattern.

Facts that constrain any rewrite:

- **`discover_available_cameras()` must be called on an SDK instance before
  `open_camera(serial)`** — without it you get error 1004 "Serial number
  not found". It is also safe to call *while* other cameras are streaming.
- **A global SDK lock costs essentially nothing.** Each camera runs the
  same fps alone as with all three streaming (aggregate scales linearly:
  67 fps across three). Do not over-engineer the locking to avoid a
  bottleneck that is not there.
- **Disposing one camera does not disturb the others.**
- Per-camera fps differs because of state persisted **on the cameras**:
  32943 does ~30 fps, 29559 and 35969 cap at ~17.8 fps at 5 ms exposure.
  Not a dock behaviour; worth matching if the experiment needs equal rates.

See [[daq-server-platform]] for the Windows/Linux question and
[[fast-vs-slow-control-architecture]] for where this sits.
