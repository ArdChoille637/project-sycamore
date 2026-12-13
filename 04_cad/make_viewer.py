"""
Build a self-contained interactive 3-D viewer for the Sycamore airframe.

Writes 04_cad/output/viewer_baseline.html with the meshes embedded as JSON and
three.js loaded from a CDN (orbit, per-part toggles, wireframe toggle, key numbers).

Run:  ~/sycamore-cad-env/bin/python 04_cad/make_viewer.py
"""
from __future__ import annotations

import json

import numpy as np

import samara_wireframe as sw

PARTS = ("blade", "root", "boss", "pod", "core")
COLOURS = {"blade": "#2b8a5f", "root": "#7a8a96", "boss": "#9aa5ad", "pod": "#c0572b", "core": "#3b6fb6"}

HTML = """<title>Sycamore airframe — baseline (3-D)</title>
<style>
 html,body{margin:0;height:100%;background:#f4f6f5;font:13px/1.4 system-ui,sans-serif;color:#1d2a24}
 #wrap{position:relative;height:100%}
 #panel{position:absolute;top:12px;left:12px;background:#fffffff0;border:1px solid #cfd8d3;border-radius:8px;padding:12px 14px;max-width:300px}
 #panel h1{font-size:15px;margin:0 0 4px}
 #panel .sub{color:#56655d;margin-bottom:10px}
 #panel label{display:block;margin:4px 0;cursor:pointer}
 #panel .sw{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:6px;vertical-align:middle}
 table{border-collapse:collapse;margin-top:8px;width:100%}
 td{padding:2px 4px;border-top:1px solid #e3e9e6}
 td:last-child{text-align:right;font-variant-numeric:tabular-nums}
 .tag{font-size:11px;color:#6b7a72}
 canvas{display:block}
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
"three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}
</script>
<div id="wrap">
<div id="panel">
 <h1>Sycamore airframe — baseline</h1>
 <div class="sub">Samara wing, root, boss and envelope parts · metres in the model, mm in the table</div>
 <div id="toggles"></div>
 <label><input type="checkbox" id="wire"> show wireframe</label>
 <table id="stats"></table>
 <div class="tag">Drag to orbit · scroll to zoom · right-drag to pan. Pod and core are placeholder envelopes, not real masses.</div>
</div></div>
<script type="module">
import * as THREE from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

const DATA = __DATA__;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0xf4f6f5);
const camera = new THREE.PerspectiveCamera(40, innerWidth / innerHeight, 0.001, 10);
camera.up.set(0, 0, 1);                      // z = spin axis
camera.position.set(0.55, -0.55, 0.35);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(devicePixelRatio);
document.getElementById("wrap").appendChild(renderer.domElement);
const controls = new OrbitControls(camera, renderer.domElement);
controls.target.set(0.05, 0, 0);
controls.enableDamping = true;

scene.add(new THREE.HemisphereLight(0xffffff, 0x8a9a92, 1.1));
const key = new THREE.DirectionalLight(0xffffff, 1.2);
key.position.set(0.5, -0.4, 0.8);
scene.add(key);
scene.add(new THREE.AxesHelper(0.05));

const groups = {};
const toggles = document.getElementById("toggles");
for (const p of DATA.parts) {
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.Float32BufferAttribute(p.v, 3));
  geo.setIndex(p.f);
  geo.computeVertexNormals();
  const mat = new THREE.MeshStandardMaterial({ color: p.colour, roughness: 0.6, side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(geo, mat);
  const wire = new THREE.LineSegments(new THREE.WireframeGeometry(geo),
                                      new THREE.LineBasicMaterial({ color: 0x0f2a1f, transparent: true, opacity: 0.35 }));
  wire.visible = false;
  const g = new THREE.Group();
  g.add(mesh); g.add(wire);
  scene.add(g);
  groups[p.name] = { g, wire };
  const label = document.createElement("label");
  label.innerHTML = `<input type="checkbox" checked> <span class="sw" style="background:${p.colour}"></span>${p.name}`;
  label.querySelector("input").addEventListener("change", e => { g.visible = e.target.checked; });
  toggles.appendChild(label);
}
document.getElementById("wire").addEventListener("change", e => {
  for (const k in groups) groups[k].wire.visible = e.target.checked;
});

const tbl = document.getElementById("stats");
for (const [k, v] of DATA.stats) {
  const tr = document.createElement("tr");
  tr.innerHTML = `<td>${k}</td><td>${v}</td>`;
  tbl.appendChild(tr);
}

addEventListener("resize", () => {
  camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
renderer.setAnimationLoop(() => { controls.update(); renderer.render(scene, camera); });
</script>
"""


def main():
    cfg = sw.sb.SAMARA
    parts = sw.build_airframe(cfg)
    cc = sw.cross_check(cfg, parts)

    payload_parts = []
    for name in PARTS:
        V, F = parts[name]
        payload_parts.append(dict(
            name=name, colour=COLOURS[name],
            v=np.round(V.astype(float), 6).ravel().tolist(),
            f=F.astype(int).ravel().tolist(),
        ))
    stats = [
        ["Blade mass (PLA)", f"{cc['m_blade']*1e3:.1f} g (budget {cc['m_budget_wing']*1e3:.2f} g)"],
        ["Blade volume", f"{cc['vol_mesh']*1e6:.2f} cm³ ({cc['vol_err']*100:.2f}% vs analytic)"],
        ["Radial gyration, mesh vs mass model", f"{cc['kr2_err']*100:.2f}% apart"],
        ["Chordwise gyration (omitted by line model)", f"{np.sqrt(cc['ky2_chordwise'])*1e3:.1f} mm"],
        ["Root + boss mass", f"{(cc['masses']['root']+cc['masses']['boss'])*1e3:.1f} g"],
        ["Pod envelope (placeholder)", f"{cc['masses']['pod']*1e3:.1f} g vs prop budget {cc['budget']['prop']*1e3:.1f} g"],
        ["Core envelope (placeholder)", f"{cc['masses']['core']*1e3:.1f} g vs core budget {cc['budget']['core']*1e3:.1f} g"],
    ]
    data = json.dumps({"parts": payload_parts, "stats": stats})

    out = sw.OUT / "viewer_baseline.html"
    out.write_text(HTML.replace("__DATA__", data), encoding="utf-8")
    print(f"wrote {out}  ({out.stat().st_size/1e3:.0f} kB)")


if __name__ == "__main__":
    main()
