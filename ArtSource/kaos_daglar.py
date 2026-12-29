"""Tek çizim ve çarpışma ağı, bir halka albedosu ve beş yardımcı doku.
blender -b --factory-startup -P ArtSource/kaos_daglar.py -- Assets/KAOS/Map/Daglar.fbx Assets/KAOS/Map/Daglar.png
Doku aşaması sistem Python'unda numpy ve opencv-python kullanır.
"""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import bpy
import numpy as np


def model(veri, hedef):
    with np.load(veri) as data:
        pts, quads, tris = data["points"], data["quads"], data["triangles"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me = bpy.data.meshes.new("Daglar")
    me.from_pydata(pts[:, :3].tolist(), [], quads.tolist() + tris.tolist())
    ids = np.empty(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", ids)
    uv = pts[ids, 3:].astype(np.float32)
    for yuz in (uv[:quads.size].reshape(-1, 4, 2), uv[quads.size:].reshape(-1, 3, 2)):
        # Dikişin son yüzünde U=0 yerine U=1. Geometri tek parça.
        u = yuz[..., 0]
        u[(u.max(axis=1, keepdims=True) - u) > .5] += 1
    me.uv_layers.new(name="UV").data.foreach_set("uv", uv.ravel())
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    me.update()
    assert len(tris) + 2 * len(quads) <= 160000
    me.materials.append(bpy.data.materials.new("Daglar"))
    obj = bpy.data.objects.new("Daglar", me)
    bpy.context.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.fbx(filepath=str(hedef), use_selection=True, axis_forward="-Z", axis_up="Y",
                             bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL",
                             mesh_smooth_type="OFF", bake_anim=False)


out, tex = [Path(arg).resolve() for arg in sys.argv[sys.argv.index("--") + 1:][:2]]
with tempfile.TemporaryDirectory() as tmp:
    ag = Path(tmp) / "dag.npz"
    python = ["py", "-3"] if sys.platform == "win32" else ["python3"]
    subprocess.run([*python, Path(__file__).parent / "dag/arazi.py", ag], check=True)
    model(ag, out)
    for img in ag.parent.glob("Dag*.png"):
        shutil.copyfile(img, tex if img.name == "Daglar.png" else tex.with_name(img.name))
