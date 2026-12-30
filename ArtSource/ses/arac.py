"""Araç sesleri: korna, alarm, siren, kapı, cam, lastik, elektrik motoru, yangın, hava kapısı."""
from cik import *
from isabet import an, karis, dib
A = "Features/Araclar/Audio/"
def tur_bul(x, a, b):
    """x'in [a, b] sn arasındaki en iyi tekrar süresi (zarf ve dalga benzerliği)."""
    y = suz(x, "bandpass", (300, 3000)); n = len(y) - int(b * H) - 1; n = min(n, 4 * H); r = np.arange(int(a * H), int(b * H)); F = np.fft.rfft(y[:n + int(b * H)], 1 << 20); G = np.fft.rfft(y[:n], 1 << 20); c = np.fft.irfft(F * np.conj(G), 1 << 20)[r]; e = np.concatenate([[0], np.cumsum(y ** 2)]); return r[int(np.argmax(c / np.sqrt(e[r + n] - e[r] + 1e-9)))]
def ambulans():
    """Uluyan siren: hoparlörün yanında duran kayıt; bir tam uluma, dönüş noktası yumuşatılıp düzey eşitlenerek döngülenir."""
    for ad, no, a, b, t0, pa, pb in (("KornaAmbulans", 325280, 0, 18, 4.9, 4.2, 5.2),):
        x = ust(oku(no, a, b), 300); p = tur_bul(x, pa, pb); z = zarf(x, 250); x = x * np.clip((np.median(z) / z) ** .8, .3, 4); i = int(t0 * H); n = int(.12 * H); y = dongu(x[i:i + p + n], .12); y = egri(np.concatenate([y] * 3), [(200, -20), (450, 0), (1500, 1), (4000, 0), (12000, -4)])[len(y):2 * len(y)]; cik(A + ad + ".wav", y, [no], tp=-3, dongu=True)
R = 32000   # eski dosyalarla aynı biçim
def tut(x, sure, gecis=.12):
    """Basılı tutulan korna: kayıttaki sabit bölümden, düzeyi eşitlenmiş dikişsiz döngü."""
    z = zarf(x, 60); x = x * np.clip(np.median(z) / z, .5, 2); n, g = int(sure * H), int(gecis * H)
    if len(x) < n + g: x = np.concatenate([dongu(x, gecis)] * 6)
    m = suz(x, "bandpass", (200, 3000)); en = max(range(n - int(.03 * H), min(n + int(.03 * H), len(x) - g)), key=lambda k: float((m[:g] * m[k:k + g]).sum()))   # dalga hizası
    return dongu(x[:en + g], gecis)
def yazd(ad, x, kay, lu, tp=-3): x = x - x.mean(); x = x * gen(lu - lufs(np.concatenate([x] * 4))); x = sinirla(x, tp) if tepe(x) > tp else x; return cik(A + ad + ".wav", x, kay, hz=R, tp=min(tp, tepe(x)), dongu=True, islem="dongu")
def korna():
    P = [(60, -20), (200, -3), (450, 0), (2500, 0), (5000, -4), (12000, -12)]
    yazd("Korna", tut(egri(oku(450821, 6.25, 7.65), P), 1.), [450821], -16)
    yazd("KornaKucuk", tut(egri(oku(182474, 1.7, 2.5), [(60, -20), (300, -8), (700, 0), (2500, 1), (5000, -3), (12000, -12)]), .5, .1), [182474], -17)
    yazd("KornaOtobus", tut(egri(oku(637920, 5.1, 6.55), [(60, -8), (150, 0), (2500, 0), (5000, -4), (12000, -12)]), 1.), [637920], -14)
    x = oku(51747, 0, 2.62); p = tur_bul(x, .6, .72); y = egri(np.concatenate([x[:p + int(.02 * H)]]), P); yazd("Alarm", np.tile(dongu(y, .02), 2), [51747], -17)
def kapi():
    K1 = [(60, 1), (200, 1), (900, 1), (3000, 2), (12000, 0)]
    y = lambda ad, x, k, tp=-3: cik(A + ad + ".wav", x, k, hz=R, tp=tp, bas=1, son=40)
    y("Kapi", karis(.5, (an(154751, 1.48, .5, K1, son=260), 0, 1), (an(208695, .14, .4, K1, son=200), .004, .45)), [154751, 208695])
    y("KapiAc", karis(.42, (an(335102, .46, .3, K1, son=150), 0, 1), (an(335102, .82, .1, K1, son=60), .17, .6)), [335102], -5)
    c = an(587928, .06, .75, [(60, -10), (300, 0), (2500, -1), (6000, -4), (12000, -8)], son=350); d = an(163364, 9.02, .7, [(60, -6), (300, 0), (12000, -3)], son=350); v = an(452666, 1.62, .5, [(60, 0), (300, 0), (3000, -4), (12000, -8)], son=300)
    y("Cam", np.tanh(karis(.9, (c, 0, .8), (d, .012, .8), (v, 0, .6)) * 1.4), [587928, 163364, 452666])
    # havalı kapı: valfin boşalması, kanadın yürümesi, yerine oturması
    h = egri(ust(oku(341200, .92, 1.75), 200), [(200, -4), (900, 0), (4000, 0), (9000, -6), (14000, -14)]); h = bas_son(h / np.abs(h).max(), 1, 500); q = np.arange(len(h)) / H; h = h * np.exp(-q * 2.2)
    m = egri(ust(oku(379372, .3, 1.3), 120), [(60, -6), (300, 0), (12000, -4)]); m = bas_son(m / np.abs(m).max(), 60, 100); o = an(379374, 1.1, .35, [(60, 2), (300, 1), (12000, -4)], son=200); o2 = an(379372, 1.57, .3, [(60, 2), (300, 1), (12000, -4)], son=200)
    y("HavaliKapi", np.tanh(karis(1.15, (h, 0, 1), (m, .05, .35), (o, .74, .75), (o2, .76, .5)) * 1.2), [341200, 379372, 379374], -4)
def yol():
    x, _ = en_iyi_dongu(egri(ust(oku(179121, 2, 29), 45), [(60, -6), (150, -2), (400, 1), (1500, 2), (4000, 0), (12000, -6)]), 3., .5); yazd("Lastik", x, [179121], -18)
    # elektrik motoru: yavaş giden elektrikli trenin çekiş motoru ve evirici tınısı
    e = perde(oku(341203, 21.2, 24.4), .66); e = egri(ust(e, 60), [(60, -10), (150, 0), (700, 1), (1800, -4), (4000, -14), (12000, -30)]); z = zarf(e, 400); e = e * np.clip(np.median(z) / z, .3, 3); d = egri(np.tile(dongu(perde(oku(647663, .05, 2.25), .8), .3), 3), [(60, -6), (150, 0), (900, -3), (2500, -16), (12000, -40)])[:len(e)]
    x, _ = en_iyi_dongu(e / np.sqrt((e ** 2).mean()) + .6 * d / np.sqrt((d ** 2).mean()), 2.6, .7); yazd("Elektrik", x, [341203, 647663], -19)
    # yanan araç: alevin gürlemesi ile çıtırtılar
    e = egri(ust(oku(234548, 2.5, 12.5), 45), [(60, -5), (200, 0), (1500, 2), (5000, 0), (12000, -5)]); c = egri(ust(oku(370938, 4, 14), 500), [(500, -6), (1500, 0), (6000, 0), (12000, -4)]); n = min(len(e), len(c)); x, _ = en_iyi_dongu(e[:n] / np.sqrt((e ** 2).mean()) + .8 * c[:n] / np.sqrt((c ** 2).mean()), 5., .6)
    x = x - x.mean(); x = sinirla(x * gen(-18 - lufs(np.tile(x, 2))), -3); cik(A + "Yangin.wav", x, [234548, 370938], tp=min(-3, tepe(x)), dongu=True)
def dinle():
    for ad, L, t in (("korna", ("Korna", "KornaKucuk", "KornaOtobus", "Alarm"), 3), ("kapi", ("Kapi", "KapiAc", "Cam", "HavaliKapi"), 1), ("yol", ("Lastik", "Elektrik", "Yangin"), 2)):
        r = []
        for a in L:
            f = f"{TAS}/{A}{a}.wav"
            if os.path.exists(f): p = oku(f); print(a, f"{len(p)/H:.2f}sn tepe {tepe(p):.1f} lufs {lufs(np.concatenate([p]*3)):.1f}", end="; "); r += [np.tile(p, t), np.zeros(int(.8 * H))]
        if r: yaz(f"{TAS}/_dinle/a_{ad}.wav", np.concatenate(r))
if __name__ == "__main__":
    import sys
    for f in sys.argv[1:]: globals()[f]()
    dinle()
