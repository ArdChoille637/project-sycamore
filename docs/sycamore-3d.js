// sycamore-3d.js — Procedural 3D wireframe lab for Project Sycamore
// Pure-wireframe (CAD edge) geometry, 5 configurations, sim parameters,
// OBJ export for CFD/FEA. Depends on global THREE + OrbitControls +
// OBJExporter + CSS2DRenderer (examples/js, r0.128).

(function () {
  'use strict';

  // ── Palette (brightened Sycamore hues for a dark technical viewport) ──
  const PAL = {
    bg:        0x0b1310,
    grid1:     0x21362c,
    grid2:     0x16241d,
    green:     0x5fc88f,
    greenHi:   0x8ef0b4,
    amber:     0xf2b24a,
    slate:     0x7fb0e0,
    dim:       0xb7cabf,
    du:        0xd98a6a,
  };

  // ── Module state ──
  const S = {
    scene: null, camera: null, renderer: null, labelRenderer: null,
    controls: null, clock: null, container: null,
    craft: null, coreOuter: null, coreInner: null, wing: null, prop: null,
    skinStack: null, pathLine: null, pathHead: null, floor: null,
    labelGroup: null, allLineMats: [], clipPlane: null,
    exportTargets: [],          // Mesh objects to feed OBJExporter
    // runtime params
    config: 'active',
    playing: true,
    showLabels: true,
    showTrace: true,
    morph: 0,                   // 0 = fixed-wing, 1 = samara
    rpm: 220,                   // autorotation spin rate
    counter: 100,               // % core counter-rotation (decoupling)
    descent: 1.2,               // m/s
    // integrators
    craftAngle: 0, innerAngle: 0, propAngle: 0,
    pathPts: [], pathT: 0,
    onReadout: null,
  };

  // ── Wireframe helper: invisible Mesh (for export) + visible edge lines ──
  function part(parent, geo, color, opts) {
    opts = opts || {};
    const mesh = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ visible: false }));
    let lineGeo;
    if (opts.full) {
      lineGeo = new THREE.WireframeGeometry(geo);
    } else {
      lineGeo = new THREE.EdgesGeometry(geo, opts.threshold == null ? 1 : opts.threshold);
    }
    const mat = new THREE.LineBasicMaterial({
      color: color, transparent: true,
      opacity: opts.opacity == null ? 0.92 : opts.opacity,
    });
    S.allLineMats.push(mat);
    const lines = new THREE.LineSegments(lineGeo, mat);
    lines.renderOrder = 2;
    mesh.add(lines);
    mesh.userData.lines = lines;
    parent.add(mesh);
    S.exportTargets.push(mesh);
    return mesh;
  }

  // Free-form line (ribs, rails, arcs) — not exported as surface
  function poly(parent, points, color, opts) {
    opts = opts || {};
    const g = new THREE.BufferGeometry().setFromPoints(points);
    const mat = opts.dashed
      ? new THREE.LineDashedMaterial({ color, transparent: true, opacity: opts.opacity || 0.7, dashSize: 0.05, gapSize: 0.035 })
      : new THREE.LineBasicMaterial({ color, transparent: true, opacity: opts.opacity || 0.7 });
    S.allLineMats.push(mat);
    const ln = (opts.loop ? new THREE.LineLoop(g, mat) : new THREE.Line(g, mat));
    if (opts.dashed) ln.computeLineDistances();
    ln.renderOrder = 3;
    parent.add(ln);
    return ln;
  }

  function ancestorsVisible(obj) {
    let o = obj.parent;
    while (o) { if (o.visible === false) return false; o = o.parent; }
    return true;
  }

  function syncLabels() {
    if (!S.labelObjs) return;
    S.labelObjs.forEach((o) => { o.visible = S.showLabels && ancestorsVisible(o); });
  }

  function label(parent, text, pos, color) {
    const div = document.createElement('div');
    div.className = 'lab3d-label';
    div.innerHTML = text;
    div.style.setProperty('--lc', '#' + color.toString(16).padStart(6, '0'));
    const obj = new THREE.CSS2DObject(div);
    obj.position.set(pos[0], pos[1], pos[2]);
    parent.add(obj);
    (S.labelObjs || (S.labelObjs = [])).push(obj);
    return obj;
  }

  // ── Samara wing planform as a 2D shape (extruded to a thin blade) ──
  function wingShape() {
    const s = new THREE.Shape();
    s.moveTo(0.30, -0.14);
    s.bezierCurveTo(0.80, -0.06, 1.40, -0.01, 1.78, 0.15);
    s.bezierCurveTo(1.90, 0.21, 1.86, 0.36, 1.62, 0.37);
    s.bezierCurveTo(1.10, 0.43, 0.58, 0.36, 0.30, 0.19);
    s.lineTo(0.30, -0.14);
    return s;
  }

  // ── Build the full assembly ──
  function build() {
    // —— CRAFT root ——
    S.craft = new THREE.Group();
    S.scene.add(S.craft);

    // —— Decoupled core: OUTER shell group ——
    S.coreOuter = new THREE.Group();
    S.craft.add(S.coreOuter);

    const shell = new THREE.CylinderGeometry(0.32, 0.34, 0.56, 28, 1, true);
    part(S.coreOuter, shell, PAL.green, { threshold: 1, opacity: 0.9 });
    // shell rims
    part(S.coreOuter, new THREE.TorusGeometry(0.32, 0.012, 6, 28), PAL.green, { threshold: 30, opacity: 0.85 }).position.y = 0.28;
    part(S.coreOuter, new THREE.TorusGeometry(0.34, 0.012, 6, 28), PAL.green, { threshold: 30, opacity: 0.85 }).position.y = -0.28;
    S.coreOuter.children.forEach((c) => { if (c.userData.lines && Math.abs(c.position.y) === 0.28) c.rotation.x = Math.PI / 2; });

    // laser receiver on the underside (faces ground-station beam)
    const rx = part(S.coreOuter, new THREE.CylinderGeometry(0.12, 0.14, 0.10, 16), PAL.slate, { threshold: 1 });
    rx.position.y = -0.33;
    const rxDome = part(S.coreOuter, new THREE.SphereGeometry(0.11, 14, 8, 0, Math.PI * 2, 0, Math.PI / 2), PAL.slate, { threshold: 18, opacity: 0.8 });
    rxDome.position.y = -0.38; rxDome.rotation.x = Math.PI;

    // induction rails (twin rings around equator)
    const rail1 = part(S.coreOuter, new THREE.TorusGeometry(0.42, 0.016, 8, 40), PAL.greenHi, { threshold: 24, opacity: 0.7 });
    rail1.rotation.x = Math.PI / 2; rail1.position.y = 0.05;
    const rail2 = part(S.coreOuter, new THREE.TorusGeometry(0.42, 0.016, 8, 40), PAL.greenHi, { threshold: 24, opacity: 0.7 });
    rail2.rotation.x = Math.PI / 2; rail2.position.y = -0.05;

    // ferrofluid bearing gap ring (dashed, amber)
    const bearing = new THREE.Group();
    S.coreOuter.add(bearing);
    const bpts = ringPts(0.255, 64, 0.0);
    poly(bearing, bpts, PAL.amber, { dashed: true, opacity: 0.85, loop: true });

    // —— Decoupled core: INNER rotor group (counter-rotates) ——
    S.coreInner = new THREE.Group();
    S.craft.add(S.coreInner);
    part(S.coreInner, new THREE.CylinderGeometry(0.20, 0.20, 0.50, 20, 1, true), PAL.slate, { threshold: 1, opacity: 0.92 });
    part(S.coreInner, new THREE.CylinderGeometry(0.205, 0.205, 0.02, 20), PAL.slate, { threshold: 30, opacity: 0.8 }).position.y = 0.25;
    part(S.coreInner, new THREE.CylinderGeometry(0.205, 0.205, 0.02, 20), PAL.slate, { threshold: 30, opacity: 0.8 }).position.y = -0.25;
    // stabilized payload mass (the part counter-rotation keeps steady)
    part(S.coreInner, new THREE.BoxGeometry(0.16, 0.18, 0.16), PAL.dim, { threshold: 30, opacity: 0.85 });
    // coil rings on the rotor
    [0.14, 0.0, -0.14].forEach((y) => {
      const c = part(S.coreInner, new THREE.TorusGeometry(0.21, 0.01, 6, 24), PAL.amber, { threshold: 40, opacity: 0.5 });
      c.rotation.x = Math.PI / 2; c.position.y = y;
    });

    // —— WING (hinged at core, morphs between fixed-wing & samara) ——
    S.wing = new THREE.Group();
    S.wing.position.set(0.30, 0, 0);
    S.craft.add(S.wing);

    const ext = new THREE.ExtrudeGeometry(wingShape(), { depth: 0.05, bevelEnabled: false, steps: 1, curveSegments: 26 });
    ext.translate(0, 0, -0.025);
    ext.rotateX(-Math.PI / 2);                  // lay blade into the XZ plane
    const blade = part(S.wing, ext, PAL.greenHi, { threshold: 22, opacity: 0.9 });
    blade.userData.role = 'wing';

    // chordwise ribs (aero detail)
    [0.55, 0.85, 1.15, 1.45].forEach((x) => {
      poly(S.wing, [new THREE.Vector3(x, 0.026, -0.12), new THREE.Vector3(x, 0.026, 0.30)], PAL.green, { opacity: 0.4 });
    });
    // spar line
    poly(S.wing, [new THREE.Vector3(0.32, 0.026, 0.05), new THREE.Vector3(1.7, 0.026, 0.12)], PAL.green, { opacity: 0.55 });

    // —— PROP on top of the body / coupler, spins about the vertical (Y) axis ——
    S.prop = new THREE.Group();
    S.prop.position.set(0, 0.6, 0);
    S.coreOuter.add(S.prop);
    // mast tying the rotor down to the body
    const mast = part(S.prop, new THREE.CylinderGeometry(0.02, 0.02, 0.24, 8), PAL.amber, { threshold: 1 });
    mast.position.y = -0.14;
    // spinner cap
    const spinner = part(S.prop, new THREE.ConeGeometry(0.06, 0.10, 14), PAL.amber, { threshold: 18 });
    spinner.position.y = 0.07;
    const hub = part(S.prop, new THREE.CylinderGeometry(0.045, 0.045, 0.06, 12), PAL.amber, { threshold: 1 });
    for (let i = 0; i < 3; i++) {
      const bl = part(S.prop, new THREE.BoxGeometry(0.46, 0.02, 0.05), PAL.amber, { threshold: 40, opacity: 0.8 });
      bl.rotation.y = (i * Math.PI * 2) / 3;
    }

    // —— PYROELECTRIC SKIN STACK (separate exploded view) ——
    buildSkinStack();

    // —— Glide path trace ——
    const pg = new THREE.BufferGeometry();
    pg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(3 * 1200), 3));
    pg.setDrawRange(0, 0);
    const pmat = new THREE.LineBasicMaterial({ color: PAL.amber, transparent: true, opacity: 0.8 });
    S.allLineMats.push(pmat);
    S.pathLine = new THREE.Line(pg, pmat);
    S.pathLine.frustumCulled = false;
    S.scene.add(S.pathLine);
    S.pathHead = part(S.scene, new THREE.SphereGeometry(0.05, 10, 6), PAL.amber, { threshold: 30, opacity: 0.9 });
    S.exportTargets.pop(); // don't export the moving marker

    // —— Labels ——
    buildLabels();
  }

  function buildSkinStack() {
    S.skinStack = new THREE.Group();
    S.skinStack.visible = false;
    S.scene.add(S.skinStack);
    const layers = [
      { name: 'CMC Outer Shield',  sub: '≤1200°C structural',     color: PAL.slate,  h: 0.07 },
      { name: 'Pyroelectric Film', sub: 'PMN-PT / PVDF-TrFE',      color: PAL.amber,  h: 0.05 },
      { name: 'Electrode Array',   sub: 'segmented Pt thin-film',  color: PAL.greenHi,h: 0.03 },
      { name: 'Aerogel Buffer',    sub: 'preserves ΔT cycling',    color: PAL.dim,    h: 0.06 },
      { name: 'Inner Airframe',    sub: 'structural composite',    color: PAL.green,  h: 0.05 },
    ];
    let y = 0.52;
    layers.forEach((L) => {
      const g = new THREE.BoxGeometry(1.5, L.h, 0.95);
      const m = part(S.skinStack, g, L.color, { threshold: 30, opacity: 0.92 });
      m.position.y = y;
      label(S.skinStack, '<b>' + L.name + '</b><span>' + L.sub + '</span>', [0.86, y, 0], L.color);
      y -= (L.h / 2 + 0.16);
    });
    // heat-flux arrows (down the stack)
    for (let i = 0; i < 4; i++) {
      const x = -0.55 + i * 0.36;
      poly(S.skinStack, [new THREE.Vector3(x, 0.74, 0.0), new THREE.Vector3(x, 0.60, 0.0)], PAL.amber, { opacity: 0.6 });
    }
    label(S.skinStack, '<b>FIRE FRONT</b><span>50–200 K/s ΔT</span>', [0, 0.86, 0], PAL.amber);
  }

  function buildLabels() {
    S.labelGroup = new THREE.Group();
    S.craft.add(S.labelGroup);
    S.lblDecoupled = label(S.labelGroup, '<b>Decoupled core</b><span>ferrofluid bearing</span>', [0, 0.0, 0.55], PAL.green);
    S.lblLaser = label(S.labelGroup, '<b>Laser Rx</b>', [0, -0.52, 0], PAL.slate);
    S.lblRail = label(S.labelGroup, '<b>Induction rails</b>', [-0.55, 0.05, 0], PAL.greenHi);
    S.lblWing = label(S.wing, '<b>Samara wing</b><span>pyroelectric skin</span>', [1.2, 0.05, 0.36], PAL.greenHi);
    S.lblProp = label(S.prop, '<b>Nose prop</b>', [0, 0.34, 0], PAL.amber);
    S.lblInner = label(S.coreInner, '<b>Counter-rotating rotor</b><span>stabilised payload</span>', [0, -0.45, 0], PAL.slate);
  }

  // ── helpers ──
  function ringPts(r, n, y) {
    const a = [];
    for (let i = 0; i <= n; i++) {
      const t = (i / n) * Math.PI * 2;
      a.push(new THREE.Vector3(Math.cos(t) * r, y, Math.sin(t) * r));
    }
    return a;
  }

  // ── Public init ──
  function init(container, onReadout) {
    S.container = container;
    S.onReadout = onReadout;
    S.clock = new THREE.Clock();

    S.scene = new THREE.Scene();
    S.scene.background = new THREE.Color(PAL.bg);
    S.scene.fog = new THREE.FogExp2(PAL.bg, 0.085);

    const w = container.clientWidth, h = container.clientHeight;
    S.camera = new THREE.PerspectiveCamera(42, w / h, 0.1, 100);
    S.camera.position.set(2.6, 1.7, 3.2);

    S.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, preserveDrawingBuffer: true });
    S.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    S.renderer.setSize(w, h);
    S.renderer.localClippingEnabled = true;
    container.appendChild(S.renderer.domElement);

    S.labelRenderer = new THREE.CSS2DRenderer();
    S.labelRenderer.setSize(w, h);
    S.labelRenderer.domElement.style.position = 'absolute';
    S.labelRenderer.domElement.style.top = '0';
    S.labelRenderer.domElement.style.left = '0';
    S.labelRenderer.domElement.style.pointerEvents = 'none';
    container.appendChild(S.labelRenderer.domElement);

    S.controls = new THREE.OrbitControls(S.camera, S.labelRenderer.domElement);
    S.controls.enableDamping = true;
    S.controls.dampingFactor = 0.08;
    S.controls.minDistance = 1.2;
    S.controls.maxDistance = 14;
    S.controls.target.set(0, 0, 0);

    // floor grid
    S.floor = new THREE.GridHelper(8, 32, PAL.grid1, PAL.grid2);
    S.floor.position.y = -1.25;
    S.floor.material.transparent = true;
    S.floor.material.opacity = 0.55;
    S.scene.add(S.floor);
    // axes tick
    const axes = new THREE.AxesHelper(0.6);
    axes.position.y = -1.25;
    S.scene.add(axes);

    // clipping plane for cutaway
    S.clipPlane = new THREE.Plane(new THREE.Vector3(0, 0, 1), 0);

    build();
    applyConfig('active');

    window.addEventListener('resize', onResize);
    animate();
  }

  function onResize() {
    if (!S.container) return;
    const w = S.container.clientWidth, h = S.container.clientHeight;
    S.camera.aspect = w / h;
    S.camera.updateProjectionMatrix();
    S.renderer.setSize(w, h);
    S.labelRenderer.setSize(w, h);
  }

  // ── Config presets ──
  const CONFIGS = {
    active:   { morph: 0, spin: false, prop: true,  cutaway: false, skin: false, wingVis: true,  glide: 'forward' },
    passive:  { morph: 1, spin: true,  prop: false, cutaway: false, skin: false, wingVis: true,  glide: 'helix' },
    morph:    { morph: 0.5, spin: true, prop: false, cutaway: false, skin: false, wingVis: true, glide: 'helix' },
    cutaway:  { morph: 1, spin: true,  prop: false, cutaway: true,  skin: false, wingVis: false, glide: 'none' },
    skin:     { morph: 0, spin: false, prop: false, cutaway: false, skin: true,  wingVis: false, glide: 'none' },
  };

  function applyConfig(name) {
    S.config = name;
    const c = CONFIGS[name];
    if (name !== 'morph') S.morph = c.morph;
    S.craft.visible = !c.skin;
    S.skinStack.visible = c.skin;
    S.wing.visible = c.wingVis;
    // clip planes on/off
    const planes = c.cutaway ? [S.clipPlane] : [];
    S.allLineMats.forEach((m) => { m.clippingPlanes = planes; });
    // reset spin so cutaway reads clearly
    if (c.cutaway) { S.craftAngle = 0; S.craft.rotation.y = 0; }
    // path
    resetTrace();
    // camera framing
    frameFor(name);
    updateMorph();
    emit();
  }

  function frameFor(name) {
    const targets = {
      active:  { t: [0.7, 0, 0],  p: [2.8, 1.6, 3.4] },
      passive: { t: [0.3, -0.1, 0], p: [3.0, 1.9, 3.2] },
      morph:   { t: [0.5, 0, 0],  p: [3.0, 1.7, 3.4] },
      cutaway: { t: [0, 0, 0],    p: [1.7, 0.8, 1.9] },
      skin:    { t: [0, 0.05, 0], p: [1.9, 1.0, 2.4] },
    };
    const f = targets[name];
    S.controls.target.set(f.t[0], f.t[1], f.t[2]);
    S.camera.position.set(f.p[0], f.p[1], f.p[2]);
  }

  // ── Morph: interpolate wing pose between fixed-wing and samara ──
  function updateMorph() {
    const t = S.morph;
    // fixed-wing: blade roughly level, low pitch, slight forward sweep
    // samara:     blade pitched up (autorotation AoA) + coned (dihedral)
    const pitch = THREE.MathUtils.lerp(0.04, 0.42, t);   // about Z (leading edge up)
    const cone  = THREE.MathUtils.lerp(-0.02, 0.30, t);  // about X (dihedral up)
    const sweep = THREE.MathUtils.lerp(0.0, -0.18, t);   // about Y (sweep back)
    S.wing.rotation.set(cone, sweep, pitch, 'ZYX');
    // prop folds away as we go passive
    S.prop.scale.setScalar(THREE.MathUtils.lerp(1, 0.35, t));
    S.prop.children.forEach((ch) => { if (ch.material) ch.material.opacity = THREE.MathUtils.lerp(0.85, 0.12, t); });
  }

  // ── Glide path integrator (craft stays centred; path visualises trajectory) ──
  function resetTrace() {
    S.pathPts = [];
    S.pathT = 0;
    S.pathLine.geometry.setDrawRange(0, 0);
    S.pathHead.visible = false;
  }

  function stepTrace(dt) {
    const c = CONFIGS[S.config];
    if (c.glide === 'none' || !S.showTrace) { S.pathLine.visible = false; S.pathHead.visible = false; return; }
    S.pathLine.visible = true;
    S.pathHead.visible = true;
    S.pathT += dt;
    // start path at top, integrate downward
    const startY = 1.0;
    let x, y, z;
    if (c.glide === 'helix') {
      const omega = (S.rpm / 60) * Math.PI * 2 * 0.25; // visual scale of spin
      const r = THREE.MathUtils.clamp(0.9 - S.descent * 0.12, 0.35, 1.0);
      const ang = S.pathT * omega;
      x = Math.cos(ang) * r;
      z = Math.sin(ang) * r;
      y = startY - S.descent * S.pathT * 0.55;
    } else { // forward glide slope
      const glideRatio = 6.0;
      x = S.pathT * S.descent * 0.55 * (glideRatio / 6);
      z = Math.sin(S.pathT * 1.5) * 0.06;
      y = startY - (S.pathT * S.descent * 0.55) / glideRatio * 4.0;
    }
    S.pathPts.push(x, y, z);
    if (S.pathPts.length > 3 * 1200) S.pathPts.splice(0, 3);
    const arr = S.pathLine.geometry.attributes.position.array;
    arr.set(S.pathPts);
    S.pathLine.geometry.attributes.position.needsUpdate = true;
    S.pathLine.geometry.setDrawRange(0, S.pathPts.length / 3);
    S.pathHead.position.set(x, y, z);
    if (y < -1.2) resetTrace();
  }

  // ── Animation loop ──
  function animate() {
    requestAnimationFrame(animate);
    const dt = Math.min(S.clock.getDelta(), 0.05);
    const c = CONFIGS[S.config];

    if (S.playing) {
      const omega = (S.rpm / 60) * Math.PI * 2;
      if (c.spin && !c.cutaway) {
        S.craftAngle += omega * dt * 0.18;       // scaled for legibility
        S.craft.rotation.y = S.craftAngle;
      }
      // counter-rotating inner rotor (decoupling). counter=100% -> world-steady payload
      const innerLocal = -omega * (S.counter / 100) * (c.spin ? 1 : 0);
      if (c.cutaway) {
        // in cutaway, show both bodies turning in place at true differential
        S.coreOuter.rotation.y += omega * dt * 0.18;
        S.coreInner.rotation.y += (omega * 0.18 + innerLocal) * dt;
      } else {
        S.coreInner.rotation.y += innerLocal * dt * 0.18;
      }
      if (c.prop) { S.propAngle += dt * 26; S.prop.rotation.y = S.propAngle; }
      stepTrace(dt);
    }

    syncLabels();
    S.controls.update();
    S.renderer.render(S.scene, S.camera);
    S.labelRenderer.render(S.scene, S.camera);
  }

  // ── Readout ──
  function emit() {
    if (!S.onReadout) return;
    const slip = Math.round(S.rpm * (1 - S.counter / 100));
    S.onReadout({
      config: S.config,
      morph: Math.round(S.morph * 100),
      rpm: Math.round(S.rpm),
      counter: Math.round(S.counter),
      descent: S.descent.toFixed(1),
      slip: slip,
    });
  }

  // ── OBJ export (surfaces, for CFD/FEA) ──
  function exportOBJ() {
    const grp = new THREE.Group();
    // export the currently-relevant assembly
    const src = (S.config === 'skin') ? S.skinStack : S.craft;
    src.updateWorldMatrix(true, true);
    src.traverse((o) => {
      if (o.isMesh && o.material && o.material.visible === false && o.geometry) {
        const clone = o.clone();
        clone.matrixAutoUpdate = false;
        clone.matrix.copy(o.matrixWorld);
        clone.material = new THREE.MeshBasicMaterial();
        // strip line children so exporter only sees the surface
        clone.children = [];
        grp.add(clone);
      }
    });
    const exporter = new THREE.OBJExporter();
    const text = exporter.parse(grp);
    const blob = new Blob([text], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'sycamore_' + S.config + '.obj';
    a.click();
    URL.revokeObjectURL(url);
  }

  // ── Setters exposed to UI ──
  function setConfig(n) { applyConfig(n); }
  function setMorph(v) { S.morph = v; if (S.config !== 'morph') applyConfig('morph'); updateMorph(); emit(); }
  function setRPM(v) { S.rpm = v; emit(); }
  function setCounter(v) { S.counter = v; emit(); }
  function setDescent(v) { S.descent = v; resetTrace(); emit(); }
  function togglePlay() { S.playing = !S.playing; return S.playing; }
  function toggleLabels() { S.showLabels = !S.showLabels; S.labelRenderer.domElement.style.display = S.showLabels ? '' : 'none'; return S.showLabels; }
  function toggleTrace() { S.showTrace = !S.showTrace; if (!S.showTrace) resetTrace(); return S.showTrace; }
  function resetView() { frameFor(S.config); }

  function _debug() {
    return {
      calls: S.renderer.info.render.calls,
      tris: S.renderer.info.render.triangles,
      lines: S.renderer.info.render.lines,
      craftVisible: S.craft.visible,
      skinVisible: S.skinStack.visible,
      lineMats: S.allLineMats.length,
      camPos: S.camera.position.toArray().map((n) => +n.toFixed(2)),
    };
  }

  window.SycamoreLab = {
    init, setConfig, setMorph, setRPM, setCounter, setDescent,
    togglePlay, toggleLabels, toggleTrace, resetView, exportOBJ, _debug,
  };
})();
