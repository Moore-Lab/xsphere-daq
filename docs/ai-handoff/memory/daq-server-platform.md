---
name: daq-server-platform
description: "xsphere-daq runs on Windows by choice; the Zelux SDK supports Linux but not macOS, and the DAQ is already usable remotely from any machine"
metadata: 
  node_type: memory
  type: project
  originSessionId: 8a60a7cc-050d-4ec5-b50f-7b6630d4dce7
  modified: 2026-08-02T20:26:19.110Z
---

The rig PC runs Windows and that is a deliberate choice as of 2026-08-02, not an
accident. Decided after checking the actual constraints:

- **The Zelux CS165MU works on Linux.** The installed `thorlabs_tsi_sdk` wrapper
  (`tl_camera.py`) branches on `platform.system()` and loads
  `libthorlabs_tsi_camera_sdk.so` on Linux. **macOS hits the `else` and raises** —
  it is explicitly unsupported.
- **Reason to stay on Windows:** the paused drivers in the repo (`basler-acA1440`,
  `ids-ueye`, `hayear`) are all written against Windows DLL loading, and ThorCam's
  GUI is useful for checking the camera outside our own stack. The vendors mostly
  do support Linux — it is our driver code that is Windows-bound.
- **The real risk Windows carries is Windows Update rebooting mid-run** — the rig
  does 10-hour timelapses. Mitigate with active hours / deferred feature updates
  rather than a port.
- **A camera must be physically attached to the machine running the driver**
  (USB3). But the DAQ is a web app served with `--host 0.0.0.0`, so it is already
  usable from any Mac/Linux/tablet on the network with no changes — "use it from
  another machine" and "run the server on another machine" are different questions.
- The likelier worthwhile split is moving **droplab analysis** (scipy/matplotlib,
  CPU-heavy, works on finished recordings) off the acquisition machine — not the
  cameras.

See [[fast-vs-slow-control-architecture]] and [[hayear-camera-support-pending]].
