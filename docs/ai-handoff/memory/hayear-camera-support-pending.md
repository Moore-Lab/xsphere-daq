---
name: hayear-camera-support-pending
description: The connected Hayear (HY-1136) is a UVC webcam-class color camera, NOT a ToupCam-SDK device — drive via OpenCV, not hycam
metadata:
  type: project
---

**Correction (2026-06-12, camera now connected):** the connected Hayear is model
**HY-1136**, and it is a **UVC webcam-class color camera**, NOT a ToupCam-SDK scientific
camera. Determined empirically:

- The `hycam`/ToupCam SDK **enumerates 0 devices**. The native DLL is real and 64-bit at
  `C:\Program Files\HAYEAR\HAYEAR\x64\hycam.dll` (export prefix `Toupcam_`), loads fine,
  but finds no SDK camera → HY-1136 is not an SDK device.
- It **streams via OpenCV** `cv2.VideoCapture(0, cv2.CAP_DSHOW)` (the only DirectShow
  device, name "HY-1136"). **1080p color** (BGR uint8); modes 640×480 / 1280×720 /
  1920×1080.
- **No manual exposure / gain / frame-rate control** via UVC (DSHOW and MSMF both refuse
  — `set` returns False, props read -1). Auto-everything.

**Implication:** drive it with a UVC/OpenCV driver, not the hycam SDK. The earlier
hycam-SDK scaffold under `xsphere-camera-dock/hayear/` (untracked) is the wrong approach
and should be replaced with a UVC `cv2.VideoCapture` driver.

**Open design questions (awaiting user):** (1) is HY-1136 actually the intended camera,
or is there a separate scientific Hayear? (2) it has no exposure/gain/ROI controls and is
**color** — the dock pipeline is currently mono + assumes exposure control, so a UVC
driver means adding a `has_exposure`-style capability gate and deciding grayscale-vs-color
support. Stream / snapshot / record all work today.

See [[fast-vs-slow-control-architecture]] and [[session-log-convention]].
