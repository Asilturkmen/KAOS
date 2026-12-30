"""Pişen haritalardan dokuları boyar: renk (sRGB), normal (OpenGL), metal (R) + kapanma (G) + pürüzsüzlük (A).
python doku.py tufek|tabanca <ara klasör> <çıktı klasörü>
Bütün boya ve kabartma burada üretilir; dışarıdan tarama dokusu yoktur. Gürültü modelin 3B yerinden okunur, UV dikişinde kırılmaz."""
import sys, os, json, math, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
import importlib.util
AD, ARA, CIK = sys.argv[1:4]; t0 = time.time(); cv2.setNumThreads(8)
spec = importlib.util.spec_from_file_location("boya", os.path.join(os.path.dirname(os.path.abspath(__file__)), AD + "_boya.py")); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
bilgi = json.load(open(f"{ARA}/bilgi.json")); N = bilgi["boy"]; M = bilgi["malzeme"]; GR = [g[1] for g in bilgi["gruplar"]]; PR = [g[0] for g in bilgi["gruplar"]]


def de(*a): print("==", round(time.time() - t0, 1), *a, flush=True)
def yukle(ad): return np.load(f"{ARA}/{ad}.npy")


kim = yukle("kimlik").astype("f4"); mat = np.round(kim[..., 0] * 32).astype("i2") - 1; grp = np.round(kim[..., 1] * 256).astype("i2") - 1; dolu = mat >= 0; IDX = np.flatnonzero(dolu); K = len(IDX); de("dolu", round(K / N / N, 3))
al = lambda a: a.reshape(N * N, -1)[IDX]
q = al(yukle("konum")).astype("f4") * 2 - 1; P = np.stack([-q[:, 0], q[:, 2], -q[:, 1]], 1) * 1000
q = al(yukle("yon")).astype("f4") * 2 - 1; Y = np.stack([-q[:, 0], q[:, 2], -q[:, 1]], 1)
ke = al(yukle("kenar")).astype("f4"); ao = al(yukle("ao")).astype("f4"); mt = mat.ravel()[IDX]; gr = grp.ravel()[IDX]


# ---------------------------------------------------------------- gürültü
def _h(x, y, z, t):
    n = (x * 374761393 + y * 668265263 + z * 1274126177 + t * 1431655765) & 0xffffffff; n = ((n ^ (n >> 13)) * 1103515245) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff).astype("f4") / 32767.5 - 1


def gur(p, dalga, t=0):
    """Değer gürültüsü, -1..1. dalga: mm."""
    p = p / np.asarray(dalga, "f4") + 1000.5; i = np.floor(p).astype("i8"); f = p - i; f = f * f * (3 - 2 * f); x, y, z = i.T; a, b, c = f.T
    k = lambda dx, dy, dz: _h(x + dx, y + dy, z + dz, t)
    l0 = k(0, 0, 0) * (1 - a) + k(1, 0, 0) * a; l1 = k(0, 1, 0) * (1 - a) + k(1, 1, 0) * a; l2 = k(0, 0, 1) * (1 - a) + k(1, 0, 1) * a; l3 = k(0, 1, 1) * (1 - a) + k(1, 1, 1) * a
    return ((l0 * (1 - b) + l1 * b) * (1 - c) + (l2 * (1 - b) + l3 * b) * c).astype("f4")


def fbm(p, dalga, n=4, t=0, az=.5):
    s = 0; g = 1; tt = 0
    for i in range(n): s = s + gur(p, np.asarray(dalga, "f4") / 2 ** i, t + i * 7) * g; tt += g; g *= az
    return s / tt * 1.6


def ss(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def kar(a, b, m): m = m[:, None] if np.ndim(a) > 1 or np.ndim(b) > 1 or (np.ndim(b) == 1 and len(b) == 3 and len(m) != 3) else m; return a * (1 - m) + np.asarray(b, "f4") * m


# ---------------------------------------------------------------- çizik ve parmak izi levhaları (kendi üretimimiz, 100 mm, 2048)
def cizik_levha(t, adet, uz, egri=.15):
    r = np.random.RandomState(t); s = 4096; im = np.zeros((s, s), "u1")
    for _ in range(adet):
        x, y = r.rand(2) * s; a = r.normal(0, .5) + (r.rand() < .25) * r.rand() * 3; L = s * uz * r.rand() ** 2.2 + 30; b = r.normal(0, egri); n = 14; k = np.linspace(0, 1, n); aa = a + b * k
        p = np.stack([x + np.cumsum(np.cos(aa)) * L / n, y + np.cumsum(np.sin(aa)) * L / n], 1); c = int(70 + 185 * r.rand() ** 2)
        for dx in (-s, 0, s):
            for dy in (-s, 0, s): cv2.polylines(im, [np.int32((p + (dx, dy)) * 16)], False, c, 1 + (r.rand() < .12), cv2.LINE_AA, 4)
    return cv2.resize(im, (2048, 2048), interpolation=cv2.INTER_AREA).astype("f4") / 255


def parmak_levha(t, adet):
    r = np.random.RandomState(t); s = 2048; im = np.zeros((s, s), "f4"); mm = s / 100; yy, xx = np.mgrid[0:s, 0:s].astype("f4")
    ku = cv2.resize(r.rand(24, 24).astype("f4"), (s, s), interpolation=cv2.INTER_CUBIC); k2 = cv2.resize(r.rand(200, 200).astype("f4"), (s, s), interpolation=cv2.INTER_CUBIC)
    for _ in range(adet):
        cx, cy = r.rand(2) * s; a = r.rand() * 6.3; dx = (xx - cx + s / 2) % s - s / 2; dy = (yy - cy + s / 2) % s - s / 2; u = (dx * math.cos(a) + dy * math.sin(a)) / mm; v = (-dx * math.sin(a) + dy * math.cos(a)) / mm
        el = (u / 9) ** 2 + (v / 6.5) ** 2; mask = np.clip(1.25 - el, 0, 1) * np.clip(ku * 2.2 - .35 + .4 * r.rand(), 0, 1); ris = np.hypot(u + 2 + ku * 2.2, v * 1.35 + ku * 1.6)
        iz = .5 + .5 * np.sin(ris * 2 * math.pi / .52); im = np.maximum(im, mask * (.35 + .65 * iz) * (.45 + .55 * r.rand()) * np.clip(k2 * 1.6, .3, 1))
    return im


def levhalar():
    y = f"{ARA}/levha3.npz"
    if not os.path.exists(y): np.savez(y, c1=cizik_levha(1, 1500, .16), c2=cizik_levha(2, 260, .5, .4), pi=parmak_levha(3, 46))
    d = np.load(y); return {k: d[k] for k in d.files}


LV = levhalar(); de("levhalar")


def ornek(im, u, v, mm=100.0):
    s = im.shape[0]; n = len(u); w = 2048; pad = (-n) % w; f = lambda a: np.pad((a / mm * s) % s, (0, pad)).reshape(-1, w).astype("f4")
    if n == 0: return np.zeros(0, "f4")
    return cv2.remap(im, f(u), f(v), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).ravel()[:n]


def yuzey_uv(p, n):
    """Yüzün baktığı ana eksene göre düzlem izdüşümü (levha okumak için)."""
    a = np.abs(n); e = np.argmax(a, 1); u = np.where(e == 2, p[:, 0], p[:, 2]); v = np.where(e == 1, p[:, 0], p[:, 1]); return u + e * 37.0 + (n[np.arange(len(n)), e] > 0) * 19, v + e * 23.0


# ---------------------------------------------------------------- yazılar
YZ = np.zeros(K, "f4"); YR = np.zeros((K, 3), "f4"); YB = np.zeros(K, "f4"); GI = {g: np.flatnonzero(gr == i) for i, g in enumerate(GR)}


def yazilar():
    mmpx = 40
    for y in B.YAZILAR:
        m, g, yon, (a, b), boy = y[:5]; o = y[5] if len(y) > 5 else {}; f = ImageFont.truetype("C:/Windows/Fonts/" + o.get("font", "bahnschrift.ttf"), 400)
        if o.get("font", "").startswith("bahn") or "font" not in o: f.set_variation_by_axes([o.get("kalin", 600), o.get("dar", 87.5)])
        if callable(m): im = m(ImageDraw, Image, mmpx * boy)
        else:
            x0, y0, x1, y1 = f.getbbox(m); ca = f.getbbox("H"); k = boy * mmpx / (ca[3] - ca[1]); im = Image.new("L", (x1 - x0 + 40, y1 - y0 + 40), 0); ImageDraw.Draw(im).text((20 - x0, 20 - y0), m, 255, font=f); im = im.resize((max(4, int(im.width * k)), max(4, int(im.height * k))), Image.LANCZOS)
        im = np.pad(np.asarray(im, "f4") / 255, 12); im = cv2.GaussianBlur(im, (0, 0), mmpx * .05); h, w = im.shape
        ii = GI[g]; p = P[ii]; n = Y[ii]
        u, v, d = {"sol": (-(p[:, 2] - a), p[:, 1] - b, -n[:, 0]), "sag": (p[:, 2] - a, p[:, 1] - b, n[:, 0]), "ust": (p[:, 0] - a, p[:, 2] - b, n[:, 1]), "arka": (p[:, 0] - a, p[:, 1] - b, -n[:, 2])}[yon]
        if o.get("aci"): r = math.radians(o["aci"]); u, v = u * math.cos(r) + v * math.sin(r), -u * math.sin(r) + v * math.cos(r)
        if o.get("hiza") == "bas": u = u - w / mmpx / 2
        s = np.flatnonzero((d > .75) & {"sol": p[:, 0] < 0, "sag": p[:, 0] > 0}.get(yon, d > 0) & (np.abs(u) < w / mmpx / 2) & (np.abs(v) < h / mmpx / 2)); 
        if not len(s): print("UYARI yazı boşta", m, g); continue
        px = (u[s] * mmpx + w / 2).astype("f4"); py = (h / 2 - v[s] * mmpx).astype("f4"); n_ = len(s); pad = (-n_) % 512; t = cv2.remap(im, np.pad(px, (0, pad)).reshape(-1, 512), np.pad(py, (0, pad)).reshape(-1, 512), cv2.INTER_LINEAR).ravel()[:n_]
        j = ii[s]; YZ[j] = np.maximum(YZ[j], t * o.get("derin", .12)); YR[j] = np.where(t[:, None] > .02, np.array(o.get("renk", (.62, .62, .60)), "f4"), YR[j]); YB[j] = np.maximum(YB[j], t * o.get("boya", 0.0))


yazilar(); de("yazılar", len(B.YAZILAR))
AS = np.array([B.ASINMA.get(g, B.ASINMA.get(p, 1.0)) for g, p in zip(GR, PR)], "f4")


# ---------------------------------------------------------------- boya
class Ortam: pass


O = Ortam(); O.gur, O.fbm, O.ss, O.kar, O.ornek, O.LV, O.yuzey_uv, O.M, O.GR, O.PR = gur, fbm, ss, kar, ornek, LV, yuzey_uv, M, GR, PR
RENK = np.zeros((K, 3), "f4"); MET = np.zeros(K, "f4"); PUR = np.zeros(K, "f4"); YUK = np.zeros(K, "f4")


def parca(s):
    e = min(s + 60000, K); c = Ortam(); c.p = P[s:e]; c.n = Y[s:e]; c.m = mt[s:e]; c.g = gr[s:e]; c.as_ = AS[c.g]
    c.cukur = 1 - ke[s:e, 0]; c.kenar = 1 - ke[s:e, 1]; c.kenar2 = 1 - ke[s:e, 2]; c.ao = ao[s:e, 0]; c.ao2 = ao[s:e, 1]; c.yazi = YZ[s:e]; c.yrenk = YR[s:e]; c.yboya = YB[s:e]
    RENK[s:e], MET[s:e], PUR[s:e], YUK[s:e] = B.boya(O, c)


with ThreadPoolExecutor(12) as ex: list(ex.map(parca, range(0, K, 60000)))
de("boya"); YUK -= YZ

# ---------------------------------------------------------------- kabartmayı normale kat
def ac(a, bos=0.0): r = np.full((N * N,) + a.shape[1:], bos, a.dtype); r[IDX] = a; return r.reshape((N, N) + a.shape[1:])


def turev(img, ek, gecer):
    """Parça sınırında tek yanlı fark."""
    a = np.roll(img, -1, ek); b = np.roll(img, 1, ek); ga = np.roll(gecer, -1, ek); gb = np.roll(gecer, 1, ek); sh = (slice(None),) * 2 + ((None,) if img.ndim == 3 else ())
    fa = np.where(ga[sh], a - img, 0); fb = np.where(gb[sh], img - b, 0); s = (ga.astype("f4") + gb.astype("f4"))[sh]; return (fa + fb) / np.maximum(s, 1)


Pi = ac(P); dPx = np.linalg.norm(turev(Pi, 1, dolu), axis=2); med = np.median(dPx[dolu]); de("mm/piksel", round(float(med), 4), "piksel/mm", round(1 / float(med), 2)); del Pi
mmpx = np.clip(ndimage.uniform_filter(np.where(dolu, dPx, med), 5), med * .4, med * 8).astype("f4"); H = ac(YUK); dx = turev(H, 1, dolu) / mmpx; dy = turev(H, 0, dolu) / mmpx; lim = 1.6; dx = np.clip(dx, -lim, lim); dy = np.clip(dy, -lim, lim)
nb = yukle("normal").astype("f4") * 2 - 1; nb[~dolu] = (0, 0, 1); nx = nb[..., 0] - dx * nb[..., 2]; ny = nb[..., 1] + dy * nb[..., 2]; nz = np.maximum(nb[..., 2], .05); L = np.sqrt(nx * nx + ny * ny + nz * nz); nrm = np.stack([nx / L, ny / L, nz / L], 2)
# Kabartmanın çukuru rengi ve parlaklığı da etkiler
Hf = ac(YUK); of = np.where(dolu, Hf, 0); bl = ndimage.gaussian_filter(of, 3) / np.maximum(ndimage.gaussian_filter(dolu.astype("f4"), 3), .2); cuk = np.clip((bl - Hf) * 5, 0, 1) * dolu
de("normal")
renk = ac(RENK); met = ac(MET); pur = ac(PUR); kap = ac(np.clip(ao[:, 0] * .55 + ao[:, 1] * .45, 0, 1)); renk *= (1 - .45 * cuk)[..., None]; pur *= 1 - .25 * cuk; kap = np.clip(kap * (1 - .5 * cuk), 0, 1)

# ---------------------------------------------------------------- kenar taşırma ve yazma
uz, ind = ndimage.distance_transform_edt(~dolu, return_indices=True); tas = uz <= 20; iy, ix = ind[0], ind[1]
def yay(a, bos): r = a[iy, ix]; r[~tas] = bos; return r
renk = yay(renk, (.05, .05, .05)); nrm = yay(nrm, (0, 0, 1)); met = yay(met, 0); pur = yay(pur, .4); kap = yay(kap, 1)
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-6, 1) ** (1 / 2.4) - .055)
rs = np.random.RandomState(0); tit = rs.rand(N, N).astype("f4") - .5
b8 = lambda x: np.clip(x * 255 + .5 + (tit[..., None] if x.ndim == 3 else tit) * .5, 0, 255).astype("u1")
os.makedirs(CIK, exist_ok=True); A = AD.capitalize()
Image.fromarray(b8(srgb(renk))).save(f"{CIK}/{A}_Renk.png", compress_level=6); Image.fromarray(b8(nrm * .5 + .5)).save(f"{CIK}/{A}_Normal.png", compress_level=6)
Image.fromarray(np.dstack([b8(met), b8(kap), np.zeros((N, N), "u1"), b8(pur)]), "RGBA").save(f"{CIK}/{A}_MetalPuruzsuz.png", compress_level=6); de("yazıldı", [round(os.path.getsize(f"{CIK}/{A}_{k}.png") / 1e6, 1) for k in ("Renk", "Normal", "MetalPuruzsuz")])
