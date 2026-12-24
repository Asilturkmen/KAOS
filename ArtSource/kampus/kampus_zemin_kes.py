"""Zemin.fbx'ten, sonradan kaplanan alanların (kampus_zemin_ek.KES) içinde kalan eski kaldırım kenarlarını siler. Kaç kez çalıştırılsa aynı sonucu verir.
  blender -b --factory-startup -P kampus_zemin_kes.py -- <zemin_ek_kes.json> <.../Kampus/Models/Zemin.fbx>"""
import bpy, bmesh, json, sys
A = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=A[1]); K = [q for p in json.load(open(A[0])) for q in p]; KUT = [(min(x for x, _ in q), min(y for _, y in q), max(x for x, _ in q), max(y for _, y in q)) for q in K]; sil = 0
def icinde(x, y):
    for q, (a, b, c, d) in zip(K, KUT):
        if a < x < c and b < y < d:
            ic = False
            for (x0, y0), (x1, y1) in zip(q, q[1:]): ic ^= (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0
            if ic: return True
    return False
bpy.ops.object.select_all(action="SELECT"); bpy.context.view_layer.objects.active = bpy.data.objects[0]; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for o in [o for o in bpy.data.objects if o.type == "MESH"]:
    if o.name.startswith("Zemin_Bordur"):
        b = bmesh.new(); b.from_mesh(o.data); M = o.matrix_world; F = [f for f in b.faces if (lambda c: icinde(-c.x, -c.y))(M @ f.calc_center_median())]   # dışa aktarırken x ve y ters çevrilmişti
        if F: sil += len(F); bmesh.ops.delete(b, geom=F, context="FACES"); b.to_mesh(o.data)
        b.free()
    o.select_set(True)
if sil: bpy.ops.export_scene.fbx(filepath=A[1], use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False)
print("KESİLDİ", sil, "yüzey")
