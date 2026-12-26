// A small WebGL viewer for the cryostat's CAD (cad/mesh.json + mesh.bin, made by
// xsphere_daq/thermal/cadmesh.py). No library: one shader with a headlight, an orbit camera
// (z up), colour per vertex from the thermal model's node temperatures, picking by part, and
// see-through groups so the trap shows inside the cube.
"use strict";

function createViewer(canvas, meta, buf, opts = {}) {
  const gl = canvas.getContext("webgl", { antialias: true, alpha: false, preserveDrawingBuffer: false });
  if (!gl) throw new Error("this browser has no WebGL");
  const q = meta.quant;
  // ------------------------------------------------------------------ shaders
  const VS = `
    attribute vec3 aPos; attribute vec4 aNrm; attribute vec3 aCol;
    uniform mat4 uMVP; varying vec3 vN; varying vec3 vC; varying vec3 vP;
    void main() { vN = aNrm.xyz; vC = aCol; vP = aPos; gl_Position = uMVP * vec4(aPos, 1.0); }`;
  const FS = `
    precision mediump float;
    varying vec3 vN; varying vec3 vC; varying vec3 vP;
    uniform vec3 uEye; uniform float uAlpha; uniform vec4 uTint;
    void main() {
      vec3 n = normalize(vN);
      vec3 v = normalize(uEye - vP);
      if (dot(n, v) < 0.0) n = -n;
      float d = 0.30 + 0.62 * max(dot(n, v), 0.0) + 0.12 * max(dot(n, normalize(vec3(0.3, -0.4, 1.0))), 0.0);
      vec3 h = normalize(v + normalize(vec3(0.2, 0.2, 1.0)));
      float s = 0.10 * pow(max(dot(n, h), 0.0), 24.0);
      vec3 c = mix(vC, uTint.rgb, uTint.a) * d + s;
      gl_FragColor = vec4(c, uAlpha);
    }`;
  const PFS = `precision mediump float; uniform vec3 uId; void main() { gl_FragColor = vec4(uId, 1.0); }`;
  function prog(vs, fs) {
    const p = gl.createProgram();
    for (const [t, src] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
      const s = gl.createShader(t);
      gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
      gl.attachShader(p, s);
    }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
    return p;
  }
  const P = prog(VS, FS), PP = prog(VS, PFS);
  const loc = {
    aPos: gl.getAttribLocation(P, "aPos"), aNrm: gl.getAttribLocation(P, "aNrm"), aCol: gl.getAttribLocation(P, "aCol"),
    uMVP: gl.getUniformLocation(P, "uMVP"), uEye: gl.getUniformLocation(P, "uEye"),
    uAlpha: gl.getUniformLocation(P, "uAlpha"), uTint: gl.getUniformLocation(P, "uTint"),
    pPos: gl.getAttribLocation(PP, "aPos"), pMVP: gl.getUniformLocation(PP, "uMVP"), pId: gl.getUniformLocation(PP, "uId"),
  };

  // ------------------------------------------------------------------ the parts
  const parts = meta.parts.map((m, i) => {
    const nv = m.nv;
    const qp = new Int16Array(buf, m.pos, nv * 3);
    const pos = new Float32Array(nv * 3);
    for (let k = 0; k < nv; k++) for (let c = 0; c < 3; c++) pos[3 * k + c] = q.lo[c] + (qp[3 * k + c] + 32767) * q.scale[c];
    const nrm = new Int8Array(buf, m.nrm, nv * 4);
    const idx = new Uint16Array(buf, m.idx, m.nt * 3);
    const w = m.w != null ? new Uint8Array(buf, m.w, nv * m.nodes.length) : null;
    const b = (data, target = gl.ARRAY_BUFFER, usage = gl.STATIC_DRAW) => {
      const o = gl.createBuffer(); gl.bindBuffer(target, o); gl.bufferData(target, data, usage); return o;
    };
    const part = {
      i, meta: m, nv, pos, w, group: m.group, visible: true,
      bPos: b(pos), bNrm: b(nrm), bIdx: b(idx, gl.ELEMENT_ARRAY_BUFFER), n: m.nt * 3,
      col: w ? new Float32Array(nv * 3) : null, flat: [0.5, 0.5, 0.5], temps: null,
    };
    if (w) part.bCol = b(part.col, gl.ARRAY_BUFFER, gl.DYNAMIC_DRAW);
    return part;
  });
  const byId = {};
  parts.forEach(p => { byId[p.meta.id] = p; });
  let lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
  for (const p of parts) for (let c = 0; c < 3; c++) { lo[c] = Math.min(lo[c], p.meta.bbox[0][c]); hi[c] = Math.max(hi[c], p.meta.bbox[1][c]); }

  // ------------------------------------------------------------------ camera
  const cam = { target: [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2], dist: 900, yaw: -0.9, pitch: 0.35, fov: 35 * Math.PI / 180 };
  const VIEWS = {
    fit: () => { cam.target = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2]; cam.dist = fitDist(lo, hi); },
    cube: () => { cam.target = meta.cube_center.slice(); cam.dist = 330; },
    // the cube, the cold fingers, the tree and the nozzle clamp, from above the +y side
    cold: () => { cam.target = [-25, -12, 432]; cam.dist = 600; cam.yaw = 1.95; cam.pitch = 0.32; },
  };
  function fitDist(a, b) {
    const r = 0.5 * Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
    return r / Math.sin(cam.fov / 2) * 0.95;
  }
  function eye() {
    const cp = Math.cos(cam.pitch);
    return [cam.target[0] + cam.dist * cp * Math.cos(cam.yaw), cam.target[1] + cam.dist * cp * Math.sin(cam.yaw), cam.target[2] + cam.dist * Math.sin(cam.pitch)];
  }
  function mats() {
    const w = canvas.width, h = canvas.height, e = eye(), t = cam.target;
    const f = norm(sub(t, e)), s = norm(cross(f, [0, 0, 1])), u = cross(s, f);
    const V = [s[0], u[0], -f[0], 0, s[1], u[1], -f[1], 0, s[2], u[2], -f[2], 0, -dot(s, e), -dot(u, e), dot(f, e), 1];
    const near = Math.max(1, cam.dist / 50), far = cam.dist * 6 + 3000, a = 1 / Math.tan(cam.fov / 2);
    const Pm = [a * h / w, 0, 0, 0, 0, a, 0, 0, 0, 0, (far + near) / (near - far), -1, 0, 0, 2 * far * near / (near - far), 0];
    return { MVP: mul(Pm, V), eye: e };
  }
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
  const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
  const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  const norm = a => { const l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
  function mul(A, B) {             // column-major 4x4: A * B
    const o = new Array(16);
    for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) {
      let s = 0; for (let k = 0; k < 4; k++) s += A[k * 4 + r] * B[c * 4 + k]; o[c * 4 + r] = s;
    }
    return o;
  }

  // ------------------------------------------------------------------ drawing
  let xray = new Set(opts.xray || ["cube", "viewports"]);
  let selected = null, hovered = null, M = null, frame = 0;
  function resize() {
    const r = canvas.getBoundingClientRect(), d = window.devicePixelRatio || 1;
    const w = Math.max(1, Math.round(r.width * d)), h = Math.max(1, Math.round(r.height * d));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; pick.size = null; }
  }
  function bindPart(p, program) {
    const lp = program === P ? loc.aPos : loc.pPos;
    gl.bindBuffer(gl.ARRAY_BUFFER, p.bPos);
    gl.enableVertexAttribArray(lp);
    gl.vertexAttribPointer(lp, 3, gl.FLOAT, false, 0, 0);
    if (program === P) {
      gl.bindBuffer(gl.ARRAY_BUFFER, p.bNrm);
      gl.enableVertexAttribArray(loc.aNrm);
      gl.vertexAttribPointer(loc.aNrm, 4, gl.BYTE, true, 0, 0);
      if (p.col) {
        gl.bindBuffer(gl.ARRAY_BUFFER, p.bCol);
        gl.enableVertexAttribArray(loc.aCol);
        gl.vertexAttribPointer(loc.aCol, 3, gl.FLOAT, false, 0, 0);
      } else {
        gl.disableVertexAttribArray(loc.aCol);
        gl.vertexAttrib3f(loc.aCol, p.flat[0], p.flat[1], p.flat[2]);
      }
    }
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, p.bIdx);
  }
  function render() {
    frame = 0;
    resize();
    M = mats();
    gl.viewport(0, 0, canvas.width, canvas.height);
    gl.clearColor(0.06, 0.06, 0.065, 1);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.useProgram(P);
    gl.uniformMatrix4fv(loc.uMVP, false, new Float32Array(M.MVP));
    gl.uniform3fv(loc.uEye, M.eye);
    const pass = (seeThrough) => {
      for (const p of parts) {
        if (!p.visible || xray.has(p.group) !== seeThrough) continue;
        bindPart(p, P);
        const tint = p === selected ? [1, 1, 1, 0.35] : p === hovered ? [1, 1, 1, 0.18] : [0, 0, 0, 0];
        gl.uniform4fv(loc.uTint, tint);
        gl.uniform1f(loc.uAlpha, seeThrough ? (p === selected ? 0.5 : 0.2) : 1.0);
        gl.drawElements(gl.TRIANGLES, p.n, gl.UNSIGNED_SHORT, 0);
      }
    };
    gl.disable(gl.BLEND);
    gl.depthMask(true);
    pass(false);
    gl.enable(gl.BLEND);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    gl.depthMask(false);
    pass(true);
    gl.depthMask(true);
    gl.disable(gl.BLEND);
    if (opts.onRender) opts.onRender();
  }
  function redraw() { if (!frame) frame = requestAnimationFrame(render); }

  // ------------------------------------------------------------------ picking
  const pick = { fb: null, tex: null, rb: null, size: null };
  function pickAt(cx, cy) {
    resize();
    const w = canvas.width, h = canvas.height;
    if (!pick.fb || pick.size !== w + "x" + h) {
      if (pick.fb) { gl.deleteFramebuffer(pick.fb); gl.deleteTexture(pick.tex); gl.deleteRenderbuffer(pick.rb); }
      pick.fb = gl.createFramebuffer();
      pick.tex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, pick.tex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
      pick.rb = gl.createRenderbuffer();
      gl.bindRenderbuffer(gl.RENDERBUFFER, pick.rb);
      gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT16, w, h);
      gl.bindFramebuffer(gl.FRAMEBUFFER, pick.fb);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, pick.tex, 0);
      gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, pick.rb);
      pick.size = w + "x" + h;
    }
    gl.bindFramebuffer(gl.FRAMEBUFFER, pick.fb);
    gl.viewport(0, 0, w, h);
    gl.clearColor(0, 0, 0, 1);
    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.enable(gl.DEPTH_TEST);
    gl.disable(gl.BLEND);
    gl.useProgram(PP);
    gl.uniformMatrix4fv(loc.pMVP, false, new Float32Array((M || mats()).MVP));
    // only the position is read here: every other array off, whatever program left it on
    const nAttr = gl.getParameter(gl.MAX_VERTEX_ATTRIBS);
    for (let a = 0; a < Math.min(nAttr, 8); a++) if (a !== loc.pPos) gl.disableVertexAttribArray(a);
    // see-through parts pick only where nothing solid is in front: draw them first, solid last
    const order = parts.filter(p => p.visible).sort((a, b) => (xray.has(b.group) ? 1 : 0) - (xray.has(a.group) ? 1 : 0));
    for (const p of order) {
      const id = p.i + 1;
      gl.uniform3f(loc.pId, (id & 255) / 255, ((id >> 8) & 255) / 255, 0);
      bindPart(p, PP);
      gl.drawElements(gl.TRIANGLES, p.n, gl.UNSIGNED_SHORT, 0);
    }
    const r = canvas.getBoundingClientRect(), d = canvas.width / r.width;
    const px = new Uint8Array(4);
    gl.readPixels(Math.round(cx * d), Math.round(h - cy * d), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    const id = px[0] + (px[1] << 8);
    return id ? parts[id - 1] : null;
  }

  // ------------------------------------------------------------------ colours
  // colorFn(T) -> [r, g, b] in 0..1; temps: {node: K}
  function setTemps(temps, colorFn, missing = [0.32, 0.32, 0.32]) {
    for (const p of parts) {
      const nodes = p.meta.nodes;
      const Ts = nodes.map(n => temps[n]);
      p.temps = Ts;
      if (!p.col) {
        p.flat = Ts[0] == null ? missing : colorFn(Ts[0]);
        continue;
      }
      const k = nodes.length, w = p.w, col = p.col;
      const cache = new Map();
      for (let v = 0; v < p.nv; v++) {
        let T = 0, ws = 0;
        for (let j = 0; j < k; j++) {
          const wj = w[v * k + j];
          if (wj && Ts[j] != null) { T += wj * Ts[j]; ws += wj; }
        }
        let c;
        if (!ws) c = missing;
        else {
          const key = Math.round(T / ws * 50);          // 0.02 K bins: few colour calls
          c = cache.get(key);
          if (!c) { c = colorFn(key / 50); cache.set(key, c); }
        }
        col[3 * v] = c[0]; col[3 * v + 1] = c[1]; col[3 * v + 2] = c[2];
      }
      gl.bindBuffer(gl.ARRAY_BUFFER, p.bCol);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, col);
    }
    redraw();
  }

  // ------------------------------------------------------------------ mouse
  let drag = null, lastPick = 0;
  canvas.addEventListener("contextmenu", e => e.preventDefault());
  canvas.addEventListener("mousedown", e => {
    drag = { x: e.clientX, y: e.clientY, b: e.button, shift: e.shiftKey, moved: false };
  });
  window.addEventListener("mouseup", e => {
    if (drag && !drag.moved && drag.b === 0) {
      const r = canvas.getBoundingClientRect();
      const p = pickAt(e.clientX - r.left, e.clientY - r.top);
      selected = p;
      redraw();
      if (opts.onPick) opts.onPick(p, e);
    }
    drag = null;
  });
  window.addEventListener("mousemove", e => {
    if (drag) {
      const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      if (Math.abs(dx) + Math.abs(dy) > 2) drag.moved = true;
      drag.x = e.clientX; drag.y = e.clientY;
      if (drag.b === 2 || drag.b === 1 || drag.shift) {
        const e2 = eye(), f = norm(sub(cam.target, e2)), s = norm(cross(f, [0, 0, 1])), u = cross(s, f);
        const k = cam.dist * Math.tan(cam.fov / 2) * 2 / canvas.getBoundingClientRect().height;
        for (let c = 0; c < 3; c++) cam.target[c] += (-dx * s[c] + dy * u[c]) * k;
      } else {
        cam.yaw -= dx * 0.008;
        cam.pitch = Math.max(-1.5, Math.min(1.5, cam.pitch + dy * 0.008));
      }
      redraw();
      return;
    }
    if (e.target !== canvas) { if (hovered) { hovered = null; redraw(); if (opts.onHover) opts.onHover(null, e); } return; }
    const now = performance.now();
    if (now - lastPick < 60) return;
    lastPick = now;
    const r = canvas.getBoundingClientRect();
    const p = pickAt(e.clientX - r.left, e.clientY - r.top);
    if (p !== hovered) { hovered = p; redraw(); }
    if (opts.onHover) opts.onHover(p, e);
  });
  canvas.addEventListener("wheel", e => {
    e.preventDefault();
    cam.dist = Math.max(30, Math.min(5000, cam.dist * Math.exp(e.deltaY * 0.0012)));
    redraw();
  }, { passive: false });
  canvas.addEventListener("dblclick", () => { VIEWS.fit(); redraw(); });
  canvas.addEventListener("mouseleave", () => { if (hovered) { hovered = null; redraw(); } if (opts.onHover) opts.onHover(null); });
  new ResizeObserver(() => redraw()).observe(canvas);

  VIEWS[opts.view || "cold"]();
  redraw();
  return {
    parts, byId, redraw, setTemps,
    project(pt) {
      const m = M || mats();
      const A = m.MVP, x = pt[0], y = pt[1], z = pt[2];
      const cx = A[0] * x + A[4] * y + A[8] * z + A[12], cy = A[1] * x + A[5] * y + A[9] * z + A[13];
      const cw = A[3] * x + A[7] * y + A[11] * z + A[15];
      if (cw <= 0) return null;
      const r = canvas.getBoundingClientRect();
      return [(cx / cw * 0.5 + 0.5) * r.width, (1 - (cy / cw * 0.5 + 0.5)) * r.height];
    },
    setGroupVisible(g, on) { for (const p of parts) if (p.group === g) p.visible = on; redraw(); },
    setXray(groups) { xray = new Set(groups); redraw(); },
    view(name) { (VIEWS[name] || VIEWS.fit)(); redraw(); },
    orbit(yaw, pitch) { cam.yaw = yaw; cam.pitch = pitch; redraw(); },
    select(p) { selected = p; redraw(); },
    get selected() { return selected; },
  };
}
