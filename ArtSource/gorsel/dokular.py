"""Taranmış CC0 yüzeyleri indirir ve kampüsün dokularına çevirir. python ArtSource/gorsel/dokular.py [ad...]
Her yüzey iki dosya: <Ad>.jpg renk, <Ad>_NR.jpg (R,G eğim, B pürüz; doğrusal). İndirilenler Logs/ham içinde kalır, repoya girmez."""
import sys, io, os, json, zipfile, urllib.request, concurrent.futures as cf, numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8'); HAM = 'Logs/ham/'; K = 'Assets/KAOS/Features/Kampus/Textures/'; os.makedirs(HAM, exist_ok=True)
def al(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'asset-fetcher/1.0'}), timeout=60).read()
def kaynak(k):
    """(renk, normalGL, pürüz) 2048 kare"""
    y = [HAM + f'{k.strip("@")}_{p}.jpg' for p in ('renk', 'normal', 'puruz')]
    if not all(map(os.path.exists, y)):
        if k[0] == '@':
            z = zipfile.ZipFile(io.BytesIO(al(f'https://ambientcg.com/get?file={k[1:]}_2K-JPG.zip'))); ad = z.namelist()
            for p, s in zip(y, ('_Color.jpg', '_NormalGL.jpg', '_Roughness.jpg')): open(p, 'wb').write(z.read(next(a for a in ad if a.endswith(s))))
        else:
            d = json.loads(al(f'https://api.polyhaven.com/files/{k}')); bul = lambda *a: next(d[x]['2k']['jpg']['url'] for x in a if x in d)
            for p, u in zip(y, (bul('Diffuse', 'diff_png', 'Color'), bul('nor_gl'), bul('Rough', 'rough'))): open(p, 'wb').write(al(u))
    return [np.asarray(Image.open(p).convert(m).resize((2048, 2048), Image.LANCZOS), np.float32) / 255 for p, m in zip(y, ('RGB', 'RGB', 'L'))]
L = lambda c: c @ np.array([.3, .59, .11], np.float32)
def renkle(c, hedef, guc=1., doy=1.):
    """Ortalamayı hedef sRGB'ye taşır, dokunun kendi oynaklığını korur."""
    h = np.array(hedef, np.float32) / 255; m = c.mean((0, 1)); g = L(c)[..., None]; c = g + (c - g) * doy; return np.clip(h * (1 + (c / np.maximum(c.mean((0, 1)), 1e-3) - 1) * guc), 0, 1)
def yaz(ad, c, n, r, boy=2048):
    for son, a in ((ad, c), (ad + '_NR', np.dstack([n[..., 0], n[..., 1], r]))): Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((boy, boy), Image.LANCZOS).save(K + son + '.jpg', quality=90, subsampling=0 if son.endswith('_NR') else 2)
    # eski png yerini aynı kimlikle (guid) jpg'ye bırakır: malzemeler ve prefab'lar kopmaz
    for u in ('.png',):
        if os.path.exists(K + ad + u):
            os.remove(K + ad + u)
            if os.path.exists(K + ad + u + '.meta'): os.replace(K + ad + u + '.meta', K + ad + '.jpg.meta')
    print(ad, os.path.getsize(K + ad + '.jpg') // 1024, 'KB', (c.mean((0, 1)) * 255).round())
def hn(h, g):   # yükseklikten eğim (GL: +Y yukarı), döşenir
    x = (np.roll(h, 1, 1) - np.roll(h, -1, 1)) * g; y = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * g; z = np.ones_like(h); k = 1 / np.sqrt(x * x + y * y + 1); return np.dstack([x * k, y * k, z * k]) * .5 + .5
def kat(a, b): t = np.dstack([a[..., 0] + b[..., 0] - .5, a[..., 1] + b[..., 1] - .5, a[..., 2]]); return np.clip(t, 0, 1)
def tek(ad, k, hedef, guc=1., doy=1., boy=2048): c, n, r = kaynak(k); yaz(ad, renkle(c, hedef, guc, doy), n, r, boy)
def parke(ad, k, hedef):
    """Kampüsün kilit parke deseni kalır, taşların yüzü taranmış beton olur."""
    y = HAM + ad + '_desen.png'
    if not os.path.exists(y): Image.open(K + ad + '.png').save(y)
    p = np.asarray(Image.open(y).convert('RGB').resize((2048, 2048), Image.BICUBIC), np.float32) / 255; g = L(p); c, n, r = kaynak(k); cl = L(c); d = cl / cl.mean()
    from PIL import ImageFilter
    yum = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)), np.float32) / 255; derz = np.clip((np.median(yum) * .86 - yum) / .12, 0, 1); renk = p * (.55 + .45 * d)[..., None] * (1 - .35 * derz[..., None])
    yaz(ad, renkle(renk, hedef, 1.) if hedef else renk, kat(hn(yum, 7.), n), np.clip(r * .9 + derz * .25, 0, 1))
def siva():
    c, n, r = kaynak('@PaintedPlaster017'); e = HAM + 'Siva_eski.png'
    if not os.path.exists(e): Image.open(K + 'Siva.png').save(e)
    es = np.asarray(Image.open(e).convert('RGBA').resize((2048, 2048), Image.BICUBIC), np.float32) / 255; l = L(c); b = np.clip(.5 + (l - l.mean()) * 1.5, 0, 1)
    Image.fromarray((np.dstack([n[..., 0], n[..., 1], b, es[..., 3]]) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(K + 'Siva.png'); print('Siva')
IS = {
    'Asfalt': lambda: tek('Asfalt', 'asphalt_02', (92, 92, 94), .95, .5), 'TasDoseme': lambda: tek('TasDoseme', '@PavingStones128', (186, 178, 164), .9, .8), 'Parke': lambda: parke('Parke', 'concrete_floor_worn_001', (158, 148, 132)), 'ParkeNotr': lambda: parke('ParkeNotr', 'concrete_floor_worn_001', None),
    'KiremitCati': lambda: tek('KiremitCati', '@RoofingTiles014A', (176, 92, 62), 1.05, 1.), 'KoyuKiremitCati': lambda: tek('KoyuKiremitCati', 'clay_roof_tiles', (104, 62, 48), .9, .8), 'DuzCati': lambda: tek('DuzCati', 'concrete_floor_worn_001', (168, 163, 154), 1.2, .8, 1024),
    'Cim': lambda: tek('Cim', '@Grass004', (92, 108, 54), .85, .8), 'KuruOt': lambda: tek('KuruOt', '@Ground037', (134, 120, 84), .85, .55), 'KirmiziToprak': lambda: tek('KirmiziToprak', 'dirt', (132, 98, 72), 1., .8), 'AcikToprak': lambda: tek('AcikToprak', '@Ground106', (164, 144, 114), .85, .7), 'Kum': lambda: tek('Kum', 'sandy_gravel_02', (196, 176, 142), .9, .6, 1024),
    'Kabuk': lambda: tek('Kabuk', 'bark_brown_02', (104, 86, 68), 1., .7, 1024), 'PalmiyeGovde': lambda: tek('PalmiyeGovde', 'palm_tree_bark', (128, 112, 92), 1., .8, 1024), 'Tugla': lambda: tek('Tugla', 'red_brick', (150, 84, 64), 1., .9, 1024), 'Siva': siva,
}
if __name__ == '__main__':
    q = sys.argv[1:] or list(IS)
    with cf.ThreadPoolExecutor(3) as h: list(h.map(lambda a: IS[a](), q))
