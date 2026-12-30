"""F-16: rölanti, kükreme ve art yakıcı gerçek F-16 kayıtlarından; top gerçek Gatling atışlarının M61 hızında üst üste binmesinden; füze gerçek roket ateşlemesinden."""
from cik import *
from isabet import an, karis
from ic import don
F, R = "Features/F16/Audio/", 32000
def d3(ad, x, k, ek, lu, sure=3., gecis=.7, duz=1.):
    x = egri(ust(x, 32), ek); z = zarf(x, 700); x = x * np.clip((np.median(z) / z) ** duz, .3, 3); x, _ = en_iyi_dongu(x, sure, gecis); x = np.tanh(x / np.sqrt((x ** 2).mean()) * .22) ; don(ad, F, x, k, lu, -2)
if __name__ == "__main__":
    d3("Rolanti", oku(322178, 28, 48), [322178], [(60, -4), (200, 0), (1500, 0), (5000, -2), (9000, -7), (14000, -14)], -18)
    d3("Kukreme", oku(276290, 6.6, 12.6), [276290], [(40, 0), (100, 2), (400, 0), (2000, 1), (6000, 2), (12000, 0)], -14.5)
    d3("ArtYakici", oku(276291, 7.6, 13.8), [276291], [(40, 2), (100, 3), (400, 0), (2000, 1), (6000, 3), (12000, 2)], -13, 3., .8, .8)
    a = egri(ust(oku(162368, .02, 1.95), 35), [(40, 3), (120, 3), (600, 0), (3000, 0), (8000, 0)]); a = a / np.abs(a).max(); b = egri(ust(oku(428360, 0, 2.1), 40), [(60, 0), (400, 0), (5000, -2), (12000, -6)]); b = b / np.abs(b).max(); t = an(554148, 8.0, .4, [(60, 4), (300, 2), (3000, -4), (12000, -12)], on=.02, son=250); n = int(1.9 * H); u = np.arange(n) / H; e = np.interp(u, [0, .05, .35, 1.9], [.75, 1, .8, .0]) ** 1.2
    y = karis(1.9, (a, 0, .8), (b, 0, .8)) * e; koy(y, t, 0, .6); y = np.tanh(y * 1.6); don_ = cik(F + "Fuze.wav", y, [162368, 428360, 554148], hz=R, tp=-2, bas=1, son=250)
    # top: tek tek kesilen gerçek Gatling atışları, dakikada 5400 mermi; 1 sn döngü, atışlar rastgele değil gerçek kayıttaki sırayla
    x = ust(oku(239596, 0, 5.75), 45); z = zarf(x, 6); from scipy.signal import find_peaks
    p = find_peaks(20 * np.log10(z + 1e-6), distance=int(.1 * H), prominence=8)[0]; A = []
    for i in p:
        s = x[max(0, i - int(.006 * H)):i + int(.09 * H)]
        if len(s) > .09 * H: A.append(bas_son(s / np.abs(s).max(), .5, 60))
    print(len(A), "atış"); n = H; y = np.zeros(2 * n); g = np.random.default_rng(5); ar = n / 90
    for k in range(180): s = A[(k * 7) % len(A)]; koy(y, s, (k * ar + g.uniform(-.0004, .0004) * H) / H, g.uniform(.75, 1.))
    y = y[n // 2:n // 2 + n]; y = egri(np.tile(y, 3), [(50, 4), (150, 3), (600, 0), (2500, 0), (6000, -3), (12000, -8)])[n:2 * n]; y = np.tanh(y / np.sqrt((y ** 2).mean()) * .3); don("Top", F, y, [239596], -13, -2)
    r = []
    for a, t in (("Rolanti", 2), ("Kukreme", 2), ("ArtYakici", 2), ("Top", 2), ("Fuze", 1)): p = oku(f"{TAS}/{F}{a}.wav"); print(a, f"{len(p)/H:.2f} tepe {tepe(p):.1f} lufs {lufs(np.tile(p,3)):.1f}", end="; "); r += [np.tile(p, t), np.zeros(int(.8 * H))]
    yaz(f"{TAS}/_dinle/f16.wav", np.concatenate(r))
