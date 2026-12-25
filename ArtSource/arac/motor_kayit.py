"""Araçların motor, fren, marş ve çarpma seslerini gerçek CC0 kayıtlardan üretir.

    python motor_kayit.py KAYIT_KLASORU [CIKTI_KLASORU]

Gerekenler: numpy, scipy. KAYIT_KLASORU içinde her kayıt Freesound numarasıyla, mono 44100 Hz durur (496171.wav gibi).
Numaralar ve bağlantılar Features/Araclar/KAYNAK.txt içindedir. Çıktı verilmezse doğrudan Assets'e yazar.

Bir motor katmanı şöyle çıkar: kayıttaki ateşleme frekansı izlenir, kayıt o eğriye göre gerilip devir sabitlenir, ses rengi
takımın ortak rengine yaklaştırılır, tam sayıda ateşlemeden dikişsiz döngü kesilir. Her döngü ateşlemenin aynı anında başlar,
bu yüzden AracSes komşu katmanları birbirini söndürmeden geçirebilir. Devirler Audio/katmanlar.txt dosyasına yazılır; Unity'deki
MotorSesi asset'lerini SesKur bu dosyadan kurar.
"""
import os, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, resample_poly, sosfiltfilt, welch

HZ, CIKIS = 44100, 32000
KOK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Assets/KAOS/Features"))
BANT = np.array([20, 60, 150, 400, 1000, 2500, 5000, 9000, 16000.])
# takımların ortak ses rengi: bantların toplam güce göre dB'si. En alt bant kısık: küçük hoparlörde duyulmaz, sadece yer kaplar
RENK = {
    "Motor": [-16, -6, -4.5, -5, -7.5, -14, -22, -34],
    "Spor": [-14, -5, -4, -5, -8, -13, -20, -32],
    "Dizel": [-9, -5, -5.5, -6, -7, -13, -21, -34],
    "F1": [-30, -16, -7, -3.5, -5, -9, -15, -26],
}

# ad: (devirdeki ateşleme sayısı, [(katman, kayıt, başlangıç, bitiş, [(an, ateşleme Hz)...], faz kilidi)])
# Katman adındaki G gaza basılıyken, B gaz bırakılmışken, R rölantide (ikisinde de) çalar.
TAKIM = {
    "Motor": (2, [
        ("R", "200973", 14, 26, [(14, 37), (26, 36)], 0),
        ("G1", "669623", 1.15, 2.7, [(1.0, 40), (3.8, 130)], 1),
        ("G2", "669623", 32.4, 34.6, [(32.2, 99), (39, 146)], 1),
        ("G3", "669623", 36.3, 38.8, [(32.2, 99), (39, 146)], 1),
        ("G4", "669623", 7.7, 9.05, [(4, 88), (9.1, 215)], 1),
        ("B1", "669623", 52.3, 53.7, [(51.4, 147), (54, 55)], 1),
        ("B2", "669623", 47.9, 50.4, [(44.1, 163), (50.6, 107)], 1),
        ("B3", "669623", 44.3, 46.6, [(44.1, 163), (50.6, 107)], 1),
    ]),
    "Spor": (4, [
        ("R", "585215", .3, 7.3, [(0, 57), (8, 57)], 0),
        ("G1", "496171", 1.95, 2.9, [(2, 108), (2.45, 120), (2.8, 110)], 1),
        ("G2", "496171", 12, 16, [(11.5, 158), (18, 180)], 1),
        ("G3", "496171", 19.5, 21, [(19, 187), (20, 202), (21, 225), (22, 258)], 1),
        ("G4", "496171", 21.9, 23, [(21, 225), (22, 258), (23, 330), (24, 385), (25, 420)], 1),
        ("G5", "496171", 23.9, 25.2, [(23, 330), (24, 385), (25, 420)], 1),
        ("B1", "496171", 28.8, 31, [(28.6, 97), (31.2, 78)], 1),
        ("B2", "496171", 27, 28.3, [(25.5, 410), (26, 350), (27, 250), (28, 150), (28.6, 115)], 1),
        ("B3", "496171", 26.15, 27.2, [(25.5, 410), (26, 350), (27, 250), (28, 150), (28.6, 115)], 1),
    ]),
    "Dizel": (3, [
        ("R", "418436", .5, 9, [(0, 30), (9, 30)], 0),
        ("G1", "418436", 16.6, 18, [(16, 57), (17.4, 64), (18, 57)], 1),
        ("G2", "418436", 50.5, 54, [(50, 78), (54, 79)], 1),
    ]),
    "F1": (2, [
        ("R", "181187", .1, 2.3, [(0, 144), (2.4, 144)], 1),
        ("G1", "185152", 4.35, 5.45, [(4.3, 345), (5.5, 345)], 1),
        ("G2", "181187", 11.95, 13.1, [(11.8, 410), (13.2, 520)], 1),
        ("G3", "14833", 5, 8.2, [(5, 598), (8.2, 598)], 1),
    ]),
}
HARM = (.5, 1, 1.5, 2, 3, 4)


def oku(klasor, no):
    hz, x = wavfile.read(os.path.join(klasor, no + ".wav"))
    assert hz == HZ and x.ndim == 1, f"{no}.wav mono {HZ} Hz olmalı"
    return x / 32768.


def suz(x, tur, f, hz=HZ, derece=4):
    return sosfiltfilt(butter(derece, f, tur, fs=hz, output="sos"), x)


def izle(x, t0, t1, yol):
    """Kaba yolun çevresinde ateşleme frekansını harmonik toplamıyla bulur, aykırıları atıp düzgün bir eğri geçirir."""
    d, adim = 5, .02
    q, n, nf = HZ / d, int(.18 * HZ / d), 1 << 16
    y, w, T = resample_poly(x, 1, d), np.hanning(n), np.arange(t0, t1 + 1e-6, adim)
    F, G = [], []
    for t in T:
        a = int(t * q) - n // 2
        s = np.zeros(n)
        i, j = max(0, a), min(len(y), a + n)
        s[i - a:j - a] = y[i:j]
        S = np.abs(np.fft.rfft(s * w, nf))
        S = np.log(S + 1e-3 * S.max())
        C = np.interp(t, *zip(*yol)) * np.linspace(.93, 1.07, 281)
        v = sum(S[(C * h / q * nf).round().astype(int)] for h in HARM)
        F.append(C[v.argmax()])
        G.append(v.max() - np.median(v))
    F, G, m = np.array(F), np.clip(G, .1, None), np.ones(len(T), bool)
    for _ in range(4):
        p = np.polyfit(T[m] - t0, F[m], min(4, max(1, len(T) // 12)), w=G[m])
        e = np.abs(F - np.polyval(p, T - t0))
        m = e < 2.5 * (1.5 * np.median(e[m]) + .004 * F.mean())
    return lambda t: np.polyval(p, t - t0)


def ornekle(x, an):
    """x'i verilen anlarda okur (kübik)."""
    i = np.clip(an * HZ, 1, len(x) - 3)
    k = i.astype(int)
    u = i - k
    a, b, c, d = x[k - 1], x[k], x[k + 1], x[k + 2]
    return b + .5 * u * (c - a + u * (2 * a - 5 * b + 4 * c - d + u * (3 * (b - c) + d - a)))


def sabitle(x, t0, t1, yol, kilit):
    """Kaydı ateşleme hep aynı hızda olacak şekilde gerer. Geriye (ses, ateşleme Hz) verir."""
    f = izle(x, t0, t1, yol)
    t = np.linspace(t0, t1, int((t1 - t0) * HZ))
    faz = np.concatenate([[0], np.cumsum((f(t[1:]) + f(t[:-1])) / 2 * np.diff(t))])
    f0 = faz[-1] / (t1 - t0)
    for _ in range(3 if kilit else 0):
        # temel sesin kalan faz kaymasını da düzelt, böylece döngü boyu tam sayıda ateşleme olur
        g = np.arange(0, faz[-1] / f0, 1 / HZ)
        y = ornekle(x, np.interp(g * f0, faz, t))
        z = y * np.exp(-2j * np.pi * f0 * g)
        bant = max(4, f0 * .06)
        z = suz(z.real, "low", bant, derece=2) + 1j * suz(z.imag, "low", bant, derece=2)
        p = np.unwrap(np.angle(z)) / (2 * np.pi)
        faz = np.maximum.accumulate(faz + np.interp(faz / f0, g, p))
    g = np.arange(0, (faz[-1] - faz[0]) / f0, 1 / HZ)
    return ornekle(x, np.interp(g * f0 + faz[0], faz, t)), f0


def bantlar(y):
    f, p = welch(y, HZ, nperseg=min(8192, len(y)))
    return np.array([10 * np.log10(p[(f >= a) & (f < b)].sum() / p.sum() + 1e-9) for a, b in zip(BANT[:-1], BANT[1:])])


def renk(y, hedef):
    """Bant dengesini hedefe yaklaştırır; kayıtlar farklı mikrofondan geldiği için katmanlar yoksa ayrı arabalar gibi durur."""
    for _ in range(2):
        k = np.clip(.75 * (np.array(hedef) - bantlar(y)), -14, 9)
        S, f = np.fft.rfft(y), np.fft.rfftfreq(len(y), 1 / HZ)
        merkez = np.log(np.sqrt(BANT[:-1] * BANT[1:]))
        db = np.interp(np.log(np.maximum(f, 1)), merkez, k)
        db = db + np.where(f < 28, -30, 0) + np.where(f > 12000, -30, 0)
        y = np.fft.irfft(S * 10 ** (db / 20), len(y))
    return y


def agirlik(f):
    f2 = np.maximum(f, 1.) ** 2
    return 1.2589 * 12194 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194 ** 2))


def gurluk(y, hz):
    """Kulağın duyduğu güç (A ağırlıklı) ile düz gücün ortası, dB."""
    S, f = np.abs(np.fft.rfft(y)) ** 2, np.fft.rfftfreq(len(y), 1 / hz)
    a, d = (S * agirlik(f) ** 2).sum(), S.sum()
    return 10 * np.log10(np.sqrt(a * d) * 2) - 20 * np.log10(len(y))


def duzle(y, pencere=.3):
    """Kayıt boyunca süren ses yükselmesini, alçalmasını alır."""
    n = int(pencere * HZ)
    w = np.hanning(n)
    g = np.sqrt(np.maximum(fftconvolve(np.pad(y * y, n // 2, mode="reflect"), w / w.sum(), "same")[n // 2:n // 2 + len(y)], 1e-12))
    return y * np.sqrt((y * y).mean()) / g


def dongu(y, f0, kilit, uzun=3.):
    """Tam sayıda ateşlemeden dikişsiz döngü. Dikişte iki ucun benzerliğine göre güç sabit tutulur. (ses, ateşleme Hz)"""
    y = y[int(.03 * HZ):-int(.03 * HZ)]
    P = HZ / f0
    gecis = int(min(.35 * HZ, len(y) * .22))
    kat = 4                                                # 4 silindirde tam tur (ateşleme sırası tekrar başa gelir)
    en = int(min(uzun * HZ, len(y) - gecis - P) / P / kat)
    # başı ve sonu birbirine en çok benzeyen parçayı ara; kısa döngü tekrarını belli ettiği için uzun olan kayrılır
    puan = []
    for n in range(max(1, int(en * .7)), en + 1):
        for bas in range(0, int(len(y) - gecis - n * kat * P - P), max(1, int(P * kat))):
            boy = n * kat * P
            aday = [int(round(boy))] if kilit else range(int(boy - P * .5), int(boy + P * .5), 6)
            a = y[bas:bas + gecis:3]
            for L in aday:
                c = y[bas + L:bas + L + gecis:3]
                r = np.dot(a, c) / np.sqrt(np.dot(a, a) * np.dot(c, c))
                puan.append((r + .5 * n / en, bas, L, n * kat))
    _, bas, L, N = max(puan)
    y = y[bas:]
    a, b = y[L:L + gecis], y[:gecis]
    ro = np.clip(np.dot(a, b) / np.sqrt(np.dot(a, a) * np.dot(b, b)), 0, 1)
    u = .5 - .5 * np.cos(np.pi * (np.arange(gecis) + .5) / gecis)
    z = y[:L].copy()
    z[:gecis] = (a * (1 - u) + b * u) / np.sqrt((1 - u) ** 2 + u ** 2 + 2 * ro * u * (1 - u))
    if not kilit:                                          # ateşleme sayısını döngünün kendi tayfından doğrula
        S = np.log(np.abs(np.fft.rfft(z)) + 1e-9)
        N = max(range(N - 2, N + 3), key=lambda n: sum(S[n * h] for h in (1, 2, 3, 4)))
    # ateşlemenin aynı anından başlat
    faz = np.angle(np.sum(z * np.exp(-2j * np.pi * N / L * np.arange(L)))) / (2 * np.pi)
    return np.roll(z, int(round(faz * L / N))), N, ro


def cevir(z, N):
    """Döngüyü çıkış hızına çevirir; boy tam sayıya yuvarlanır, ateşleme hızı ona göre hesaplanır."""
    M = int(round(len(z) * CIKIS / HZ))
    S = np.fft.rfft(z)
    k = M // 2 + 1
    S = np.concatenate([S, np.zeros(max(0, k - len(S)))])[:k]
    S[-1] = 0
    return np.fft.irfft(S, M) * M / len(z), N * CIKIS / M


def yaz(yol, y, tepe=.97):
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    y = np.where(np.abs(y) > .7, np.sign(y) * (.7 + (tepe - .7) * np.tanh((np.abs(y) - .7) / (tepe - .7))), y)
    wavfile.write(yol, CIKIS, (y * 32767).round().astype(np.int16))


def tek(x, t0, t1, giris=.004, cikis=.2, alt=60, ust=12000, siddet=-17.):
    """Tek seferlik ses: kes, süz, uçlarını yumuşat."""
    y = x[int(t0 * HZ):int(t1 * HZ)].copy()
    y = suz(suz(y, "high", alt, derece=2), "low", ust, derece=2)
    a, b = int(giris * HZ), int(cikis * HZ)
    y[:a] *= np.linspace(0, 1, a)
    y[-b:] *= np.linspace(1, 0, b) ** 2
    y = resample_poly(y, 320, 441)
    ilk = y[:int(.4 * CIKIS)]
    return y * 10 ** ((siddet - gurluk(ilk, CIKIS)) / 20)


def main():
    kayit = sys.argv[1]
    cikti = sys.argv[2] if len(sys.argv) > 2 else None
    A = cikti or os.path.join(KOK, "Araclar/Audio")
    B = cikti or os.path.join(KOK, "F1/Audio")
    ses, satirlar, yedek = {}, [], {}
    al = lambda no: ses.setdefault(no, oku(kayit, no))
    for takim, (devirde, katmanlar) in TAKIM.items():
        for ad, no, t0, t1, yol, kilit in katmanlar:
            x = al(no)
            if no == "585215":                             # kayıttaki sabit 85 Hz uğultu
                x = x - suz(x, "band", [84, 87.5], derece=2)
            y, f0 = sabitle(x, t0, t1, yol, kilit)
            hedef = np.array(RENK[takim], float)
            if ad[0] == "B":
                hedef[4:] -= 4
            if ad == "R":
                hedef[3:] -= 2
            y = duzle(renk(y, hedef))
            z, N, ro = dongu(y, f0, kilit)
            z, f = cevir(z, N)
            z *= 10 ** ((-14.5 - gurluk(z, CIKIS)) / 20)
            dosya = f"{'Motor' if takim != 'Motor' else ''}{takim}_{ad}"
            yaz(os.path.join(B if takim == "F1" else A, dosya + ".wav"), z)
            yedek[takim, ad] = z
            satirlar.append(f"{takim} {ad} {dosya} {f * 60 / devirde:.2f} {devirde}")
            print(f"{dosya:14s} {f * 60 / devirde:7.0f} devir  {f:6.1f} Hz  {len(z) / CIKIS:4.2f} sn  dikiş benzerliği {ro:.2f}  tepe {np.abs(z).max():.2f}  ({no})")
    # tek kliple çalan yerler (uzaktaki oyuncunun aracı, takımı olmayan araç) eski adlarla en uygun katmanı kullanır
    for eski, k in {"Motor": ("Motor", "G1"), "MotorSpor": ("Spor", "G2"), "Dizel": ("Dizel", "G1")}.items():
        yaz(os.path.join(A, eski + ".wav"), yedek[k])
    yaz(os.path.join(B, "MotorF1.wav"), yedek["F1", "G1"])

    # lastik: motor uğultusu süzülür, geriye cıyaklama kalır
    x = suz(al("71739")[int(5 * HZ):int(9.2 * HZ)], "high", 480)
    z, N, _ = dongu(duzle(suz(x, "low", 9000)), 100., 0, 3.4)
    z, _ = cevir(z, N)
    yaz(os.path.join(A, "Kayma.wav"), z * 10 ** ((-12.5 - gurluk(z, CIKIS)) / 20))
    yaz(os.path.join(A, "Mars.wav"), tek(al("437983"), 17.5, 19.05, .02, .55, 90))
    yaz(os.path.join(A, "Carpma1.wav"), tek(al("386798"), 0, 1.1, .001, .4, 40))
    yaz(os.path.join(A, "Carpma2.wav"), tek(al("562198"), .05, 1.0, .002, .4))
    yaz(os.path.join(A, "Carpma3.wav"), tek(al("592388"), 0, 1.6, .001, .7, 45))
    # gaz kesilince egzoz patlaması; motorun uğultusu kayıtta kalsın diye alttan süzülür
    for i, (t0, t1) in enumerate([(1.004, 1.17), (2.05, 2.15), (2.152, 2.28), (2.286, 2.46), (3.482, 3.72)], 1):
        yaz(os.path.join(A, f"Patlak{i}.wav"), tek(al("505321"), t0, t1, .002, (t1 - t0) * .75, 170, 9000, -15))
    with open(os.path.join(A, "katmanlar.txt"), "w", encoding="utf-8", newline="\n") as d:
        d.write("\n".join(satirlar) + "\n")


if __name__ == "__main__":
    main()
