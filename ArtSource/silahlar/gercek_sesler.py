"""Silah sesleri: CC0 gerçek kayıtlardan kesilir, yakın + orta mesafe birleştirilir, oyuna göre sıkıştırılır.
python gercek_sesler.py <Prepared SFX Library> <dolum klasörü> <Core/Audio> <Silahlar/Audio>   (kaynaklar: Features/Silahlar/KAYNAK.txt, ffmpeg gerekir)"""
import sys, wave, subprocess, numpy as np
H = 44100; KUT, DOL, CORE, SIL = sys.argv[1:5]
def oku(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "2", "-ar", str(H), "-f", "f32le", "-"], capture_output=True); return np.frombuffer(r.stdout, "<f4").reshape(-1, 2).astype(float)
def suz(x, lo=0, hi=1e9):
    f = np.fft.rfftfreq(len(x), 1 / H)[:, None]; g = 1 / np.sqrt(1 + (f / hi) ** 4) / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4) if lo else 1 / np.sqrt(1 + (f / hi) ** 4)
    return np.fft.irfft(np.fft.rfft(x, axis=0) * g, len(x), axis=0)
def norm(x): return x / max(1e-9, np.abs(x).max())
def basla(a, sn):
    """Verilen saniyenin yakınındaki patlamanın tam başladığı örnek."""
    i = int((sn - .06) * H); p = np.abs(a[i:i + int(.16 * H)]).max(1); return i + int(np.argmax(p > p.max() * .12)) - 40
def kes(f, sn, sure):
    a = oku(f"{KUT}/{f}"); i = basla(a, sn); x = a[i:i + int(sure * H)]; x = np.vstack([x, np.zeros((int(sure * H) - len(x), 2))]); return norm(x)
def sikistir(x, c, zemin=-52):
    """Kuyruğu öne çıkarır: gerçek kayıtta patlama ile yankı arasındaki fark hoparlöre sığmaz."""
    e = np.abs(x).max(1); n = 256; b = np.sqrt(np.add.reduceat(e ** 2, np.arange(0, len(e), n)) / n)
    for i in range(1, len(b)): b[i] = max(b[i], b[i - 1] * .90)
    g = (np.maximum(b / b.max(), 10 ** (zemin / 20))) ** -c; k = np.interp(np.arange(len(x)), np.arange(len(g)) * n + n / 2, g); return norm(x * k[:, None])
def govde(x, sure, guc, tohum):
    """Patlama ile alan yankısı arasındaki boşluğu atışın kendi erken yansımaları doldurur (yer, duvar, silahın gövdesi)."""
    rg = np.random.default_rng(tohum); k = np.zeros_like(x); n = int(sure * H); q = np.arange(n) / H
    for ch in (0, 1):
        d = rg.standard_normal(n) * (rg.random(n) < .05) * np.exp(-q * 5.2 / sure); d[:int(.0015 * H)] = 0; k[:n, ch] = d / np.sqrt((d ** 2).sum())
    N = 2 * len(x); y = np.fft.irfft(np.fft.rfft(suz(x, 45, 5200), N, axis=0) * np.fft.rfft(k, N, axis=0), N, axis=0)[:len(x)]; return x + guc * norm(y) * np.abs(x).max()
def vur(f0, sure, uz):
    """Göğse vuran derin darbe: kayıt mikrofonu en alt frekansı yakalamaz."""
    q = np.arange(int(uz * H)) / H; f = f0 * (1 + 1.6 * np.exp(-q * 55)); return (np.sin(2 * np.pi * np.cumsum(f) / H) * np.exp(-q / sure) * np.clip(q / .002, 0, 1))[:, None]
def atis(yakin, orta, sure, tok, c, ortaPay, surus, bitis, dolgu=(.16, .5), darbe=(70, .05, .5)):
    x = kes(*yakin, sure) + ortaPay * kes(*orta, sure); x = suz(x, 32); x = norm(x + tok * suz(x, 30, 130)); x = np.tanh(x * 3) / np.tanh(3)
    x = govde(x, dolgu[0], dolgu[1], int(yakin[1] * 100)); koy(x, vur(darbe[0], darbe[1], .4) * np.ones((1, 2)), .001, darbe[2])
    x = sikistir(norm(x), c); x = np.tanh(norm(x) * surus); q = np.arange(len(x)) / H
    return x * np.clip((sure - q) / bitis, 0, 1)[:, None] ** 1.6
def koy(a, b, sn, g=1.):
    i = int(sn * H); n = min(len(b), len(a) - i); a[i:i + n] += g * b[:n]
def parca(f, a, b, sil=.02):
    x = suz(oku(f"{DOL}/{f}"), 90)[int(a * H):int(b * H)]; k = int(sil * H); x = norm(x); x[:60] *= np.linspace(0, 1, 60)[:, None]; x[-k:] *= np.linspace(1, 0, k)[:, None]; return x
def yaz(yol, x, tepe=.95):
    x = norm(x) * tepe; k = int(.01 * H); x[-k:] *= np.linspace(1, 0, k)[:, None]
    with wave.open(yol + ".wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(H); w.writeframes((x * 32767).astype("<i2").tobytes())
    e = (x ** 2).mean(1); print(yol.split("/")[-1], f"{len(x)/H:.2f}s ilk 0.2 sn rms {e[:int(.2*H)].mean()**.5:.2f}", "zarf dB (10 50 100 150 250 500 900 ms):", *[f"{10*np.log10(e[int(u*H):int((u+.02)*H)].mean()+1e-9):.0f}" for u in (.01, .05, .1, .15, .25, .5, .9) if (u + .02) * H < len(e)])
A, W, C, M = "AR-15/", "Walther PPQ/", "CD/", "Mosin Nagant/"
for ad, y, o in (("Tufek", .70, .54), ("Tufek2", 5.64, 3.91), ("Tufek3", .70, 3.91)): yaz(f"{CORE}/{ad}", atis((A + "D_32P.wav", y), (A + "D_24P.wav", o), 1.25, .45, .20, .45, 2.2, .9, (.12, .45), (84, .030, .45)), .78)   # saniyede 10 atış üst üste biner: kuyruk kısık
for ad, y, o in (("Tabanca", 1.40, 1.08), ("Tabanca2", 6.44, 5.24), ("Tabanca3", 10.66, 1.08)): yaz(f"{CORE}/{ad}", atis((W + "X_39P.wav", y), (W + "X_31P.wav", o), 1.2, .6, .40, .6, 2.6, .7, (.22, .85), (95, .035, .45)), .88)
yaz(f"{SIL}/Cifte", atis((C + "H_21P.wav", .46), (C + "H_16P.wav", .60), 2.2, 1.2, .42, .7, 3.2, 1.4, (.24, .65), (52, .085, .8))); yaz(f"{SIL}/Nisanci", atis((M + "M_21P.wav", 1.03), (M + "M_26P.wav", 6.10), 2.9, 1.1, .48, .75, 3.4, 1.8, (.26, .65), (56, .080, .8)))
# el bombası: iki ağır atış yavaşlatılıp üst üste, derin gövde
def yavas(x, k): n = int(len(x) * k); q = np.linspace(0, len(x) - 1.001, n); i = q.astype(int); return x[i] + (x[i + 1] - x[i]) * (q - i)[:, None]
b = np.zeros((int(3.9 * H), 2)); koy(b, yavas(kes(M + "M_26P.wav", 1.13, 1.7), 2.3), 0); koy(b, yavas(kes(C + "H_16P.wav", .60, 1.6), 1.6), .012, .8); koy(b, kes("Mossberg/N_26P.wav", 7.94, 2.4), 0, .45)
b = govde(norm(b), .5, .6, 9); koy(b, vur(38, .20, 1.) * np.ones((1, 2)), 0, .9); b = sikistir(suz(b, 26) + 1.6 * suz(b, 26, 95), .42); q = np.arange(len(b)) / H; yaz(f"{SIL}/BombaPatla", np.tanh(norm(b) * 2.6) * np.clip((3.9 - q) / 2.4, 0, 1)[:, None] ** 1.5)
# mekanik sesler: anlar silah animasyonlarının anlarıdır
bos = lambda s: np.zeros((int(s * H), 2)); P = "pompa/ShotgunSounds/"
m = bos(1.5); koy(m, parca("assaultriflereload1_0.wav", .10, .60), .02, .55); koy(m, parca("clipload1.wav", .05, .26), .90, .9); koy(m, parca("assaultriflereload1_0.wav", 1.03, 1.17), .93, .45); koy(m, parca("assaultriflereload1_0.wav", 1.17, 1.55), 1.10, .9); yaz(f"{CORE}/TufekSarjor", m, .75)
m = bos(1.2); koy(m, parca("gunreload1.wav", .06, .40), .03, .5); koy(m, parca("clipload2.wav", .05, .21), .70, .9); koy(m, parca("gunreload1.wav", 1.22, 1.57), .83, .9); yaz(f"{CORE}/Sarjor", m, .7)
m = bos(.12); koy(m, parca("singlebullet1.wav", .115, .23), 0); yaz(f"{CORE}/Bos", m, .5)
cek, it = parca(P + "Rack.mp3", .60, .77), parca(P + "Rack.mp3", .78, 1.05)
tik = parca("singlebullet1.wav", .10, .27); fisek = parca(P + "Subsequent Shells.mp3", 1.09, 1.30)
def mekanizma(m, ac, kapat): koy(m, tik, ac - .02, .55); koy(m, cek, ac + .11, .85); koy(m, it, kapat - .06, .9); koy(m, tik, kapat + .10, .75)
m = bos(.95); mekanizma(m, .02, .56); yaz(f"{SIL}/Mekanizma", m, .75)
m = bos(1.85); mekanizma(m, .02, 1.47)
for i in range(5): koy(m, fisek, .39 + i * .17, .5 + .1 * (i % 2))
yaz(f"{SIL}/NisanciDoldur", m, .75)
m = bos(1.7); koy(m, cek, .02, .7); koy(m, tik, .42, .35); koy(m, tik, .51, .3); koy(m, fisek, .73, .8); koy(m, fisek, .95, .85); koy(m, it, 1.28, 1.); koy(m, tik, 1.33, .5); yaz(f"{SIL}/CifteDoldur", m, .78)
