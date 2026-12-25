"""Dünyanın kenarında yolların dağa girdiği tünel ağızları (yerleri cevre_yol.py). Tünel kapalıdır: önünde bariyer durur, oyunun sınırı orada biter."""
from kampus_kit import *
import json, math, os
TUNEL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cevre_tunel.json")))   # python cevre_yol.py yazar
AD = ["TUZLA", "GAZİMAĞUSA", "KARPAZ", "İSKELE", "MARAŞ", "SAKARYA", "LEFKOŞA", "LİMAN"]
def tunel(i, x, y, aci, w):
    with yerel(x, y, aci):   # +x dağın içine doğru
        en, D = w / 2 + 1.0, 30
        for s in (-1, 1):
            kutu((D / 2, s * (en + .45), 3.2), (D, .9, 6.4), "Beton", kati=True); kutu((.1, s * (en + 1.5), 4.1), (1.4, 3.0, 8.2), "BetonKoyu", kati=True); kutu((-.62, s * (en + .35), 2.9), (.08, .5, 5.8), "Sari", uzak=False)
            for k in range(4): kutu((-.66, s * (en + .35), .7 + k * 1.45), (.06, .52, .7), "Siyah", uzak=False)
            a = math.radians(aci + 90 * s); u = en + 9   # yanda ikinci tünel varsa aradaki kanat duvarı yapılmaz
            if not any(math.dist((x + u * math.cos(a), y + u * math.sin(a)), t[:2]) < 10 for t in TUNEL):
              with yerel(-.4, s * (en + 2.9), s * -38): kutu((-4.5, 0, 2.2), (9, .7, 4.4), "TasKaplama", kati=True); kutu((-4.5, 0, 4.48), (9.2, 1.0, .2), "Beton")
            for k in range(3): kutu((5 + k * 8, s * (en - .1), 4.9), (2.2, .16, .22), "SariAcik")
            kutu((D / 2, s * (en - .32), .2), (D, .5, .4), "Beton")
        kutu((D / 2, 0, 6.75), (D, 2 * en + 1.8, .7), "Beton", kati=True); kutu((.05, 0, 7.3), (1.6, 2 * en + 6.2, 1.8), "BetonKoyu", kati=True); kutu((0, 0, 8.3), (2.0, 2 * en + 6.8, .26), "Beton"); kutu((-.8, 0, 6.32), (.16, 2 * en, .16), "Sari", uzak=False)
        kutu((22, 0, 3.2), (.5, 2 * en + .4, 6.4), "Siyah", kati=True); kutu((11, 0, 6.36), (22, 2 * en, .05), "Antrasit", uzak=False)
        kutu((-.86, 0, 7.35), (.1, 6.4, 1.15), "MaviKoyu"); yazi(AD[i % len(AD)] + " TÜNELİ", -.91, 0, 7.35, .5, "Beyaz", yon=180)
        for s in (-1, 1):   # kapalı yol bariyeri ve levhası
            kutu((1.6, s * w / 4, .95), (.12, w / 2 - .3, .26), "Beyaz", kati=True); kutu((1.6, s * w / 4, .5), (.12, w / 2 - .3, .2), "Beyaz")
            for k in range(3): kutu((1.53, s * (w / 4 + (k - 1) * w / 6.5), .95), (.04, .42, .27), "Kirmizi")
            for k in (-1, 1): kutu((1.6, s * w / 4 + k * (w / 4 - .5), .5), (.5, .1, 1.0), "GriKoyu")
        kutu((1.5, 0, 1.62), (.06, 2.0, .7), "Sari"); yazi("YOL KAPALI", 1.46, 0, 1.62, .26, "Siyah", yon=180); kutu((1.58, 0, .8), (.08, .08, 1.6), "GriKoyu")
for _i, _t in enumerate(TUNEL): bina(f"TUNEL{_i}")(lambda i=_i, t=_t: tunel(i, *t))
