"""Sergideki üç tablo: deniz ve kale, zeytinlik, soyut portre. python resimler.py <klasör>"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
K = sys.argv[1]; r = np.random.default_rng(7)
def gur(h, w, o): return np.asarray(Image.fromarray(r.random((max(2, h // o), max(2, w // o))).astype("f4")).resize((w, h), 3))
def firca(im, n=9000, boy=16, say=2):
    """Resmi fırça darbelerine çevirir."""
    a = np.asarray(im).astype(int); h, w = a.shape[:2]; o = im.filter(ImageFilter.GaussianBlur(6))
    for t in range(say):
        d = ImageDraw.Draw(o); L = boy / (t + 1); yon = gur(h, w, 90) * 5
        for x, y in zip(r.integers(0, w, n * (t + 1)), r.integers(0, h, n * (t + 1))):
            c = np.clip(a[y, x] + r.integers(-16, 17, 3), 0, 255); g = yon[y, x]; dx, dy = np.cos(g) * L, np.sin(g) * L * .45; d.line([(x - dx, y - dy), (x + dx, y + dy)], tuple(int(v) for v in c), max(2, int(L / 3.2)))
    b = np.asarray(o).astype("f4") * (.94 + .12 * gur(h, w, 3)[..., None]); return Image.fromarray(np.clip(b, 0, 255).astype("u1"))
def gecis(w, h, renk):
    y = np.linspace(0, 1, h); return np.stack([np.interp(y, [q[0] for q in renk], [q[1][i] for q in renk]) for i in range(3)], 1)[:, None].repeat(w, 1)
w, h = 768, 512; a = gecis(w, h, [(0, (58, 74, 122)), (.3, (214, 122, 84)), (.52, (250, 206, 128)), (.53, (60, 96, 122)), (1, (18, 44, 74))]); im = Image.fromarray(a.astype("u1")); d = ImageDraw.Draw(im); d.ellipse((470, 190, 550, 270), (255, 240, 196))
for i in range(60): y = 272 + i * 4; g = 8 + i * 1.2; x = 510 + r.normal(0, 12); d.line([(x - g, y), (x + g, y)], (250, 206, 140), 2)
d.polygon([(0, 270), (0, 214), (90, 176), (170, 210), (260, 188), (380, 268)], (70, 62, 92)); d.polygon([(30, 300), (30, 210), (60, 210), (60, 196), (100, 196), (100, 214), (210, 214), (210, 190), (262, 190), (262, 300)], (150, 104, 74)); [d.rectangle((34 + 24 * i, 200, 44 + 24 * i, 216), (150, 104, 74)) for i in range(9)]; d.polygon([(0, 330), (0, 292), (300, 290), (360, 318), (200, 340)], (62, 48, 52)); d.polygon([(600, 330), (690, 330), (676, 348), (612, 348)], (44, 34, 42)); d.polygon([(644, 236), (644, 326), (596, 326)], (240, 226, 206)); firca(im).save(K + "/Tablo1.png")
w, h = 640, 512; a = gecis(w, h, [(0, (120, 168, 196)), (.4, (232, 226, 196)), (.41, (196, 172, 92)), (1, (128, 92, 44))]); im = Image.fromarray(a.astype("u1")); d = ImageDraw.Draw(im); d.polygon([(0, 210), (120, 140), (230, 190), (360, 120), (500, 186), (640, 150), (640, 214)], (122, 134, 150))
for y, s in ((232, .5), (290, .85), (390, 1.4)):
    for x in range(int(40 * s), w, int(150 * s)):
        x += int(r.normal(0, 12)); d.polygon([(x - 8 * s, y + 60 * s), (x - 3 * s, y), (x + 6 * s, y), (x + 12 * s, y + 60 * s)], (74, 56, 40)); [d.ellipse((x + dx * s - 30 * s, y + dy * s - 22 * s, x + dx * s + 30 * s, y + dy * s + 22 * s), c) for dx, dy, c in ((-20, -8, (78, 98, 58)), (22, -6, (92, 112, 66)), (0, -26, (112, 132, 82)), (6, 4, (62, 82, 50)))]
firca(im).save(K + "/Tablo2.png")
w, h = 512, 640; im = Image.new("RGB", (w, h), (196, 176, 140)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 200, 640), (176, 74, 48)); d.rectangle((200, 420, 512, 640), (38, 66, 84)); d.polygon([(120, 640), (180, 430), (330, 430), (420, 640)], (24, 30, 44)); d.ellipse((150, 140, 360, 430), (222, 176, 128)); d.pieslice((150, 140, 360, 430), 90, 270, (120, 150, 160)); d.polygon([(255, 220), (296, 330), (252, 330)], (198, 128, 82)); d.polygon([(190, 250), (222, 232), (252, 252), (222, 266)], (246, 238, 220)); d.ellipse((214, 240, 232, 260), (26, 26, 34)); d.polygon([(276, 244), (314, 230), (340, 250), (310, 264)], (246, 238, 220)); d.ellipse((300, 236, 320, 258), (26, 26, 34)); d.polygon([(220, 366), (256, 354), (300, 368), (256, 386)], (168, 42, 40)); d.pieslice((130, 90, 380, 330), 180, 360, (44, 30, 28)); d.ellipse((396, 60, 470, 134), (232, 170, 60)); firca(im, 7000, 13).save(K + "/Tablo3.png")
