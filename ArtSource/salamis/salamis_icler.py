"""Dükkân içleri. Oda ölçüleri salamis_plan.ICLER içinde (binanın kabuğunu salamis_binalar.py aynı ölçüyle oyar).
  blender -b --factory-startup -P salamis_icler.py -- --ara <geçici klasör> [--oda QBAR,BARCODE] [--say 160] [--fbx <mutlak yol>/Models/Icler.fbx]
--oda verilen odaların ışığı yeniden hesaplanır ve geçici klasöre yazılır; --fbx klasördeki bütün odaları birleştirir."""
import bpy, sys, os, math, pickle, traceback
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [D]; A = sys.argv[sys.argv.index("--") + 1:]; al = lambda k, y=None: A[A.index(k) + 1] if k in A else y
bpy.ops.wm.read_factory_settings(use_empty=True)
import ic_kit as I
from salamis_plan import ICLER, ic_yer
from salamis_odalar import ODA
ARA = al("--ara"); os.makedirs(ARA, exist_ok=True); I._ORNEK["say"] = int(al("--say", "160"))
for kod in (al("--oda").split(",") if al("--oda") else []):
    try: q = ICLER[kod]; o = I.Oda(kod, q["w"], q["D"], q["h"], sum(map(ord, kod))); ODA[kod](o); (x, y, z), a = ic_yer(kod); pickle.dump(I.hesapla(o, (x, y, z), a), open(f"{ARA}/ic_{kod}.pkl", "wb"))
    except Exception: print("HATA", kod); traceback.print_exc(file=sys.stdout)
if al("--fbx"):
    var = [k for k in ICLER if os.path.exists(f"{ARA}/ic_{k}.pkl")]; print("eksik", [k for k in ICLER if k not in var])
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
    for k in var:
        q = pickle.load(open(f"{ARA}/ic_{k}.pkl", "rb")); q["v"] = q["v"] * (-1, -1, 1); q["n"] = q["n"] * (-1, -1, 1); q["kv"] = [(-x, -y, z) for x, y, z in q["kv"]]; I.kur(q)
    for o in bpy.data.objects: o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=al("--fbx"), use_selection=True, axis_forward="-Z", axis_up="Y", bake_space_transform=True, apply_scale_options="FBX_SCALE_ALL", mesh_smooth_type="OFF", bake_anim=False, colors_type="SRGB"); print("AKTARILDI", var)
