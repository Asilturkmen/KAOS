"""Salamis tarafında (kampüs sınırının doğusu) hiçbir ot haritasının kapsamadığı yeri doldurur: Data/OtCevre.bytes.
Zemin türünü oyunun ses haritasından okur (Resources/KaosSes/ZeminTuru.bytes, 0 çim 1 toprak), yol ve kaldırıma dokunmaz.
Tekrar çalıştırmak zararsızdır. kampus_cevre.py yeniden çalıştırılırsa ardından bunu da çalıştır:  python ArtSource/gorsel/ot_bosluk.py"""
import gzip, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Assets', 'KAOS', 'Features')
SINIR = [(270, 575), (270, 520), (352, 400), (346, 350), (545, 112), (604, 98), (735, -80), (852, -320), (932, -442), (985, -478), (985, 575)]
N = 2048
yol = os.path.join(K, 'Kampus', 'Data', 'OtCevre.bytes'); b = np.fromfile(yol, np.uint8)
t = np.zeros(N * N, np.uint8)
for k in range(4): t[k::4] = b >> 2 * k & 3
t = t.reshape(N, N)
im = Image.new('L', (N, N)); ImageDraw.Draw(im).polygon([((x + 1000) / 2000 * N, (1000 - z) / 2000 * N) for x, z in SINIR], fill=255); alan = np.array(im) > 0
z = np.frombuffer(gzip.decompress(open(os.path.join(K, 'Ses', 'Resources', 'KaosSes', 'ZeminTuru.bytes'), 'rb').read()), np.uint8)
y = np.zeros(4096 * 4096, np.uint8); y[0::2] = z & 15; y[1::2] = z >> 4; y = y.reshape(4096, 4096)[::-1]       # görüntü sırası: kuzey üstte
bitki = (y <= 1).reshape(N, 2, N, 2).all((1, 3)); toprak = (y == 1).reshape(N, 2, N, 2).mean((1, 3)) > .5
r = np.random.default_rng(7); g = sum(np.array(Image.fromarray(r.random((n, n)).astype(np.float32)).resize((N, N), Image.BICUBIC)) * a for n, a in ((40, .6), (130, .3), (400, .1)))
yeni = np.where(toprak, 3, np.where(g > .50, 1, 2)).astype(np.uint8)
sec = alan & bitki & (t == 0); t[sec] = yeni[sec]; q = t.reshape(-1, 4); (q[:, 0] | q[:, 1] << 2 | q[:, 2] << 4 | q[:, 3] << 6).astype(np.uint8).tofile(yol)
print('doldurulan', int(sec.sum()), 'kare; toplam', np.bincount(t.ravel(), minlength=4).tolist())
