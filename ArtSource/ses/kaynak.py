"""Yerine konmuş her son ses için kaynak satırlarını yazar: ortak sesler Features/Ses/KAYNAK.txt'ye, ötekiler kendi özelliğinin KAYNAK.txt'sine."""
import os, json, re
from cik import *
BAS, SON = "--- Gerçek ses kayıtları (ArtSource/ses, hepsi CC0 1.0) ---", "--- gerçek ses kayıtları sonu ---"
def main():
    kay = {f[:-5]: json.load(open(f"{K}/ham/kayit/{f}", encoding="utf8")) for f in os.listdir(f"{K}/ham/kayit")}; oz = {}
    for f in sorted(os.listdir(LIS)):
        v = json.load(open(f"{LIS}/{f}", encoding="utf8")); y = v["yol"]
        if not os.path.exists(f"{KOK}/{y}") or os.path.basename(y).startswith("_"): continue
        for n in v["kaynak"]: assert kay[n]["cc0"], n
        o = "/".join(y.split("/")[:2]) if y.startswith("Features") else "Core"; oz.setdefault(o, []).append((y[len(o) + 1:], list(dict.fromkeys(v["kaynak"]))))
    for o, L in oz.items():
        p = f"{KOK}/{'Features/Ses' if o == 'Core' else o}/KAYNAK.txt"; t = open(p, encoding="utf8").read() if os.path.exists(p) else "Ortak sesler (adım, ortam, tek vuruşlar, arayüz, isabet, müzik)\n"; ad = BAS if o != "Core" else BAS.replace("Gerçek", "Core/Audio: gerçek"); so = SON if o != "Core" else SON.replace("gerçek", "Core/Audio: gerçek")
        g = [ad, "Freesound'un üyelik istemeyen yüksek kaliteli önizleme dosyalarından kesilip işlendi. Lisans her kaydın kendi sayfasından doğrulandı: Creative Commons 0 (https://creativecommons.org/publicdomain/zero/1.0/)", ""]
        for y, k in L: g.append(f"{y}: " + "; ".join(f'"{kay[n]["ad"]}", {kay[n]["yazar"]}, {kay[n]["adres"]}, CC0 1.0' for n in k))
        b = "\n".join(g + [so]) + "\n"; t = re.sub(re.escape(ad) + ".*?" + re.escape(so) + r"\n?", "", t, flags=re.S).rstrip() + "\n\n" + b; open(p, "w", encoding="utf8", newline="\n").write(t); print(p[len(KOK) + 1:], len(L), "dosya")
if __name__ == "__main__": main()
