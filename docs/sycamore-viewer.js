// sycamore-viewer.js — Three.js scene + interaction for Project Sycamore wireframes
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js';
import {
  PAL, buildWing, buildCore, buildProp, buildSkinStack, buildRails, lineMat,
} from './sycamore-geo.js';

const SCALE = 0.01; // mm -> scene units

export function createViewer(canvas, labelLayer) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));

  const labelRenderer = new CSS2DRenderer({ element: labelLayer });
  labelRenderer.domElement.style.position = 'absolute';
  labelRenderer.domElement.style.top = '0';
  labelRenderer.domElement.style.pointerEvents = 'none';

  const scene = new THREE.Scene();

  // cameras
  const persp = new THREE.PerspectiveCamera(38, 1, 0.1, 1000);
  persp.position.set(7, 5, 9);
  const ortho = new THREE.OrthographicCamera(-1, 1, 1, -1, -500, 1000);
  ortho.position.set(7, 5, 9);
  let camera = persp;

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.target.set(0, 0, 0);

  // ---- reference scaffold (grid, axes, bounds) ----
  const scaffold = new THREE.Group();
  scene.add(scaffold);

  const grid = new THREE.GridHelper(16, 32, PAL.gridMaj, PAL.grid);
  grid.position.y = -3;
  scaffold.add(grid);

  // axis triad
  const axes = new THREE.Group();
  const axisData = [
    [new THREE.Vector3(2.2, 0, 0), 0xc56b54, 'X'],
    [new THREE.Vector3(0, 2.2, 0), PAL.green, 'Y'],
    [new THREE.Vector3(0, 0, 2.2), PAL.slate, 'Z'],
  ];
  for (const [v, c, name] of axisData) {
    const geo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(0, -3, 0), v.clone().setY(-3)]);
    axes.add(new THREE.Line(geo, lineMat(c, 0.5)));
    const d = document.createElement('div');
    d.className = 'axis-tag';
    d.textContent = name;
    d.style.color = '#' + c.toString(16).padStart(6, '0');
    const o = new CSS2DObject(d);
    o.position.copy(v.clone().setY(-3));
    axes.add(o);
  }
  scaffold.add(axes);

  // ---- model groups ----
  const root = new THREE.Group();         // scaled assembly
  root.scale.setScalar(SCALE);
  scene.add(root);

  const wingGroup = new THREE.Group();    // spins +
  const coreGroup = new THREE.Group();    // spins - (counter-rotation)
  const stackGroup = new THREE.Group();
  root.add(wingGroup, coreGroup, stackGroup);

  // dimension labels container
  const dimGroup = new THREE.Group();
  root.add(dimGroup);

  // ---- state ----
  const state = {
    config: 'active',
    morph: 0,
    rep: 'ribs',
    rpm: 0,
    counterRot: true,
    coreRatio: 1.6,
    descend: false,
    descentRate: 1.8, // m/s
    showDims: true,
    showScaffold: true,
    spinPhase: 0,
  };

  let wingMesh = null, propMesh = null, coreMesh = null, railsMesh = null, stackMesh = null;
  const streamlines = makeStreamlines();
  root.add(streamlines);

  function clearGroup(g) { while (g.children.length) { const c = g.children.pop(); g.remove(c); } }

  function rebuildWing() {
    if (wingMesh) wingGroup.remove(wingMesh);
    wingMesh = buildWing({ morph: state.morph }, state.rep);
    wingGroup.add(wingMesh);
    if (propMesh) wingGroup.remove(propMesh);
    if (state.config === 'active' || state.morph < 0.4) {
      propMesh = buildProp({ r: 46 });
      propMesh.position.copy(wingMesh.userData.tip);
      wingGroup.add(propMesh);
    } else propMesh = null;
  }

  function buildAll() {
    clearGroup(wingGroup); clearGroup(coreGroup); clearGroup(stackGroup);
    wingMesh = propMesh = coreMesh = railsMesh = stackMesh = null;

    if (state.config === 'skin') {
      stackMesh = buildSkinStack();
      stackGroup.add(stackMesh);
      stackGroup.visible = true;
      wingGroup.visible = coreGroup.visible = false;
      buildDims();
      return;
    }
    stackGroup.visible = false;
    wingGroup.visible = coreGroup.visible = true;

    rebuildWing();
    coreMesh = buildCore({ cutaway: state.config === 'cutaway' });
    coreGroup.add(coreMesh);
    railsMesh = buildRails({});
    coreGroup.add(railsMesh);

    if (state.config === 'cutaway') wingGroup.visible = false;
    buildDims();
  }

  // ---- dimension callouts ----
  function dimLabel(text, pos) {
    const d = document.createElement('div');
    d.className = 'dim-tag';
    d.textContent = text;
    const o = new CSS2DObject(d);
    o.position.copy(pos);
    return o;
  }
  function buildDims() {
    clearGroup(dimGroup);
    if (!state.showDims) return;
    if (state.config === 'skin') {
      stackMesh.children.forEach((c) => {
        if (c.userData.label) dimGroup.add(dimLabel(c.userData.label, c.userData.anchor));
      });
      dimGroup.add(dimLabel('Δθ 50–200 K/s', new THREE.Vector3(0, 180, 0)));
      return;
    }
    if (wingMesh) {
      dimGroup.add(dimLabel('span 712 mm ·', wingMesh.userData.tip.clone().add(new THREE.Vector3(0, 40, 0))));
    }
    dimGroup.add(dimLabel('Ø116 core', new THREE.Vector3(0, -120, 0)));
    if (state.config === 'cutaway') {
      dimGroup.add(dimLabel('wing  +ω', new THREE.Vector3(120, 30, 0)));
      dimGroup.add(dimLabel('core  −ω', new THREE.Vector3(0, 10, 60)));
    }
  }

  // ---- airflow / descent streamlines (helix) ----
  function makeStreamlines() {
    const g = new THREE.Group();
    g.name = 'streamlines';
    const mat = lineMat(PAL.slate, 0.32);
    for (let s = 0; s < 5; s++) {
      const R = 180 + s * 70;
      const pts = [];
      for (let i = 0; i <= 80; i++) {
        const t = i / 80;
        const a = t * Math.PI * 4 + s;
        pts.push(new THREE.Vector3(Math.cos(a) * R, -260 + t * 520, Math.sin(a) * R));
      }
      const line = new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), mat.clone());
      line.userData.phase = s;
      g.add(line);
    }
    g.visible = false;
    return g;
  }

  // ---- public API ----
  function set(key, val) {
    state[key] = val;
    if (key === 'morph') { rebuildWing(); buildDims(); }
    else if (key === 'rep') { rebuildWing(); }
    else if (key === 'config') { applyConfig(val); }
    else if (key === 'showDims') { buildDims(); }
    else if (key === 'showScaffold') { scaffold.visible = val; }
    else if (key === 'descend') { streamlines.visible = val; }
  }

  function applyConfig(cfg) {
    // sensible defaults per config
    if (cfg === 'active') { state.morph = 0; state.rpm = 0; state.descend = false; }
    else if (cfg === 'passive') { state.morph = 1; state.rpm = 240; state.descend = true; }
    else if (cfg === 'transition') { state.morph = 0.5; state.rpm = 90; state.descend = false; }
    else if (cfg === 'cutaway') { state.morph = 1; state.rpm = 150; state.descend = false; }
    else if (cfg === 'skin') { state.rpm = 0; state.descend = false; }
    streamlines.visible = state.descend;
    buildAll();
    if (onConfigApplied) onConfigApplied(state);
  }

  let onConfigApplied = null;
  function onConfig(fn) { onConfigApplied = fn; }

  function getState() { return state; }

  // ---- view presets ----
  function setView(name) {
    const d = 13;
    const targets = {
      iso: [7, 5, 9], top: [0, d, 0.001], front: [0, 0, d], side: [d, 0, 0], rear: [0, 0, -d],
    };
    const p = targets[name] || targets.iso;
    camera.position.set(...p);
    controls.target.set(0, 0, 0);
    controls.update();
  }
  function setProjection(kind) {
    const pos = camera.position.clone();
    camera = kind === 'ortho' ? ortho : persp;
    camera.position.copy(pos);
    controls.object = camera;
    onResize();
    controls.update();
  }

  // ---- resize / loop ----
  function onResize() {
    const w = canvas.clientWidth, h = canvas.clientHeight;
    renderer.setSize(w, h, false);
    labelRenderer.setSize(w, h);
    persp.aspect = w / h; persp.updateProjectionMatrix();
    const fr = 4.2, a = w / h;
    ortho.left = -fr * a; ortho.right = fr * a; ortho.top = fr; ortho.bottom = -fr;
    ortho.updateProjectionMatrix();
  }

  const clock = new THREE.Clock();
  function animate() {
    requestAnimationFrame(animate);
    const dt = clock.getDelta();
    const w = (state.rpm / 60) * Math.PI * 2 * dt; // rad this frame
    if (wingGroup.visible) wingGroup.rotation.y += w;
    if (coreGroup.visible && state.counterRot) coreGroup.rotation.y -= w * state.coreRatio;
    else if (coreGroup.visible) coreGroup.rotation.y += w;
    // prop spin (fast) in active
    if (propMesh && state.config === 'active') propMesh.rotation.z += dt * 30;
    // streamline drift
    if (streamlines.visible) {
      state.spinPhase += dt;
      streamlines.children.forEach((l, i) => { l.rotation.y = state.spinPhase * 0.6 + i; });
      streamlines.rotation.y -= w * 0.4;
    }
    controls.update();
    renderer.render(scene, camera);
    labelRenderer.render(scene, camera);
  }

  // init
  buildAll();
  onResize();
  animate();
  window.addEventListener('resize', onResize);

  return { set, setView, setProjection, getState, onConfig, applyConfig, _resize: onResize };
}
