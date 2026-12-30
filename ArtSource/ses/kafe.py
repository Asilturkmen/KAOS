"""Kafe: espresso makinesi, değirmen, dökme, fokurdama, fincan, lokma, yudum, zil. Hepsi yakın mikrofon, aynı sıcak renkte."""
from cik import *
from isabet import an, karis
from ic import don
C, R = "Features/Kafe/Audio/", 32000
def dg(ad, no, a, b, sure, ek, lu, tp=-3, gecis=.35, tem=False):
    x = ust(oku(no, a, b), 60); x = temizle(x, 1.4, 14, 15) if tem else x; x = egri(x, ek); z = zarf(x, 500); x = x * np.clip(np.median(z) / z, .5, 2); x, _ = en_iyi_dongu(x, sure, gecis); don(ad, C, x, [no], lu, tp)
def tk(ad, x, k, tp=-4, son=40): cik(C + ad + ".wav", x, k, hz=R, tp=tp, bas=1, son=son)
if __name__ == "__main__":
    dg("Buhar", 474599, 5, 32, 2., [(60, -14), (300, 0), (2500, 0), (6000, -4), (12000, -10)], -21); dg("Degirmen", 56563, .4, 4., 2., [(60, -4), (300, 0), (3000, -1), (7000, -5), (12000, -10)], -20)
    dg("Pompa", 474599, 40, 62, 2., [(60, 0), (200, 1), (1200, 1), (5000, -3), (12000, -8)], -22); dg("Fokur", 403524, 95, 112, 2., [(60, -4), (250, 2), (1200, 1), (4000, -4), (12000, -12)], -23)
    x = egri(temizle(ust(oku(502769, 2.6, 5.0), 150), 1.4, 14, 10), [(150, -4), (400, 1), (1500, 1), (6000, 0), (12000, -5)]); x = x[:int(1.6 * H)]; u = np.arange(len(x)) / H; x = x * np.interp(u, [0, .12, 1.25, 1.6], [.35, 1, .9, 0]); tk("Dokme", x, [502769], -5, 90)
    tk("Koy", karis(.36, (an(382647, 9.42, .34, [(60, 0), (300, 2), (3000, 0), (12000, -3)], son=200), 0, 1)), [382647], -4); tk("Tik", an(382647, 5.55, .18, [(60, -6), (400, 0), (4000, 0), (12000, -4)], son=110), [382647], -8)
    tk("Isir", karis(.34, (an(398756, 1.24, .3, [(100, 0), (300, 3), (3000, 0), (12000, -3)], son=130), 0, 1), (an(370368, 1.66, .22, [(100, 0), (300, 3), (12000, -3)], son=110), .035, .7)), [398756, 370368], -4)
    y = egri(ust(oku(462270, .28, 1.62), 120), [(120, -3), (400, 1), (2000, 0), (6000, -5), (12000, -12)]); s = y[int(.32 * H):int(.75 * H)]; s = bas_son(s, 70, 50); g = y[int(1.0 * H):int(1.22 * H)]; g = bas_son(g, 5, 80); tk("Yudum", karis(.62, (s / np.abs(s).max(), 0, .8), (g / np.abs(g).max(), .4, 1.)), [462270], -5)
    tk("Zil", an(149270, .12, 1.7, [(100, 0), (900, 0), (4000, -2), (9000, -7), (14000, -14)], son=900), [149270], -4, 300)
    r = []
    for a, t in (("Buhar", 2), ("Degirmen", 2), ("Pompa", 2), ("Fokur", 2), ("Dokme", 1), ("Koy", 1), ("Tik", 1), ("Isir", 1), ("Yudum", 1), ("Zil", 1)): p = oku(f"{TAS}/{C}{a}.wav"); print(a, f"{len(p)/H:.2f} tepe {tepe(p):.1f} gur {gurluk(p):.1f}", end="; "); r += [np.tile(p, t), np.zeros(int(.7 * H))]
    yaz(f"{TAS}/_dinle/kaf.wav", np.concatenate(r))
