"""Silahı baştan sona üretir ve Assets/KAOS/Core/Weapons/V2 içine yazar.
python hepsi.py tufek|tabanca [ara=<klasör>] [adim=uret,doku,uzak,kopya]
Gerekenler: Blender 5.3 (Manifold boolean, Cycles), numpy, pillow, opencv-python-headless, scipy.
Sıra: uret.py (geometri, UV, pişirme, FBX) -> doku.py (boya) -> uzak.py (üçüncü şahıs modeli) -> kopya. Tüfek 4 dakika, tabanca 2 dakika sürer."""
import os, shutil, subprocess, sys, tempfile
A = sys.argv[1:]; AD = A[0]; KOK = os.path.dirname(os.path.abspath(__file__)); BL = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
al = lambda k, v: next((a[len(k) + 1:] for a in A if a.startswith(k + "=")), v)
ARA = al("ara", os.path.join(tempfile.gettempdir(), "silah_" + AD)); DOKU = os.path.join(ARA, "doku"); V2 = os.path.join(KOK, "..", "..", "Assets", "KAOS", "Core", "Weapons", "V2"); BAS = AD.capitalize(); BOY = {"tufek": (4096, 1024), "tabanca": (2048, 512)}[AD]
os.makedirs(DOKU, exist_ok=True); os.makedirs(V2, exist_ok=True); adim = al("adim", "uret,doku,uzak,kopya").split(",")
bl = lambda b, *a: subprocess.run([BL, "-b", "--factory-startup", "--python-exit-code", "1", "-P", os.path.join(KOK, b), "--", *map(str, a)], check=True)
if "uret" in adim: bl("uret.py", AD, ARA, os.path.join(ARA, BAS + ".fbx"), BOY[0])
if "doku" in adim: subprocess.run([sys.executable, "-X", "utf8", os.path.join(KOK, "doku.py"), AD, ARA, DOKU], check=True)
if "uzak" in adim: bl("uzak.py", AD, ARA, DOKU, os.path.join(ARA, BAS + "_Uzak.fbx"), BOY[1])
if "kopya" in adim:
    for f in [os.path.join(ARA, BAS + ".fbx"), os.path.join(ARA, BAS + "_Uzak.fbx")] + [os.path.join(DOKU, f) for f in os.listdir(DOKU) if f.startswith(BAS)]: shutil.copyfile(f, os.path.join(V2, os.path.basename(f))); print("yazıldı", os.path.basename(f))
