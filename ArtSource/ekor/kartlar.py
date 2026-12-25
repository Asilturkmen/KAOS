"""Oyun kartları: 13 sütun (2..as), 4 sıra (maça, kupa, karo, sinek), 5. sıranın ilk gözü kart arkası.
  blender -b --factory-startup -P kartlar.py -- <mutlak>/Kartlar.png"""
import bpy, sys, math
W, H = 156, 218; C, R = 13, 5; YOL = sys.argv[sys.argv.index("--") + 1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; KOL = sc.collection; F = {k: bpy.data.fonts.load("C:/Windows/Fonts/" + v) for k, v in dict(yazi="GOTHICB.TTF", simge="seguisym.ttf").items()}
def mal(r):
    ad = "m" + r
    if ad in bpy.data.materials: return bpy.data.materials[ad]
    m = bpy.data.materials.new(ad); m.use_nodes = True; n = m.node_tree; n.nodes.clear(); e = n.nodes.new("ShaderNodeEmission"); o = n.nodes.new("ShaderNodeOutputMaterial"); c = [int(r[i:i + 2], 16) / 255 for i in (0, 2, 4)]; e.inputs[0].default_value = (*[((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c], 1); n.links.new(e.outputs[0], o.inputs[0]); return m
def yuz(P, r, z):
    me = bpy.data.meshes.new("y"); me.from_pydata([(x, y, z) for x, y in P], [], [list(range(len(P)))]); me.materials.append(mal(r)); KOL.objects.link(bpy.data.objects.new("y", me))
def yuvarlak(x0, y0, x1, y1, k, r, z): yuz([(cx + k * math.cos(math.radians(a + 90 * q / 6)), cy + k * math.sin(math.radians(a + 90 * q / 6))) for cx, cy, a in ((x1 - k, y1 - k, 0), (x0 + k, y1 - k, 90), (x0 + k, y0 + k, 180), (x1 - k, y0 + k, 270)) for q in range(7)], r, z)
def yazi(m, x, y, h, r, z, f="yazi", don=0, en=None):
    """h: harfin gerçek yüksekliği; ortası (x, y)."""
    c = bpy.data.curves.new("t", "FONT"); c.body = m; c.font = F[f]; o = bpy.data.objects.new("t", c); KOL.objects.link(o); bpy.context.view_layer.update(); b = o.bound_box; x0, x1, y0, y1 = b[0][0], b[6][0], b[0][1], b[6][1]; s = h / (y1 - y0); sx = min(s, en / (x1 - x0)) if en else s; ca, sa = math.cos(don), math.sin(don); mx, my = (x0 + x1) / 2 * sx, (y0 + y1) / 2 * s
    o.scale = (sx, s, 1); o.rotation_euler = (0, 0, don); o.location = (x - mx * ca + my * sa, y - mx * sa - my * ca, z); c.materials.append(mal(r))
yuz([(0, 0), (C * W, 0), (C * W, R * H), (0, R * H)], "f7f3e8", 0)
for s, sim in enumerate("♠♥♦♣"):
    r = "c4141c" if s in (1, 2) else "16161c"
    for d, ad in enumerate(("2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A")):
        x, y = d * W, (R - 1 - s) * H
        for t in (0, 1): f = lambda u, v: (x + u, y + H - v) if t == 0 else (x + W - u, y + v); yazi(ad, *f(29, 34), 42, r, 2, don=math.pi * t, en=40); yazi(sim, *f(29, 76), 30, r, 2, "simge", math.pi * t)
        if ad in "JQK": yuvarlak(x + 54, y + 30, x + W - 52, y + H - 30, 8, "c79a3a", 1); yuvarlak(x + 57, y + 33, x + W - 55, y + H - 33, 6, "7a1420" if s in (1, 2) else "10202c", 1.2); cx = (x + 54 + x + W - 52) / 2; yazi(ad, cx, y + H / 2 + 6, 50, "f0d48a", 2, en=34); yazi({"J": "★", "Q": "♛", "K": "♚"}[ad], cx, y + H / 2 + 56, 24, "f0d48a", 2, "simge"); yazi(sim, cx, y + H / 2 - 50, 26, "f0d48a", 2, "simge")
        else: yazi(sim, x + W / 2 + 6, y + H / 2, 92 if ad == "A" else 70, r, 2, "simge")
x, y = 0, 0; yuz([(x, y), (x + W, y), (x + W, y + H), (x, y + H)], "f7f3e8", 1); yuvarlak(x + 9, y + 9, x + W - 9, y + H - 9, 9, "7a1420", 2); yuvarlak(x + 14, y + 14, x + W - 14, y + H - 14, 7, "c79a3a", 2.1); yuvarlak(x + 17, y + 17, x + W - 17, y + H - 17, 6, "5e0f1a", 2.2)
for i in range(16): a = math.tau * i / 16; k = 60 if i % 2 == 0 else 36; w = 4; yuz([(x + W / 2 - w * math.sin(a), y + H / 2 + w * math.cos(a)), (x + W / 2 + w * math.sin(a), y + H / 2 - w * math.cos(a)), (x + W / 2 + k * math.cos(a), y + H / 2 + k * math.sin(a) * 1.3)], "e0b250", 3)
yazi("V", x + W / 2, y + H / 2, 26, "f7f3e8", 5); yuvarlak(x + W / 2 - 21, y + H / 2 - 21, x + W / 2 + 21, y + H / 2 + 21, 20, "7a1420", 4)
c = bpy.data.cameras.new("k"); c.type = "ORTHO"; c.ortho_scale = C * W; c.clip_end = 100; k = bpy.data.objects.new("k", c); k.location = (C * W / 2, R * H / 2, 50); KOL.objects.link(k); sc.camera = k; sc.render.resolution_x, sc.render.resolution_y = C * W, R * H; sc.render.engine = "BLENDER_EEVEE"; sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "Standard"; sc.render.filepath = YOL; sc.render.image_settings.color_mode = "RGB"; bpy.ops.render.render(write_still=True)
