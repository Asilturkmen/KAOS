"""Dokusuz hızlı önizleme. blender -b --factory-startup -P kil.py -- tufek|tabanca <klasör> [kare,kare] [fonksiyon,fonksiyon]"""
import bpy, sys, os, importlib, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
import ortak as o, sahne
mod = importlib.import_module(A[0]); S = mod.kur(A[3].split(",") if len(A) > 3 and A[3] else None); top = {}
for p, ad, n in S.gruplar:
    o.temizle(n); o.cevir(n); o.yumusat(n, getattr(mod, "SERT", {}).get(ad, 32)); n.name = ad; top[p] = top.get(p, 0) + len(n.data.polygons)
    if "-v" in A: print("  ", ad, len(n.data.polygons))
    if p.startswith("Kovan"): n.hide_render = True
print("UCGEN", top, sum(v for k, v in top.items() if not k.startswith("Kovan")))
for c in S.cam: o.cevir(c); c.hide_render = True
sc = bpy.context.scene; sahne.cycles(sc, 48); sahne.dunya(sc, arka=(.16, .18, .21), yon=(.55, -.8, .35)); sahne.pah_malzeme(o.malzemeler()); sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
K = getattr(mod, "KARELER", sahne.KARELER)
for k in A[2].split(",") if len(A) > 2 else ("kalca",):
    t = time.time()
    if ":" in k: a = [tuple(float(v) for v in q.split("/")) for q in k.split(":")]; k = f"ozel{len(K)}"; K = {**K, k: (a[0], a[1], a[2][0])}   # x/y/z:hx/hy/hz:açı
    sahne.kare(sc, k, f"{A[1]}/{k}.png", kareler=K); print("KARE", k, round(time.time() - t, 1), flush=True)
