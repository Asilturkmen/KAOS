# Bir klasördeki kareleri tek sayfada toplar: python sayfa.py <klasör> [sütun] [sol,üst,sağ,alt (0-1)]
import glob, os, sys
from PIL import Image, ImageDraw
k = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 5; b = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else [0, 0, 1, 1]
fs = sorted(glob.glob(k + '/*.png')); w = 2400 // n; im = None
for i, f in enumerate(fs):
    a = Image.open(f).convert('RGB'); W, H = a.size; a = a.crop((int(b[0]*W), int(b[1]*H), int(b[2]*W), int(b[3]*H))); h = w * a.height // a.width
    if im is None: im = Image.new('RGB', (w*n, h*((len(fs)+n-1)//n)))
    a = a.resize((w, h), Image.LANCZOS); ImageDraw.Draw(a).text((6, 4), os.path.basename(f)[:-4], fill=(255, 255, 0)); im.paste(a, (i % n*w, i//n*h))
im.save(k + '.jpg', quality=88); print(len(fs), im.size)
