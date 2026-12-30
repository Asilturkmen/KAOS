"""Ortam yatakları: stereo, ek yeri duyulmayan döngü, -28 LUFS. Gündüz ve şehir gerçekten Kıbrıs'ta kaydedilmiştir (gladkiy)."""
from cik import *
def yatak(ad, no, a, b, ek=None, gecis=4., alt_kes=45, denge=True, kaynak=None, st=True):
    if isinstance(a, list):   # insan sesi olan anlar atlanır, parçalar uzun geçişle birleşir
        x = oku(no, *a[0], st=True); n = 3 * H; t = np.linspace(0, 1, n)[:, None]
        for q in a[1:]: y = oku(no, *q, st=True); x = np.concatenate([x[:-n], x[-n:] * (1 - t) ** .5 + y[:n] * t ** .5, y[n:]])
        x = ust(x, alt_kes)
    else: x = ust(oku(no, a, b, st=st), alt_kes)
    if ek: x = egri(x, ek)
    if denge:   # yavaş düzey dalgalanması yumuşatılır ki döngü ve oyun içi karışım sabit kalsın
        z = zarf(x, 4000); m = np.median(z); x = x * np.clip((m / np.maximum(z, 1e-6)) ** .6, .5, 2)[:, None] if st else x * np.clip((m / np.maximum(z, 1e-6)) ** .6, .5, 2)
    return dongu_cik(f"{ORT}Ortam/{ad}.ogg", dongu(x, gecis), kaynak or [no])
def agac():
    """Yakın yaprak hışırtısı ile ağaç tepelerindeki uğultu: ikisi de rüzgârla kendi kendine kabarıp iner."""
    a = egri(ust(oku(159606, 70, 140, st=True), 45), [(60, -10), (400, 0), (1500, 1), (4000, -2), (9000, -7)]); b = egri(ust(oku(656999, 20, 90, st=True), 45), [(60, -14), (200, -6), (600, 0), (3000, 0), (8000, -4)]); n = min(len(a), len(b))
    return dongu_cik(f"{ORT}Ortam/agac.ogg", dongu(a[:n] * gen(-28 - lufs(a)) + b[:n] * gen(-30 - lufs(b)), 4.), [159606, 656999])
if __name__ == "__main__":
    import sys; s = sys.argv[1:]
    D = {"gunduz": lambda: yatak("gunduz", 393679, [(44.5, 69.5), (79, 109.5)], None, [(60, -30), (300, -20), (1200, -12), (2300, 0), (9000, 1)]), "sehir": lambda: yatak("sehir", 393674, 36, 104, [(60, -2), (200, 0), (2000, -2), (6000, -6), (12000, -10)]),
         "agac": agac,
         "gece": lambda: yatak("gece", 637083, 0, 59.7, [(60, -6), (200, -3), (800, 0), (8000, -1)]),
         "koridor": lambda: yatak("koridor", 454167, 20, 80, [(60, 0), (3000, -2), (9000, -6)]), "su": lambda: yatak("su", 177758, 4, 34, [(60, -4), (300, 1), (2000, 0), (5000, -5), (12000, -10)], gecis=2.5, st=False),
         "yuksek": lambda: yatak("yuksek", 454092, 21, 68, [(60, -2), (8000, 0)], denge=False), "acik": lambda: yatak("acik", 454092, 118, 171, [(60, -2), (8000, 0)], denge=False)}
    for k in s or D:
        x = D[k](); print(k, f"{len(x)/H:.1f}sn {lufs(x):.1f} LUFS tepe {tepe(x):.1f}", os.path.getsize(f"{TAS}/{ORT}Ortam/{k}.ogg") // 1024, "KB")
