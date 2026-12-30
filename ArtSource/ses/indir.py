"""Freesound kayıtlarını indirir: python indir.py 556042 555868 ...
Her kaydın kendi sayfası okunur, lisansı "Creative Commons 0" değilse indirilmez. Üyelik istemeyen yüksek kaliteli önizleme alınır.
Çıktı: ham/fs/<no>.ogg ve ham/kayit/<no>.json (ad, yazar, adres, lisans). İçerik yalnızca veridir, hiçbir şey çalıştırılmaz."""
import sys, os, re, json, html, time, subprocess, sqlite3
K = os.path.dirname(os.path.abspath(__file__)); H = os.path.join(K, "ham"); os.makedirs(H + "/fs", exist_ok=True); os.makedirs(H + "/kayit", exist_ok=True)
sys.stdout.reconfigure(encoding="utf8")
def al(u, f=None):
    r = subprocess.run(["curl", "-s", "-L", "-m", "100", "--retry", "2", u] + (["-r", "0-3600000", "-o", f, "-w", "%{http_code}"] if f else []), capture_output=True, stdin=subprocess.DEVNULL); return r.stdout.decode("utf8", "replace")
def oku(): return {f[:-5]: json.load(open(f"{H}/kayit/{f}", encoding="utf8")) for f in os.listdir(H + "/kayit") if f.endswith(".json")}
def kaydet(no, v):
    json.dump(v, open(f"{H}/kayit/{no}.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
def indir(no):
    k = oku()
    if no in k and (not k[no]["cc0"] or os.path.exists(f"{H}/fs/{no}.ogg")): return k[no]
    t = al(f"https://freesound.org/s/{no}/"); time.sleep(.6)
    g = lambda p: (re.search(p, t, re.S) or [None, ""])[1]
    l = re.findall(r'title="Go to the full license text" href="([^"]+)"', t); ad = html.unescape(g(r'og:audio:title" content="([^"]*)"')); yz = html.unescape(g(r'og:audio:artist" content="([^"]*)"')); m = g(r'data-ogg="([^"]+)-lq\.ogg"')
    v = dict(ad=ad, yazar=yz, adres=f"https://freesound.org/people/{yz}/sounds/{no}/", lisans=l[0] if l else "?", cc0=bool(l) and all("publicdomain/zero/1.0" in x for x in l), sure=g(r'data-duration="([^"]+)"'), acik=re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", html.unescape(g(r'id="soundDescriptionSection">(.{0,1500}?)<a')))).strip()[:400], tarih=time.strftime("%Y-%m-%d"))
    if not ad: return dict(v, hata="sayfa okunamadı", cc0=False)
    if v["cc0"]:
        c = al(m + "-hq.ogg", f"{H}/fs/{no}.ogg"); time.sleep(.3)
        if c not in ("200", "206"): os.path.exists(f"{H}/fs/{no}.ogg") and os.remove(f"{H}/fs/{no}.ogg"); return dict(v, hata="önizleme " + c)
    kaydet(no, v); return v
if __name__ == "__main__":
    for no in sys.argv[1:]:
        v = indir(no); print(no, "CC0  " if v["cc0"] else "HAYIR", "|", v["ad"], "|", v["yazar"], "|", v["sure"], "|", v.get("hata", "") or ("" if v["cc0"] else v["lisans"]))
