"""Freesound kayıt dizininde arama (site taranmaz: FSD50K ve WavCaps veri kümelerinin açık künyeleri kullanılır).
    python ara.py "footsteps grass" [en_az_sn] [en_cok_sn] [adet]
Lisans burada kesinleşmez: indir.py her kaydın kendi sayfasından doğrular."""
import sys, os, json, sqlite3, re
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ham", "dizin"); DB = os.path.join(D, "dizin.db")
def kur():
    c = sqlite3.connect(DB); c.execute("create virtual table k using fts5(id unindexed, ad, etiket, acik, yazar, sure unindexed, lisans unindexed)")
    lis = {}
    for f in ("dev", "eval"):
        for i, v in json.load(open(f"{D}/FSD50K.metadata/{f}_clips_info_FSD50K.json", encoding="utf8")).items(): lis[i] = v
    gor = set(); s = []
    for v in json.load(open(f"{D}/fsd_final.json", encoding="utf8"))["data"]:
        l = lis.get(v["id"], {}).get("license", ""); gor.add(v["id"]); s.append((v["id"], v["file_name"], " ".join(v["tags"]), (v["description"] or "") + " | " + v["caption"], v["author"], v["duration"], l))
    for i, v in lis.items():
        if i not in gor: s.append((i, v["title"], " ".join(v["tags"]), v["description"], v["uploader"], -1, v["license"]))
    c.executemany("insert into k values(?,?,?,?,?,?,?)", s); c.commit(); print(len(s), "kayıt")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    if not os.path.exists(DB): kur()
    if len(sys.argv) < 2: sys.exit()
    c = sqlite3.connect(DB); yz = {}
    for y, l in c.execute("select yazar, lisans from k where lisans != ''"): z = yz.setdefault(y.lower(), [0, 0]); z["zero" in l] += 1   # yazarın bilinen kayıtlarının lisansı: iyi bir ipucu
    q, a, b, n = sys.argv[1], *(list(map(float, sys.argv[2:5])) + [0, 1e9, 25][len(sys.argv) - 2:])
    say = 0
    for r in c.execute("select id,ad,yazar,sure,lisans,substr(acik,1,150) from k where k match ? and (sure<0 or (sure>=? and sure<=?)) and (lisans='' or lisans like '%zero%') order by rank limit 400", (q, a, b)):
        z = yz.get(r[2].lower())
        if not r[4] and z and z[1] <= z[0]: continue
        say += 1
        if say > n: break
        print(r[0], "|", r[1][:60], "|", r[2], "|", f"{r[3]:.1f}", "|", "CC0" if r[4] else "?" if r[2].lower() not in yz else "cc0?" if yz[r[2].lower()][1] > yz[r[2].lower()][0] else "by", "|", re.sub(r"\s+", " ", re.sub("<[^>]+>", "", r[5])))
