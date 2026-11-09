"""The boiling check (xsphere_daq/boiling.py) on synthetic frames: a still
scene is not boiling, flicker at one site is, overlays and jitter are not."""
import cv2
import numpy as np

from xsphere_daq import boiling


def _scene(seed=0, h=304, w=480):
    rng = np.random.default_rng(seed)
    f = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), 3)
    return 60 + f / f.std() * 25


def _frames(n=4, bubbles=False, shift_px=0.0, seed=1):
    base = _scene()
    rng = np.random.default_rng(seed)
    out = []
    for k in range(n):
        img = base.copy()
        if shift_px:
            m = np.float32([[1, 0, shift_px * k], [0, 1, 0]])
            img = cv2.warpAffine(img, m, (img.shape[1], img.shape[0]),
                                 borderMode=cv2.BORDER_REFLECT)
        if bubbles:                      # a boiling site: fresh bright blobs each frame
            for _ in range(15):
                x, y = rng.integers(140, 200), rng.integers(150, 200)
                cv2.circle(img, (int(x), int(y)), 2, float(img[y, x] + 60), -1)
        img = img + rng.normal(0, 1.2, img.shape)
        out.append(np.clip(img, 0, 255).astype(np.uint8))
    return out


def test_a_still_scene_is_not_boiling():
    m = boiling.quick_metrics(_frames())
    assert m["verdict"] == "not boiling" and m["mean_events"] < boiling.POSSIBLE_AT, m["events_per_pair"]


def test_flicker_at_one_site_is_boiling_and_recurs():
    m = boiling.quick_metrics(_frames(bubbles=True))
    assert m["verdict"] == "boiling" and m["mean_events"] >= boiling.BOILING_AT, m["events_per_pair"]
    assert m["recurring"] > 0
    xs = [p[0] for p in m["recurring_points"]]
    assert min(xs) >= 130 and max(xs) <= 210                # where the bubbles were


def test_a_changing_coloured_timestamp_is_ignored():
    frames, bgrs = [], []
    for k, img in enumerate(_frames()):
        bgr = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        cv2.putText(bgr, f"02:54:{10 + 7 * k:02d}.{k}", (280, 296), cv2.FONT_HERSHEY_SIMPLEX,
                    0.5, (0, 255, 0), 1, cv2.LINE_AA)
        cv2.putText(bgr, f"label {k}", (200, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                    (80, 220, 255), 1, cv2.LINE_AA)
        bgrs.append(bgr)
        frames.append(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY))
    mask = None
    for bgr in bgrs:
        m = boiling.overlay_mask(bgr)
        mask = m if mask is None else mask | m
    unmasked = boiling.quick_metrics(frames)
    masked = boiling.quick_metrics(frames, mask)
    assert unmasked["mean_events"] > masked["mean_events"]           # the text would count
    assert masked["verdict"] == "not boiling", masked["events_per_pair"]


def test_slight_jitter_is_not_boiling():
    m = boiling.quick_metrics(_frames(shift_px=0.3))
    assert m["verdict"] != "boiling", m["events_per_pair"]


def test_any_frame_width_is_brought_to_the_calibrated_one():
    big = [cv2.resize(f, (960, 608)) for f in _frames(bubbles=True)]
    m = boiling.quick_metrics(big)
    assert m["median"].shape[1] == boiling.WIDTH and m["verdict"] == "boiling"
