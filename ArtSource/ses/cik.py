"""Çıktıları önce ham/taslak altına yazar, kaynaklarını ham/cikti.json'da tutar. Beğenilince: python cik.py yerlestir <kategori ya da yol parçası>"""
import os, sys, json, shutil, time
from ses import *
TAS = os.path.join(K, "ham", "taslak"); LIS = os.path.join(K, "ham", "cikti"); PRO = os.path.normpath(os.path.join(K, "../..")); os.makedirs(LIS, exist_ok=True); ORT = "Features/Ses/Audio/"
def cik(yol, x, kaynak, hz=H, tp=-3., gur=None, sinir=True, bas=2, son=10, dongu=False, islem=""):
    """yol: Assets/KAOS altındaki yer. gur: 50 ms gürlük hedefi (dB), yoksa gerçek tepe tp'ye çekilir. sinir: tepe tp'yi aşarsa sınırla."""
    x = x - x.mean(0)
    if not dongu: x = bas_son(x, bas, son)
    if hz != H: x = esitle(x, hz) if not dongu else esitle(np.concatenate([x, x, x]), hz)[round(len(x) * hz / H):2 * round(len(x) * hz / H)]
    if gur is not None: x = x * gen(gur - gurluk(x, hz=hz)); x = sinirla(x, tp, hz) if sinir and tepe(x, hz) > tp else x
    else: x = x * gen(tp - tepe(x, hz))
    yaz(f"{TAS}/{yol}", x, hz); json.dump(dict(yol=yol, kaynak=[str(k) for k in kaynak], islem=islem), open(f"{LIS}/{yol.replace('/', '__')}.json", "w", encoding="utf8"), ensure_ascii=False); return x
def dongu_cik(yol, x, kaynak, lu=-28., tp=-1., hz=H, q=5):
    x = x - x.mean(0); x = x * gen(lu - lufs(x)); x = sinirla(x, tp - .3) if tepe(x) > tp - .3 else x
    if hz != H: n = round(len(x) * hz / H); x = esitle(np.concatenate([x, x, x]), hz)[n:2 * n]
    yaz(f"{TAS}/{yol}", x, hz, q); json.dump(dict(yol=yol, kaynak=[str(k) for k in kaynak], islem="dongu"), open(f"{LIS}/{yol.replace('/', '__')}.json", "w", encoding="utf8"), ensure_ascii=False); return x
def yerlestir(par):
    n = 0
    for d, _, F in os.walk(TAS):
        for f in F:
            t = os.path.join(d, f); y = os.path.relpath(t, TAS).replace("\\", "/")
            if par not in y or "_dinle" in y or f.startswith("_"): continue
            h = f"{KOK}/{y}"; e = f"{PRO}/Logs/ses_eski/Assets/KAOS/{y}"
            if os.path.exists(h) and not os.path.exists(e) and not y.startswith(ORT): os.makedirs(os.path.dirname(e), exist_ok=True); shutil.copy2(h, e)
            os.makedirs(os.path.dirname(h), exist_ok=True); shutil.copyfile(t, h); n += 1
    print(n, "dosya yerinde:", par)
if __name__ == "__main__" and len(sys.argv) > 2 and sys.argv[1] == "yerlestir": [yerlestir(p) for p in sys.argv[2:]]
