"""Blender -b -t 5 -P ArtSource/arac/model_kontrol.py -- <klasör> Spor [uret] [ciz] [orta] [referans klasörü]
FBX'i yeniden okur. Yakın modelde 4 teker, direksiyon, ışıklar ve opsiyonel eki de sayar.
"""
from pathlib import Path
import sys
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
folder, name, *args = sys.argv[sys.argv.index("--")+1:]
folder = Path(folder).resolve()
folder.mkdir(parents=True, exist_ok=True)
if "uret" in args:
    import otomobil
    otomobil.uret(name)
    otomobil.P.aktar(str(folder / (name+".fbx")), str(folder / (name+".txt")))


def oku(root):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.wm.fbx_import(filepath=str(root / (name+".fbx")))
    parca = {}
    sayi = 0
    for o in bpy.context.scene.objects:
        me = o.data
        assert o.name == me.name
        p = np.empty(len(me.vertices)*3, np.float32)
        me.vertices.foreach_get("co", p)
        assert np.isfinite(p).all() and me.uv_layers.active
        parca[o.name] = tuple(m.name for m in me.materials)
        u = len(me.loop_triangles)
        if not o.name.endswith(("_L1", "_L2")):
            sayi += u * (4 if o.name.endswith("_Teker") else 1)
        else:
            print(o.name, u)
    print(name, "YAKIN", sayi, "NESNE", len(parca))
    return parca, (root / (name+".txt")).read_text().splitlines(), sayi


ref = Path(args[-1]) if args and args[-1] not in ("uret", "ciz", "orta") else None
if ref:
    eski, old, _ = oku(ref)
pieces, lines, count = oku(folder)
if ref:
    assert old == lines, set(lines).symmetric_difference(old)
    assert pieces == eski, [(ad, pieces.get(ad), eski.get(ad)) for ad in set(pieces) | set(eski)
                             if pieces.get(ad) != eski.get(ad)]
    print("Noktalar, pivotlar, mesh ve malzeme adlari ayni")


def ciz():
    import onizle
    sc = bpy.context.scene
    for o in list(sc.objects):
        o.hide_render = o.name.endswith(("_L1", "_L2", "_Stop", "_Far", "_Teker", "_Taksi", "_Guvenlik"))
    for row in lines:
        label, x, y, z, _ = row.split()
        tag = label.removeprefix("Parca_")
        if tag.startswith("Teker"):
            o = bpy.data.objects[name+"_Teker"].copy()
            sc.collection.objects.link(o)
            o.hide_render = False
            if float(x) < 0:
                o.matrix_world = Matrix.Rotation(math.pi, 4, "Z") @ o.matrix_world
        elif tag == "Kapi" or tag == "Direksiyon" or label.startswith("Parca_"):
            o = bpy.data.objects[name+"_"+tag]
            if tag == "Direksiyon":
                o.matrix_world = Matrix.Rotation(math.radians(-62), 4, "X") @ o.matrix_world
        else:
            continue
        o.location = (-float(x), -float(z), float(y))
    onizle.kur((.63, .023, .013) if name == "Spor" else (.055, .15, .32))
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 5
    sc.cycles.max_bounces = 2
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "Khronos PBR Neutral"
    sc.render.resolution_x, sc.render.resolution_y = 1024, 576
    for x, y, z, w, h, power in ((3, -3, 6, 5, 1.4, 370), (-4, 3, 4, 6, 1, 560)):
        bpy.ops.object.light_add(type="AREA", location=(x, y, z))
        o = bpy.context.object
        o.rotation_euler = (-o.location).to_track_quat("-Z", "Y").to_euler()
        o.data.shape = "RECTANGLE"
        o.data.size, o.data.size_y, o.data.energy = w, h, power
    bpy.ops.object.camera_add()
    cam = sc.camera = bpy.context.object
    for view, angle, height in [("on", -38, 1.97), ("arka", 136, 1.68), ("yan", -90, 1.05)]:
        az = math.radians(angle)
        cam.location = (-math.sin(az)*7, -math.cos(az)*7, height)
        cam.rotation_euler = (Vector((0, 0, .66))-cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = 38 if name == "Pikap" else 44
        sc.render.filepath = str(folder / (name+"-"+view+".png"))
        if "ciz" in args:
            bpy.ops.render.render(write_still=True)
        if "orta" in args and view == "on":
            gorunum = [(o,o.hide_render) for o in sc.objects if o.name.startswith(name)]
            for o,_ in gorunum:
                o.hide_render = o.name != name+"_L1"
            sc.render.filepath = str(folder / (name+"-orta.png"))
            bpy.ops.render.render(write_still=True)
            for o, gizli in gorunum:
                o.hide_render = gizli


if "ciz" in args or "orta" in args:
    ciz()
if ref:
    assert count <= 25000
