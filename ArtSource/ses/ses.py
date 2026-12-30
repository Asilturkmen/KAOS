"""Ses işleme araçları: okuma, süzme, vuruş bulma, döngü, düzey ölçümü (BS.1770, gerçek tepe) ve yazma. Gerekenler: numpy, scipy, ffmpeg."""
import os, subprocess, functools
import numpy as np
from scipy.signal import butter, sosfiltfilt, sosfilt, resample_poly, welch
H = 44100; K = os.path.dirname(os.path.abspath(__file__)); HAM = os.path.join(K, "ham", "fs"); KOK = os.path.normpath(os.path.join(K, "../../Assets/KAOS"))
db = lambda v: 20 * np.log10(max(float(v), 1e-9)); gen = lambda d: 10 ** (d / 20)

@functools.lru_cache(maxsize=6)
def _oku(yol, hz):
    k = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels", "-of", "csv=p=0", yol], capture_output=True, stdin=subprocess.DEVNULL).stdout.strip()
    if k == b"1":   # ffmpeg tek kanalı ikiye açarken 3 dB kısar; elle çoğalt
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", yol, "-ar", str(hz), "-f", "f32le", "-"], capture_output=True, stdin=subprocess.DEVNULL); return np.repeat(np.frombuffer(r.stdout, "<f4")[:, None], 2, 1).astype(float)
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", yol, "-ac", "2", "-ar", str(hz), "-f", "f32le", "-"], capture_output=True, stdin=subprocess.DEVNULL); return np.frombuffer(r.stdout, "<f4").reshape(-1, 2).astype(float)
def oku(no, a=0, b=None, st=False, hz=H, kanal=None):
    """Kaydın [a, b) saniyesi. Tek kanal istenince iki kanal toplanır; kanallar ters fazlıysa ya da kanal verilmişse biri alınır."""
    y = str(no) if os.path.exists(str(no)) else next(p for p in (f"{HAM}/{no}{u}" for u in (".ogg", ".mp3", ".wav", ".flac")) if os.path.exists(p))
    x = _oku(y, hz)[int(a * hz):None if b is None else int(b * hz)].copy()
    if st: return x
    if kanal is not None: return x[:, kanal]
    m = x.mean(1); e = (x ** 2).mean(0); return m if (m ** 2).mean() > .3 * e.max() else x[:, int(e.argmax())]
def suz(x, tur, f, derece=2, hz=H):
    pad = min(len(x) - 1, 3 * hz // 10); return sosfiltfilt(butter(derece, f, tur, fs=hz, output="sos"), x, axis=0, padlen=pad)
def alt(x, f, d=2): return suz(x, "lowpass", f, d)
def ust(x, f, d=2): return suz(x, "highpass", f, d)
def egri(x, noktalar, hz=H):
    """Sıfır fazlı EQ: [(Hz, dB), ...] arasında logaritmik geçiş."""
    n = len(x) + hz // 4; f = np.fft.rfftfreq(n, 1 / hz); g = gen(np.interp(np.log(np.maximum(f, 1)), np.log([p[0] for p in noktalar]), [p[1] for p in noktalar]))
    g = g if x.ndim == 1 else g[:, None]; return np.fft.irfft(np.fft.rfft(x, n, axis=0) * g, n, axis=0)[:len(x)]
def zarf(x, ms=5, hz=H):
    n = max(1, int(ms * hz / 1000)); e = x ** 2 if x.ndim == 1 else (x ** 2).mean(1); c = np.concatenate([[0], np.cumsum(e)]); i = np.arange(len(e)); return np.sqrt((c[np.minimum(i + n // 2 + 1, len(e))] - c[np.maximum(i - n // 2, 0)]) / n)
def vuruslar(x, esik=12, ara=.18, hz=H, bas=None):
    """Vuruşların (başlangıç sn, tepe dB, süre sn) listesi. esik: gürültü tabanının kaç dB üstü."""
    z = zarf(ust(x, 60) if x.ndim == 1 else ust(x.mean(1), 60), 8, hz)[::hz // 1000]; L = 20 * np.log10(z + 1e-7); tab = np.percentile(L, 20) if bas is None else bas; r = []; i = 0; son = -9
    while i < len(L):
        if L[i] > tab + esik and i / 1000 - son > ara:
            j = i + int(np.argmax(L[i:i + 150])); k = i
            while k > max(0, i - 60) and L[k - 1] < L[k] + .5 and L[k] > tab + 4: k -= 1
            s = j
            while s < len(L) and L[s] > max(tab + 6, L[j] - 32): s += 1
            r.append((k / 1000, float(L[j]), (s - k) / 1000)); son = i / 1000; i = max(s, i + int(ara * 1000))
        else: i += 1
    return r
def merkez(x, hz=H):
    f, p = welch(x if x.ndim == 1 else x.mean(1), hz, nperseg=min(2048, len(x))); return float((f * p).sum() / p.sum())
def bas_son(x, bas=2, son=10, hz=H):
    x = x - x.mean(0); a, b = min(len(x) // 4, max(1, int(bas * hz / 1000))), min(len(x) * 3 // 4, max(1, int(son * hz / 1000))); w = np.ones(len(x)); w[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2; w[-b:] = np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x * (w if x.ndim == 1 else w[:, None])
def tepe(x, hz=H): return db(np.abs(resample_poly(x, 4, 1, axis=0)).max())
def _k(x, hz):
    # BS.1770 K süzgeci: raf + alçak kesim, her örnekleme hızında analog karşılığından
    from scipy.signal import bilinear, lfilter
    w0 = 2 * np.pi * 1681.97 / hz; A = 10 ** (4 / 40); al = np.sin(w0) / (2 * .7072); c = np.cos(w0); q = 2 * np.sqrt(A) * al
    b = [A * ((A + 1) + (A - 1) * c + q), -2 * A * ((A - 1) + (A + 1) * c), A * ((A + 1) + (A - 1) * c - q)]; a = [(A + 1) - (A - 1) * c + q, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - q]
    y = lfilter(np.array(b) / a[0], np.array(a) / a[0], x, axis=0); w0 = 2 * np.pi * 38.13 / hz; al = np.sin(w0) / (2 * .5003); c = np.cos(w0); b = [(1 + c) / 2, -(1 + c), (1 + c) / 2]; a = [1 + al, -2 * c, 1 - al]; return lfilter(np.array(b) / a[0], np.array(a) / a[0], y, axis=0)
def lufs(x, hz=H):
    """Bütün (kapılı) gürlük. 0,4 sn'den kısa seste bütün dosyanın K ağırlıklı düzeyi."""
    y = _k(x if x.ndim == 2 else x[:, None], hz) ** 2; n = int(.4 * hz)
    if len(y) <= n: return -.691 + 10 * np.log10(y.mean(0).sum() + 1e-12)
    c = np.vstack([np.zeros((1, y.shape[1])), np.cumsum(y, 0)]); i = np.arange(0, len(y) - n, n // 4); z = ((c[i + n] - c[i]) / n).sum(1); l = -.691 + 10 * np.log10(z + 1e-12); z = z[l > -70]
    if not len(z): return -70.
    l = -.691 + 10 * np.log10(z + 1e-12); z = z[l > -.691 + 10 * np.log10(z.mean() + 1e-12) - 10]; return float(-.691 + 10 * np.log10(z.mean() + 1e-12))
def gurluk(x, ms=50, hz=H):
    """Kısa vuruşların kulağa göre düzeyi: K ağırlıklı en yüksek 50 ms."""
    y = _k(x if x.ndim == 1 else x.mean(1), hz); return db(zarf(y, ms, hz).max())
def sinirla(x, tav=-1., hz=H):
    """Yumuşak tepe sınırlayıcı (gerçek tepeye göre)."""
    t = gen(tav); a = np.abs(resample_poly(x, 4, 1, axis=0)); a = a if a.ndim == 1 else a.max(1); a = a[:len(x) * 4].reshape(-1, 4).max(1); g = np.minimum(1, t / np.maximum(a, 1e-9)); n = int(.004 * hz)
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    g = uniform_filter1d(minimum_filter1d(g, 2 * n + 1), 2 * n + 1); y = x * (g if x.ndim == 1 else g[:, None]); p = tepe(y, hz); return y * gen(min(0, tav - p))
def dongu(x, gecis=.5, hz=H):
    """Ek yeri duyulmayan döngü: son bölüm başa eşit güçle karıştırılır, faz benzerliğine göre geçiş eğrisi seçilir."""
    n = int(gecis * hz); a, b = x[:n], x[-n:]; r = float((a * b).sum() / np.sqrt((a ** 2).sum() * (b ** 2).sum() + 1e-12)); t = np.linspace(0, 1, n); g = t ** (1. if r > .5 else .5); h = (1 - t) ** (1. if r > .5 else .5)
    if x.ndim == 2: g, h = g[:, None], h[:, None]
    y = x[:-n].copy(); y[:n] = a * g + b * h; return y
def en_iyi_dongu(x, sure, gecis=.25, hz=H, adim=.05):
    """Kayıttan 'sure' uzunluğunda, başı ile sonu tayf ve düzeyce en çok benzeyen parçayı seçer ve döngüler."""
    n, g = int(sure * hz), int(gecis * hz); en = None
    m = x if x.ndim == 1 else x.mean(1); z = zarf(m, 50, hz)
    def par(i): s = m[i:i + g] * np.hanning(g); S = np.abs(np.fft.rfft(s)); q = np.array([np.sqrt((v ** 2).mean()) for v in np.array_split(S[:g // 3], 24)]); return 20 * np.log10(q + 1e-6)
    for i in range(0, max(1, len(x) - n - g), int(adim * hz)):
        f = np.abs(par(i) - par(i + n)).mean() + 40 * abs(np.std(z[i:i + n]) / (z[i:i + n].mean() + 1e-9)) * .1
        if en is None or f < en[0]: en = (f, i)
    i = en[1]; o = int(.02 * hz); a = m[i:i + g]   # ek yerinde dalgalar aynı fazda buluşsun: süre 20 ms içinde kaydırılır
    if len(m) >= i + n + g + o and i + n - o > 0:
        c = np.correlate(m[i + n - o:i + n + g + o], a, "valid"); k = n - o + int(np.argmax(c))
    else: k = n
    return dongu(x[i:i + k + g], gecis, hz), i / hz
def esitle(x, hz2, hz=H):
    if hz2 == hz: return x
    from math import gcd; g = gcd(hz, hz2); return resample_poly(x, hz2 // g, hz // g, axis=0)
def yaz(yol, x, hz=H, q=5):
    """hz: x'in ve dosyanın örnekleme hızı. .ogg ise vorbis, değilse 16 bit wav (titreşimli yuvarlama)."""
    os.makedirs(os.path.dirname(yol), exist_ok=True); ch = 1 if x.ndim == 1 else 2; r = np.random.default_rng(len(x)); d = (r.random(x.shape) - r.random(x.shape)) * .5
    v = np.clip(np.round(x * 32767 + d), -32768, 32767).astype("<i2")
    if yol.endswith(".ogg"): subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(hz), "-ac", str(ch), "-i", "-", "-map_metadata", "-1", "-c:a", "libvorbis", "-q:a", str(q), yol], input=v.tobytes(), check=True)
    else:
        import wave
        with wave.open(yol, "wb") as w: w.setnchannels(ch); w.setsampwidth(2); w.setframerate(hz); w.writeframes(v.tobytes())
def temizle(x, guc=1.6, en_cok=16, taban=12, hz=H, gur=None):
    """Kaydın kendi sessiz anlarından öğrenilen gürültüyü tayfta kısar (en_cok dB). gur: ayrı oda sessizliği kaydı."""
    from scipy.signal import stft, istft
    from scipy.ndimage import uniform_filter
    n = 1024; f, t, S = stft(x, hz, nperseg=n, noverlap=n * 3 // 4); A = np.abs(S); G = np.abs(stft(gur, hz, nperseg=n, noverlap=n * 3 // 4)[2]) if gur is not None else A
    N = np.percentile(G, 50 if gur is not None else taban, axis=1)[:, None] * guc * 1.4; g = np.maximum(1 - (N / np.maximum(A, 1e-9)) ** 2, gen(-en_cok) ** 2) ** .5; g = uniform_filter(g, (3, 3))
    y = istft(S * g, hz, nperseg=n, noverlap=n * 3 // 4)[1]; return np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]
def bantlar(x, n=20, hz=H):
    """Ses rengi: 60 Hz - 14 kHz arası n bandın dB'si, toplam güce göre."""
    f, p = welch(x if x.ndim == 1 else x.mean(1), hz, nperseg=min(4096, len(x)), nfft=8192); k = np.geomspace(60, 14000, n + 1); b = np.array([p[(f >= a) & (f < c)].mean() * (c - a) if ((f >= a) & (f < c)).any() else 1e-12 for a, c in zip(k, k[1:])]); return 10 * np.log10(b / b.sum() + 1e-9)
def koy(a, b, sn, g=1., hz=H):
    i = int(sn * hz); s = max(0, -i); i = max(0, i); n = min(len(b) - s, len(a) - i)
    if n > 0: a[i:i + n] += g * b[s:s + n]
    return a
def perde(x, k):
    """Kaydı k kat hızlandırır (perde de değişir)."""
    q = np.arange(0, len(x) - 1.001, k); i = q.astype(int); u = q - i; u = u if x.ndim == 1 else u[:, None]; return x[i] * (1 - u) + x[i + 1] * u
