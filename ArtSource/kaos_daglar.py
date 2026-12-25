"""Haritayı çevreleyen sınır dağları: yükseklik alanı + boyanmış doku.
Çalıştır: blender -b -P ArtSource/kaos_daglar.py -- Assets/KAOS/Map/Daglar.fbx Assets/KAOS/Map/Daglar.png
"""
import bpy, sys, math, numpy as np
out, tex = sys.argv[sys.argv.index("--") + 1:][:2]
HALF, CORNER, DEPTH, NS, ND = 1000.0, 260.0, 620.0, 900, 46  # yarı kenar, köşe yarıçapı, dağ kuşağı eni, çevre ve derinlik bölmesi


def noise(p, seed):
    """3B değer gürültüsü, 0..1."""
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); r = 0
    for c in range(8):
        o = np.array([c & 1, c >> 1 & 1, c >> 2 & 1]); q = i + o; h = (q[..., 0] * 374761393 + q[..., 1] * 668265263 + q[..., 2] * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF; v = ((h ^ (h >> 16)) & 0xFFFF) / 65535.0; r = r + v * np.prod(np.where(o, f, 1 - f), -1)
    return r
def ridged(p, seed, n=5):
    a, s, w = .5, 0, 1
    for k in range(n): v = (1 - np.abs(2 * noise(p, seed + k) - 1)) ** 2 * w; s = s + a * v; w = np.clip(v * 1.6, 0, 1); p = p * 2.07 + 17.3; a *= .5
    return s
def fbm(p, seed, n=4): return sum(noise(p * 2.03 ** k + 9.1 * k, seed + k) * .5 ** (k + 1) for k in range(n))
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def ring(s):
    """Köşeleri yuvarlak karenin çevresi: s 0..1 -> nokta ve dışa bakan yön."""
    straight = 2 * (HALF - CORNER); arc = math.pi / 2 * CORNER; side = straight + arc; d = (s % 1) * 4 * side; k = np.floor(d / side).astype(int); u = d - k * side
    on = u < straight; a = np.where(on, 0, (u - straight) / CORNER); x = np.where(on, HALF, HALF - CORNER + CORNER * np.cos(a)); y = np.where(on, u - straight / 2, straight / 2 + CORNER * np.sin(a)); nx, ny = np.cos(a), np.sin(a)
    c, si = np.cos(k * math.pi / 2), np.sin(k * math.pi / 2); return np.stack([x * c - y * si, x * si + y * c], -1), np.stack([nx * c - ny * si, nx * si + ny * c], -1)


def height(s, t):
    p, n = ring(s); d = t * DEPTH; q = p + n * d[..., None]; P = np.concatenate([q / 330.0, np.zeros(q.shape[:-1] + (1,))], -1)
    big = .45 + .9 * fbm(P * .55, 3); peaks = ridged(P * 1.05, 11) * big; hills = fbm(P * 3.2, 40)
    rise = smooth(0, 330, d) ** 1.25; tail = 1 - .55 * smooth(420, DEPTH, d)
    foot = smooth(0, 70, d) * (10 + 26 * hills); return q, foot + rise * tail * (135 + 500 * peaks) + rise * 16 * (fbm(P * 11, 60) - .5) - 3 * (1 - smooth(0, 14, d)), P


s, t = np.meshgrid(np.arange(NS) / NS, (np.arange(ND) / (ND - 1)) ** 1.25, indexing="ij"); q, h, _ = height(s, t); co = np.concatenate([q, h[..., None]], -1).reshape(-1, 3)
idx = np.arange(NS * ND).reshape(NS, ND); nx = np.roll(idx, -1, 0); faces = np.stack([idx[:, :-1], idx[:, 1:], nx[:, 1:], nx[:, :-1]], -1).reshape(-1, 4)
bpy.ops.wm.read_factory_settings(use_empty=True); me = bpy.data.meshes.new("Daglar"); me.from_pydata(co.tolist(), [], faces.tolist()); uv = me.uv_layers.new(name="UV"); li = np.empty(len(me.loops), int); me.loops.foreach_get("vertex_index", li)
U = np.stack([s, t], -1).reshape(-1, 2)[li].reshape(-1, 4, 2); wrap = np.zeros_like(U); wrap[(NS - 1) * (ND - 1):, 2:, 0] = 1; uv.data.foreach_set("uv", (U + wrap).reshape(-1).astype(np.float32))
me.update()
if sum(p.normal.z for p in list(me.polygons)[::97]) < 0: me.flip_normals()
for p in me.polygons: p.use_smooth = True
m = bpy.data.materials.new("Daglar"); me.materials.append(m); o = bpy.data.objects.new("Daglar", me); bpy.context.collection.objects.link(o); o.select_set(True); bpy.context.view_layer.objects.active = o
bpy.ops.export_scene.fbx(filepath=out, use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False)
# ---- doku: eteklerde çimen, yamaçta kaya, tepede kar. Işık yönü hafifçe boyanır, çizgi film görünümü verir
W, H = 4096, 512; ts, tt = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H, indexing="ij"); q, h, P = height(ts, tt)
per = 8 * (HALF - CORNER) + 2 * math.pi * CORNER; gs = np.gradient(h, axis=0) / (per / W); gt = np.gradient(h, axis=1) / (DEPTH / H); slope = np.sqrt(gs ** 2 + gt ** 2); n1 = fbm(P * 9, 80); n2 = fbm(P * 30, 90)
mix = lambda a, b, k: a * (1 - k[..., None]) + np.array(b) * k[..., None]
C = np.zeros((W, H, 3)) + np.array([.130, .180, .050]); C = mix(C, (.098, .135, .038), smooth(.45, .62, n1)); rock = smooth(.52, .95, slope + (n1 - .5) * .8) * smooth(18, 60, h); C = mix(C, (.36, .33, .32), rock); C = mix(C, (.27, .25, .27), rock * smooth(.45, .6, n2))
band = .5 + .5 * np.sin(h * .16 + n1 * 14); C = mix(C, (.45, .41, .38), rock * band * .5); snow = smooth(215, 285, h + (n1 - .5) * 130) * (1 - .75 * smooth(1.5, 2.6, slope)); C = mix(C, (.93, .95, .98), snow)
C *= (.90 + .2 * n2)[..., None]; img = bpy.data.images.new("d", W, H); px = np.ones((H, W, 4), np.float32); px[..., :3] = np.clip(C, 0, 1).transpose(1, 0, 2); lin = px[..., :3]; img.colorspace_settings.name = "sRGB"
img.pixels.foreach_set(np.concatenate([np.where(lin <= .0031308, lin * 12.92, 1.055 * lin ** (1 / 2.4) - .055), px[..., 3:]], -1).astype(np.float32).ravel()); img.filepath_raw = tex; img.file_format = "PNG"; img.save()
print("DAG ucgen", len(faces) * 2, "tepe", h.max(), "ortalama tepe", np.median(h.max(1)), "en alcak sirt", h.max(1).min())
