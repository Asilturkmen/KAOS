"""FBX denetimi: dosyayı geri okur; parça adı, eksen noktası (Unity ekseni, m), sınır kutusu, üçgen, UV ve malzeme yazar.
blender -b --factory-startup -P denet.py -- dosya.fbx [dosya.fbx...]"""
import bpy, sys
import numpy as np
for f in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f, use_custom_normals=True); print("##", f)
    for o in sorted((o for o in bpy.data.objects if o.type == "MESH"), key=lambda o: o.name):
        W = o.matrix_world; v = np.array([(W @ q.co)[:] for q in o.data.vertices]); u = np.stack([-v[:, 0], v[:, 2], -v[:, 1]], 1); p = W.translation; r = W.to_euler()
        uv = np.zeros(len(o.data.loops) * 2, "f"); o.data.uv_layers[0].data.foreach_get("uv", uv) if o.data.uv_layers else None
        print(f"## {o.name:18s} eksen ({-p.x:.4f}, {p.z:.4f}, {-p.y:.4f}) kutu {u.min(0).round(4).tolist()} .. {u.max(0).round(4).tolist()} üçgen {sum(len(q.vertices) - 2 for q in o.data.polygons)} uv {uv.min():.3f}-{uv.max():.3f} {[m.name for m in o.data.materials]} ölçek {tuple(round(s, 4) for s in W.to_scale())}")
