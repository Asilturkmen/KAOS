"""Prime Living'in ortak ölçüleri: dış cephe (../kampus/bolge_yurtlar.py) ve iç mekân (prime.py) aynı sayıları okur, pencere ile oda hep karşılıklı durur.
Bina ekseni: x uzun kenar (doğu +), y kuzey, metre; z = 0 yer. Batı blok "B", doğu blok "D".

Dayanak:
- Kat planı: Eslamnoor 2018, DAÜ yüksek lisans tezi, şekil 33 (oda sırası, mutfak, merdiven ve asansör yerleri, zeminde güneye uzanan geçit).
- Pencere sayıları: tez şekil 32 ve cephe fotoğrafları. Batı kanadın kuzeyi 6 pencere + merdiven camı + 5 pencere; doğu kanadın güneyi 11 pencere,
  içten beşincisi dar (tek kişilik oda), köşede panjurlu yangın merdiveni.
- Oda ölçüleri: yurdun resmî oda planı (tek, çift, 1+1).
- Tahmin: batı ve doğu blokların birbirinin aynası olduğu; dış ölçü OSM'den geldiği için modüller oda planından en çok %6 dar."""
KH, ZH, KAT, F0 = 3.05, 3.65, 9, .62                       # kat yüksekliği, zemin kat yüksekliği (dış), kat sayısı, iç döşeme kotu
DEN, BOY, EN, EN_DAR = .38, 2.0, 1.9, 1.5                  # pencere: dış kat tabanından denizlik, boy, genişlik, tek odanın dar penceresi
DEN0 = .98                                                 # zemin katta denizlik (yerden)
PEN_IC = dict(en=EN, z0=DEN - .02, z1=DEN + BOY - .02)     # aynı pencere, iç döşemeden
SON = 1.6                                                  # kanat ucunda köşeyi dönen panjurlu yangın merdiveninin payı
sira = lambda bas, adim, n: [round(bas + adim * (i + .5), 4) for i in range(n)]
KUZEY = dict(B=sira(-58.4, 42.7 / 12, 12), D=sira(24.0, 45.6 / 12, 12)); SERIT = dict(B=6, D=5)          # x; SERIT: merdiven camının modülü
GUNEY = dict(B=sira(-15.7, -(42.7 - SON) / 11, 11), D=sira(24.0, (45.6 - SON) / 11, 11)); TEK = 4        # iç köşeden uca doğru x; TEK: dar pencereli tek oda
BACAK_DIS = dict(B=sira(.3, -(18.2 - SON) / 4, 4), D=sira(.3, -(17.9 - SON) / 4, 4))                     # bacağın dış yüzü, y
BACAK_IC = dict(B=sira(6.25, -4.05, 6), D=sira(6.6, -4.02, 6))                                            # bacakların birbirine bakan yüzü, y (batıda kapılar koridor parçasının ek yerine gelmesin diye 35 cm kaydı)
ORTA = dict(B=[-8.15, -3.85, .45], D=[8.85, 12.85, 16.85])                                               # girişin iki yanındaki kütlelerin kuzey yüzü, x
YAN = 17.15                                                # uçtaki 1+1 dairenin yan duvardaki ikinci penceresi (y)
KOPRU = (1, 8)                                             # 8: fotoğrafta en üst kat. 1: hiçbir karede görünmüyor, önceki modelden kaldı
GECIT = (1.6, -13.9, 8.1, 6.8)                             # zemin katta iki bacağın arası: güney girişinden lobiye geçit
ISIKLIK = (3.0, -3.2, 6.7, 4.4)                            # geçidin üstündeki çatı ışıklığı
