"""Birinci şahıs kolları: insan.py çıktısındaki (blend=) T pozundaki insandan iki kolu alır, sıklaştırır, ön kola burulma kemikleri ekler.
Çalıştır: blender -b --factory-startup -P kollar.py -- <insan.blend> <Kollar.fbx> <gövde rengi.png> [önizleme.blend]
Malzemeler: Mont (kumaş kol), Ten (el). Burulma: lowerarm -> burma_1 (yarım) -> burma_2 (tam), bilek dönünce kol şeker kâğıdı gibi büzülmez.
"""
import bpy, bmesh, sys, math, numpy as np
from mathutils import Matrix
args = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=args[0])
rig = bpy.data.objects["Iskelet"]; o = bpy.data.objects["Insan"]; me = o.data; K = {b.name: np.array(b.head_local) for b in rig.data.bones}
KOL = ("upperarm", "lowerarm", "hand", "index", "middle", "ring", "pinky", "thumb"); ad = {g.index: g.name for g in o.vertex_groups}
kolw = np.zeros(len(me.vertices)); elw = np.zeros(len(me.vertices))
for v in me.vertices:
    for g in v.groups:
        n = ad[g.group].split("_")[0]
        if n in KOL: kolw[v.index] += g.weight
        if n in KOL[2:]: elw[v.index] += g.weight
body = next(i for i, m in enumerate(me.materials) if m.name.endswith("_body"))
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
sil = [f for f in bm.faces if f.material_index != body or np.mean([kolw[v.index] for v in f.verts]) < .5]; bmesh.ops.delete(bm, geom=sil, context="FACES")
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=math.radians(40), angle_shape_threshold=math.radians(40), cmp_uvs=True)
bm.to_mesh(me); bm.free(); me.attributes.remove(me.attributes["custom_normal"]) if "custom_normal" in me.attributes else None
# Kumaş ve ten: manşetin bittiği yer elle bilek ağırlığından ayrılır
me.materials.clear(); [me.materials.append(bpy.data.materials.new(n)) for n in ("Mont", "Ten")]
dl = me.vertices; W = {n: np.zeros(len(dl)) for n in ad.values()}
for v in dl:
    for g in v.groups: W[ad[g.group]][v.index] = g.weight
el = sum(w for n, w in W.items() if n.split("_")[0] in KOL[2:])
for m in list(o.modifiers): o.modifiers.remove(m)
bpy.context.view_layer.objects.active = o; sb = o.modifiers.new("S", "SUBSURF"); sb.levels = 1; sb.uv_smooth = "PRESERVE_BOUNDARIES"; bpy.ops.object.modifier_apply(modifier="S")
# Kemikler: yalnızca kollar + burulma
bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT"); eb = rig.data.edit_bones
for b in list(eb):
    if b.name.split("_")[0] not in KOL: eb.remove(b)
for e in ("_r", "_l"):
    a, b = K["lowerarm" + e], K["hand" + e]
    for i, t in ((1, 0.0), (2, 0.5)):
        n = eb.new(f"burma_{i}{e}"); n.head = a + (b - a) * t; n.tail = a + (b - a) * (t + .4); n.roll = 0; n.parent = eb["lowerarm" + e]
bpy.ops.object.mode_set(mode="OBJECT")
g = {x.name: x for x in o.vertex_groups}
for e in ("_r", "_l"):
    a, b = K["lowerarm" + e][0], K["hand" + e][0]; g1, g2 = o.vertex_groups.new(name="burma_1" + e), o.vertex_groups.new(name="burma_2" + e); L = g["lowerarm" + e]
    for v in o.data.vertices:
        w = next((x.weight for x in v.groups if x.group == L.index), 0)
        if w <= 0: continue
        t = min(1, max(0, (v.co.x - a) / (b - a)))
        w0, w1, w2 = (1 - 2 * t, 2 * t, 0) if t < .5 else (0, 2 - 2 * t, 2 * t - 1); L.add([v.index], w * w0, "REPLACE"); g1.add([v.index], w * w1, "REPLACE"); g2.add([v.index], w * w2, "REPLACE")
for x in list(o.vertex_groups):
    if x.name.split("_")[0] not in KOL + ("burma",): o.vertex_groups.remove(x)
# Malzeme: dokudaki renge bakılır (kumaş mavi/beyaz/lacivert, ten turuncu tonlu)
img = bpy.data.images.load(args[2]); w, h = img.size; px = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)[:, :, :3]; uv = o.data.uv_layers[0].data; n = 0
for p in o.data.polygons:
    u = np.mean([uv[l].uv[:] for l in p.loop_indices], 0); c = px[int(u[1] % 1 * (h - 1)), int(u[0] % 1 * (w - 1))]; x = abs(p.center.x); wr = abs(K["hand_r"][0])
    p.material_index = 1 if x > wr + .03 or (x > wr - .06 and c[0] > c[2] * 1.25 and c[0] > .12) else 0; p.use_smooth = True; n += p.material_index
o.name = o.data.name = "Kollar"; m = o.modifiers.new("Iskelet", "ARMATURE"); m.object = rig
for v in o.data.vertices:
    if not v.groups: print("AGIRLIKSIZ", v.index)
print("KOL", len(o.data.polygons), "ten", n, "ust", np.linalg.norm(K["lowerarm_r"] - K["upperarm_r"]), "on", np.linalg.norm(K["hand_r"] - K["lowerarm_r"]), "bilek", K["hand_r"], "parmak", [round(float(K[f"{f}_01_r"][0] - K["hand_r"][0]), 3) for f in KOL[3:]])
if len(args) > 3: bpy.ops.wm.save_as_mainfile(filepath=args[3])
for x in [y for y in bpy.data.objects if y not in (rig, o)]: bpy.data.objects.remove(x, do_unlink=True)
tur = Matrix.Rotation(math.pi, 4, "Z")
for x in (rig, o): x.data.transform(tur); x.select_set(True)
bpy.context.view_layer.objects.active = rig
bpy.ops.export_scene.fbx(filepath=args[1], use_selection=True, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False, add_leaf_bones=False, bake_space_transform=False); print("BITTI")
