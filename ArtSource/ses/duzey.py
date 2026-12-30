"""Raporda 'düzeltilsin' denen ve gerçek tepesi -1 dBTP'yi aşan dosyaların yalnız düzeyini indirir (biçim, süre, içerik aynı kalır). Eskisi Logs/ses_eski altına kopyalanır."""
import csv, shutil, wave, sys
from cik import *
from ses import _oku
def bilgi(y): return subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=channels,sample_rate", "-of", "csv=p=0", y], capture_output=True, text=True).stdout.strip().split(",")
def main():
    cikan = {json.load(open(f"{LIS}/{f}", encoding="utf8"))["yol"] for f in os.listdir(LIS)}; n = 0
    for r in csv.reader(open(f"{PRO}/Logs/ses_rapor.csv", encoding="utf8"), delimiter=";"):
        if r[-1] != "düzeltilsin" or r[0] in cikan: continue
        y = f"{KOK}/{r[0]}"; e = f"{PRO}/Logs/ses_eski/Assets/KAOS/{r[0]}"; hz, ch = map(int, bilgi(y)[:2]); kay = e if os.path.exists(e) else y; x = oku(kay, st=True, hz=hz); x = x[:, 0] if ch == 1 else x; t = tepe(x, hz)
        if r[0].endswith("Kilit.wav"): g = -3 - t
        elif t > -1.05: g = -1.3 - t
        else: print("düzeyi uygun, dokunulmadı:", r[0], f"{t:.1f}"); continue
        if not os.path.exists(e): os.makedirs(os.path.dirname(e), exist_ok=True); shutil.copy2(y, e)
        yaz(y, x * gen(g), hz, 8); _oku.cache_clear(); s = oku(y, st=True, hz=hz); print(f"{r[0]} {t:.1f} -> {tepe(s if ch == 2 else s[:, 0], hz):.1f}  {len(x)}/{len(s)} örnek"); n += 1; _oku.cache_clear()
    print(n, "dosya")
if __name__ == "__main__": main()
