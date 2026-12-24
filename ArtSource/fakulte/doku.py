"""Fakülte iç mekânının tek dokusu: oda tabelaları, ekranlar, tahtalar, afişler, kitaplar... (python, Pillow gerekir)
  python doku.py <çıktı klasörü>      -> Fakulte.png, dilim.json (ad -> u0, v0, u1, v1)"""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFont
import plan as F
C = "C:/Windows/Fonts/"; _f = {}
def ft(ad, b): return _f.setdefault((ad, b), ImageFont.truetype(C + ad, b))
N, B, M = "segoeui.ttf", "segoeuib.ttf", "consola.ttf"; O = {}; rnd = random.Random(5)
LAC, SARI, KREM = (28, 44, 92), (236, 178, 44), (246, 243, 234)


def yeni(ad, w, h, renk): im = Image.new("RGB", (w, h), renk); O[ad] = im; return im, ImageDraw.Draw(im)
def sig(d, yazi, font, boy, en):
    while d.textlength(yazi, font=ft(font, boy)) > en and boy > 8: boy -= 1
    return ft(font, boy)


yeni("Beyaz", 16, 16, (255, 255, 255))
for o in F.ODA:   # oda tabelası
    im, d = yeni("T_" + o["kod"], 256, 60, (250, 250, 248)); d.rectangle((0, 0, 73, 60), fill=LAC); f = sig(d, o["kod"], B, 32, 64); d.text((37, 29), o["kod"], font=f, fill="white", anchor="mm"); d.rectangle((74, 0, 77, 60), fill=SARI)
    ad = o["ad"]; f = ft(B, 20)
    if d.textlength(ad, font=f) < 168: d.text((86, 30), ad, font=f, fill=LAC, anchor="lm")
    else:
        k = ad.split(" "); i = min(range(1, len(k)), key=lambda i: abs(len(" ".join(k[:i])) - len(" ".join(k[i:])))) if len(k) > 1 else 1; d.text((86, 18), " ".join(k[:i]), font=sig(d, " ".join(k[:i]), B, 19, 166), fill=LAC, anchor="lm"); d.text((86, 42), " ".join(k[i:]), font=sig(d, " ".join(k[i:]), B, 19, 166), fill=LAC, anchor="lm")

KOD = {"KodPy": ["import kaos", "", "def en_kisa(harita, a, b):", "    kuyruk = [(0, a)]", "    onceki = {a: None}", "    while kuyruk:", "        m, d = heappop(kuyruk)", "        if d == b: break", "        for k in harita[d]:", "            ekle(kuyruk, m + 1, k)", "    return yol(onceki, b)", "", "print(en_kisa(kampus, 'CMPE', 'CL'))"],
       "KodC": ["#include <stdio.h>", "", "int main(void) {", "    int i, n = 10;", "    long f = 1;", "    for (i = 1; i <= n; i++)", "        f *= i;", "    printf(\"%d! = %ld\\n\", n, f);", "    /* odev yarin teslim */", "    return 0;", "}"],
       "KodCs": ["public class Araba : Arac", "{", "    float hiz;", "    void Update()", "    {", "        hiz += gaz * dt;", "        if (hiz > 300f)", "            Kaos.Baslat(this);", "        Sur(hiz);", "    }", "}"]}
ANA = {"import", "def", "while", "if", "for", "return", "in", "public", "class", "void", "int", "long", "float", "break", "#include"}
for ad, sat in KOD.items():
    im, d = yeni("E_" + ad, 256, 160, (30, 32, 40)); d.rectangle((0, 0, 256, 13), fill=(48, 50, 62)); d.rectangle((0, 13, 34, 160), fill=(38, 40, 50)); [d.rectangle((4, 20 + i * 11, 4 + 12 + i * 5 % 14, 23 + i * 11), fill=(90, 96, 120)) for i in range(9)]; d.rectangle((0, 151, 256, 160), fill=(38, 98, 180)); d.text((40, 0), ad + ".src", font=ft(N, 9), fill=(210, 210, 220))
    for i, s in enumerate(sat):
        x = 50; d.text((38, 15 + i * 10), str(i + 1), font=ft(M, 8), fill=(96, 100, 120)); bas = len(s) - len(s.lstrip()); x += bas * 5
        for k in s.split(): r = (240, 130, 160) if k.strip("(){}:;") in ANA else (240, 200, 110) if '"' in k or "'" in k else (120, 200, 140) if k[:2] in ("/*", "od", "ya", "te", "*/") else (200, 210, 230); d.text((x, 15 + i * 10), k, font=ft(M, 9), fill=r); x += (len(k) + 1) * 5
im, d = yeni("E_Masa", 256, 160, (30, 80, 140)); [d.line((0, y, 256, y), fill=(26 + y // 4, 74 + y // 3, 140 + y // 2)) for y in range(160)]; d.rectangle((0, 148, 256, 160), fill=(20, 26, 44)); [d.rounded_rectangle((8, 8 + i * 26, 24, 24 + i * 26), 3, fill=c) for i, c in enumerate(((240, 200, 90), (90, 200, 240), (240, 110, 100), (120, 220, 130)))]; d.text((128, 70), "DAÜ", font=ft(B, 34), fill="white", anchor="mm"); d.text((128, 98), "Bilgisayar Laboratuvarı", font=ft(N, 13), fill=(220, 232, 246), anchor="mm"); [d.rectangle((8 + i * 13, 151, 16 + i * 13, 158), fill=c) for i, c in enumerate(((80, 160, 240), (240, 200, 90), (120, 220, 130)))]
im, d = yeni("E_Term", 256, 160, (12, 14, 16)); [d.text((6, 5 + i * 11), s, font=ft(M, 9), fill=(110, 230, 130) if i % 4 else (230, 230, 230)) for i, s in enumerate(["ogrenci@cmpe:~$ make kaos", "gcc -Wall -c araba.c", "gcc -Wall -c uzayli.c", "gcc -Wall -c silah.c", "ogrenci@cmpe:~$ ./kaos", "dunya yuklendi: 2000 x 2000", "araba: tamam", "uzayli: tamam", "ogrenci@cmpe:~$ git push", "Everything up-to-date", "", "ogrenci@cmpe:~$ _"])]
im, d = yeni("E_Mac", 256, 160, (200, 120, 170)); [d.line((0, y, 256, y), fill=(230 - y // 2, 130 + y // 4, 150 + y // 2)) for y in range(160)]; d.rectangle((0, 0, 256, 9), fill=(240, 240, 244)); d.rounded_rectangle((52, 140, 204, 157), 6, fill=(236, 230, 240)); [d.rounded_rectangle((58 + i * 18, 142, 71 + i * 18, 155), 3, fill=c) for i, c in enumerate(((60, 140, 240), (90, 200, 120), (250, 190, 60), (240, 90, 90), (160, 110, 230), (70, 70, 80), (250, 130, 60), (90, 200, 220)))]; d.rounded_rectangle((40, 24, 206, 122), 5, fill=(250, 250, 252)); d.rectangle((40, 32, 96, 118), fill=(232, 232, 240)); [d.ellipse((45 + i * 8, 27, 50 + i * 8, 32), fill=c) for i, c in enumerate(((240, 90, 80), (240, 190, 60), (90, 200, 90)))]; [d.rectangle((104, 40 + i * 12, 104 + 40 + i * 23 % 54, 44 + i * 12), fill=(150, 154, 170)) for i in range(6)]
im, d = yeni("E_Osil", 96, 72, (10, 34, 30)); [d.line((x, 0, x, 72), fill=(24, 70, 60)) for x in range(0, 96, 12)]; [d.line((0, y, 96, y), fill=(24, 70, 60)) for y in range(0, 72, 12)]; d.line([(x, 28 + 16 * math.sin(x / 7)) for x in range(96)], fill=(110, 250, 170), width=2); d.line([(x, 60 - 12 * (x // 14 % 2)) for x in range(96)], fill=(250, 220, 90), width=2)


def slayt(ad, baslik, ciz):
    im, d = yeni("S_" + ad, 400, 250, (252, 252, 250)); d.rectangle((0, 0, 400, 44), fill=LAC); d.rectangle((0, 44, 400, 48), fill=SARI); d.text((16, 22), baslik, font=sig(d, baslik, B, 23, 370), fill="white", anchor="lm"); d.text((388, 240), "DAÜ Bilgisayar Mühendisliği", font=ft(N, 10), fill=(130, 134, 150), anchor="rm"); ciz(d)
def agac(d):
    def k(x, y, v, dx, i):
        if i < 2:
            for s in (-1, 1): d.line((x, y, x + s * dx, y + 58), fill=(90, 96, 120), width=3); k(x + s * dx, y + 58, v + s * (8 >> i), dx // 2, i + 1)
        d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=(70, 140, 220), outline=LAC, width=2); d.text((x, y), str(v), font=ft(B, 15), fill="white", anchor="mm")
    k(140, 82, 16, 64, 0); [d.text((262, 72 + i * 26), s, font=ft(N, 15), fill=(40, 44, 60)) for i, s in enumerate(["Sol: küçükler", "Sağ: büyükler", "Arama: O(log n)", "Dengesizse: O(n)"])]
def sinir(d):
    K = [(60, 3), (150, 5), (240, 5), (330, 2)]; P = [[(x, 140 + (i - (n - 1) / 2) * 34) for i in range(n)] for x, n in K]
    for a, b in zip(P, P[1:]): [d.line((*p, *q), fill=(190, 196, 214)) for p in a for q in b]
    for i, s in enumerate(P): [d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=((90, 180, 130), (70, 140, 220), (70, 140, 220), (236, 120, 80))[i], outline=LAC) for x, y in s]
    d.text((60, 220), "girdi", font=ft(N, 13), fill=(60, 60, 80), anchor="mm"); d.text((330, 220), "çıktı", font=ft(N, 13), fill=(60, 60, 80), anchor="mm")
def dongu(d):
    s = ["Gereksinim", "Tasarım", "Kodlama", "Test", "Bakım"]
    for i, t in enumerate(s):
        a = -math.pi / 2 + i * 2 * math.pi / 5; x, y = 200 + 120 * math.cos(a), 146 + 68 * math.sin(a); b = a + .9; d.arc((80, 78, 320, 214), math.degrees(a) + 14, math.degrees(b), fill=(150, 156, 180), width=3); d.rounded_rectangle((x - 46, y - 14, x + 46, y + 14), 8, fill=((236, 120, 80), (236, 178, 44), (90, 180, 130), (70, 140, 220), (150, 110, 210))[i]); d.text((x, y), t, font=ft(B, 14), fill="white", anchor="mm")
def grafik(d):
    d.line((50, 60, 50, 220), fill=LAC, width=2); d.line((50, 220, 290, 220), fill=LAC, width=2)
    for f, c, t, y in ((lambda x: x * x / 260, (230, 90, 80), "O(n²)", 80), (lambda x: x * .62, (236, 178, 44), "O(n log n)", 112), (lambda x: x * .3, (90, 180, 130), "O(n)", 144), (lambda x: 14 * math.log(x / 8 + 1), (70, 140, 220), "O(log n)", 176)): d.line([(50 + x, 220 - min(f(x), 156)) for x in range(1, 236, 4) if f(x) < 156], fill=c, width=4); d.line((306, y, 324, y), fill=c, width=5); d.text((330, y), t, font=ft(N, 14), fill=(40, 44, 60), anchor="lm")
slayt("Agac", "Veri Yapıları: İkili Arama Ağacı", agac); slayt("Sinir", "Yapay Zekâ: Sinir Ağları", sinir); slayt("Dongu", "Yazılım Geliştirme Yaşam Döngüsü", dongu); slayt("Grafik", "Algoritma Analizi", grafik)


def tahta(ad, ciz): im, d = yeni("W_" + ad, 480, 192, (248, 250, 250)); [d.line((rnd.randint(0, 480), rnd.randint(0, 192), rnd.randint(0, 480), rnd.randint(0, 192)), fill=(240, 243, 246), width=14) for _ in range(9)]; ciz(d)
EL = "segoepr.ttf" if os.path.exists(C + "segoepr.ttf") else N; MV, KR, SY, YS = (34, 72, 180), (200, 44, 44), (40, 42, 50), (30, 130, 70)
def t1(d): d.text((14, 8), "Hash tablosu", font=ft(EL, 22), fill=MV); d.line((14, 42, 150, 42), fill=MV, width=2); [d.rectangle((20 + i * 34, 60, 54 + i * 34, 92), outline=SY, width=2) or d.text((37 + i * 34, 76), v, font=ft(EL, 16), fill=KR if i == 3 else SY, anchor="mm") for i, v in enumerate(["7", "", "23", "12", "", "41", "5"])]; d.text((20, 104), "h(k) = k mod 7", font=ft(EL, 20), fill=SY); d.text((20, 140), "çakışma → zincirle!", font=ft(EL, 19), fill=KR); d.text((290, 20), "Final: her şey dahil", font=ft(EL, 18), fill=YS); d.rectangle((284, 16, 470, 54), outline=YS, width=2); d.line([(300 + i * 26, 170 - v) for i, v in enumerate((0, 20, 12, 50, 44, 90))], fill=MV, width=3)
def t2(d): [d.rounded_rectangle((x, 30, x + 100, 80), 4, outline=MV, width=3) or d.text((x + 50, 55), s, font=ft(EL, 17), fill=SY, anchor="mm") for x, s in ((20, "Arayüz"), (180, "Sunucu"), (340, "Veritabanı"))]; [d.line((x, 55, x + 56, 55), fill=KR, width=3) or d.polygon([(x + 60, 55), (x + 48, 48), (x + 48, 62)], fill=KR) for x in (121, 281)]; d.text((20, 102), "1) giriş   2) sorgu   3) cevap", font=ft(EL, 19), fill=SY); d.text((20, 142), "teslim: CUMA (uzatma yok)", font=ft(EL, 21), fill=KR)
def t3(d): d.text((14, 6), "VE / VEYA / DEĞİL", font=ft(EL, 20), fill=MV); [d.text((20 + j * 34, 42 + i * 28), v, font=ft(EL, 18), fill=KR if i == 0 else SY) for i, r in enumerate(["ABQ", "000", "010", "100", "111"]) for j, v in enumerate(r)]; d.line((16, 70, 118, 70), fill=SY, width=2); d.line((84, 44, 84, 184), fill=SY, width=2); d.arc((220, 50, 300, 130), -90, 90, fill=SY, width=3); d.line((200, 50, 260, 50), fill=SY, width=3); d.line((200, 130, 260, 130), fill=SY, width=3); d.line((200, 50, 200, 130), fill=SY, width=3); [d.line((160, y, 200, y), fill=SY, width=3) for y in (70, 110)]; d.line((300, 90, 350, 90), fill=SY, width=3); d.text((362, 74), "Q = A·B", font=ft(EL, 22), fill=MV)
def t4(d): d.text((14, 8), "∑ i = n(n+1) / 2", font=ft(N, 28), fill=SY); d.text((14, 56), "T(n) = 2T(n/2) + n", font=ft(EL, 23), fill=MV); d.text((14, 98), "     = O(n log n)", font=ft(EL, 23), fill=KR); d.text((14, 146), "kahve molası 10:50", font=ft(EL, 18), fill=YS); [d.rectangle((330 + i * 20, 160 - h, 346 + i * 20, 160), outline=MV, width=3) for i, h in enumerate((30, 90, 50, 120, 70, 104))]
tahta("Hash", t1); tahta("Mimari", t2); tahta("Mantik", t3); tahta("Karma", t4)


def afis(ad, zem, ust, alt, ciz, yr=(255, 255, 255)):
    im, d = yeni("A_" + ad, 168, 240, zem); ciz(d); y = 168
    for s in ust: f = sig(d, s, B, 25, 148); d.text((84, y), s, font=f, fill=yr, anchor="mm"); y += 25
    d.text((84, 226), alt, font=sig(d, alt, N, 13, 152), fill=yr, anchor="mm"); d.rectangle((0, 0, 167, 239), outline=tuple(int(c * .7) for c in zem))
afis("Hack", (40, 24, 84), ["KAOS", "HACKATHON"], "24 saat, 4 kişi, sıfır uyku", lambda d: [d.text((84, 74), "{ }", font=ft(M, 88), fill=(120, 240, 200), anchor="mm"), [d.rectangle((rnd.randint(0, 160), rnd.randint(0, 140), rnd.randint(0, 160) + 0, 0) if 0 else (x, y, x + 5, y + 5), fill=(240, 90, 160)) for x, y in ((14, 20), (140, 32), (28, 122), (150, 118), (84, 14))]])
afis("Sergi", (236, 120, 70), ["BİTİRME", "SERGİSİ"], "Lobi, dönem sonu", lambda d: [d.rounded_rectangle((44, 30, 124, 90), 6, fill=(255, 240, 220)), d.rectangle((52, 38, 116, 82), fill=(60, 60, 90)), d.polygon([(74, 46), (74, 74), (98, 60)], fill=(255, 210, 90)), d.rectangle((78, 90, 90, 108), fill=(255, 240, 220)), d.rectangle((60, 108, 108, 114), fill=(255, 240, 220))])
afis("Robot", (32, 120, 130), ["YAPAY ZEKÂ", "TOPLULUĞU"], "Her çarşamba 114'te", lambda d: [d.rounded_rectangle((46, 40, 122, 104), 14, fill=(230, 244, 244)), d.ellipse((58, 58, 78, 78), fill=(32, 120, 130)), d.ellipse((90, 58, 110, 78), fill=(32, 120, 130)), d.rectangle((66, 88, 102, 93), fill=(240, 120, 90)), d.line((84, 40, 84, 24), fill=(230, 244, 244), width=5), d.ellipse((76, 12, 92, 28), fill=(240, 200, 80))])
afis("Git", KREM, ["git commit", "git push"], "Yangında önce bunu yap", lambda d: [d.line((40, 120, 40, 24), fill=(236, 90, 60), width=6), d.line((40, 90, 110, 60, 110, 24), fill=(70, 140, 220), width=6), [d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=KREM, outline=c, width=5) for x, y, c in ((40, 120, (236, 90, 60)), (40, 74, (236, 90, 60)), (40, 28, (236, 90, 60)), (110, 58, (70, 140, 220)), (110, 26, (70, 140, 220)))]], (40, 44, 60))
afis("Sessiz", (60, 90, 170), ["ŞŞŞT!", "DERLENİYOR"], "Etüt salonunda sessiz olalım", lambda d: [d.ellipse((34, 24, 134, 124), fill=(250, 210, 90)), d.ellipse((58, 56, 70, 70), fill=(60, 50, 40)), d.ellipse((98, 56, 110, 70), fill=(60, 50, 40)), d.line((66, 98, 102, 98), fill=(60, 50, 40), width=5), d.rounded_rectangle((78, 76, 90, 124), 6, fill=(240, 180, 130))])
afis("Bug", (90, 150, 70), ["HATA DEĞİL", "ÖZELLİK"], "Yazılım Kulübü, Z09", lambda d: [d.ellipse((54, 40, 114, 124), fill=(200, 50, 50)), d.line((84, 40, 84, 124), fill=(40, 30, 30), width=4), d.ellipse((66, 22, 102, 54), fill=(40, 30, 30)), [d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(40, 30, 30)) for x, y in ((69, 70), (99, 70), (69, 98), (99, 98))], [d.line((84 + s * 28, y, 84 + s * 52, y + (y - 80) // 3), fill=(40, 30, 30), width=4) for s in (-1, 1) for y in (60, 82, 104)]])

im, d = yeni("Pano", 480, 240, (190, 140, 90)); [d.point((rnd.randint(0, 479), rnd.randint(0, 239)), fill=(160, 112, 66)) for _ in range(5000)]
for x, y, w, h, c, t in ((14, 14, 92, 122, KREM, "Sınav Takvimi"), (120, 22, 120, 84, (255, 240, 170), "Staj Duyurusu"), (256, 12, 88, 118, (210, 230, 250), "Ders Programı"), (360, 24, 104, 80, (250, 214, 210), "Kayıp USB"), (24, 150, 110, 78, (214, 240, 210), "Ev arkadaşı aranıyor"), (150, 122, 92, 108, KREM, "Danışmanlık Saatleri"), (258, 146, 100, 76, (255, 240, 170), "Satılık hesap mak."), (372, 118, 92, 112, (235, 226, 250), "Kulüp Kayıtları")):
    d.rectangle((x + 3, y + 3, x + w + 3, y + h + 3), fill=(130, 90, 54)); d.rectangle((x, y, x + w, y + h), fill=c); d.text((x + w / 2, y + 16), t, font=sig(d, t, B, 13, w - 8), fill=LAC, anchor="mm"); [d.line((x + 8, y + 30 + i * 9, x + w - 8 - i * 13 % 30, y + 30 + i * 9), fill=(120, 124, 140)) for i in range(int((h - 36) // 9))]; d.ellipse((x + w / 2 - 4, y - 1, x + w / 2 + 4, y + 7), fill=(210, 50, 50))
im, d = yeni("Kitap", 480, 96, (60, 44, 34)); x = 2
while x < 474:
    w = rnd.randint(9, 20); h = rnd.randint(66, 92); c = rnd.choice([(150, 50, 46), (40, 74, 130), (44, 110, 80), (214, 170, 70), (92, 60, 120), (226, 222, 210), (50, 54, 66), (208, 104, 54)]); d.rectangle((x, 96 - h, x + w, 96), fill=c); d.rectangle((x + 2, 96 - h + 10, x + w - 2, 96 - h + 22), fill=tuple(min(255, int(v * 1.3 + 30)) for v in c)); d.line((x + w, 96 - h, x + w, 96), fill=(24, 18, 14)); x += w + 1
im, d = yeni("Otomat", 160, 280, (30, 60, 130)); d.rectangle((10, 12, 112, 210), fill=(24, 26, 34))
for r in range(5):
    for k in range(5): c = rnd.choice([(230, 70, 60), (240, 190, 60), (90, 180, 90), (80, 150, 230), (240, 130, 60), (220, 220, 230)]); d.rounded_rectangle((14 + k * 20, 18 + r * 39, 29 + k * 20, 48 + r * 39), 3, fill=c); d.rectangle((16 + k * 20, 28 + r * 39, 27 + k * 20, 35 + r * 39), fill=(250, 250, 250))
    d.line((12, 51 + r * 39, 110, 51 + r * 39), fill=(130, 136, 150), width=2)
d.rectangle((120, 30, 152, 56), fill=(20, 60, 50)); d.text((136, 43), "5 TL", font=ft(B, 12), fill=(120, 250, 170), anchor="mm"); [d.rectangle((122 + i % 3 * 10, 66 + i // 3 * 12, 129 + i % 3 * 10, 75 + i // 3 * 12), fill=(210, 214, 224)) for i in range(12)]; d.rectangle((16, 226, 106, 262), fill=(14, 16, 22)); d.text((62, 244), "BURADAN ALIN", font=ft(N, 10), fill=(150, 156, 170), anchor="mm")
im, d = yeni("Sunucu", 144, 288, (28, 30, 36))
for i in range(16): y = 6 + i * 17; d.rectangle((6, y, 138, y + 14), fill=(46, 49, 58)); [d.rectangle((10 + k * 13, y + 3, 19 + k * 13, y + 11), fill=(24, 26, 32)) for k in range(7)]; [d.rectangle((108 + k * 8, y + 5, 112 + k * 8, y + 9), fill=rnd.choice([(90, 250, 130), (90, 250, 130), (80, 170, 255), (255, 180, 60), (50, 60, 60)])) for k in range(3)]
im, d = yeni("Klavye", 144, 48, (38, 40, 46)); [d.rounded_rectangle((3 + k * 9.3 + r * 1.5, 3 + r * 8.6, 10.5 + k * 9.3 + r * 1.5, 9.6 + r * 8.6), 1, fill=(78, 82, 92)) for r in range(4) for k in range(14 if r < 1 else 13)]; d.rounded_rectangle((36, 38, 100, 45), 1, fill=(78, 82, 92))
im, d = yeni("KlavyeMac", 144, 48, (214, 216, 220)); [d.rounded_rectangle((3 + k * 10, 3 + r * 8.6, 11 + k * 10, 9.6 + r * 8.6), 1, fill=(250, 250, 252)) for r in range(4) for k in range(14)]; d.rounded_rectangle((36, 38, 100, 45), 1, fill=(250, 250, 252))
im, d = yeni("Saat", 96, 96, (250, 250, 248)); [d.line((48 + 38 * math.sin(a), 48 - 38 * math.cos(a), 48 + 43 * math.sin(a), 48 - 43 * math.cos(a)), fill=(30, 30, 40), width=3) for a in [i * math.pi / 6 for i in range(12)]]; d.line((48, 48, 48 - 20, 48 - 12), fill=(30, 30, 40), width=5); d.line((48, 48, 48 + 30, 48 - 16), fill=(30, 30, 40), width=3); d.ellipse((44, 44, 52, 52), fill=(200, 40, 40))
for ad, t in (("Cikis", "ÇIKIŞ"),): im, d = yeni("Cikis", 144, 48, (20, 140, 70)); d.text((84, 24), t, font=ft(B, 25), fill="white", anchor="mm"); d.polygon([(8, 24), (24, 10), (24, 38)], fill="white"); d.rectangle((24, 19, 36, 29), fill="white")
for k, t in enumerate(("ZEMİN KAT", "1. KAT", "2. KAT")): im, d = yeni(f"Kat{k}", 224, 72, LAC); d.rectangle((0, 66, 224, 72), fill=SARI); d.text((112, 32), t, font=ft(B, 36), fill="white", anchor="mm")
im, d = yeni("Baslik", 960, 112, LAC); d.rectangle((0, 104, 960, 112), fill=SARI); d.text((480, 34), "BİLGİSAYAR MÜHENDİSLİĞİ BÖLÜMÜ", font=ft(B, 42), fill="white", anchor="mm"); d.text((480, 78), "Bilgisayar  •  Yazılım  •  Yapay Zekâ Mühendisliği", font=ft(N, 25), fill=(220, 226, 242), anchor="mm")
im, d = yeni("Rehber", 480, 420, (250, 250, 248)); d.rectangle((0, 0, 480, 46), fill=LAC); d.rectangle((0, 46, 480, 50), fill=SARI); d.text((240, 23), "KAT REHBERİ", font=ft(B, 27), fill="white", anchor="mm"); gor = lambda o: o["tip"] not in ("wc", "depo", "sunucu", "fotokopi")
for k in range(3):
    x = 10 + k * 158; d.text((x, 58), ("Zemin", "1. Kat", "2. Kat")[k], font=ft(B, 20), fill=LAC); y = 88
    for o in F.ODA:
        if o["kat"] == k and gor(o): d.text((x, y), o["kod"], font=ft(B, 12), fill=(200, 120, 20)); d.text((x + 28, y), o["ad"], font=sig(d, o["ad"], N, 12, 124), fill=(40, 44, 60)); y += 19
im, d = yeni("Menu", 400, 176, (34, 40, 38)); d.rectangle((4, 4, 395, 171), outline=(150, 110, 70), width=5); d.text((200, 26), "KANTİN", font=ft(B, 27), fill=(250, 214, 120), anchor="mm")
for i, (a, b) in enumerate((("Çay", "10"), ("Türk kahvesi", "35"), ("Tost", "70"), ("Hellimli tost", "85"), ("Simit", "20"), ("Ayran", "25"), ("Limonata", "40"), ("Final duası", "bedava"))): x = 18 + i // 4 * 192; y = 54 + i % 4 * 28; d.text((x, y), a, font=ft(N, 18), fill=(240, 240, 232)); d.text((x + 176, y), b, font=ft(B, 17), fill=(250, 214, 120), anchor="ra")
for ad, c, t in (("Tuvalet", LAC, "WC"), ("Dikkat", (240, 190, 40), "YÜKSEK GERİLİM")): im, d = yeni(ad, 96, 96, c); d.text((48, 48), t if len(t) < 4 else "⚡", font=ft(B if len(t) < 4 else "seguisym.ttf", 44), fill="white" if len(t) < 4 else (30, 30, 30), anchor="mm")
im, d = yeni("Devre", 128, 80, (30, 110, 80)); [d.line([(x, rnd.randint(4, 76)), (x + 14, rnd.randint(4, 76)), (x + 30, rnd.randint(4, 76))], fill=(210, 190, 90)) for x in range(4, 100, 8)]; [d.rectangle((x, y, x + 20, y + 12), fill=(24, 24, 28)) for x, y in ((14, 14), (54, 44), (88, 18), (20, 54))]; [d.ellipse((x, y, x + 7, y + 7), fill=c) for x, y, c in ((60, 10, (250, 70, 60)), (72, 10, (250, 200, 60)), (100, 60, (80, 250, 120)))]
im, d = yeni("Tablo", 200, 136, (120, 180, 220)); d.rectangle((0, 80, 200, 136), fill=(60, 140, 190)); d.polygon([(0, 84), (40, 40), (84, 84)], fill=(120, 130, 150)); d.polygon([(50, 84), (110, 24), (180, 84)], fill=(96, 106, 130)); d.ellipse((150, 12, 176, 38), fill=(255, 230, 150)); d.rectangle((0, 112, 200, 136), fill=(220, 196, 140)); [d.line((10 + i * 30, 96 + i % 3 * 5, 30 + i * 30, 96 + i % 3 * 5), fill=(220, 236, 246), width=2) for i in range(6)]

G = 2048; T = Image.new("RGB", (G, G), (128, 128, 128)); R = {}; x = y = sat = 0; P = 4
for ad, im in sorted(O.items(), key=lambda t: (-t[1].height, -t[1].width)):
    w, h = im.size
    if x + w + 2 * P > G: x, y, sat = 0, y + sat, 0
    b = Image.new("RGB", (w + 2 * P, h + 2 * P)); b.paste(im.resize((w + 2 * P, h + 2 * P)), (0, 0)); b.paste(im, (P, P)); T.paste(b, (x, y)); assert y + h + 2 * P <= G, ad; i = .5
    R[ad] = [round(v, 6) for v in ((x + P + i) / G, 1 - (y + P + h - i) / G, (x + P + w - i) / G, 1 - (y + P + i) / G)]; x += w + 2 * P; sat = max(sat, h + 2 * P)
K = sys.argv[1]; T.save(os.path.join(K, "Fakulte.png"), optimize=True); json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "dilim.json"), "w"), indent=0); print("doku", len(O), "dilim, dolu satir", y + sat, "/", G)
