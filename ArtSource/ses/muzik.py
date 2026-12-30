"""Menü müziği: tek gitarla yavaş parmak çalışı (kvgarlic, kendi kaydı). Döngü, parçanın aynı cümleye döndüğü iki an arasında kurulur."""
from cik import *
from scipy.signal import stft
def cumle(m, a0, a1, enaz, encok, pen=3.):
    f, t, S = stft(m, H, nperseg=4096, noverlap=4096 - 882); k = np.geomspace(75, 3500, 61); B = np.array([np.abs(S[(f >= a) & (f < max(b, a + 12))]).max(0) for a, b in zip(k, k[1:])]); B = np.log1p(B / (np.median(B) + 1e-9)); B = (B - B.mean(0)) / (B.std(0) + 1e-6); h = H / 882; w = int(pen * h); en = None
    for i in range(int(a0 * h), int(a1 * h), 3):
        for j in range(i + int(enaz * h), min(B.shape[1] - w, i + int(encok * h)), 3):
            s = float((B[:, i:i + w] * B[:, j:j + w]).mean())
            if en is None or s > en[0]: en = (s, i / h, j / h)
    return en
if __name__ == "__main__":
    x = oku(209334, 0, 114.5, st=True); m = x.mean(1); s, a, b = cumle(m, 3, 34, 62, 100); print(f"benzerlik {s:.2f}, {a:.2f} -> {b:.2f}")
    z = zarf(ust(m, 300), 8); d = np.maximum(0, np.diff(np.log(z[::44] + 1e-6), prepend=0)); i = int(a * 1000 + np.argmax(d[int(a * 1000) - 250:int(a * 1000) + 250]) - 250) * 44 / H   # vuruşun hemen öncesi
    o = int(.25 * H); p, q = int(i * H) - int(.02 * H), int((i + b - a) * H) - int(.02 * H); n = int(.6 * H); c = np.correlate(suz(m[q - o:q + n + o], "bandpass", (80, 1200)), suz(m[p:p + n], "bandpass", (80, 1200)), "valid"); q += int(np.argmax(c)) - o; g = int(.09 * H); y = x[p:q + g].copy(); t = np.linspace(0, 1, g)[:, None]; y[:g] = y[:g] * t + y[-g:] * (1 - t); y = y[:-g]
    y = egri(ust(y, 55), [(55, -3), (120, -2), (250, -1), (900, 0), (3000, 0), (8000, 1), (14000, -1)]); print(f"döngü {len(y)/H:.1f} sn"); y = y * gen(-20 - lufs(y)); y = sinirla(y, -2.5) if tepe(y) > -2.5 else y
    yaz(f"{TAS}/{ORT}Muzik/menu.ogg", y, H, 6); json.dump(dict(yol=f"{ORT}Muzik/menu.ogg", kaynak=["209334"], islem="dongu"), open(f"{LIS}/{(ORT + 'Muzik/menu.ogg').replace('/', '__')}.json", "w")); print(f"lufs {lufs(y):.1f} tepe {tepe(y):.1f}"); yaz(f"{TAS}/_dinle/menu_ek.wav", np.concatenate([y[-9 * H:], y[:9 * H]]))
