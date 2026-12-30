"""F1 rölantisi: arkadaki pit konuşması motorun harmoniklerinin arasına düşer. Döngünün tayfında ateşleme harmonikleri korunur, konuşma bandındaki aralar kısılır; motorun kendi hışırtısı döngünün konuşmasız bölümünden geri eklenir."""
from cik import *
from ses import _oku
import shutil
Y = "Features/F1/Audio/MotorF1_R.wav"; y = f"{KOK}/{Y}"; e = f"{PRO}/Logs/ses_eski/Assets/KAOS/{Y}"
if not os.path.exists(e): os.makedirs(os.path.dirname(e), exist_ok=True); shutil.copy2(y, e)
hz = 32000; x = oku(e, hz=hz); n = len(x); F = np.fft.rfft(x); A = np.abs(F); f = np.fft.rfftfreq(n, 1 / hz)
def puan(c): return sum(np.log(A[max(0, round(c * h) - 1):round(c * h) + 2].max() + 1e-6) for h in range(1, 40))
c = max(np.arange(round(138 * n / hz), round(150 * n / hz) + 1), key=puan); print("ateşleme", round(c * hz / n, 1), "Hz")
u = np.arange(len(F)) / (c / 2); w = np.abs(u - np.round(u)) * (c / 2); gn = 3 + .004 * np.arange(len(F)) / (c / 2) * 2; k = np.exp(-np.maximum(0, w - gn) ** 2 / 18); kis = gen(-20); g = kis + (1 - kis) * k; g[f < 170] = 1; ust_ = np.clip((f - 4200) / 1800, 0, 1); g = g * (1 - ust_) + ust_ * np.maximum(g, .6)
z = np.fft.irfft(F * g, n); r = np.random.default_rng(2); P = np.abs(np.fft.rfft(x)); from scipy.ndimage import median_filter
zem = median_filter(P, 41) * .4; hs = np.fft.irfft(zem * np.exp(1j * r.uniform(0, 2 * np.pi, len(zem))) * (f > 170), n)   # motorun geniş bant hışırtısı, konuşmanın izini taşımaz
z = z + hs; z = z / np.sqrt((z ** 2).mean()) * np.sqrt((x ** 2).mean()); z = z * gen(min(0, -1.3 - tepe(z, hz))); yaz(y, z, hz); _oku.cache_clear(); print("tepe", round(tepe(oku(y, hz=hz), hz), 1), len(z) == n)
