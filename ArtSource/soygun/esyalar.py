"""Soygun eşyaları: çalınacak mallar, matkap, çivili şerit, kamera, iş panosu.
blender -b --factory-startup -P esyalar.py -- <mutlak yol>/Esyalar.fbx     (tablo resimleri: resimler.py, sesler: sesler.py)"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from parca import *

A, KO, SI, ME, BR, BE, KI, MA, YE, SA = "Altin", "Ahsap", "Siyah", "Metal", "Bronz", "Beyaz", "Kirmizi", "Mavi", "Kumas", "Sari"

def cerceve(w, h, k=.09):
    kutu((0, 0, .015), (w, h, .02), KO, r=.002)
    for s in (-1, 1): kutu((s * (w / 2 + k / 2 - .01), 0, .03), (k, h + 2 * k - .02, .06), A, r=.018, seg=3); kutu((0, s * (h / 2 + k / 2 - .01), .03), (w, k, .06), A, r=.018, seg=3)
for i, (w, h) in enumerate(((1.2, .8), (1.0, .8), (.8, 1.0)), 1): cerceve(w, h); tabela((0, 0, .028), w, h, f"Tablo{i}"); bitir(f"Tablo{i}")

# kanatlı heykel: bronz, koyu taş tabanda
kutu((0, .04, 0), (.3, .08, .3), SI, r=.01); torna([(0, .08), (.09, .08), (.05, .16), (.035, .3), (.06, .42), (.045, .5), (0, .5)], BR); top((0, .56, .01), (.045, .055, .05), BR)
for s in (-1, 1):
    levha([(0, 0), (.10 * s, .10), (.24 * s, .34), (.19 * s, .33), (.17 * s, .27), (.12 * s, .27), (.10 * s, .2), (.05 * s, .19), (.0, .12)], .022, BR, (.03 * s, .3, -.02), (0, 18 * s, 0), r=.006)
bitir("Heykel")
torna([(0, 0), (.09, 0), (.10, .02), (.07, .05), (.13, .16), (.165, .28), (.14, .40), (.07, .48), (.06, .53), (.09, .57), (.08, .57), (.05, .53), (0, .5)], "Cini"); torna([(.166, .27), (.169, .28), (.166, .29)], A); torna([(.092, .565), (.095, .575), (.085, .575)], A); bitir("Vazo")
torna([(0, 0), (.09, 0), (.09, .06), (.03, .09), (.022, .16), (.05, .2), (.11, .30), (.125, .42), (.115, .42), (.09, .3), (0, .22)], A)
for s in (-1, 1): boru([(.115 * s, .40, 0), (.19 * s, .39, 0), (.18 * s, .29, 0), (.085 * s, .25, 0)], .011, A)
kutu((0, .03, 0), (.2, .06, .2), SI); bitir("Kupa")
kutu((0, .012, 0), (.36, .022, .25), ME, r=.006); kutu((0, .024, .03), (.32, .003, .12), SI, r=.001); kutu((0, .13, -.15), (.36, .24, .012), ME, r=.005, rot=(-14, 0, 0)); kutu((0, .132, -.142), (.335, .212, .004), "Ekran", r=.001, rot=(-14, 0, 0)); bitir("Laptop")
kutu((0, .07, 0), (.32, .14, .24), "Yesil", r=.012); kutu((0, .143, 0), (.325, .012, .245), "Yesil", r=.005); boru([(-.06, .15, 0), (-.05, .185, 0), (.05, .185, 0), (.06, .15, 0)], .007, ME); kutu((0, .1, .122), (.05, .05, .008), A); bitir("Kutu")
# spor çanta: ağzından para desteleri görünür
kutu((0, .17, 0), (.62, .3, .32), YE, r=.09, seg=4); [kutu((x, .17, 0), (.03, .31, .33), SI, r=.004) for x in (-.17, .17)]
for i in range(5): kutu((-.18 + .09 * i, .325, (-1) ** i * .02), (.08, .03, .15), "Para", r=.003, rot=(0, 12 * (i % 3 - 1), 4 * (i % 2))); kutu((-.18 + .09 * i, .326, (-1) ** i * .02), (.082, .031, .03), BE, r=.002, rot=(0, 12 * (i % 3 - 1), 4 * (i % 2)))
for s in (-1, 1): boru([(-.17, .3, .15 * s), (-.14, .42, .1 * s), (.14, .42, .1 * s), (.17, .3, .15 * s)], .012, SI)
bitir("Canta")
for z in range(3):
    for x in range(3 - z): kutu((-.1 * (2 - z) / 1 + .2 * x, .035 + .07 * z, 0), (.17, .06, .3 - .01 * z), A, r=.012)
bitir("Kulce")
# küçük kasa
kutu((0, .42, 0), (.72, .8, .66), SI, r=.03, seg=3); kutu((0, .42, .335), (.6, .68, .03), "Antrasit", r=.012); torna([(0, 0), (.07, 0), (.07, .02), (.05, .04), (0, .04)], ME, (.0, .5, .35), rot=(90, 0, 0)); [boru([(0, .5, .385), (.12 * math.cos(a), .5 + .12 * math.sin(a), .385)], .009, ME) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6)]; kutu((.2, .5, .355), (.04, .16, .03), ME); [kutu((s * .3, .02, t * .26), (.08, .04, .08), ME) for s in (-1, 1) for t in (-1, 1)]; kutu((0, .24, .352), (.22, .06, .004), A); bitir("Kasa")
kutu((0, .05, 0), (.22, .1, .2), KO, r=.012); kutu((0, .105, 0), (.18, .012, .16), "Kirmizi", r=.004); torna([(.034, 0), (.05, 0), (.052, .008), (.034, .012)], A, (0, .115, 0)); torna([(0, 0), (.036, 0), (.036, .006), (0, .006)], BE, (0, .117, 0)); [kutu((0, .116, s * .062), (.03, .008, .05), A, r=.002) for s in (-1, 1)]; bitir("Saat")
kutu((0, .002, 0), (.086, .003, .054), MA, r=.001); kutu((0, .004, -.012), (.086, .001, .012), SI, r=0); kutu((-.026, .004, .012), (.016, .001, .012), A, r=0); bitir("Kart")
# matkap: kapıya yapışan sehpa, gövde, uç (+z kapıya bakar)
[boru([(s * .16, -.9 if s else -.9, -.35), (s * .06, 0, -.1)], .014, SI) for s in (-1, 1)]; boru([(0, -.9, -.75), (0, 0, -.12)], .014, SI); kutu((0, .02, -.18), (.13, .16, .34), SA, r=.03); kutu((0, -.12, -.24), (.06, .16, .08), SI, r=.02); silindir((0, .02, 0), (0, .02, .1), .035, ME, .02); silindir((0, .02, .1), (0, .02, .24), .009, ME); kutu((0, .13, -.2), (.09, .05, .12), "Ekran", r=.01); bitir("Matkap", (0, 0, 0))
# çivili şerit: 4,2 m
for i in range(14):
    x = -1.95 + .3 * i; kutu((x, .012, 0), (.27, .02, .22), SI, r=.006); [torna([(0, .02), (.012, .02), (0, .085)], ME, (x + a, 0, b), n=6) for a in (-.08, .0, .08) for b in (-.05, .05)]
boru([(-2.1, .02, 0), (2.1, .02, 0)], .012, SA); bitir("Civi")
# duvar kamerası: +z ileri, arkası duvarda
kutu((0, 0, .02), (.09, .09, .04), BE, r=.01); boru([(0, 0, .04), (0, -.05, .12)], .014, BE); bitir("KameraAyak")
kutu((0, 0, .06), (.1, .09, .24), BE, r=.02); silindir((0, 0, .17), (0, 0, .2), .036, SI); kutu((0, .055, .05), (.12, .012, .28), BE, r=.004); kutu((.035, -.02, .181), (.008, .008, .004), "Kirmizi", r=.001); bitir("KameraBas")
# iş panosu: iki ayaklı, çatılı mantar pano
for s in (-1, 1): kutu((s * .85, 1.0, 0), (.09, 2.0, .09), KO, r=.012, kati=True)
kutu((0, 1.35, 0), (1.7, 1.05, .05), KO, kati=True); kutu((0, 1.35, .028), (1.58, .93, .01), "Mantar", r=.002); kutu((0, 2.03, .05), (1.98, .05, .4), KO, r=.01, rot=(10, 0, 0)); yazi("GECE İŞLERİ", (0, 1.74, .04), .09, SI, kalin=.01)
for i, (x, y, w, h, c, a) in enumerate(((-.52, 1.42, .3, .38, BE, 3), (-.14, 1.36, .3, .4, SA, -4), (.24, 1.44, .28, .36, BE, 2), (.58, 1.36, .26, .4, "Kagit", -3), (-.5, 1.03, .34, .24, "Kagit", -2), (.1, 1.02, .4, .24, BE, 1.5), (.56, 1.04, .26, .22, SA, 5))):
    kutu((x, y, .036 + .001 * i), (w, h, .003), c, r=0, rot=(0, 0, a)); [kutu((x, y + h * (.28 - .16 * j), .039 + .001 * i), (w * (.8 if j else .6), .014 if j else .03, .001), SI, r=0, rot=(0, 0, a)) for j in range(4)]; top((x, y + h * .42, .042), .012, KI, n=8)
bitir("Pano"); carpisma("Pano_Carpisma")
aktar(sys.argv[sys.argv.index("--") + 1])
