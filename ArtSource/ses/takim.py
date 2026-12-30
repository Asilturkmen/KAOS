"""Kasnak takımı, balyoz, bomba, eski katana adları ve Core'daki yedek adım, iniş, kayma, isabet sesleri."""
from cik import *
from isabet import an, karis
from katana import sav, KT
Q, W, C = "Features/Kasnak/Audio/", "Features/Silahlar/Audio/", "Core/Audio/"
def tk(yol, x, k, tp=-3, son=40, **o): return cik(yol + ".wav", x, k, tp=tp, bas=.8, son=son, **o)
def duz(x, ms=180): z = zarf(x, ms); return x * np.clip(np.median(z) / z, .3, 3)   # döngüde düzey dalgası kalmasın
def don(yol, x, k, lu, tp=-3): x = x - x.mean(); x = x * gen(lu - lufs(np.tile(x, 3))); x = sinirla(x, tp) if tepe(x) > tp else x; cik(yol + ".wav", x, k, tp=min(tp, tepe(x)), dongu=True, islem="dongu")
def tel(t, uz, k, ek=None):
    """Çelik telin boşalması: olta makarasının cırcırı, yavaşlatılıp bıçak ağzının sürtme tınısıyla karışır."""
    a = perde(oku(507074, t, t + uz * k + .05), k)[:int(uz * H)]; b = perde(oku(434338, 11.2, 11.2 + uz * .8 + .05), .8)[:int(uz * H)]; n = min(len(a), len(b)); x = a[:n] / np.sqrt((a ** 2).mean()) + .6 * b[:n] / np.sqrt((b ** 2).mean()); x = egri(ust(x, 300), ek or [(300, -8), (900, 0), (3500, 1), (7000, -5), (12000, -14)]); x = bas_son(x, 8, uz * 600); return x / np.abs(x).max()
def kasnak():
    K1 = [(60, 0), (250, 2), (1500, 0), (6000, -1), (12000, -4)]
    v = egri(ust(oku(131302, .42, .73), 90), [(60, 0), (400, 1), (4000, -2), (12000, -8)]); v = bas_son(v / np.abs(v).max(), 1, 180)
    tk(Q + "Firlat", np.tanh(karis(.42, (an(384918, .06, .3, K1, son=160, on=.03), 0, 1), (v, .002, .55), (an(249810, .3, .3, K1, son=140, on=.03), 0, .55), (tel(2.2, .38, .8), .03, .5)) * 1.5), [384918, 131302, 249810, 507074, 434338])
    tk(Q + "Saplan", np.tanh(karis(.4, (an(434338, 9.65, .38, [(60, -4), (300, 1), (2000, 1), (12000, -4)], son=220), 0, .9), (an(354111, 21.6, .2, [(60, 3), (12000, 0)], son=100), 0, .9), (an(567701, 6.42, .34, [(60, -20), (500, -3), (12000, -2)], on=.02, son=180), .02, .35), (an(473805, .33, .16, [(60, 4), (300, 3), (900, -8), (12000, -30)], son=100), 0, 1.1)) * 1.5), [434338, 354111, 567701, 473805])
    tk(Q + "Birak", karis(.26, (an(457460, .49, .2, K1, son=90), 0, 1), (an(457460, .67, .12, K1, son=80), .055, .7), (tel(4.4, .2, 1.15), .05, .5)), [457460, 507074, 434338], -4)
    b = egri(ust(oku(463656, 25.2, 26.1), 90), K1); b = b[int(np.argmax(np.abs(b) > np.abs(b).max() * .06)):]; b = bas_son(b / np.abs(b).max(), 6, 150); tk(Q + "Giy", karis(.78, (b[:int(.6 * H)], 0, .75), (an(154355, 5.35, .22, K1, son=100, on=.03), .3, .55), (an(457460, .49, .2, K1, son=90), .5, .7), (an(457460, .67, .2, K1, son=120), .58, .9)), [463656, 154355, 457460], -4)
    x = egri(ust(oku(507074, 1.95, 4.5), 250), [(250, -6), (900, 1), (3000, 0), (6000, -6), (12000, -16)]); y = egri(ust(oku(386178, 7, 9.55), 80), [(60, 0), (300, 1), (1200, -6), (4000, -22), (12000, -40)]); n = min(len(x), len(y)); b = egri(ust(perde(oku(434338, 11.2, 12.4), .55), 200), [(200, -6), (900, 0), (4000, 0), (12000, -12)]); b = np.tile(dongu(duz(b, 80), .3), 4)[:n]; x, _ = en_iyi_dongu(duz(.8 * perde(np.concatenate([x, x]), .72)[:n] / np.sqrt((x ** 2).mean()) + .3 * y[:n] / np.sqrt((y ** 2).mean()) + .9 * b / np.sqrt((b ** 2).mean())), 1.1, .3); don(Q + "Makara", x, [507074, 386178, 434338], -18)
    g = egri(ust(oku(476839, 8., 10.7), 120), [(120, 0), (400, 4), (1500, 3), (4000, -2), (8000, -9), (14000, -18)]); a = egri(ust(oku(131302, .36, .72), 90), [(90, 0), (12000, -8)]); a = np.tile(dongu(a, .1), 12)[:len(g)]; x, _ = en_iyi_dongu(duz(g / np.sqrt((g ** 2).mean()) + .8 * a / np.sqrt((a ** 2).mean())), 1.4, .4); don(Q + "Gaz", x, [476839, 131302], -17)
    r = egri(ust(oku(454092, 141, 158), 60), [(60, -8), (200, -3), (1500, 4), (5000, 5), (12000, 1)]); r = duz(r, 350); x, _ = en_iyi_dongu(r, 3., 1.); don(Q + "Ruzgar", x, [454092], -19)
def silah():
    AG = [(50, 0), (150, 2), (500, 0), (2500, -3), (7000, -7), (14000, -14)]
    s = karis(.6, (sav(380488, 1.15, .5, .72, AG, -26, .6, 45), .0, 1), (sav(451128, 1.72, .5, .8, AG, -26, .55, 45), 0, .7)); tk(W + "BalyozSavur", np.tanh(s * 1.2), [380488, 451128], -5, 120)
    v = karis(.95, (an(354111, 45.6, .3, [(50, 4), (300, 3), (3000, 0), (12000, -3)], son=160), 0, 1), (an(473805, 5.4, .4, [(50, 6), (250, 4), (900, -6), (12000, -26)], son=220), 0, 1.1), (an(554148, 8.0, .9, [(50, 0), (400, -2), (2000, 0), (12000, -4)], on=.02, son=500), .003, .7), (an(434338, 6.8, .5, [(50, -6), (300, 0), (2000, 0), (6000, -6), (12000, -12)], son=350), 0, .4)); tk(W + "BalyozVurus", np.tanh(v * 1.7), [354111, 473805, 554148, 434338], -2, 250)
    tk(W + "BombaAt", np.tanh(karis(.42, (sav(391447, 5.05, .4, .95, [(60, -4), (300, 0), (3000, 0), (12000, -4)], -26, .6, 60), 0, .9), (sav(380488, .4, .34, .95, [(60, -6), (400, 0), (12000, -6)], -26, .6, 60), .02, .8), (an(457460, .49, .12, None, son=60), 0, .25)) * 1.2), [391447, 380488, 457460], -5, 100)
    tk(W + "BombaSek", karis(.24, (an(181115, .02, .22, [(60, 2), (300, 4), (1500, 0), (5000, -5), (12000, -12)], son=140, on=.02), 0, .8), (an(354111, 13.95, .16, [(60, 3), (12000, -3)], son=80), 0, 1)), [181115, 354111], -4)
    a = f"{TAS}/{KT}"
    tk(W + "KatanaSavur", np.pad(oku(a + "savur_1.wav"), (0, int(.1 * H))), [403235, 371313], -5); tk(W + "KatanaVurus", karis(.5, (oku(a + "et_1.wav"), 0, 1), (oku(a + "et_3.wav"), .012, .5), (oku(a + "metal_2.wav"), 0, .16)), [259542, 540077, 542506, 259541, 473805, 434338, 321488], -3)
def core():
    a = f"{TAS}/{ORT}"; ky = lambda f: json.load(open(f"{LIS}/{(ORT + f).replace('/', '__')}.json", encoding="utf8"))["kaynak"]
    for ad, f, tp in (("Adim", "Adim/parke_yuru_2.wav", -3), ("Inis", "Adim/parke_inis_1.wav", -3), ("Kayma", "Adim/kay_1.wav", -4)): tk(C + ad, oku(a + f), ky(f), tp)
    # isabet geri bildirimi: kısa, tok, tiz olmayan vuruş
    tk(C + "Isabet", karis(.1, (an(452621, 16.0, .09, [(60, 0), (200, 2), (1200, 3), (4000, 1), (12000, -6)], son=50), 0, 1), (an(542507, .48, .07, [(60, 0), (400, 2), (3000, 0), (12000, -6)], son=40), 0, .6)), [452621, 542507], -3)
if __name__ == "__main__":
    kasnak(); silah(); core()
    for g, L in (("kas", [(Q, "Firlat", 1), (Q, "Saplan", 1), (Q, "Makara", 2), (Q, "Gaz", 2), (Q, "Ruzgar", 2), (Q, "Birak", 1), (Q, "Giy", 1)]), ("sil", [(W, "BalyozSavur", 1), (W, "BalyozVurus", 1), (W, "BombaAt", 1), (W, "BombaSek", 1), (W, "KatanaSavur", 1), (W, "KatanaVurus", 1), (C, "Isabet", 1), (C, "Kayma", 1)])):
        r = []
        for y, a, t in L: p = oku(f"{TAS}/{y}{a}.wav"); print(a, f"{len(p)/H:.2f} tepe {tepe(p):.1f} gur {gurluk(p):.1f}", end="; "); r += [np.tile(p, t), np.zeros(int(.7 * H))]
        yaz(f"{TAS}/_dinle/{g}.wav", np.concatenate(r))
