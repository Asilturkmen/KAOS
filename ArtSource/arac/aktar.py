"""Araçları Unity'ye verir: blender -b --factory-startup -P aktar.py -- Otobus Sedan DaVinci ..."""
import os, sys; D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import bpy, kaporta
P = kaporta.P; M = os.path.join(D, "../../Assets/KAOS/Features/Araclar/Models")
for ad in sys.argv[sys.argv.index("--") + 1:]:
    P.nesneler.clear(); P.noktalar.clear()
    if ad == "Otobus": import otobus; otobus.uret()
    elif ad == "DaVinci": import davinci; davinci.uret()
    else: import otomobil; otomobil.uret(ad)
    P.aktar(os.path.join(M, ad + ".fbx"), os.path.join(M, ad + ".txt"))
