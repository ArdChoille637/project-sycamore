// sycamore-geo.js — parametric wireframe geometry for Project Sycamore
// Pure edge-only line geometry, CAD/CFD-reference style. Units: millimetres.
import * as THREE from 'three';

export const PAL = {
  green:    0x5fc391,
  greenDim: 0x2f7d56,
  amber:    0xd9933f,
  amberDim: 0x8a6428,
  slate:    0x6fb3cf,
  slateDim: 0x35657a,
  steel:    0x9fb2ba,
  uranium:  0xc56b54,
  white:    0xe6efe8,
  grid:     0x223029,
  gridMaj:  0x33473c,
};

// ---- low-level line helpers -------------------------------------------------
function segGeom(pairs) {
  const pos = new Float32Array(pairs.length * 6);
  let i = 0;
  for (const [a, b] of pairs) {
    pos[i++] = a.x; pos[i++] = a.y; pos[i++] = a.z;
    pos[i++] = b.x; pos[i++] = b.y; pos[i++] = b.z;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  return g;
}

export function lineMat(color, opacity = 1, dashed = false) {
  if (dashed) return new THREE.LineDashedMaterial({ color, transparent: opacity < 1, opacity, dashSize: 6, gapSize: 4 });
  return new THREE.LineBasicMaterial({ color, transparent: opacity < 1, opacity });
}

function segMesh(pairs, mat) {
  const ls = new THREE.LineSegments(segGeom(pairs), mat);
  return ls;
}

// grid of Vector3 -> structured wireframe (stringers along span j, ribs along chord k)
function gridSegments(grid, { closedK = true, stringers = true, ribs = true } = {}) {
  const pairs = [];
  const N = grid.length, M = grid[0].length;
  if (stringers) for (let k = 0; k < M; k++) for (let j = 0; j < N - 1; j++) pairs.push([grid[j][k], grid[j + 1][k]]);
  if (ribs) for (let j = 0; j < N; j++) {
    for (let k = 0; k < M - 1; k++) pairs.push([grid[j][k], grid[j][k + 1]]);
    if (closedK) pairs.push([grid[j][M - 1], grid[j][0]]);
  }
  return pairs;
}

// triangulated diagonals (FEA-mesh feel)
function gridDiagonals(grid) {
  const pairs = [];
  const N = grid.length, M = grid[0].length;
  for (let j = 0; j < N - 1; j++)
    for (let k = 0; k < M - 1; k++) pairs.push([grid[j][k], grid[j + 1][k + 1]]);
  return pairs;
}

// ---- airfoil ----------------------------------------------------------------
function yt(x, t) {
  return 5 * t * (0.2969 * Math.sqrt(x) - 0.1260 * x - 0.3516 * x * x + 0.2843 * x * x * x - 0.1015 * x * x * x * x);
}
// closed loop of [chordFrac, thickFrac] points around airfoil
function airfoil(nAf, thick = 0.13) {
  const pts = [];
  const half = Math.max(4, Math.floor(nAf / 2));
  for (let i = 0; i <= half; i++) { const x = i / half; pts.push([x, +yt(x, thick)]); }
  for (let i = half - 1; i >= 1; i--) { const x = i / half; pts.push([x, -yt(x, thick)]); }
  return pts;
}

const UP = new THREE.Vector3(0, 1, 0);
const smooth = (u) => u * u * (3 - 2 * u);

// ---- the samara wing (single blade, morphable) ------------------------------
// morph 0 = active extended fixed-wing, 1 = passive folded samara
export function wingGrid({
  morph = 0, span = 650, rootChord = 150, tipChord = 44, rootX = 60,
  nSpan = 22, nAf = 28, thick = 0.13,
} = {}) {
  const af = airfoil(nAf, thick);
  const M = af.length;
  const sweepMax = 0.95;     // rad, tip sweep when folded
  const coneMax = 0.20;      // rad, blade coning when autorotating
  const washout = 7 * Math.PI / 180;   // root->tip washout
  const aoaPassive = 6 * Math.PI / 180; // extra incidence when folded

  // spine points S(u)
  const S = [];
  for (let j = 0; j <= nSpan; j++) {
    const u = j / nSpan;
    const r = rootX + u * span;
    const phi = sweepMax * morph * Math.pow(u, 1.15);
    const x = rootX + Math.cos(phi) * (u * span);
    const z = Math.sin(phi) * (u * span);
    const y = Math.sin(coneMax * morph * u) * (u * span) * 0.9;
    S.push(new THREE.Vector3(x, y, z));
  }

  const grid = [];
  for (let j = 0; j <= nSpan; j++) {
    const u = j / nSpan;
    // chord with a samara mid-span bulge
    const base = THREE.MathUtils.lerp(rootChord, tipChord, smooth(u));
    const bulge = rootChord * 0.18 * Math.sin(Math.PI * Math.min(u * 1.05, 1)) * (0.4 + 0.6 * morph);
    const c = base + bulge;
    const pitch = washout * (1 - u) + aoaPassive * morph;

    const s = S[j];
    const sNext = S[Math.min(j + 1, nSpan)];
    const sPrev = S[Math.max(j - 1, 0)];
    const T = new THREE.Vector3().subVectors(sNext, sPrev).normalize();
    const C = new THREE.Vector3().crossVectors(UP, T).normalize();
    const U = new THREE.Vector3().crossVectors(T, C).normalize();
    const cp = Math.cos(pitch), sp = Math.sin(pitch);

    const ring = [];
    for (let k = 0; k < M; k++) {
      const [xc, th] = af[k];
      let co = (xc - 0.25) * c;
      let uo = th * c;
      const co2 = co * cp - uo * sp;
      const uo2 = co * sp + uo * cp;
      const p = new THREE.Vector3()
        .copy(s)
        .addScaledVector(C, co2)
        .addScaledVector(U, uo2);
      ring.push(p);
    }
    grid.push(ring);
  }
  return { grid, S, M, tip: S[nSpan].clone(), root: S[0].clone() };
}

// build wing Group from a representation mode
export function buildWing(opts = {}, rep = 'ribs') {
  const { grid, S, tip } = wingGrid(opts);
  const g = new THREE.Group();
  g.name = 'wing';

  const matSkin = lineMat(PAL.green, 0.92);
  const matLE = lineMat(PAL.amber, 0.9);
  const matMesh = lineMat(PAL.greenDim, 0.6);

  if (rep === 'sections') {
    g.add(segMesh(gridSegments(grid, { stringers: false }), matSkin));
    // spine + leading edge stringer for reference
    g.add(segMesh(gridSegments(grid, { ribs: false }).filter((_, i) => i % 1 === 0), matMesh));
  } else if (rep === 'mesh') {
    g.add(segMesh(gridSegments(grid), matMesh));
    g.add(segMesh(gridDiagonals(grid), lineMat(PAL.greenDim, 0.32)));
  } else { // 'ribs'
    g.add(segMesh(gridSegments(grid), matSkin));
  }

  // leading-edge highlight (k=0 stringer)
  const lePairs = [];
  for (let j = 0; j < grid.length - 1; j++) lePairs.push([grid[j][0], grid[j + 1][0]]);
  g.add(segMesh(lePairs, matLE));

  // spine reference line
  const spinePairs = [];
  for (let j = 0; j < S.length - 1; j++) spinePairs.push([S[j], S[j + 1]]);
  const spine = segMesh(spinePairs, lineMat(PAL.slate, 0.4, true));
  spine.computeLineDistances();
  g.add(spine);

  g.userData.tip = tip;
  return g;
}

// ---- cylinder / ring helpers ------------------------------------------------
function ring(r, y, seg, axisY = true) {
  const pts = [];
  for (let i = 0; i < seg; i++) {
    const a = (i / seg) * Math.PI * 2;
    pts.push(new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r));
  }
  return pts;
}
function ringSeg(pts) {
  const pairs = [];
  for (let i = 0; i < pts.length; i++) pairs.push([pts[i], pts[(i + 1) % pts.length]]);
  return pairs;
}
export function cylinderLines(r, h, seg = 24, rings = 3, mat) {
  const pairs = [];
  const ys = [];
  for (let i = 0; i < rings; i++) ys.push(-h / 2 + (h * i) / (rings - 1));
  const ringPts = ys.map((y) => ring(r, y, seg));
  ringPts.forEach((rp) => pairs.push(...ringSeg(rp)));
  for (let i = 0; i < seg; i++) pairs.push([ringPts[0][i], ringPts[rings - 1][i]]);
  return segMesh(pairs, mat);
}
export function torusLines(R, rMinor, segMajor = 28, segMinor = 8, mat) {
  const pairs = [];
  const loops = [];
  for (let i = 0; i < segMajor; i++) {
    const a = (i / segMajor) * Math.PI * 2;
    const cx = Math.cos(a) * R, cz = Math.sin(a) * R;
    const loop = [];
    for (let k = 0; k < segMinor; k++) {
      const b = (k / segMinor) * Math.PI * 2;
      const rr = R + Math.cos(b) * rMinor;
      loop.push(new THREE.Vector3(Math.cos(a) * rr, Math.sin(b) * rMinor, Math.sin(a) * rr));
    }
    loops.push(loop);
    pairs.push(...ringSeg(loop));
  }
  for (let i = 0; i < segMajor; i++) for (let k = 0; k < segMinor; k++)
    pairs.push([loops[i][k], loops[(i + 1) % segMajor][k]]);
  return segMesh(pairs, mat);
}

// ---- decoupled core assembly ------------------------------------------------
export function buildCore({ coreR = 56, coreH = 78, cutaway = false } = {}) {
  const g = new THREE.Group();
  g.name = 'core';
  // outer shell
  g.add(cylinderLines(coreR, coreH, 28, 4, lineMat(PAL.green, 0.85)));
  // inner rotor (decoupled)
  g.add(cylinderLines(coreR * 0.58, coreH * 0.7, 20, 3, lineMat(PAL.amber, 0.8)));
  // ferrofluid bearing rings (top & bottom)
  g.add(torusLines(coreR + 7, 6, 30, 8, lineMat(PAL.slate, 0.75)).translateY(coreH * 0.32));
  g.add(torusLines(coreR + 7, 6, 30, 8, lineMat(PAL.slate, 0.6)).translateY(-coreH * 0.32));
  // laser receiver puck on top
  const rx = cylinderLines(coreR * 0.34, 10, 16, 2, lineMat(PAL.slate, 0.85));
  rx.translateY(coreH / 2 + 6);
  rx.name = 'laser-rx';
  g.add(rx);
  // axis line
  const axis = segMesh([[new THREE.Vector3(0, -coreH, 0), new THREE.Vector3(0, coreH, 0)]], lineMat(PAL.steel, 0.35, true));
  axis.computeLineDistances();
  g.add(axis);

  if (cutaway) {
    // counter-rotation indicator arcs
    g.add(arcArrow(coreR + 24, 0, 1, lineMat(PAL.green, 0.9)));        // wing dir
    g.add(arcArrow(coreR * 0.58 + 8, -coreH * 0.1, -1, lineMat(PAL.amber, 0.9))); // core dir
  }
  return g;
}

function arcArrow(r, y, dir, mat) {
  const pairs = [];
  const a0 = 0.2, a1 = 2.4;
  const N = 24;
  let last = null;
  for (let i = 0; i <= N; i++) {
    const a = a0 + (a1 - a0) * (i / N) * dir + (dir < 0 ? 0.3 : 0);
    const p = new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r);
    if (last) pairs.push([last, p]);
    last = p;
  }
  // arrow head
  const aH = a0 + (a1 - a0) * dir + (dir < 0 ? 0.3 : 0);
  const tip = new THREE.Vector3(Math.cos(aH) * r, y, Math.sin(aH) * r);
  const back = new THREE.Vector3(Math.cos(aH - 0.18 * dir) * (r + 8 * dir), y, Math.sin(aH - 0.18 * dir) * (r + 8 * dir));
  const back2 = new THREE.Vector3(Math.cos(aH - 0.18 * dir) * (r - 8 * dir), y, Math.sin(aH - 0.18 * dir) * (r - 8 * dir));
  pairs.push([tip, back], [tip, back2]);
  return segMesh(pairs, mat);
}

// ---- wingtip propeller (active mode) ----------------------------------------
export function buildProp({ r = 46 } = {}) {
  const g = new THREE.Group();
  g.name = 'prop';
  const mat = lineMat(PAL.amber, 0.85);
  g.add(cylinderLines(8, 16, 10, 2, mat)); // hub
  // 2 blades
  for (let b = 0; b < 2; b++) {
    const sgn = b ? -1 : 1;
    const blade = [
      [new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, 0, sgn * r)],
      [new THREE.Vector3(6, 0, sgn * r * 0.2), new THREE.Vector3(2, 0, sgn * r)],
      [new THREE.Vector3(-6, 0, sgn * r * 0.2), new THREE.Vector3(-2, 0, sgn * r)],
      [new THREE.Vector3(6, 0, sgn * r * 0.2), new THREE.Vector3(-6, 0, sgn * r * 0.2)],
      [new THREE.Vector3(2, 0, sgn * r), new THREE.Vector3(-2, 0, sgn * r)],
    ];
    g.add(segMesh(blade, mat));
  }
  // disk swept circle
  const disk = segMesh(ringSeg(ring(r, 0, 32)), lineMat(PAL.amberDim, 0.35, true));
  disk.computeLineDistances();
  g.add(disk);
  g.rotation.x = Math.PI / 2; // disk faces flow
  return g;
}

// ---- exploded pyroelectric skin stack ---------------------------------------
export function buildSkinStack({ w = 340, d = 220, nx = 10, nz = 7, gap = 60 } = {}) {
  const g = new THREE.Group();
  g.name = 'skin-stack';
  const layers = [
    { label: 'CMC Outer Shield', color: PAL.slate, curve: 1.0 },
    { label: 'Pyroelectric Film', color: PAL.amber, curve: 0.92 },
    { label: 'Electrode Array', color: PAL.green, curve: 0.86 },
    { label: 'Aerogel Buffer', color: PAL.steel, curve: 0.80 },
    { label: 'Inner Airframe', color: PAL.greenDim, curve: 0.72 },
  ];
  const total = (layers.length - 1) * gap;
  layers.forEach((L, li) => {
    const y = total / 2 - li * gap;
    const grid = [];
    for (let i = 0; i <= nx; i++) {
      const row = [];
      const xt = i / nx - 0.5;
      for (let k = 0; k <= nz; k++) {
        const zt = k / nz - 0.5;
        const curveY = -Math.cos(xt * Math.PI) * 26 * L.curve; // gentle shell curvature
        row.push(new THREE.Vector3(xt * w, y + curveY, zt * d));
      }
      grid.push(row);
    }
    const panel = segMesh(gridSegments(grid, { closedK: false }), lineMat(L.color, 0.85));
    panel.userData.label = L.label;
    panel.userData.anchor = grid[nx][Math.floor(nz / 2)].clone();
    g.add(panel);
  });
  // fire-front heat arrows
  for (let i = 0; i < 4; i++) {
    const x = -w / 2 + (w * (i + 0.5)) / 4;
    const a = segMesh([
      [new THREE.Vector3(x, total / 2 + 70, 0), new THREE.Vector3(x, total / 2 + 30, 0)],
      [new THREE.Vector3(x, total / 2 + 30, 0), new THREE.Vector3(x - 5, total / 2 + 42, 0)],
      [new THREE.Vector3(x, total / 2 + 30, 0), new THREE.Vector3(x + 5, total / 2 + 42, 0)],
    ], lineMat(PAL.amber, 0.6));
    g.add(a);
  }
  return g;
}

// ---- induction rails (arcs near core) ---------------------------------------
export function buildRails({ coreR = 56 } = {}) {
  const g = new THREE.Group();
  g.name = 'rails';
  const mat = lineMat(PAL.green, 0.55, true);
  for (const yy of [-12, 12]) {
    const pts = [];
    for (let i = 0; i <= 30; i++) {
      const a = Math.PI * 0.15 + (Math.PI * 0.7) * (i / 30);
      pts.push(new THREE.Vector3(Math.cos(a) * (coreR + 14), yy, Math.sin(a) * (coreR + 14)));
    }
    const pairs = [];
    for (let i = 0; i < pts.length - 1; i++) pairs.push([pts[i], pts[i + 1]]);
    const ls = segMesh(pairs, mat); ls.computeLineDistances(); g.add(ls);
  }
  return g;
}
