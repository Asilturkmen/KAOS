"""Köpekler: üç havlama aynı köpeğin yakın kaydı; hırıltı, inleme ve ısırma gerçek köpek kayıtlarından."""
from cik import *
from isabet import an, karis
D, R = "Features/Kopekler/Audio/", 32000
if __name__ == "__main__":
    E = [(60, -14), (150, 0), (900, 0), (3000, -1), (12000, -4)]; y = lambda ad, x, k, tp=-3, son=40, **o: cik(D + ad + ".wav", x, k, hz=R, tp=tp, bas=1.5, son=son, **o)
    for i, (t, uz) in enumerate(((2.8, .34), (3.38, .30), (5.0, .38))): y(f"Havla{i + 1}", np.tanh(an(199261, t, uz, E, son=130) * 1.5), [199261], gur=-10)
    h = egri(ust(oku(266897, 19.5, 25.6), 55), [(60, 0), (200, 2), (900, 1), (3000, 0), (12000, -5)]); z = zarf(h, 60); h = h[z > np.median(z) * .5]; z = zarf(h, 300); h = h * np.clip(np.median(z) / z, .4, 2.5); x, _ = en_iyi_dongu(h, 2.88, .35); x = sinirla(x * gen(-17 - lufs(np.tile(x, 3))), -3); cik(D + "Hirla.wav", x, [266897], hz=R, tp=min(-3, tepe(x)), dongu=True)
    y("Inle", an(350593, .02, .5, [(200, -10), (500, 0), (12000, -6)], on=.02, son=200), [350593], -4)
    g, c, d = an(266897, 6.1, .3, [(60, 0), (200, 2), (12000, -2)], son=140), an(427190, .02, .26, [(100, -6), (400, 0), (12000, -3)], on=.02, son=140), an(542507, .48, .15, [(60, 0), (300, 1), (3000, -3), (12000, -12)], son=80)
    s = an(264480, 9.15, .1, [(60, -6), (400, 2), (2500, 0), (12000, -6)], son=60); y("Isir", np.tanh(karis(.32, (g, 0, .7), (c, .012, .45), (s, .055, 1.), (d, .058, .8)) * 1.5), [266897, 427190, 264480, 542507])
    r = []
    for a in ("Havla1", "Havla2", "Havla3", "Hirla", "Inle", "Isir"): p = oku(f"{TAS}/{D}{a}.wav"); print(a, f"{len(p)/H:.2f} tepe {tepe(p):.1f} gur {gurluk(p):.1f}", end="; "); r += [np.tile(p, 2) if a == "Hirla" else p, np.zeros(int(.8 * H))]
    yaz(f"{TAS}/_dinle/kop.wav", np.concatenate(r))
