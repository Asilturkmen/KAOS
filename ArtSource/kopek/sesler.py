"""Köpek sesleri, tamamı kodla üretilir. Çalıştır: python ArtSource/kopek/sesler.py Assets/KAOS/Features/Kopekler/Audio"""
import sys, wave, numpy as np
out = sys.argv[1]; R = 32000; rng = np.random.default_rng(11)
def band(x, lo, hi, w=1.5): f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); return np.fft.irfft(f / (1 + (lo / np.maximum(q, 1)) ** (2 * w)) / (1 + (q / hi) ** (2 * w)), len(x))
def save(n, x, peak=.8, loop=False):
    x = x / np.abs(x).max() * peak
    if not loop: k = int(R * .006); x[:k] *= np.linspace(0, 1, k); x[-k * 3:] *= np.linspace(1, 0, k * 3)
    with wave.open(f"{out}/{n}.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((x * 32767).astype("<i2").tobytes())
def smooth_noise(n, hz): k = max(2, int(n / R * hz) + 3); return np.interp(np.linspace(0, k - 1, n), np.arange(k), rng.normal(size=k))
def glottis(f0, jitter, rough):
    """Gırtlak: düzensiz darbeler. rough alt perdeyi karıştırır, hırıltı verir."""
    n = len(f0); f = f0 * (1 + jitter * smooth_noise(n, 90)); ph = np.cumsum(f) / R; p = ph % 1; s = np.where(p < .62, np.sin(np.pi * p / .62) ** 2, 0) - .3
    return np.diff(s, prepend=0) * 14 * (1 + rough * np.sign(np.sin(np.pi * ph)) * .6) * (1 + .35 * smooth_noise(n, 60))
def tract(x, formants):
    """Ağız boşluğu: (Hz, genişlik, güç) tepe süzgeçleri toplamı."""
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / R); g = sum(a / (1 + ((q - c) / b) ** 2) for c, b, a in formants); return np.fft.irfft(f * (g + .02), len(x))
def bark(d, lo, hi, seed):
    n = int(R * d); t = np.arange(n) / n; f0 = lo + (hi - lo) * np.exp(-((t - .22) / .20) ** 2); env = np.minimum(1, t / .035) * np.exp(-np.maximum(t - .30, 0) * 6.5)
    v = glottis(f0, .05, .55); v = v / np.abs(v).max(); breath = band(rng.normal(size=n), 500, 4500); breath /= np.abs(breath).max()
    x = tract(np.tanh(v * 2.2) + .45 * breath * np.exp(-((t - .12) / .16) ** 2), [(480, 160, 1), (980, 220, .9), (1750, 350, .45), (2900, 600, .22)]); x = x / np.abs(x).max()
    return np.tanh(x * env * 2.4)
for i, (d, lo, hi) in enumerate(((.34, 120, 265), (.30, 135, 300), (.38, 105, 235))): save(f"Havla{i + 1}", bark(d, lo, hi, i), .85)
n = R * 3; t = np.arange(n) / R; f0 = 62 + 7 * np.sin(2 * np.pi * t / 3) + 4 * np.sin(2 * np.pi * 2 * t / 3); amp = .72 + .28 * np.sin(2 * np.pi * t / 1.5 + .6)
g = glottis(f0, .09, .9); g = g / np.abs(g).max() + .22 * band(rng.normal(size=n), 200, 2200); g = tract(g, [(330, 120, 1), (760, 180, .7), (1500, 350, .3), (2500, 500, .12)]) * amp; k = int(R * .12); w = np.linspace(0, 1, k); g[:k] = g[:k] * w + g[-k:] * (1 - w); g = g[:-k]; save("Hirla", np.tanh(g / np.abs(g).max() * 1.8), .7, loop=True)
def snap(): n = int(R * .30); t = np.arange(n) / n; v = glottis(170 - 80 * t, .10, 1.0); x = tract(v / np.abs(v).max() + .6 * band(rng.normal(size=n), 400, 5000), [(560, 200, 1), (1250, 300, .8), (2300, 500, .4)]) * np.minimum(1, t / .03) * np.exp(-t * 3.2); x /= np.abs(x).max(); c = int(R * .15); m = int(R * .02); x[c:c + m] += band(rng.normal(size=m), 1200, 7000) * np.exp(-np.arange(m) / m * 6) * .5; return np.tanh(x * 2)
save("Isir", snap(), .85)
n = int(R * .42); t = np.arange(n) / n; f0 = 620 + 520 * np.exp(-((t - .18) / .14) ** 2) - 220 * t; v = np.sin(2 * np.pi * np.cumsum(f0) / R) + .5 * np.sin(4 * np.pi * np.cumsum(f0) / R) + .22 * np.sin(6 * np.pi * np.cumsum(f0) / R) + .12 * band(rng.normal(size=n), 900, 5000); save("Inle", v * np.minimum(1, t / .05) * np.exp(-t * 2.6) * (1 + .15 * smooth_noise(n, 40)), .7)
print("tamam")
