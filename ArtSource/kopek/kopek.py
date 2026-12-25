"""Sivas kangalı: yontulmuş gövde, iskelet, deri ağırlıkları. Hareketi Unity'de kod verir (KopekGovde.cs).
Çalıştır: blender -b --factory-startup -P ArtSource/kopek/kopek.py -- <önbellek klasörü> [fbx=<çıktı.fbx>] [resim=<önizleme.png>]
Eksen: x sağ, y ileri, z yukarı, metre."""
import bpy, sys, os, math, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from yontu import *
args = sys.argv[sys.argv.index("--") + 1:]; opt = dict(a.split("=", 1) for a in args[1:] if "=" in a)
bpy.ops.wm.read_factory_settings(use_empty=True)

COLORS = {"KopekKurk": ((.50, .33, .17), .85, 0), "KopekMaske": ((.022, .018, .017), .75, 0), "KopekKrem": ((.70, .56, .38), .85, 0), "KopekBurun": ((.008, .008, .010), .22, 0), "KopekDis": ((.80, .72, .54), .28, 0),
          "KopekEt": ((.26, .030, .035), .30, 0), "KopekGoz": ((1.0, .30, .02), .3, 3.0), "KopekTasma": ((.10, .095, .09), .45, 0), "KopekMetal": ((.42, .42, .45), .32, 0)}
mats = {}
for n, (c, r, em) in COLORS.items():
    m = bpy.data.materials.new(n); m.use_nodes = True; m.diffuse_color = (*c, 1); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = r; b.inputs["Metallic"].default_value = .85 if n == "KopekMetal" else 0
    if em: b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = em
    mats[n] = m

# ---------------------------------------------------------------- iskelet (sağ taraf, sol aynası)
B = {"Kalca": ((0, -.43, .70), (0, -.10, .735)), "Bel": ((0, -.10, .735), (0, .16, .72)), "Gogus": ((0, .16, .72), (0, .38, .79)), "Boyun": ((0, .38, .79), (0, .60, 1.00)),
     "Kafa": ((0, .60, 1.00), (0, .95, .945)), "Cene": ((0, .665, .935), (0, .90, .885)), "Kuyruk1": ((0, -.52, .75), (0, -.655, .86)), "Kuyruk2": ((0, -.655, .86), (0, -.62, 1.03)), "Kuyruk3": ((0, -.62, 1.03), (0, -.41, 1.00)),
     "OnUst_r": ((.105, .325, .655), (.118, .225, .425)), "OnAlt_r": ((.118, .225, .425), (.112, .265, .145)), "OnPati_r": ((.112, .265, .145), (.112, .33, .02)),
     "ArkaUst_r": ((.095, -.41, .66), (.122, -.275, .42)), "ArkaAlt_r": ((.122, -.275, .42), (.112, -.505, .225)), "ArkaPati_r": ((.112, -.505, .225), (.112, -.435, .02)), "Kulak_r": ((.096, .592, 1.080), (.182, .624, .955))}
PARENT = {"Kalca": None, "Bel": "Kalca", "Gogus": "Bel", "Boyun": "Gogus", "Kafa": "Boyun", "Cene": "Kafa", "Kuyruk1": "Kalca", "Kuyruk2": "Kuyruk1", "Kuyruk3": "Kuyruk2",
          "OnUst_r": "Gogus", "OnAlt_r": "OnUst_r", "OnPati_r": "OnAlt_r", "ArkaUst_r": "Kalca", "ArkaAlt_r": "ArkaUst_r", "ArkaPati_r": "ArkaAlt_r", "Kulak_r": "Kafa"}
BONES, PAR = {}, {}
for n, (a, b) in B.items():
    BONES[n] = (np.array(a), np.array(b)); PAR[n] = PARENT[n]
    if n.endswith("_r"):
        s = np.array([-1, 1, 1]); BONES[n[:-2] + "_l"] = (np.array(a) * s, np.array(b) * s); p = PARENT[n]; PAR[n[:-2] + "_l"] = p[:-2] + "_l" if p.endswith("_r") else p

# ---------------------------------------------------------------- gövde
def coat(P):
    Q = mirror(P); x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    d = ellipsoid(P, (0, .20, .665), (.172, .285, .205))                                     # derin göğüs kafesi
    d = smin(d, ellipsoid(P, (0, -.12, .695), (.138, .29, .138)), .10)                      # karın
    d = smin(d, ellipsoid(P, (0, -.40, .690), (.142, .172, .142)), .09)                     # sağrı
    d = smin(d, ellipsoid(Q, (.085, .30, .69), (.080, .13, .16)), .05)                    # kürek kası
    d = smin(d, tube(P, [(0, .27, .755, .165), (0, .42, .850, .148), (0, .555, .975, .122)]), .08)   # boyun
    # bacaklar
    front = tube(Q, [(.095, .315, .66, .088), (.116, .235, .43, .060), (.114, .25, .29, .047), (.112, .265, .15, .040), (.112, .278, .075, .040)])
    d = smin(d, front, .045)
    rear = tube(Q, [(.085, -.40, .655, .122), (.115, -.315, .48, .088), (.120, -.30, .41, .063), (.115, -.42, .29, .044), (.112, -.498, .225, .038), (.112, -.485, .12, .034), (.112, -.472, .06, .036)])
    d = smin(d, rear, .045)
    for px, py in ((.112, .315), (.112, -.435)):
        paw = ellipsoid(Q, (px, py, .036), (.054, .070, .040))
        for t in (-.026, 0, .026): paw = smin(paw, ellipsoid(Q, (px + t, py + .046 - abs(t) * .35, .028), (.0165, .034, .026)), .008)
        d = smin(d, paw, .022)
    # kuyruk
    d = smin(d, tube(P, [(0, -.50, .735, .048), (0, -.615, .80, .047), (0, -.672, .91, .054), (0, -.635, 1.025, .058), (0, -.53, 1.075, .055), (0, -.43, 1.035, .042), (0, -.385, .975, .016)]), .04)
    # kafa: geniş kafatası, güçlü çene kası, uzun burun
    head = ellipsoid(P, (0, .610, 1.020), (.118, .128, .084))
    head = smin(head, ellipsoid(Q, (.078, .635, .965), (.054, .078, .062)), .03)
    muz = box(P, (0, .815, .978), (.053, .125, .036), .030); muz = smin(muz, ellipsoid(P, (0, .735, .985), (.074, .075, .048)), .03)
    head = smin(head, muz, .035)
    head = smin(head, tube(Q, [(.020, .725, 1.050, .012), (.050, .712, 1.055, .017), (.077, .675, 1.043, .012)]), .014)                 # çatık kaş
    head = smax(head, -ellipsoid(Q, (.049, .728, 1.022), (.021, .022, .013)), .008)                                            # göz çukuru
    wr = np.sin((y - z * .9) * 230) * smooth(.735, .765, y) * smooth(.87, .83, y) * smooth(.965, .985, z); head = head - .0024 * wr        # hırlarken kırışan burun
    head = smax(head, -box(P, (0, .845, .926), (.034, .125, .018), .008), .008)                                                    # ağzın üst boşluğu
    d = smin(d, head, .045)
    ruff = np.sin(y * 71 + z * 47 + np.sin(x * 60) * 1.4) * np.sin(z * 83 - y * 29) * smooth(.12, .02, np.abs(y - .40)) * smooth(.60, .72, z) * .0065
    return d - ruff + .0016 * wrinkle(P, 5, 95, 6)

def ear(P):
    """Başın yanından sarkan, ucu yuvarlak üçgen kulak."""
    a, b = V(.092, .590, 1.088), V(.186, .625, .945); L = np.linalg.norm(b - a); ax = (b - a) / L; q = P - a; t = q @ ax; k = clamp(t / L)
    side = V(-.12, 1, .10); side = side - ax * (side @ ax); side /= np.linalg.norm(side); f = np.cross(ax, side); u = q @ side; v = q @ f
    w = .054 * np.sqrt(np.maximum(1 - k ** 2.2, 0)) + .004; plate = smax(np.abs(u) - w, np.abs(v + .30 * u * u / .05 + .012 * np.sin(k * 3.1)) - .0085, .008); return smax(plate, np.maximum(-t - .012, t - L), .008)

def jaw(P):
    d = smin(tube(mirror(P), [(.046, .675, .935, .024), (.038, .77, .905, .019), (.022, .885, .892, .0165)]), box(P, (0, .80, .896), (.032, .105, .010), .009), .014)
    return smin(d, ellipsoid(P, (0, .895, .892), (.030, .026, .017)), .012)

def gum(P): return np.minimum(box(P, (0, .820, .945), (.034, .100, .006), .005), box(P, (0, .81, .909), (.029, .098, .006), .005))
def tongue(P):
    y = P[..., 1]; Q = P.copy(); Q[..., 2] = Q[..., 2] - .006 * np.sin((y - .70) * 22); return box(Q, (0, .815, .919), (.021, .095, .0055), .005) + .003 * smooth(.006, 0, np.abs(P[..., 0]))
def cone(P, a, b, r): return tube(P, [(*a, r), ((a[0] * .6 + b[0] * .4), (a[1] * .6 + b[1] * .4) + .001, (a[2] * .6 + b[2] * .4), r * .82), (*b, .0012)], 4)
def upper_teeth(P):
    Q = mirror(P); d = cone(Q, (.031, .905, .946), (.033, .914, .893), .0095)
    for y, h in ((.872, .020), (.846, .024), (.818, .027), (.788, .024), (.76, .018)): d = np.minimum(d, cone(Q, (.036, y, .944), (.038, y - .002, .944 - h), .0085))
    for x, h in ((.007, .017), (.020, .020)): d = np.minimum(d, cone(Q, (x, .931, .945), (x, .934, .945 - h), .0062))
    return d
def lower_teeth(P):
    Q = mirror(P); d = cone(Q, (.024, .888, .903), (.027, .899, .950), .0085)
    for y, h in ((.856, .018), (.83, .021), (.80, .023), (.77, .019)): d = np.minimum(d, cone(Q, (.029, y, .904), (.030, y - .002, .904 + h), .0078))
    for x, h in ((.006, .014), (.016, .016)): d = np.minimum(d, cone(Q, (x, .906, .903), (x, .909, .903 + h), .0055))
    return d
def nose(P):
    Q = mirror(P); d = smin(ellipsoid(P, (0, .938, .990), (.026, .019, .017)), ellipsoid(Q, (.015, .936, .984), (.013, .016, .013)), .008); return smax(d, -ellipsoid(Q, (.013, .955, .984), (.0055, .010, .0050)), .003)
def eye(P): return ellipsoid(P, (.050, .724, 1.0215), (.0155, .0135, .0098))
def pupil(P): return ellipsoid(P, (.0535, .7365, 1.0215), (.0040, .0030, .0075))
def claws(P):
    Q = mirror(P); d = None
    for py in (.315, -.435):
        for t in (-.026, 0, .026):
            c = cone(Q, (.112 + t, py + .072 - abs(t) * .35, .024), (.112 + t * 1.1, py + .100 - abs(t) * .35, .006), .0068); d = c if d is None else np.minimum(d, c)
    return d
AX = np.array([0, .72, .69]); AX /= np.linalg.norm(AX); C0 = np.array([0, .462, .888])
def _ring(P):
    q = P - C0.astype(np.float32); t = q @ AX.astype(np.float32); u = q[..., 0]; v = q @ np.cross(AX, [1, 0, 0]).astype(np.float32); return np.sqrt(u * u + (v * .93) ** 2), t, np.arctan2(v, u)
def collar(P):
    r, t, _ = _ring(P); return smax(np.abs(r - .150) - .0085, np.abs(t) - .024, .005)
def studs(P):
    n = 14; r, t, a = _ring(P); a = (np.round(a / (2 * np.pi / n)) * (2 * np.pi / n) - a); q = np.stack([r * np.cos(a), r * np.sin(a), t], -1)
    s = tube(q, [(.154, 0, 0, .0125), (.218, 0, 0, .001)]); return s

parts = [("Kurk", "KopekKurk", coat, (-.24, -.92, -.01), (.24, .99, 1.22), .0085, 8200, "deri", False), ("Kulak", "KopekMaske", ear, (.05, .49, .91), (.23, .72, 1.13), .0045, 300, "Kulak", True),
         ("CeneKurk", "KopekKurk", jaw, (-.08, .63, .86), (.08, .94, .97), .005, 500, "Cene", False), ("DisEtiUst", "KopekEt", lambda P: box(P, (0, .820, .945), (.034, .100, .006), .005), (-.05, .70, .93), (.05, .96, .96), .004, 120, "Kafa", False),
         ("DisEtiAlt", "KopekEt", lambda P: box(P, (0, .81, .909), (.029, .098, .006), .005), (-.05, .69, .895), (.05, .93, .925), .004, 120, "Cene", False), ("Dil", "KopekEt", tongue, (-.04, .70, .90), (.04, .93, .94), .0035, 200, "Cene", False),
         ("DisUst", "KopekDis", upper_teeth, (-.055, .74, .88), (.055, .95, .96), .0022, 620, "Kafa", False), ("DisAlt", "KopekDis", lower_teeth, (-.045, .75, .89), (.045, .925, .96), .0022, 460, "Cene", False),
         ("Burun", "KopekBurun", nose, (-.04, .90, .96), (.04, .97, 1.02), .003, 260, "Kafa", False), ("Goz", "KopekGoz", eye, (.025, .70, 1.0), (.075, .75, 1.04), .002, 120, "Kafa", True), ("Bebek", "KopekBurun", pupil, (.045, .73, 1.01), (.062, .743, 1.033), .001, 60, "Kafa", True),
         ("Tirnak", "KopekBurun", claws, (-.17, -.42, -.005), (.17, .43, .04), .003, 420, "deri", False), ("Tasma", "KopekTasma", collar, (-.19, .26, .68), (.19, .66, 1.09), .005, 420, "Boyun", False), ("Civi", "KopekMetal", studs, (-.25, .21, .63), (.25, .72, 1.15), .0045, 480, "Boyun", False)]
objs = sculpt(parts, mats, args[0], globals(), job=opt.get("is"))
if "is" in opt: sys.exit()

# kara maske, krem göğüs, karın ve patiler: yüzler yerine göre boyanır
for o in objs:
    if o.name not in ("Kurk", "CeneKurk"): continue
    o.data.materials.append(mats["KopekMaske"]); o.data.materials.append(mats["KopekKrem"])
    for p in o.data.polygons:
        x, y, z = p.center; x = abs(x); j = .007 * math.sin(y * 90 + z * 70 + x * 50)
        mask = y > .665 + j + max(0, z - 1.00) * .75 and z > .80; tip = y < -.30 and z > .90 and y > -.52 + j
        cream = z < .13 + j or (y > .33 + j and z < .74 + j and x < .075 + j and z > .48) or (x < .10 and z < .60 + j and abs(y) < .30 and p.normal.z < -.45)
        p.material_index = 1 if mask or tip else 2 if cream else 0

# ---------------------------------------------------------------- iskelet ve ağırlıklar
arm = bpy.data.armatures.new("Iskelet"); rig = bpy.data.objects.new("Kopek", arm); bpy.context.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode="EDIT")
for n, (a, b) in BONES.items(): e = arm.edit_bones.new(n); e.head, e.tail = a, b
for n, p in PAR.items():
    if p: arm.edit_bones[n].parent = arm.edit_bones[p]
bpy.ops.object.mode_set(mode="OBJECT")
def seg(P, a, b): ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); return np.linalg.norm(P - a - t[:, None] * ab, axis=1)
THICK = {"Kalca": .10, "Bel": .10, "Gogus": .17, "Boyun": .13, "Kafa": .10, "OnUst": .06, "ArkaUst": .085, "OnAlt": .035, "ArkaAlt": .035, "OnPati": .03, "ArkaPati": .03, "Kuyruk1": .045, "Kuyruk2": .055, "Kuyruk3": .05}
def skin(P):
    names = [n for n in BONES if n.split("_")[0] in THICK]; D = []
    for n in names:
        d = seg(P, *BONES[n]) - THICK[n.split("_")[0]]
        if n[-2:] in ("_r", "_l"):
            s = 1 if n.endswith("_r") else -1; d = d + np.clip(-P[:, 0] * s + .01, 0, 1) * 4
            if "Ust" in n: d = d + smooth(.60, .74, P[:, 2]) * .10
        D.append(d)
    D = np.stack(D, 1); W = np.exp(-(D - D.min(1, keepdims=True)) / .017); return {n: W[:, i] for i, n in enumerate(names)}
for o in objs:
    P = np.array([v.co for v in o.data.vertices]); b = o["bag"]; left = P[:, 0].mean() < 0
    if b == "deri": W = skin(P)
    elif b == "Kulak": k = smooth(1.085, 1.045, P[:, 2]); W = {"Kulak" + ("_l" if left else "_r"): k, "Kafa": 1 - k}
    elif o.name == "CeneKurk": k = smooth(.655, .69, P[:, 1]); W = {"Cene": k, "Kafa": 1 - k}
    else: W = {b: np.ones(len(P))}
    names = list(W); M = np.stack([W[n] for n in names], 1); order = np.argsort(-M, 1)[:, 4:]
    if order.shape[1]: np.put_along_axis(M, order, 0, 1)
    M[M < .01] = 0; M /= M.sum(1, keepdims=True)
    for i, n in enumerate(names):
        nz = np.nonzero(M[:, i])[0]
        if len(nz) == 0: continue
        g = o.vertex_groups.new(name=n)
        for v in nz: g.add([int(v)], float(M[v, i]), "REPLACE")
for x in bpy.context.selected_objects: x.select_set(False)
for o in objs: o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); body = bpy.context.object; body.name = body.data.name = "KopekGovde"; body.parent = rig; m = body.modifiers.new("Iskelet", "ARMATURE"); m.object = rig
print("TOPLAM ucgen", sum(len(p.vertices) - 2 for p in body.data.polygons), "malzeme", [s.material.name for s in body.material_slots])

if "resim" in opt:
    from mathutils import Vector, Euler
    pose = opt.get("poz") == "1"
    if pose:
        for n, a in {"Cene": -26, "Kafa": 8, "Boyun": -10}.items(): pb = rig.pose.bones[n]; pb.rotation_mode = "XYZ"; ax = pb.bone.matrix_local.to_3x3().inverted() @ Vector((1, 0, 0)); from mathutils import Matrix; pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = Matrix.Rotation(math.radians(a), 3, ax).to_quaternion()
    sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE" if "BLENDER_EEVEE" in [i.identifier for i in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE_NEXT"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .52, .6, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .9
    s = bpy.data.lights.new("g", "SUN"); s.energy = 4.5; so = bpy.data.objects.new("g", s); so.rotation_euler = Euler((.7, .25, 2.4)); sc.collection.objects.link(so)
    bpy.ops.mesh.primitive_plane_add(size=8); bpy.context.object.data.materials.append(bpy.data.materials.new("z"))
    c = bpy.data.cameras.new("k"); co = bpy.data.objects.new("k", c); sc.collection.objects.link(co); sc.camera = co; sc.render.resolution_x, sc.render.resolution_y = 800, 620
    for i, (p, t, f) in enumerate([((3.0, .05, .8), (0, .08, .62), 50), ((1.35, 2.3, .95), (0, .15, .65), 50), ((.55, 1.75, .92), (0, .72, .97), 60), ((-1.6, -2.1, 1.3), (0, 0, .6), 50)]):
        co.location = p; co.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler(); c.lens = f; sc.render.filepath = opt["resim"].replace(".png", f"{i}.png"); bpy.ops.render.render(write_still=True)

if "fbx" in opt:
    from mathutils import Matrix
    far = body.copy(); far.data = body.data.copy(); far.name = far.data.name = "KopekUzak"; bpy.context.collection.objects.link(far)      # uzaktan çizilen sade hâli
    d = far.modifiers.new("d", "DECIMATE"); d.ratio = 1500 / sum(len(p.vertices) - 2 for p in far.data.polygons)
    for x in bpy.context.selected_objects: x.select_set(False)
    far.select_set(True); bpy.context.view_layer.objects.active = far; bpy.ops.object.modifier_move_to_index(modifier="d", index=0); bpy.ops.object.modifier_apply(modifier="d")
    t = Matrix.Rotation(math.pi, 4, "Z"); body.data.transform(t); far.data.transform(t); rig.data.transform(t)   # Unity'de ileri = Blender'da -y
    for x in bpy.context.selected_objects: x.select_set(False)
    rig.select_set(True); body.select_set(True); far.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=opt["fbx"], use_selection=True, axis_forward="-Z", axis_up="Y", apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False, add_leaf_bones=False, bake_space_transform=False)
    print("AKTARILDI")
