"""Oyundaki bütün sesleri ölçer: süre, kanal, hız, tepe, algılanan düzey (LUFS), baştaki sessizlik, döngü ek yeri. python ses_dokum.py > Logs/ses_dokum.csv"""
import subprocess, glob, os, re, sys, concurrent.futures as cf
sys.stdout.reconfigure(encoding='utf-8')
def olc(f):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', f, '-af', 'ebur128=peak=true,silencedetect=n=-50dB:d=0.02', '-f', 'null', '-'], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    g = lambda p, d='': (re.findall(p, r) or [d])[-1]
    s = re.search(r'Duration: (\d+):(\d+):([\d.]+)', r); sn = int(s[1]) * 3600 + int(s[2]) * 60 + float(s[3]) if s else 0
    a = re.search(r'Audio: (\w+).*?, (\d+) Hz, (\w+)', r); bas = re.search(r'silence_start: (-?[\d.]+)[\s\S]*?silence_end: ([\d.]+)', r)
    return [os.path.relpath(f, 'Assets/KAOS').replace('\\', '/'), f'{sn:.2f}', a[3] if a else '', a[2] if a else '', g(r'I:\s+(-?[\d.]+|-inf) LUFS'), g(r'Peak:\s+(-?[\d.]+|-inf) dBFS'), bas[2] if bas and float(bas[1]) <= 0.001 else '0', str(os.path.getsize(f) // 1024)]
fs = [f for e in ('wav', 'ogg', 'mp3') for f in glob.glob(f'Assets/KAOS/**/*.{e}', recursive=True)]
print('dosya;sure;kanal;hz;lufs;tepe;bas_sessizlik;kb')
with cf.ThreadPoolExecutor(8) as h:
    for r in h.map(olc, sorted(fs)): print(';'.join(r))
