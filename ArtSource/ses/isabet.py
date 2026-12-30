"""Mermi isabetleri: gerçek çarpma kayıtlarından katmanlanır (sert vuruş + malzemenin kendi dökülmesi). Hepsi aynı uzaklıkta, aynı gürlükte."""
from cik import *
def an(no, t, uz, ek=None, on=.12, son=120, alt_kes=50, kanal=None, sus=0):
    """Kayıttaki vuruşu tam başladığı örnekten keser."""
    x = ust(oku(no, max(0, t - on), t + uz + .15, kanal=kanal), alt_kes); z = zarf(x, 2); i = int(np.argmax(z[:int(.4 * H)] > z[:int(.4 * H)].max() * .12)); p = x[max(0, i - 25):i + int(uz * H)]; p = egri(p, ek) if ek else p
    p = bas_son(p, .5, son); return p / np.abs(p).max()
def karis(uz, *L):
    y = np.zeros(int(uz * H))
    for p, sn, g in L: koy(y, p, sn, g)
    return y
def dib(uz, i=0, ust_hz=210):
    """Vuruşun gövdesi: gerçek yumruk kaydının alt bölümü."""
    p = alt(an(473805, (.33, 2.72, 5.4, 9.72)[i % 4], uz, son=int(uz * 700)), ust_hz, 3); return p / np.abs(p).max()
if __name__ == "__main__":
    G = -13.5; Y = lambda ad, i, x, k: cik(f"{ORT}Isabet/{ad}_{i + 1}.wav", x, k, gur=G, tp=-3, bas=.3, son=60)
    TK = [(60, -12), (400, -3), (2000, 0), (12000, -2)]
    tas = [an(354111, t, .22, [(60, 2), (300, 2), (2500, 1), (12000, 0)], son=100) for t in (7.2, 13.95, 21.6, 25.8)]; mol = [an(554148, t, .5, TK, on=.02, son=260) for t in (4.0, 8.0, .02)] + [an(350750, .55, .45, TK, on=.02, son=200)]; dok = [an(567701, t, .5, TK, on=.02, son=280) for t in (1.6, 6.42, 8.0, 10.85)]
    for i in range(4): Y("beton", i, np.tanh(karis(.52, (tas[i], 0, .8), (mol[i], 0, .8), (dib(.16, i), 0, .7), (dok[i], .03, .35)) * 1.6), [354111, 554148, 350750, 567701, 473805])
    met = [an(n, t, .6, [(60, 0), (250, 2), (1500, 0), (4000, -4), (12000, -8)], son=300) for n, t in ((182240, 4.45), (182263, 4.42), (182240, 7.8), (182263, 7.25))]
    for i in range(4): Y("metal", i, np.tanh(karis(.6, (met[i], 0, 1), (dib(.14, i, 300), 0, .7)) * 1.3), [(182240, 182263)[i % 2], 473805])
    top = [perde(an(319214, t, .22, [(60, 1), (300, 2), (2500, 4), (12000, 3)], son=90), .9) for t in (2.02, 3.72, 7.0, 8.67)]; sac = [an(567701, t, .42, [(60, -20), (500, -2), (3000, -3), (12000, -8)], on=.02, son=240) for t in (2.95, 4.1, 13.6, 18.0)]; toz = [an(564893, t, .32, [(60, -12), (400, 0), (3000, -4), (12000, -12)], on=.01, son=260) for t in (57.4, 58.4, 59.4, 60.5)]
    for i in range(4): Y("toprak", i, np.tanh(karis(.46, (top[i], 0, 1), (dib(.2, i, 160), 0, .5), (sac[i], .015, .4), (toz[i], .004, .13)) * 1.6), [319214, 567701, 564893, 473805])
    tah = [an(463651, t, .3, [(60, -5), (250, -1), (1500, 3), (5000, 5), (12000, 4)], son=160, on=.05) for t in (6.55, 14.72, 18.87, 25.95)]; bal = [an(445782, t, .2, [(60, -8), (300, 0), (12000, 0)], son=120) for t in (3.45, 6.7, 9.75, 11.85)]; cat = [an(n, .02, .4, [(60, -20), (500, -3), (12000, 0)], on=0, son=200) for n in (403642, 403645, 403644, 403643)]
    for i in range(4): Y("ahsap", i, np.tanh(karis(.4, (tah[i], 0, 1), (bal[i], 0, .7), (cat[i][int(.09 * H):], .006, .35)) * 1.4), [463651, 445782, (403642, 403645, 403644, 403643)[i]])
    cam = [an(n, t, uz, [(60, -14), (400, -5), (2000, 0), (6000, 2), (12000, 1)], son=350) for n, t, uz in ((174747, .62, .7), (407431, .02, .5), (212698, .5, .55), (371093, .12, .8))]; kir = [an(n, t, .6, [(60, -30), (1000, -8), (3000, 0), (12000, 2)], on=0, son=300) for n, t in ((273647, .75), (273647, 1.4), (174747, 1.35), (273647, 1.9))]
    for i in range(4): Y("cam", i, np.tanh(karis(.75, (cam[i], 0, 1), (kir[i], .06, .4)) * 1.4), [(174747, 407431, 212698, 371093)[i], 273647, 174747])
    ete = [an(n, t, .26, [(60, 2), (200, 2), (1200, 0), (3500, -5), (9000, -13)], son=110) for n, t in ((542506, .66), (542507, .48), (540077, .2), (259542, 2.72))]; yum = [an(473805, t, .2, [(60, 0), (300, 0), (900, -5), (3000, -12), (12000, -20)], son=100) for t in (.33, 2.72, 5.4, 9.72)]; yas = [an(540077, .2, .16, [(60, -20), (500, -4), (2000, 0), (12000, -2)], son=90, on=.02), an(542506, .66, .18, [(60, -20), (500, -4), (2000, 0), (12000, -2)], son=90)]
    for i in range(4): Y("et", i, np.tanh(karis(.3, (ete[i], 0, 1), (yum[i], .001, .7), (perde(yas[i % 2], (.9, 1.1, 1.2, .85)[i]), .012, .45)) * 1.4), [(542506, 542507, 540077, 259542)[i], 540077, 542506, 473805])
    for m in ("beton", "metal", "toprak", "ahsap", "cam", "et"):
        r = []
        for i in range(1, 5): p = oku(f"{TAS}/{ORT}Isabet/{m}_{i}.wav"); r += [p, np.zeros(max(0, int(1.1 * H) - len(p)))]; print(m, i, f"{len(p)/H:.2f} tepe {tepe(p):.1f} gur {gurluk(p):.1f}")
        yaz(f"{TAS}/_dinle/i_{m}.wav", np.concatenate(r))
