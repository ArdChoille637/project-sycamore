#!/usr/bin/env python3
"""Write a Bambu Studio project 3MF whose objects carry modifier volumes with their own
settings (used for the vein-aligned membrane, vein_infill.py).

The layout follows Bambu Studio's own writer (libslic3r/Format/bbs_3mf.cpp): each
object in 3D/3dmodel.model is a set of components that point into
3D/Objects/object_<n>.model, one component per volume, and Metadata/model_settings.config
types each volume (normal_part / modifier_part) and holds its settings as metadata.
Only the geometry and the per-volume settings are written: printer, filament and
process presets come from whatever is selected in Bambu Studio when the file is opened.

EXPERIMENTAL: written from the file-format source, not yet opened in Bambu Studio. If
it does not open, or the modifiers are missing from the object list, use the plain
plates in species/3mf/ and the zone table in SPECIES.md.
"""
from __future__ import annotations

import uuid
import zipfile
from xml.sax.saxutils import escape, quoteattr

import numpy as np

APP = "BambuStudio-02.00.00.00"
NS = ('xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
      'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
      'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
      'requiredextensions="p"')
IDENT = "1 0 0 0 1 0 0 0 1 0 0 0"


def _mesh_xml(oid, V, F):
    out = [f'  <object id="{oid}" p:UUID="{uuid.uuid4()}" type="model">', "   <mesh>", "    <vertices>"]
    out += [f'     <vertex x="{x:.5f}" y="{y:.5f}" z="{z:.5f}"/>' for x, y, z in V]
    out += ["    </vertices>", "    <triangles>"]
    out += [f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in F]
    out += ["    </triangles>", "   </mesh>", "  </object>"]
    return out


def write_project(path, objects, title="Project Samara"):
    """objects: [dict(name, V, F, mods=[(name, V, F, {setting: value})])], V in plate
    coordinates (mm, on the bed). Every volume of an object shares the object's frame."""
    model = ['<?xml version="1.0" encoding="UTF-8"?>', f"<model unit=\"millimeter\" xml:lang=\"en-US\" {NS}>",
             f'<metadata name="Application">{APP}</metadata>',
             '<metadata name="BambuStudio:3mfVersion">1</metadata>',
             f"<metadata name=\"Title\">{escape(title)}</metadata>", "<resources>"]
    build = ["<build>"]
    rels = []
    cfg = ['<?xml version="1.0" encoding="UTF-8"?>', "<config>"]
    files = {}
    next_id = 1
    for n, ob in enumerate(objects, start=1):
        V = np.asarray(ob["V"], float)
        c = np.array([(V[:, 0].min() + V[:, 0].max()) / 2, (V[:, 1].min() + V[:, 1].max()) / 2, 0.0])
        vols = [(ob["name"], ob["V"], ob["F"], "normal_part", {})]
        vols += [(nm, Vm, Fm, "modifier_part", st) for nm, Vm, Fm, st in ob.get("mods", [])]
        sub = ['<?xml version="1.0" encoding="UTF-8"?>', f"<model unit=\"millimeter\" xml:lang=\"en-US\" {NS}>",
               f'<metadata name="BambuStudio:3mfVersion">1</metadata>', "<resources>"]
        fname = f"/3D/Objects/object_{n}.model"
        comps, parts = [], []
        for nm, Vv, Fv, kind, st in vols:
            sid = next_id; next_id += 1
            sub += _mesh_xml(sid, np.asarray(Vv, float) - c, np.asarray(Fv, int))
            comps.append(f'   <component p:path="{fname}" objectid="{sid}" p:UUID="{uuid.uuid4()}" '
                         f'transform="{IDENT}"/>')
            p = [f'    <part id="{sid}" subtype="{kind}">',
                 f'      <metadata key="name" value={quoteattr(nm)}/>',
                 '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>']
            p += [f'      <metadata key="{k}" value={quoteattr(str(v))}/>' for k, v in st.items()]
            p.append("    </part>")
            parts += p
        sub += ["</resources>", "<build/>", "</model>"]
        files[fname.lstrip("/")] = "\n".join(sub)
        rels.append(fname)
        oid = next_id; next_id += 1
        model += [f'  <object id="{oid}" p:UUID="{uuid.uuid4()}" type="model">', "   <components>"]
        model += comps + ["   </components>", "  </object>"]
        build.append(f'  <item objectid="{oid}" p:UUID="{uuid.uuid4()}" '
                     f'transform="1 0 0 0 1 0 0 0 1 {c[0]:.5f} {c[1]:.5f} {c[2]:.5f}" printable="1"/>')
        cfg += [f'  <object id="{oid}">', f'    <metadata key="name" value={quoteattr(ob["name"])}/>',
                '    <metadata key="extruder" value="1"/>'] + parts + ["  </object>"]
    model += ["</resources>"] + build + ["</build>", "</model>"]
    cfg.append("</config>")
    ctypes = ('<?xml version="1.0" encoding="UTF-8"?>'
              '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
              '<Default Extension="config" ContentType="application/xml"/>'
              '</Types>')
    root_rels = ('<?xml version="1.0" encoding="UTF-8"?>'
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 '<Relationship Target="/3D/3dmodel.model" Id="rel-1" '
                 'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
    model_rels = ['<?xml version="1.0" encoding="UTF-8"?>',
                  '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    model_rels += [f' <Relationship Target="{f}" Id="rel-{i}" '
                   'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
                   for i, f in enumerate(rels, start=1)]
    model_rels.append("</Relationships>")
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ctypes)
        z.writestr("_rels/.rels", root_rels)
        z.writestr("3D/3dmodel.model", "\n".join(model))
        z.writestr("3D/_rels/3dmodel.model.rels", "\n".join(model_rels))
        for f, txt in files.items():
            z.writestr(f, txt)
        z.writestr("Metadata/model_settings.config", "\n".join(cfg))
