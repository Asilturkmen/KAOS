"""Kodla hızlı model yapma kiti. Bir özelliğin tüm modellerini tek dosyada yazmak için (örnek: kaos_kafe.py).

    import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from parca import *
    with yer(2, 0, 3, don=90):                      # içindeki her şey buraya taşınır ve döner
        kutu((0, .5, 0), (1, .1, 1), "Ahsap", r=.02) # merkez, ölçü, malzeme, köşe yuvarlaklığı
    bitir("Masa"); aktar("Assets/KAOS/Features/X/Models/X.fbx")

Ölçüler Unity eksenindedir: x sağ, y yukarı, z ileri, birim metre. Malzeme adı Unity'deki .mat adıyla aynı olsun.
UV metre cinsindendir (1 birim = 1 m), doku ölçüsünü Unity malzemesindeki Tiling ile ver.
"""
import bpy, bmesh, math, numpy as np
from contextlib import contextmanager
from mathutils import Matrix, Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
_yigin = [np.eye(4)]; _P = {"v": [], "f": [], "m": [], "uv": []}; _mats = {}; engeller = []; noktalar = []; nesneler = []


def donus(rx=0, ry=0, rz=0):
    """Unity'nin Quaternion.Euler sırası (z, x, y) ile dönüş matrisi."""
    a, b, c = (math.radians(v) for v in (rx, ry, rz)); X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return Y @ X @ Z


def _mat4(p=(0, 0, 0), rot=(0, 0, 0), s=1):
    M = np.eye(4); M[:3, :3] = donus(*rot) * np.array(s if hasattr(s, "__len__") else (s, s, s)); M[:3, 3] = p; return M


@contextmanager
def yer(x=0, y=0, z=0, don=0, rx=0, rz=0, s=1):
    _yigin.append(_yigin[-1] @ _mat4((x, y, z), (rx, don, rz), s))
    try: yield
    finally: _yigin.pop()


def _ekle(bm, mat, M=None, uv=None, kapali=True):
    if kapali: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update(); T = _yigin[-1] if M is None else _yigin[-1] @ M; co = np.array([v.co for v in bm.verts]) @ T[:3, :3].T + T[:3, 3]; n = len(_P["v"]); ters = np.linalg.det(T[:3, :3]) < 0
    fs = [[l.vert.index for l in f.loops] for f in bm.faces]; _P["v"].extend(co.tolist()); lay = bm.loops.layers.uv.active
    for f, bf in zip(fs, bm.faces):
        u = [tuple(l[lay].uv) for l in bf.loops] if uv and lay else None
        if ters: f = f[::-1]; u = u and u[::-1]
        _P["f"].append([i + n for i in f]); _P["m"].append(mat); _P["uv"].append(u)
    bm.free()


def kutu(c, s, mat, r=.008, seg=2, rot=(0, 0, 0), kati=False):
    """Köşeleri yuvarlatılmış kutu. kati=True ise çarpışması da olur."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    r = min(r, min(s) * .49)
    if r > 0: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=seg, profile=.5, affect="EDGES")
    M = _mat4(c, rot); _ekle(bm, mat, M)
    if kati: engeller.append(_yigin[-1] @ M @ np.diag([*s, 1.0]))


def engel(c, s, rot=(0, 0, 0)):
    """Görünmeyen çarpışma kutusu."""
    engeller.append(_yigin[-1] @ _mat4(c, rot) @ np.diag([*s, 1.0]))


def _yon(a, b):
    d = np.array(b, float) - a; L = np.linalg.norm(d); y = d / L; t = np.array([0, 0, 1.0]) if abs(y[1]) > .9 else np.array([0, 1.0, 0]); x = np.cross(y, t); x /= np.linalg.norm(x); z = np.cross(x, y); M = np.eye(4); M[:3, :3] = np.stack([x, y, z], 1); M[:3, 3] = a; return M, L


def torna(profil, mat, c=(0, 0, 0), n=32, rot=(0, 0, 0), s=1, M=None):
    """(yarıçap, yükseklik) noktalarını y ekseni etrafında döndürür. Yarıçap 0 ise orada kapanır."""
    bm = bmesh.new(); rings = []
    for r, y in profil:
        if r < 1e-5: rings.append([bm.verts.new((0, y, 0))])
        else: rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n))) for i in range(n)])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n; q = [a[i % len(a)], a[j % len(a)], b[j % len(b)], b[i % len(b)]]; q = list(dict.fromkeys(q))
            if len(q) > 2: bm.faces.new(q)
    for q in (rings[0], rings[-1]):
        if len(q) > 1 and profil[0] != profil[-1]: bm.faces.new(q)
    if profil[0] == profil[-1]: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    _ekle(bm, mat, _mat4(c, rot, s) if M is None else M)


def silindir(a, b, r1, mat, r2=None, r=.003, n=20):
    """a'dan b'ye silindir veya koni, kenarları hafif yuvarlak."""
    M, L = _yon(a, b); r2 = r1 if r2 is None else r2; k = min(r, r1 * .5 if r1 else r, L * .3); k2 = min(r, r2 * .5 if r2 else r, L * .3)
    torna([(0, 0), (max(r1 - k, 0), 0), (r1 - .3 * k, .3 * k), (r1, k), (r2, L - k2), (r2 - .3 * k2, L - .3 * k2), (max(r2 - k2, 0), L), (0, L)], mat, n=n, M=M)


def boru(noktalar_, r, mat, n=10, ara=5, kapali=False):
    """Noktalardan yumuşak geçen boru. r tek sayı veya nokta başına yarıçap."""
    P = np.array(noktalar_, float); R = np.array(r if hasattr(r, "__len__") else [r] * len(P), float); m = len(P); seg = m if kapali else m - 1; pts, rad = [], []
    g = lambda i: P[i % m] if kapali else P[min(max(i, 0), m - 1)]
    for i in range(seg):
        for k in range(ara):
            t = k / ara; a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); pts.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)); rad.append(R[i] * (1 - t) + R[(i + 1) % m] * t)
    if not kapali: pts.append(P[-1]); rad.append(R[-1])
    pts = np.array(pts); T = np.roll(pts, -1, 0) - np.roll(pts, 1, 0)
    if not kapali: T[0] = pts[1] - pts[0]; T[-1] = pts[-1] - pts[-2]
    T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T[0], [0, 1, 0] if abs(T[0][1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); bm = bmesh.new(); rings = []
    for p, t, q in zip(pts, T, rad):
        u = u - t * (u @ t); u /= np.linalg.norm(u); w = np.cross(t, u); rings.append([bm.verts.new(p + q * (math.cos(a) * u + math.sin(a) * w)) for a in np.arange(n) * 2 * math.pi / n])
    for a, b in zip(rings, rings[1:] + ([rings[0]] if kapali else [])):
        off = 0 if b is not rings[0] else min(range(n), key=lambda k: (a[0].co - b[k].co).length)
        for i in range(n): bm.faces.new([a[i], a[(i + 1) % n], b[(i + 1 + off) % n], b[(i + off) % n]])
    if not kapali: bm.faces.new(rings[0]); bm.faces.new(rings[-1])
    _ekle(bm, mat)


def top(c, r, mat, n=20, rot=(0, 0, 0)):
    """Küre veya elipsoit (r üç sayı olabilir)."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=n, v_segments=max(6, n // 2), radius=1); _ekle(bm, mat, _mat4(c, rot, r))


def levha(nokta2, kalin, mat, c=(0, 0, 0), rot=(0, 0, 0), r=.003, kati=False):
    """Önden (x, y) noktalarıyla çizilen, z yönünde kalınlığı olan parça."""
    bm = bmesh.new(); a = [bm.verts.new((x, y, -kalin / 2)) for x, y in nokta2]; b = [bm.verts.new((x, y, kalin / 2)) for x, y in nokta2]; k = len(a); bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(k): bm.faces.new([a[i], a[(i + 1) % k], b[(i + 1) % k], b[i]])
    if r: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=r, segments=2, profile=.5, affect="EDGES", clamp_overlap=True)
    _ekle(bm, mat, _mat4(c, rot))
    if kati: q = np.array(nokta2); s = q.max(0) - q.min(0); o = (q.max(0) + q.min(0)) / 2; engeller.append(_yigin[-1] @ _mat4(c, rot) @ _mat4((*o, 0)) @ np.diag([*s, kalin, 1.0]))


def tabela(c, en, boy, mat, don=0, rx=0):
    """Dokulu düz yüzey. don: baktığı yön (0 = +z). Bakan kişi dokuyu düz görür."""
    bm = bmesh.new(); lay = bm.loops.layers.uv.new(); v = [bm.verts.new((-x * en / 2, y * boy / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; f = bm.faces.new(v[::-1])
    for l, uv in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))[::-1]): l[lay].uv = uv
    if (f.normal_update() or f.normal).z < 0: f.normal_flip()
    _ekle(bm, mat, _mat4(c, (rx, don, 0)), uv=True, kapali=False)


_font = None
def yazi(metin, c, boy, mat, don=0, kalin=.02, rx=0, ortala=True):
    """Kabartma yazı. don: baktığı yön (0 = +z)."""
    global _font
    import os, glob
    if _font is None: _font = bpy.data.fonts.load(glob.glob(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles", "fonts", "Inter.woff2"))[0])
    cu = bpy.data.curves.new("y", "FONT"); cu.body = metin; cu.font = _font; cu.size = boy; cu.extrude = kalin / 2; cu.offset = 0; cu.resolution_u = 4; cu.align_x = "CENTER" if ortala else "LEFT"; cu.align_y = "CENTER"
    o = bpy.data.objects.new("y", cu); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for v in bm.verts: v.co.x *= -1
    bmesh.ops.reverse_faces(bm, faces=bm.faces)  # recalc_face_normals K gibi harfleri ters çevirebiliyor
    _ekle(bm, mat, _mat4(c, (rx, don, 0)), kapali=False); bpy.data.objects.remove(o)


def nokta(ad, x=0, y=0, z=0, don=0):
    """Unity'de kullanılacak isimli yer (istasyon, koltuk, ışık). noktalar.txt dosyasına yazılır."""
    M = _yigin[-1]; p = M @ np.array([x, y, z, 1]); f = M[:3, :3] @ donus(0, don, 0) @ np.array([0, 0, 1.0]); noktalar.append((ad, *p[:3], math.degrees(math.atan2(f[0], f[2]))))


def bitir(ad, pivot=(0, 0, 0), aci=38):
    """Şimdiye kadar eklenen parçaları tek nesne yapar."""
    v = np.array(_P["v"]) - pivot; me = bpy.data.meshes.new(ad); names = list(dict.fromkeys(_P["m"])); me.from_pydata(np.stack([-v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], [f[::-1] for f in _P["f"]])
    for n in names:
        if n not in _mats: _mats[n] = bpy.data.materials.new(n)
        me.materials.append(_mats[n])
    uv = me.uv_layers.new(name="UV").data; V = np.array(_P["v"])
    for p, m, u in zip(me.polygons, _P["m"], _P["uv"]):
        p.material_index = names.index(m); p.use_smooth = True; q = V[list(p.vertices)]
        if u: u = u[::-1]
        else: k = int(np.argmax(np.abs((p.normal.x, p.normal.z, p.normal.y)))); u = q[:, [2, 1]] if k == 0 else q[:, [0, 2]] if k == 1 else q[:, [0, 1]]
        for li, t in zip(p.loop_indices, u): uv[li].uv = t
    me.set_sharp_from_angle(angle=math.radians(aci)); o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o); w = o.modifiers.new("n", "WEIGHTED_NORMAL"); w.keep_sharp = True; w.weight = 80
    for k in _P: _P[k] = []
    nesneler.append(o); print("MODEL", ad, sum(len(p.vertices) - 2 for p in me.polygons)); return o


def carpisma(ad="Carpisma"):
    """kati ve engel kutularını tek görünmez mesh yapar (Unity'de MeshCollider)."""
    vs, fs = [], []
    for M in engeller:
        n = len(vs); vs += [(M @ np.array([x, y, z, 1]))[:3] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]; fs += [[n + i for i in f] for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    v = np.array(vs); me = bpy.data.meshes.new(ad); me.from_pydata(np.stack([-v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], fs); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o); nesneler.append(o)


def aktar(fbx, nokta_dosyasi=None):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in nesneler: o.select_set(True)
    bpy.context.view_layer.objects.active = nesneler[0]
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", use_mesh_modifiers=True, bake_anim=False)
    if nokta_dosyasi: open(nokta_dosyasi, "w", encoding="utf8").write("".join(f"{a} {x:.4f} {y:.4f} {z:.4f} {r:.1f}\n" for a, x, y, z, r in noktalar))
    print("AKTARILDI", len(nesneler), "nesne")
