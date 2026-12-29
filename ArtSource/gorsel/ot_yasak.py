"""OtYasak.bytes: üstünde bina, basamak, kaldırım, platform olan yerde ot bitmez. Girdi Logs/dunya.raw (dunya.cs). 2048x2048 bit, gzip."""
import numpy as np, gzip
H = np.fromfile('Logs/dunya.raw', np.float32).reshape(2048, 2048); y = H > .045
# ağaç gövdesi ve direk tek noktadır, yasak sayılmaz
n = sum(np.roll(y, (a, b), (0, 1)).astype(int) for a in (-1, 0, 1) for b in (-1, 0, 1)); y &= n >= 4
open('Assets/KAOS/Features/Kampus/Resources/OtYasak.bytes', 'wb').write(gzip.compress(np.packbits(y, bitorder='little').tobytes(), 9)); print(y.mean())
