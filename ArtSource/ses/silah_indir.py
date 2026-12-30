"""Silah sesi ham kayıtlarını indirir (ham/silah): archive.org'daki The Free Firearm Sound Library'nin 3,3 GB'lık zip'inden yalnız gereken parçalar (HTTP aralık isteğiyle) ve FSD50K'dan (Hugging Face) birkaç kayıt.
İki yer de otomatik erişime izin verir (robots.txt, 2026-12-30). Hepsi CC0. Freesound ve OpenGameArt yapay zekâ araçlarına kapalıdır, oradan indirilmez."""
import concurrent.futures as F, io, json, os, re, struct, time, urllib.parse, urllib.request, zipfile, zlib
K = os.path.dirname(os.path.abspath(__file__)); H = f"{K}/ham/silah"; IA = "https://archive.org/download/the-free-firearm-sound-effects-library-by-still-north-media/"; HF = "https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/clips/"; UA = {"User-Agent": "ses-indirici/1.0"}
PARCA = dict(D=[*range(2, 23)], C=[0, 1, 3, 6, 7, 10, 11, 12, 13], X=[*range(2, 20), 24, 26, 27], A=[*range(2, 12), 15, 16, 17, 19, 30, 31], F=[2, 3, 4, 5, 8, 10, 16, 22, 23])
ATIS = ["D_24P", "D_32P", "W_24P", "E_18P"]   # yankı ve kuru atış (AR-15, Tikka, Arisaka); ayrı zip'te
FSD = ["dev/337233", "dev/259553", "dev/197472", "dev/264653", "dev/180780", "dev/180760", "dev/180754"]
def al(u, a=None, b=None): return urllib.request.urlopen(urllib.request.Request(u, headers=UA | ({"Range": f"bytes={a}-{b - 1}"} if b else {})), timeout=60)
class Uzak(io.RawIOBase):
    """Uzak dosyayı dosya gibi okur: zip dizini için."""
    def __init__(s, u): r = al(u, 0, 1); s.u, s.n, s.p, s.t = r.geturl(), int(r.headers["Content-Range"].split("/")[1]), 0, (0, b"")
    def seekable(s): return True
    def tell(s): return s.p
    def seek(s, o, w=0): s.p = (0, s.p, s.n)[w] + o; return s.p
    def read(s, n=-1):
        n = s.n - s.p if n < 0 else min(n, s.n - s.p); a, v = s.t
        if not (a <= s.p and s.p + n <= a + len(v)): a = s.p; v = al(s.u, a, min(s.n, a + max(n, 1 << 18))).read(); s.t = (a, v)
        r = v[s.p - a:s.p - a + n]; s.p += len(r); return r
def liste():
    """Kütüphanenin kendi tablosu: parça adı, silah, hareket."""
    import html; z = zipfile.ZipFile(io.BytesIO(al(IA + "Master%20Sheet.xlsx").read())); ss = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", s))) for s in re.findall(r"(?s)<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode("utf8"))]; R = []
    for r in re.findall(r"(?s)<row[^>]*>(.*?)</row>", z.read("xl/worksheets/sheet1.xml").decode("utf8")): R.append(" | ".join(ss[int(v[1])] if 't="s"' in a and (v := re.search(r"<v>([^<]*)</v>", b or "")) else (v[1] if (v := re.search(r"<v>([^<]*)</v>", b or "")) else "") for a, b in re.findall(r"(?s)<c([^>]*?)(?:/>|>(.*?)</c>)", r)))
    open(f"{H}/liste.txt", "w", encoding="utf8").write("\n".join(R))
def main():
    os.makedirs(H, exist_ok=True); os.path.exists(f"{H}/liste.txt") or liste(); L = [f"{k}_{i}.wav" for k, v in PARCA.items() for i in v if not os.path.exists(f"{H}/{k}_{i}.wav")]
    for zp, M in (("Raw Master Tracks.zip", L), ("Prepared SFX Library.zip", [f"{a}.wav" for a in ATIS if not os.path.exists(f"{H}/{a}.wav")])):
        if not M: continue
        u = Uzak(IA + urllib.parse.quote(zp)); A = {os.path.basename(i.filename): i for i in zipfile.ZipFile(u).infolist() if not i.filename.startswith("__MACOSX")}
        def cek(ad):
            i = A[ad]; v = al(u.u, i.header_offset, i.header_offset + 430 + len(i.filename.encode()) + i.compress_size).read(); n, e = struct.unpack("<HH", v[26:30]); d = v[30 + n + e:30 + n + e + i.compress_size]; d = zlib.decompress(d, -15) if i.compress_type == 8 else d; assert zlib.crc32(d) == i.CRC, ad; open(f"{H}/{ad}", "wb").write(d); return ad
        with F.ThreadPoolExecutor(2) as p: [print(a) for a in p.map(cek, M)]
    for q in FSD:
        s, n = q.split("/"); y = f"{H}/fsd_{n}.wav"
        if os.path.exists(y): continue
        assert "publicdomain/zero" in json.load(open(f"{K}/ham/dizin/FSD50K.metadata/{s}_clips_info_FSD50K.json", encoding="utf8"))[n]["license"], n; open(y, "wb").write(al(f"{HF}{q}.wav").read()); print("fsd", n); time.sleep(.5)
if __name__ == "__main__": main()
