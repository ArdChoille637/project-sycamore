# Unreal Engine for Sycamore — interactive renders and simulations

**Status:** research, 2026-12-04. Nothing built in Unreal yet.
**Engine on this Mac:** UE 5.8.4 (launcher build), `/Users/Shared/Epic Games/UE_5.8`.
**Machine:** Apple M1 Pro (16-core GPU), 16 GB RAM, macOS 27.3. 94 GB free on the internal disk, 876 GB on ExtSSD.

---

## Bottom line

Use Unreal as the **renderer and interactive viewer**, and keep the physics in the Python sims.
The validated numbers (BEM descent speed, spin rate, dispersal trajectories, Rothermel fire front)
come from `01_aero/`, `02_fire/` and `03_swarm/`. Unreal plays them back as a 3-D scene you can fly
around, scrub in time and render to video.

Don't re-implement the aero in Unreal's physics engine (Chaos). Chaos has no samara/LEV aerodynamics,
so anything it produced would drift away from the validated model without anyone noticing.

---

## What the installed engine already has

Checked in `Engine/Plugins` on this machine:

| Plugin | What it gives Sycamore |
|---|---|
| **Unreal MCP** (`ModelContextProtocol`) + **AllToolsets** (30 toolset plugins) + `ToolsetRegistry` | Claude Code can drive the live editor: spawn actors, build materials, make Sequencer tracks, run tests. New in 5.8, experimental. |
| **Python Editor Script Plugin** | Import meshes and build scenes from scripts in the repo. |
| **Interchange** | Imports OBJ, glTF/GLB and FBX. Does **not** import STL, so `04_cad` needs an OBJ or glTF export. |
| **Movie Render Queue** (`MovieRenderPipeline`) | High-quality offline video renders from a Level Sequence. |
| **Niagara** | Particle effects: fire, smoke, embers, and also swarms of instanced meshes. |
| **Water** | Not needed. |
| **Remote Control** | HTTP/WebSocket API to set actor properties from outside the editor (a live link from Python). |
| **Pixel Streaming / Pixel Streaming 2** | Browser streaming of a running app. Mac hosting is unreliable (see Limits). |
| **Fab** | Asset store access (terrain, foliage, Cesium for Unreal). |

Not installed: the MCP proxy binary (`Extras/Proxy` is absent), so the connection would be direct HTTP.
Cesium for Unreal (real-world terrain) is not installed but is free through Fab.

---

## Limits on this Mac

- **Nanite: not on M1.** Epic decided M1 hardware can't meet its quality bar for Nanite.
  It works on M2 and later with the SM6 renderer. Sycamore doesn't need it: the samara mesh is a few
  thousand triangles, and terrain can use a normal Landscape.
- **Lumen: software ray tracing only.** macOS has no hardware ray tracing, so Lumen runs in its lower-quality
  software mode. That's fine for this subject. Baked or simple directional lighting is cheaper still.
- **16 GB RAM is the tight resource.** The editor, shader compiles and a large landscape compete for it.
  Keep the terrain tile small (a few km²), use instanced meshes for the swarm, and keep particle counts modest.
- **Pixel Streaming from a Mac isn't dependable.** Epic's docs list one tested macOS version, and a UE 5.7
  report shows a Pixel Streaming 2 stream connecting but displaying flat colour. To share results,
  render video with Movie Render Queue or package a macOS app.
- **The MCP server is experimental.** It has no authentication and binds to localhost only. Save before bulk
  changes, because MCP edits aren't always undoable.

---

## Three ways to connect the sims to Unreal

### A. Playback (recommended first)

Python sim → export a trajectory file → Unreal editor script turns it into a Level Sequence → scrub it
interactively in the editor, or render it with Movie Render Queue.

- Deterministic: every frame is exactly what the validated model computed.
- Works offline and needs no running link between Python and Unreal.
- Interactive in the sense of flying the camera and scrubbing time, not changing inputs live.

**Data to export, per agent per time step:** position (x, y, z), heading, spin angle, mode (powered or
autorotating). Plus the fire perimeter or burn-state grid per time step from `02_fire/`, and the terrain
heightmap from `real_terrain.py`.

### B. Live link (for interactive "what-if")

Python runs the sim and streams state to a running Unreal session each tick, through Remote Control
(HTTP/WebSocket) or a small UDP socket read by a Blueprint or C++ actor.

- Lets you change wind or release altitude in Python and watch the swarm respond.
- Needs more plumbing and is harder to make deterministic. This is the lock-step co-simulation pattern
  MathWorks uses between Simulink and Unreal.

### C. Simulation inside Unreal (not recommended for physics)

Use Chaos or Blueprints to simulate the flight. Only acceptable for visual-only effects such as debris,
smoke and camera shake, never for the numbers you'd quote.

---

## How the Sycamore pieces map onto Unreal

| Sycamore piece | Unreal feature | Notes |
|---|---|---|
| Airframe mesh (`04_cad`) | Static Mesh via Interchange | Add an OBJ/glTF export. Unreal units are cm and its coordinates are left-handed, Z-up: scale ×100 and flip one axis on export. |
| Single-vehicle autorotation | Actor with rotating component, keyed in Sequencer | Spin and descent come from `samara_bem`. The rendered spin rate will need to be lower than the real rate, or motion blur will turn the wing into a disc. That's a choice to make on purpose. |
| Swarm dispersal (`03_swarm/dispersal.py`) | Instanced Static Mesh or Niagara mesh particles fed by the exported trajectories | Hundreds of agents are fine on an M1 Pro when instanced. |
| Fire front (`02_fire/`) | Niagara fire and smoke driven by the burn-state grid, or a decal/material showing burned area | Keep the fire model in Python; Unreal only draws it. |
| Terrain (`real_terrain.py`, DEM) | Landscape from a 16-bit heightmap | Or Cesium for Unreal for real geography; that needs a network connection and an Ion token. |
| Wind field | Niagara vector field or arrow glyphs | Optional, for explanation shots. |

---

## Prior work worth reading

- A UAB thesis built an Unreal + AirSim environment for **drone swarms in simulated wildfire**, with all
  control logic in Python. The closest match to Sycamore.
- **FireTwin** (arXiv 2025): a real-time wildfire digital twin on Unreal, with Niagara fire and a drone
  sensor suite.
- Linköping (2025): external flight dynamics (Hopsan) with Unreal 5.3 as the viewer. Same split as plan A/B.
- MathWorks UAV Toolbox: lock-step co-simulation between Simulink and Unreal. The pattern for plan B.

---

## Suggested first milestone

1. Create a blank UE 5.8 project on ExtSSD, for example `/Volumes/ExtSSD/Claude/Projects/sycamore-unreal/`
   (the internal disk has 94 GB free and an Unreal project grows quickly).
2. Enable `ModelContextProtocol`, `AllToolsets` and `PythonScriptPlugin`, turn on MCP auto-start, and
   generate `.mcp.json`. Then Claude Code can build the scene directly.
3. Add an OBJ/glTF export to `04_cad/samara_wireframe.py`.
4. Add a trajectory export to `03_swarm/dispersal.py` (CSV or JSON, one row per agent per step).
5. Editor script: import the mesh, build a Level Sequence that plays one samara's validated descent, render
   10 seconds with Movie Render Queue.
6. Then scale to the full swarm over terrain, then add fire.

**What needs you:** creating the project and launching the editor the first time, and approving the
`.mcp.json` connection in Claude Code. The rest can be scripted.

---

## Sources

- [Unreal MCP in Unreal Editor — Epic docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-mcp-in-unreal-editor)
- [Unreal Engine 5.8's built-in MCP server: setup, what it can do, and its limits](https://maxhp.studio/blog/unreal-engine-5-8-mcp-server/)
- [UE 5.8 embeds an MCP server — VP Land](https://www.vp-land.com/stories/unreal-engine-5-8-embeds-an-mcp-server-so-ai-agents-can-drive-the-editor)
- [Bringing Unreal Engine on macOS up to feature parity with Windows — Epic tech blog](https://www.unrealengine.com/en-US/tech-blog/bringing-unreal-engine-on-macos-up-to-feature-parity-with-windowsprogress-report)
- [UE 5.2 native Apple Silicon support — Epic tech blog](https://www.unrealengine.com/en-US/tech-blog/unreal-engine-5-2-brings-native-support-for-apple-silicon-and-other-developments-for-macos)
- [Importing assets using Interchange — Epic docs](https://dev.epicgames.com/documentation/en-us/unreal-engine/importing-assets-using-interchange-in-unreal-engine)
- [Python example for importing OBJ with Interchange — Unreal forums](https://forums.unrealengine.com/t/python-or-blueprint-example-for-importing-obj-file-in-ue5-1-interchange-import-pipeline/714987)
- [Pixel Streaming reference — Epic docs](https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-pixel-streaming-reference?lang=en-US)
- [Pixel Streaming (UE 5.7, Mac) flat-colour report — Unreal forums](https://forums.unrealengine.com/t/pixel-streaming-ue-5-7-mac-stream-connects-fine-but-browser-shows-flat-colour-instead-of-the-scene/2730308)
- [UAB thesis: Unreal + AirSim drone swarms in wildfire](https://ddd.uab.cat/pub/tfg/2025/tfg_8718954/SIGNED_TFG_Joan_Segura_Santori.pdf)
- [FireTwin (arXiv 2510.18879)](https://arxiv.org/html/2510.18879)
- [Linköping: Hopsan + Unreal co-simulation](https://ecp.ep.liu.se/index.php/ft/article/download/1188/1253/1709)
- [MathWorks: how Unreal Engine simulation for UAVs works](https://mathworks.com/help/uav/ug/how-3d-simulation-for-uav-works.html)
