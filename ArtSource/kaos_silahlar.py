"""KAOS silah modellerini üretir (karakter ve eller: kaos_karakter.py).
Çalıştır: blender -b -P ArtSource/kaos_silahlar.py -- Assets/KAOS/Core/Models/Silahlar.fbx [önizleme klasörü]
Ölçüler Unity ekseninde yazılır: x sağ, y yukarı, z ileri, birim metre.
"""
import bpy, math, sys
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)

PALETTE = {
    "Krem": (0.90, 0.84, 0.72), "Koyu": (0.045, 0.045, 0.06), "Metal": (0.2, 0.21, 0.25),
    "Turuncu": (1.0, 0.28, 0.04), "Kirmizi": (0.72, 0.07, 0.05), "Isik": (0.05, 0.9, 0.75), "Vizor": (0.01, 0.012, 0.02),
}
mats = {}
for name, c in PALETTE.items():
    m = bpy.data.materials.new(name); m.diffuse_color = (*c, 1); m.use_nodes = True
    b = m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = 0.45
    if name == "Isik": b.inputs["Emission Color"].default_value = (*c, 1); b.inputs["Emission Strength"].default_value = 3
    if name == "Vizor": b.inputs["Roughness"].default_value = 0.08
    mats[name] = m


def B(p):
    return Vector((-p[0], -p[2], p[1]))


parts = []


def add(obj, mat, bevel=0.0, seg=3, angle=40):
    obj.data.materials.clear(); obj.data.materials.append(mats[mat])
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True); bpy.context.view_layer.objects.active = obj
    if obj.type != "MESH": bpy.ops.object.convert(target="MESH"); obj = bpy.context.object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    if bevel:
        mod = obj.modifiers.new("b", "BEVEL"); mod.width = bevel; mod.segments = seg; mod.limit_method = "ANGLE"; mod.angle_limit = math.radians(35)
        bpy.ops.object.modifier_apply(modifier="b")
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle))
    parts.append(obj)
    return obj


def plate(points, width, mat, bevel=0.006, x=0.0):
    """Yandan görünüşü (z, y) noktalarıyla verilen, x yönünde kalınlığı olan parça."""
    n = len(points)
    verts = [B((x - width / 2, y, z)) for z, y in points] + [B((x + width / 2, y, z)) for z, y in points]
    faces = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    me = bpy.data.meshes.new("p"); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new("p", me); bpy.context.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode="OBJECT")
    return add(o, mat, bevel)


def box(c, s, mat, bevel=0.01, seg=3):
    x, y, z = c; w, h, d = (v / 2 for v in s)
    return plate([(z - d, y - h), (z + d, y - h), (z + d, y + h), (z - d, y + h)], s[0], mat, bevel, x)


def tube(points, radii, mat, res=6):
    """Noktalardan geçen, ucu yuvarlak, kalınlığı değişen boru (parmak, kol, bacak)."""
    if not isinstance(radii, (list, tuple)): radii = [radii] * len(points)
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 1.0; cu.bevel_resolution = res; cu.resolution_u = 6
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(points) - 1)
    for bp, p, r in zip(sp.bezier_points, points, radii):
        bp.co = B(p); bp.radius = r; bp.handle_left_type = bp.handle_right_type = "AUTO"
    o = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(o)
    add(o, mat, angle=60)
    ball(points[0], radii[0], mat); ball(points[-1], radii[-1], mat)


def ball(c, r, mat, seg=24):
    r = (r, r, r) if not isinstance(r, (tuple, list)) else r
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=B(c))
    o = bpy.context.object; o.scale = (r[0], r[2], r[1])
    return add(o, mat, angle=80)


def cyl(a, b, r1, mat, r2=None, bevel=0.002, verts=24):
    a, b = B(a), B(b); d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r1 if r2 is None else r2, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object; o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return add(o, mat, bevel, 2)


def ring(c, r, thick, mat, axis="z", scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=thick, major_segments=36, minor_segments=10, location=B(c))
    o = bpy.context.object
    if axis == "z": o.rotation_euler = (math.pi / 2, 0, 0)
    if axis == "x": o.rotation_euler = (0, math.pi / 2, 0)
    o.scale = scale
    return add(o, mat, angle=80)


def finish(name, pivot=(0, 0, 0)):
    """Eklenen parçaları tek mesh yapar, pivot noktasını sıfıra taşır."""
    global parts
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = bpy.context.object; o.name = o.data.name = name
    o.data.transform(__import__("mathutils").Matrix.Translation(-B(pivot))); o.location = (0, 0, 0)
    parts = []
    return o


# ------------------------------------------------------------------ Tüfek
def rifle():
    plate([(-.10, .02), (-.085, .066), (-.03, .08), (.20, .08), (.30, .068), (.335, .045), (.335, -.012), (.24, -.026), (.02, -.032), (-.08, -.026)], .056, "Krem", .01)
    plate([(-.095, -.018), (.235, -.018), (.225, -.05), (.17, -.058), (.0, -.055), (-.075, -.046)], .046, "Koyu", .006)
    plate([(-.05, -.045), (.012, -.045), (.0, -.1), (-.022, -.162), (-.072, -.155), (-.058, -.1)], .038, "Koyu", .011)
    # Tetik korkuluğu ve tetik
    tube([(.0, -.052, .012), (.0, -.092, .02), (.0, -.096, .058), (.0, -.055, .078)], .0045, "Koyu", 3)
    plate([(.038, -.05), (.05, -.05), (.046, -.07), (.052, -.084), (.043, -.082), (.036, -.066)], .009, "Turuncu", .002)
    # Dipçik
    plate([(-.09, .052), (-.09, -.014), (-.17, -.02), (-.275, -.082), (-.318, -.082), (-.318, .05), (-.21, .058)], .042, "Krem", .011)
    plate([(-.16, .026), (-.16, .004), (-.215, -.012), (-.27, -.045), (-.27, .026)], .047, "Koyu", .006)
    plate([(-.312, -.088), (-.336, -.084), (-.340, -.02), (-.336, .05), (-.312, .056)], .046, "Koyu", .009)
    # El kundağı, soğutma yarıkları ve namlu
    plate([(.325, .058), (.325, -.012), (.49, -.004), (.525, .012), (.525, .042), (.505, .056)], .05, "Koyu", .009)
    for i in range(4):
        box((0, .03, .365 + i * .036), (.056, .012, .018), "Metal", .003, 2)
    cyl((0, .027, .50), (0, .027, .66), .0125, "Metal")
    cyl((0, .027, .625), (0, .027, .715), .023, "Koyu", bevel=.005)
    cyl((0, .027, .640), (0, .027, .652), .0255, "Turuncu")
    cyl((0, .027, .712), (0, .027, .718), .014, "Vizor")
    # Işıklı şerit, vidalar, boş kovan kapağı
    plate([(.07, .045), (.085, .053), (.29, .050), (.30, .043), (.285, .038), (.08, .038)], .0605, "Isik", .002)
    for z, y in ((-.06, .012), (.05, .005), (.22, .004)):
        cyl((-.031, y, z), (.031, y, z), .0085, "Metal", verts=16)
    box((.027, .02, .135), (.008, .024, .07), "Koyu", .003)
    # Üst ray ve halka nişangâh
    box((0, .086, .13), (.026, .012, .34), "Koyu", .003)
    for i in range(9): box((0, .094, -.02 + i * .037), (.024, .006, .014), "Koyu", .002, 2)
    box((0, .101, .06), (.034, .014, .06), "Koyu", .004)
    ring((0, .138, .06), .031, .0052, "Koyu", scale=(1, 1, 1))
    ring((0, .138, .053), .029, .0018, "Turuncu")
    finish("Tufek_Govde")
    # Şarjör ayrı: şarjör değiştirirken hareket eder
    plate([(.095, -.035), (.165, -.035), (.175, -.10), (.20, -.175), (.193, -.185), (.135, -.200), (.126, -.195), (.103, -.11)], .032, "Turuncu", .007)
    plate([(.126, -.182), (.203, -.162), (.208, -.178), (.132, -.202)], .038, "Koyu", .004)
    for y in (-.085, -.115, -.145): box((0, y, .143 + (-.085 - y) * .32), (.0345, .007, .045), "Koyu", .002, 2)
    finish("Tufek_Sarjor")


# ------------------------------------------------------------------ Tabanca
def pistol():
    plate([(-.045, -.004), (.18, -.004), (.18, -.028), (.10, -.034), (.03, -.036), (-.05, -.03)], .034, "Koyu", .006)
    plate([(-.052, -.015), (.018, -.022), (.004, -.09), (-.008, -.142), (-.068, -.135), (-.058, -.08)], .036, "Koyu", .011)
    for y in (-.06, -.08, -.10): box((0, y, -.03 + (y + .06) * .22), (.039, .008, .034), "Metal", .003, 2)
    tube([(0, -.032, .022), (0, -.07, .026), (0, -.073, .06), (0, -.034, .078)], .004, "Koyu", 3)
    plate([(.038, -.032), (.048, -.032), (.044, -.05), (.05, -.063), (.041, -.06), (.035, -.046)], .008, "Turuncu", .002)
    finish("Tabanca_Govde")
    plate([(-.06, .002), (-.054, .034), (-.03, .042), (.17, .042), (.195, .03), (.195, .0), (-.055, -.004)], .040, "Krem", .008)
    for i in range(4): box((0, .02, -.038 + i * .011), (.0425, .026, .005), "Koyu", .0015, 2)
    plate([(.05, .024), (.06, .029), (.165, .029), (.165, .021), (.055, .021)], .0425, "Isik", .0015)
    cyl((0, .018, .185), (0, .018, .225), .0135, "Koyu"); cyl((0, .018, .222), (0, .018, .228), .008, "Vizor")
    for x in (-.0115, .0115):
        box((x, .048, -.038), (.0085, .016, .012), "Koyu", .002, 2); ball((x, .050, -.0445), .0026, "Isik", 12)
    box((0, .048, .172), (.006, .014, .012), "Koyu", .0015, 2); ball((0, .051, .1655), .003, "Turuncu", 12)
    finish("Tabanca_Surgu")
    plate([(-.060, -.125), (-.012, -.132), (-.004, -.150), (-.072, -.144)], .033, "Turuncu", .005)
    finish("Tabanca_Sarjor")


rifle(); pistol()

for o in bpy.data.objects: print("MODEL", o.name, len(o.data.polygons))
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.fbx(filepath=args[0], use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                         apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False)

if len(args) > 1:  # Önizleme
    sc = bpy.context.scene; sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x = 1000; sc.render.resolution_y = 700
    sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"; sc.display.shading.show_cavity = True; sc.display.shading.show_shadows = True
    sc.world = bpy.data.worlds.new("w"); sc.world.color = (.5, .55, .6)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"
    def shot(file, prefix, eye, target, size):
        for o in bpy.data.objects: o.hide_render = o.type == "MESH" and not o.name.startswith(prefix)
        e, t = B(eye), B(target); cam.location = e; cam.rotation_mode = "QUATERNION"; cam.rotation_quaternion = (t - e).to_track_quat("-Z", "Y"); cam.data.ortho_scale = size
        sc.render.filepath = f"{args[1]}/{file}.png"; bpy.ops.render.render(write_still=True)
    shot("m_tufek", "Tufek", (-2, .6, 1), (0, -.06, .15), 1.25); shot("m_tabanca", "Tabanca", (-2, .7, 1), (0, -.07, -.03), .75)
