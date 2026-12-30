"""Son denetim: yerine konmuş her sesin süresi, tepesi, DC'si, baş boşluğu; eskisiyle biçim karşılaştırması."""
from cik import *
def bil(y): r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,channels,sample_rate:format=duration", "-of", "csv=p=0", y], capture_output=True, text=True).stdout.split(); a = r[0].split(","); return a[0], int(a[1]), int(a[2]), float(r[1])
n = kotu = 0
for f in sorted(os.listdir(LIS)):
    v = json.load(open(f"{LIS}/{f}", encoding="utf8"))["yol"]; y = f"{KOK}/{v}"
    if not os.path.exists(y) or os.path.basename(v).startswith("_"): continue
    b = bil(y); x = oku(y, st=True, hz=b[1]); t = tepe(x, b[1]); m = np.abs(x).max(1); i = int(np.argmax(m > m.max() * .03)) / b[1]; dc = abs(x.mean()); s = []; n += 1
    if t > -1: s.append(f"tepe {t:.1f}")
    if dc > .003: s.append(f"DC {dc:.4f}")
    if i > .012 and not any(k in v for k in ("Ortam", "Tek/", "gerilim", "kin.", "Muzik", "ac.wav", "kay_")): s.append(f"baş {1000*i:.0f} ms")
    e = f"{PRO}/Logs/ses_eski/Assets/KAOS/{v}"
    if os.path.exists(e):
        o = bil(e)
        if o[:3] != b[:3]: s.append(f"biçim {o[:3]} -> {b[:3]}")
        if not .75 < b[3] / o[3] < 1.35: s.append(f"süre {o[3]:.2f} -> {b[3]:.2f}")
    if s: kotu += 1; print(v, "; ".join(s))
print(n, "dosya,", kotu, "uyarı")
