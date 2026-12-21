// A QPD as a picture: where the beam sits on the quadrant diode and how much
// light it has. Shared by the Tip-tilt tab and the dashboard's two QPD cards
// (the IR pickoff on the tip-tilt card, the imaging beam on its own).
//
// trace: K-Cube points [t (unix s), sum, x_diff, y_diff], oldest first, as
// /kcube and /tiptilt/api/qpd serve them (5 Hz). Position is x_diff/sum and
// y_diff/sum: dimensionless, about +/-1 across the diode, independent of power.
// The square zooms to fit the trail (or opts.span); the bar on the right is the
// sum, scaled to the largest seen in the trail.
//
// opts.color is the beam's colour (marker, trail and sum bar) and opts.tag its
// name in the corner, so two QPDs side by side cannot be confused: the IR
// pickoff draws red ("IR"), the imaging beam green ("imaging"). A beam off the
// plotted square is pinned to its edge as a hollow ring of the same colour.
(function () {
  const COLORS = { ir: "#ff5c5c", imaging: "#3fd36b" };

  function rgba(hex, a) {
    const h = hex.replace("#", "");
    const n = h.length === 3 ? h.split("").map(c => c + c).join("") : h;
    const v = parseInt(n, 16);
    return `rgba(${(v >> 16) & 255}, ${(v >> 8) & 255}, ${v & 255}, ${a})`;
  }

  function draw(canvas, trace, opts) {
    opts = opts || {};
    const trailS = opts.trailS || 20, minSum = opts.minSum != null ? opts.minSum : 0.02;
    const dpr = window.devicePixelRatio || 1;
    const W = canvas.clientWidth || 240, H = canvas.clientHeight || 200;
    if (canvas.width !== Math.round(W * dpr) || canvas.height !== Math.round(H * dpr)) {
      canvas.width = Math.round(W * dpr);
      canvas.height = Math.round(H * dpr);
    }
    const g = canvas.getContext("2d");
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, W, H);
    const fg = opts.fg || "#ddd", dim = opts.dim || "#555", grid = opts.grid || "#2a2a2a";
    const color = opts.color || "#66ccff";
    g.font = "11px system-ui, sans-serif";

    const bar = 34, pad = 6, txt = 16;
    const side = Math.max(40, Math.min(W - bar - 2 * pad, H - txt - 2 * pad));
    const x0 = pad, y0 = pad, cx = x0 + side / 2, cy = y0 + side / 2;

    const pts = (trace || []).filter(p => p && p.length >= 4);
    const tEnd = pts.length ? pts[pts.length - 1][0] : 0;
    const trail = pts.filter(p => p[0] >= tEnd - trailS);
    const lit = trail.filter(p => p[1] > minSum);
    const pos = p => [p[2] / p[1], p[3] / p[1]];

    // Zoom: the trail's extent (and the origin) with room, from 0.02 up to 1.
    let span = opts.span;
    if (!span) {
      let m = 0.02;
      for (const p of lit) { const [x, y] = pos(p); m = Math.max(m, Math.abs(x), Math.abs(y)); }
      span = Math.min(1.2, m * 1.25);
      const steps = [0.02, 0.05, 0.1, 0.2, 0.5, 1, 1.2];
      span = steps.find(s => s >= span) || 1.2;
    }
    const k = side / 2 / span;

    // Frame, quadrant lines and rings at half and full span.
    g.strokeStyle = grid; g.lineWidth = 1;
    g.strokeRect(x0 + 0.5, y0 + 0.5, side - 1, side - 1);
    g.beginPath();
    g.moveTo(cx, y0); g.lineTo(cx, y0 + side);
    g.moveTo(x0, cy); g.lineTo(x0 + side, cy);
    g.stroke();
    g.strokeStyle = "#333";
    for (const r of [0.5, 1]) { g.beginPath(); g.arc(cx, cy, r * side / 2, 0, 2 * Math.PI); g.stroke(); }
    g.fillStyle = dim;
    g.fillText(`±${span}`, x0 + 3, y0 + 12);
    if (opts.tag) {
      g.fillStyle = color;
      g.textAlign = "right";
      g.fillText(opts.tag, x0 + side - 4, y0 + 12);
      g.textAlign = "left";
    }

    const plotXY = p => { const [x, y] = pos(p); return [cx + x * k, cy - y * k]; };
    // The trail, fading with age.
    for (let i = 1; i < lit.length; i++) {
      const a = lit[i - 1], b = lit[i];
      if (b[0] - a[0] > 2) continue;                 // a gap: do not bridge it
      const age = (tEnd - b[0]) / trailS;
      g.strokeStyle = rgba(color, Math.max(0.08, 0.9 * (1 - age)));
      g.lineWidth = 1.5;
      const [ax, ay] = plotXY(a), [bx, by] = plotXY(b);
      g.beginPath(); g.moveTo(ax, ay); g.lineTo(bx, by); g.stroke();
    }
    const last = pts.length ? pts[pts.length - 1] : null;
    const beam = last && last[1] > minSum;
    if (beam) {
      let [px, py] = plotXY(last);
      const out = px < x0 || px > x0 + side || py < y0 || py > y0 + side;
      px = Math.max(x0 + 3, Math.min(x0 + side - 3, px));
      py = Math.max(y0 + 3, Math.min(y0 + side - 3, py));
      g.beginPath(); g.arc(px, py, 5, 0, 2 * Math.PI);
      if (out) {                       // off the square: a hollow ring at its edge
        g.strokeStyle = color; g.lineWidth = 2; g.stroke();
      } else {
        g.fillStyle = color; g.fill();
        g.strokeStyle = "#fff"; g.lineWidth = 1; g.stroke();
      }
    }

    // Sum bar.
    const bx = x0 + side + 10, bw = 14, by = y0, bh = side;
    let smax = 0;
    for (const p of trail) smax = Math.max(smax, p[1]);
    smax = Math.max(smax * 1.15, opts.sumFloor || 0.1);
    g.strokeStyle = grid; g.strokeRect(bx + 0.5, by + 0.5, bw, bh);
    if (last) {
      const f = Math.max(0, Math.min(1, last[1] / smax));
      g.fillStyle = beam ? rgba(color, 0.8) : "#666";
      g.fillRect(bx + 1, by + bh - f * bh, bw - 1, f * bh);
    }
    g.fillStyle = dim;
    g.fillText("sum", bx - 2, by + bh + 12);

    // Readout under the square.
    g.fillStyle = beam ? fg : "#c77";
    let line = "no reading";
    if (last) {
      line = beam ? (() => { const [x, y] = pos(last);
        return `x ${x >= 0 ? "+" : ""}${x.toFixed(3)}  y ${y >= 0 ? "+" : ""}${y.toFixed(3)}  sum ${last[1].toFixed(3)} V`; })()
        : `no beam (sum ${last[1].toFixed(3)} V)`;
    }
    g.fillText(line, x0, y0 + side + 13);
    return { span, beam, last };
  }

  window.drawQpd = draw;
  window.QPD_COLORS = COLORS;
})();
