"""Bina içi: kapı kolu ve kapanış, asansör kapısı ve motoru, zil, klavye."""
from cik import *
from isabet import an, karis
B, F, R = "Features/BinaIci/Audio/", "Features/Fakulte/Audio/", 32000
def don(ad, yol, x, kay, lu, tp=-3): x = x - x.mean(); x = x * gen(lu - lufs(np.tile(x, 3))); x = sinirla(x, tp) if tepe(x) > tp else x; cik(yol + ad + ".wav", x, kay, hz=R, tp=min(tp, tepe(x)), dongu=True, islem="dongu")
if __name__ == "__main__":
    AH = [(60, -2), (200, 1), (900, 1), (3000, 1), (12000, 0)]
    kol = temizle(ust(oku(104020, .24, 1.05), 60), 1.6, 18, 20); kol = egri(kol, AH); m = np.nonzero(zarf(kol, 6) > zarf(kol, 6).max() * .08)[0][0]; kol = bas_son(kol[max(0, m - 60):m + int(.68 * H)], 1.5, 200)
    kap = an(72676, 7.13, .58, AH, son=300); dil = an(72676, 6.9, .2, AH, son=90)
    kk = karis(.62, (kap, .05, 1), (dil[:int(.06 * H)], 0, .5))
    for y in (B, F): cik(y + "KapiAc.wav", kol, [104020], hz=R, tp=-4, bas=1.5, son=60); cik(y + "KapiKapat.wav", kk, [72676], hz=R, tp=-3, bas=1.5, son=60)
    x = egri(temizle(ust(oku(205658, .1, 4.1), 70), 1.2, 10, 10), [(60, -8), (200, 0), (1500, 1), (6000, 0), (12000, -4)]); a = x[int(1.5 * H):int(2.45 * H)]; a = bas_son(a, 90, 260); a = a / np.abs(a).max(); v = an(205658, 3.08, .4, [(60, -4), (200, 0), (12000, -3)], son=230)
    cik(B + "AsansorKapi.wav", karis(1.0, (a, 0, 1), (v, .62, .55)), [205658], hz=R, tp=-4, bas=3, son=80)
    # kabin yolculuğu: motorun sabit uğultusu, tıkırtılar bastırılır, üst uç kapalı kabin gibi yumuşar
    x = ust(oku(334297, 9, 25), 45); h = ust(x, 500); z = zarf(h, 15); h = h * np.minimum(1, np.median(z) * 1.3 / z); x = alt(x, 500) + h; x = egri(x, [(60, 0), (150, 1), (500, 0), (1500, -7), (4000, -15), (12000, -28)]); z = zarf(x, 700); x = x * np.clip(np.median(z) / z, .4, 2.5); x, _ = en_iyi_dongu(x, 7.5, 1.6); don("AsansorMotor", B, x, [334297], -22)
    z = egri(ust(oku(640766, .355, 2.6), 150), [(150, 0), (900, 0), (4000, -3), (12000, -9)]); cik(B + "Zil.wav", z * np.exp(-np.arange(len(z)) / H * .6), [640766], hz=R, tp=-4, bas=.8, son=500)
    k = ust(oku(331656, 0, 15.5), 150); k = temizle(k, 1.2, 10, 20); k = egri(k, [(150, -6), (400, 0), (3000, 0), (7000, -4), (12000, -9)]); x, _ = en_iyi_dongu(k, 2.4, .08); don("Klavye", F, x, [331656], -24, -4)
    r = []
    for y, a, t in ((B, "KapiAc", 1), (B, "KapiKapat", 1), (B, "AsansorKapi", 1), (B, "AsansorMotor", 1.6), (B, "Zil", 1), (F, "Klavye", 2)): p = oku(f"{TAS}/{y}{a}.wav"); print(a, f"{len(p)/H:.2f} tepe {tepe(p):.1f} gur {gurluk(p):.1f}", end="; "); r += [np.tile(p, 2)[:int(len(p) * t)], np.zeros(int(.8 * H))]
    yaz(f"{TAS}/_dinle/ic.wav", np.concatenate(r))
