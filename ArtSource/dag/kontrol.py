"""Blender 5.3: -b -t 5 -P ArtSource/dag/kontrol.py -- <FBX klasörü> [eski klasör] [açı ...]
Görsel kontrol için aynı kamera, güneş ve pus. Kaya rengi ve bitki detayı
kutu izdüşümüyle yaklaşık uygulanır. Oyun shader'ı ayrıca kaya normali kullanır.
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from math import radians, sin, cos, tan
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
folder = Path(args[0]).resolve()
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def read(path):
    bpy.ops.wm.fbx_import(filepath=str(path / "Daglar.fbx"))
    obj, = bpy.context.selected_objects
    assert obj.name == obj.data.name == "Daglar"
    mesh = obj.data
    points = np.empty((len(mesh.vertices), 3), np.float32)
    mesh.vertices.foreach_get("co", points.ravel())
    uv = np.empty((len(mesh.loops), 2), np.float32)
    mesh.uv_layers.active.data.foreach_get("uv", uv.ravel())
    vi = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get("vertex_index", vi)
    assert np.isfinite(points).all() and uv.min() == 0 and uv.max() == 1
    assert len(mesh.materials) == 1
    bpy.context.view_layer.update()
    print("FBX", path, len(points), "vertices", len(vi) - 2 * len(mesh.polygons),
          "triangles", "max", points[:, 1].max())
    return obj, points, uv, vi


if len(args) > 1 and args[1] != "-":
    ref, old, old_uv, old_vi = read(Path(args[1]).resolve())
    bpy.data.objects.remove(ref, do_unlink=True)
    for block in [bpy.data.meshes, bpy.data.materials]:
        for item in list(block):
            if not item.users:
                block.remove(item)
    old = old.reshape(900, 46, 3)
    print("Old crest min/max", old[:, :, 1].max(1).min(), old[:, :, 1].max())


obj, points, uv, vi = read(folder)
if "old" in globals():
    # Eski ve yeni kuşağın ilk 8 dörtgeni. UV, yüz bağlantısı ve konumlar.
    ref_faces = old_vi.reshape(900, 45, 4)[:, :8].reshape(-1)
    foot = vi[:900 * 8 * 4]
    diff = np.abs(points[foot] - old.reshape(-1, 3)[ref_faces])
    duv = np.abs(uv[:len(foot)] - old_uv.reshape(900, 45, 4, 2)[:, :8].reshape(-1, 2))
    print("Inner 71.571 m: max xyz difference", diff.max(0), "max UV delta", duv.max(0))
    assert diff.max() < 0.001 and duv.max() < 1e-6
    assert len(vi) - 2 * len(obj.data.polygons) <= 160000
    # Yüzler pozitif alanlı olmalı. Açık kenarlar yalnızca t=0,1.
    mesh = obj.data
    assert min(p.normal.y for p in mesh.polygons) > 0
    used = np.empty(len(vi), np.int32)
    mesh.loops.foreach_get("edge_index", used)
    count = np.bincount(used)
    assert count.max() == 2 and count.min() == 1
    start = np.array([p.loop_start for p in mesh.polygons] + [len(vi)])
    assert np.max(np.maximum.reduceat(uv[:, 0], start[:-1]) -
                  np.minimum.reduceat(uv[:, 0], start[:-1])) < 0.002
    assert np.isin(uv[count[used] == 1, 1], [0, 1]).all()
    print("Open edges", (count == 1).sum(), "all on t=0 or t=1")


def node(kind, **attrs):
    n = tree.nodes.new("ShaderNode" + kind)
    for key, value in attrs.items():
        setattr(n, key, value)
    return n


def link(a, output, b, port):
    tree.links.new(a.outputs[output], b.inputs[port])


def texture(name, linear=False):
    img = bpy.data.images.load(str(folder / name))
    if linear:
        img.colorspace_settings.name = "Non-Color"
        img.alpha_mode = "CHANNEL_PACKED"
    return node("TexImage", image=img)


def surface(color, normal=False):
    global tree
    mat = bpy.data.materials.new("Yuzey")
    tree = mat.node_tree
    tree.nodes.clear()
    diffuse = node("BsdfDiffuse")
    if color:
        diffuse.inputs["Color"].default_value = color
    else:
        base = texture("Daglar.png")
        if normal:
            bump = node("NormalMap")
            link(texture("DagNormal.png", True), "Color", bump, "Color")
            link(bump, 0, diffuse, "Normal")
            ao = node("MixRGB", blend_type="MULTIPLY")
            ao.inputs[0].default_value = 0.85
            link(base, 0, ao, 1)
            mask = texture("DagMaske.png", True)
            link(mask, "Alpha", ao, 2)
            channels = node("SeparateXYZ")
            link(mask, 0, channels, 0)

            def box(name, size, linear):
                tex = texture(name, linear)
                tex.projection = "BOX"
                tex.projection_blend = .65
                scale = node("VectorMath", operation="SCALE")
                scale.inputs["Scale"].default_value = 1/size
                link(node("TexCoord"), "Object", scale, 0)
                link(scale, 0, tex, 0)
                return tex

            rock = node("VectorMath", operation="DIVIDE")
            rock.inputs[1].default_value = (.35, .312, .256)
            link(box("DagKaya.png", 24, False), 0, rock, 0)
            shrubs = node("SeparateXYZ")
            link(box("DagDetay.png", 9, True), 0, shrubs, 0)
            gain = node("Math", operation="MULTIPLY")
            gain.inputs[1].default_value = 2
            link(shrubs, 2, gain, 0)
            detail = node("MixRGB")
            link(channels, 1, detail, 0)
            link(rock, 0, detail, 1)
            link(gain, 0, detail, 2)
            base = node("MixRGB", blend_type="MULTIPLY")
            base.inputs[0].default_value = .65
            link(ao, 0, base, 1)
            link(detail, 0, base, 2)
        link(base, 0, diffuse, "Color")
    distance = node("Math", operation="MULTIPLY")
    distance.inputs[1].default_value = 0.00013
    link(node("CameraData"), "View Distance", distance, 0)
    haze = node("Emission")
    haze.inputs[0].default_value = (0.48, 0.64, 0.83, 1)
    blend = node("MixShader")
    link(distance, 0, blend, 0)
    link(diffuse, 0, blend, 1)
    link(haze, 0, blend, 2)
    link(blend, 0, node("OutputMaterial"), "Surface")
    return mat


obj.data.materials[0] = surface(None, (folder / "DagNormal.png").exists())
bpy.ops.mesh.primitive_plane_add(size=4000)
bpy.context.object.data.materials.append(surface((0.135, 0.168, 0.066, 1)))
world = scene.world = bpy.data.worlds.new("Gok")
tree = world.node_tree
sky = tree.nodes["Background"]
mix = node("MixRGB")
mix.inputs[1].default_value = (0.54, 0.70, 0.90, 1)
mix.inputs[2].default_value = (0.095, 0.27, 0.58, 1)
vertical = node("SeparateXYZ")
link(node("TexCoord"), "Normal", vertical, 0)
factor = node("Math", operation="MULTIPLY", use_clamp=True)
factor.inputs[1].default_value = -1.8
link(vertical, "Z", factor, 0)
link(factor, 0, mix, 0)
bg = node("MixRGB")
bg.inputs[1].default_value = (0.235, 0.32, 0.45, 1)
link(node("LightPath"), "Is Camera Ray", bg, 0)
link(mix, 0, bg, 2)
link(bg, 0, sky, 0)
bpy.ops.object.light_add(type="SUN")
sun = bpy.context.object
sun.data.energy = 3.6
sun.data.color = (1.0, 0.91, 0.78)
sun.data.angle = radians(2)
sun.rotation_euler = Vector((0.78, -0.55, -0.67)).to_track_quat("-Z", "Y").to_euler()
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.clip_end = 6000
cam.data.sensor_fit = "VERTICAL"
scene.render.engine = "CYCLES"
scene.cycles.samples = 4
scene.cycles.max_bounces = 0
scene.cycles.use_denoising = True
scene.render.resolution_x, scene.render.resolution_y = 1440, 720
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "Khronos PBR Neutral"

# Oyun x, z, göz yüksekliği, yatay yön, yukarı bakış, dikey görüş.
views = {
    "900m": (0, 100, 1.7, 0, 9, 37),
    "10-dag": (820, 560, 2, 30, 8, 60),
    "ucus": (100, -300, 160, 40, -1, 32),
    "bati": (-100, 0, 1.7, 270, 9, 37),
    "yakin": (-350, 924, 1.7, 10, 18, 51),
}
for name in args[2:] or views:
    x, z, eye, yaw, pitch, fov = views[name]
    # parca.py'deki dönüşüm
    cam.location = (-x, -z, eye)
    cam.rotation_euler = Vector((-sin(radians(yaw)), -cos(radians(yaw)),
                                 tan(radians(pitch)))).to_track_quat("-Z", "Y").to_euler()
    cam.data.angle = radians(fov)
    scene.render.filepath = str(folder / (name + ".png"))
    bpy.ops.render.render(write_still=True)
