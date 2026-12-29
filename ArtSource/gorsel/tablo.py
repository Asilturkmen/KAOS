"""Kareleri tek resimde yan yana dizer. python tablo.py <çıktı.jpg> <sütun> <klasör veya resim>...  Klasör verilirse aynı adlı kareler alt alta karşılaştırılır."""
import sys, os
from PIL import Image, ImageDraw
out, n, kay = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
if all(os.path.isdir(k) for k in kay):
    ad = [a for a in sorted(os.listdir(kay[-1])) if a.endswith('.jpg')]; r = [os.path.join(k, a) for a in ad for k in kay if os.path.exists(os.path.join(k, a))]
else: r = kay
W = 1920 // n; H = W * 9 // 16; im = Image.new('RGB', (W * n, H * ((len(r) + n - 1) // n)))
for i, f in enumerate(r):
    im.paste(Image.open(f).resize((W, H), Image.LANCZOS), (i % n * W, i // n * H)); ImageDraw.Draw(im).text((i % n * W + 6, i // n * H + 4), '/'.join(f.replace('\\', '/').split('/')[-2:]), fill=(255, 255, 0))
im.save(out, quality=88)
