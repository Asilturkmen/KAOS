# Kampüs nasıl üretiliyor

DAÜ kuzey kampüsünün tamamı koddan çıkar: hiçbir şey elle modellenmedi. Bir binayı değiştirmek için ilgili `bolge_*.py` dosyasını düzenle, FBX'i yeniden üret, Unity'de **KAOS > Kampüsü Kur**'a bas.

Koordinat: metre, x doğu, y kuzey. Oyundaki yer: `Unity X = x + 303`, `Unity Z = y + 120`. Açılar saat yönünün tersine; Unity'de `yaw = -açı`.

| Dosya | Ne yapar |
|---|---|
| `kampus_kit.py`, `kampus_renk.py` | Bina kiti (kütle, cephe, pencere, çatı, saçak, tabela, balkon) ve ortak renkler |
| `kampus_uret.py` | Bina üretici: önizleme (`--bak x.png --goz x,y,hx,hy`), plan kontrolü (`--plan`), FBX (`--fbx`) |
| `bolge_muhendislik/meydan/orta/guney/yurtlar.py` | Binalar, her biri `@bina("KOD")` |
| `bolge_acik.py`, `bolge_esya.py` | CL Meydanı, amfi, yol tabelaları / bank, lamba, araba, durak gibi tekrar eden eşyalar |
| `kampus_zemin.py` + `kampus_zemin_fbx.py` | Yol, kaldırım, saha, çizgi, bordür ve bütün ağaç/eşya yerleşimi |
| `kampus_peyzaj.py` | Zemin karışımı (çim, kuru ot, toprak), ağaç ve çalıların türü ve yeri, elle dikilen köşeler. Bölge listeleri dosyanın başında |
| `kampus_peyzaj_ilk.npz` | `kampus_zemin.py`'nin ilk çıktısı. Peyzaj hep buradan başlar, o yüzden kaç kez çalışsa aynı sonucu verir |
| `kampus_zemin_ek.py` | Kaldırım ortasına sonradan konan çim yatakları ve patikalar (`Zemin_Ek.fbx`). Peyzaj da aynı listeyi okur |
| `kampus_yaprak.py`, `kampus_peyzaj_doku.py` | Yaprak dokusu (gerçek 3B yapraktan Blender'da pişirilir) / çim, toprak, bordür, kabuk dokuları |
| `kampus_agac.py`, `kampus_dokular.py`, `kampus_zemin_doku.py`, `kampus_harita_resmi.py` | Ağaçlar ve dokular |
| `kampus_osm.json`, `kampus_binalar.json` | Harita verisi, © OpenStreetMap contributors, ODbL 1.0 |

Pencere çerçevelerinin çizgileri `kampus_renk.CERCEVE` tablosundadır; doku (`Pencere.png`, alfa 0 = cam) ve 3B çıtalar aynı tablodan çıkar. `kampus_kit.SONRA[KOD]` bina bittikten sonra çağrılır; CMPE'nin içi böyle açılır (`../icler/cmpe_kabuk.py`, plan `../icler/cmpe_plan.py`).

Her yapı üç mesh olarak çıkar: `KOD` (yakın), `KOD_L1` (uzak, sade), `KOD_C` (çarpışma).

    blender -b --factory-startup -P kampus_uret.py -- bolge_meydan.py --fbx <mutlak yol>/Assets/KAOS/Features/Kampus/Models/Bina_Meydan.fbx

| `cevre_yol.py`, `kampus_cevre.py`, `bolge_cevre.py` | Kampüsün dışı: dağlara kadar toprak ve tarla, dışarı süren yollar, tünel ağızları (`Zemin_Cevre.fbx`, `Bina_Cevre.fbx`, `Cevre_Kontrol.png`, `OtCevre.bytes`) |
| `kampus_aktar.py` | Yol ya da kaldırım değişince yeni alanları peyzaja ve Salamis Yolu'na işler |

Yol ya da kaldırımı değiştirmek için sıra (`Z` geçici klasör, `örtü.npz` repoda yok, Asil'de):

    python kampus_zemin.py örtü.npz Z Z/Textures --zemin
    python kampus_aktar.py Z/sekil.pkl
    blender -b --factory-startup -P kampus_zemin_fbx.py -- Z/zemin.npz F/Kampus/Models/Zemin.fbx     # ardından kampus_zemin_kes.py
    python kampus_peyzaj.py F
    python ../salamis/salamis_zemin.py G F/SalamisYolu/Data     # ve FBX'i (salamis/BENIOKU.md)
    python ../salamis/salamis_yama.py G F
    python kampus_cevre.py Z/sekil.pkl G/sekil.pkl Z/cevre.npz F --bitki
    blender -b --factory-startup -P kampus_zemin_fbx.py -- Z/cevre.npz F/Kampus/Models/Zemin_Cevre.fbx
    python ../minimap/harita.py Z/sekil.pkl Z/harita Z/cevre.pkl     # Harita.png'yi Minimap/Textures'a kopyala, sonra salamis_yama.py --harita

`kampus_peyzaj.py` her çalıştığında dışarıdaki bitkiler silinir: ardından `salamis_yama.py` ve `kampus_cevre.py ... --bitki` de bir kez çalışmalı.

`--bitki` yola denk gelen ağaç, lamba, parmaklık gibi şeyleri de söker ve listesini yazar. "KAOS/Kampüsü Kur"u Play kapalıyken çalıştır: Play açıkken Unity yeni dosyayı içeri almaz, eski yerleşim kalır.

Peyzajı değiştirmek için sıra (`F` = `Assets/KAOS/Features`, `G` geçici klasör, yollar mutlak):

    python kampus_zemin_ek.py G/zemin_ek.npz                                   # yalnızca yatak ya da patika değiştiyse
    blender -b --factory-startup -P kampus_zemin_fbx.py -- G/zemin_ek.npz F/Kampus/Models/Zemin_Ek.fbx
    python kampus_peyzaj.py F
    python ../salamis/salamis_yama.py G F                                      # G: salamis_zemin.py'nin çıktı klasörü

Sonra Unity'de **KAOS > Kampüsü Kur**, ardından **KAOS > Salamis Yolu'nu Kur**. `kampus_zemin.py` yeniden çalışırsa bitki yerleşimini ve `Zemin_Kontrol.png`'yi eskisiyle ezer, peşinden `kampus_peyzaj.py` gerekir.

Yakındaki çim telleri (`CimCizer`) `Data/Ot.bytes` haritasından çizilir: "Hafif" ayarda 7 m, normalde 17 m çevrede.

`kampus_peyzaj.py` `scipy contourpy pillow shapely`, `kampus_zemin.py` `numpy scipy shapely pillow` gerekir.

## Arazi ve yükseklikler · 26 Aralık 2026

Oyun stadyumu, merkezdeki kafeyi ve dış sınırı sıfır kotunda tutar. Kuzey kampüsünde doğu ve güneydoğu yönündeki yükseliş [DeltaDTM](https://doi.org/10.4121/21997565) yüzeyinden gelir. [Kaynaklar ve lisanslar](KAYNAK.txt) veri kesitini ve model referanslarını belirtir.

### Oyunda hangi değerler kullanılıyor?

Aşağıdaki iki sütun da stadyuma göre metre cinsindendir. Soldaki fark, her bölge için 3 × 3 kaynak hücrenin ortancasından stadyumun 2,47 m değerini çıkarır. Sağdaki değer, Unity'de yapı tabanının ya da belirtilen döşemenin kotudur. İki ondalık, oyun verisini karşılaştırmak içindir. Tek bir hücre yaklaşık 25 × 31 m alan kaplar.

| Yer | Arazi verisi | Oyun |
|---|---:|---:|
| Stadyum | 0,00 | 0,00 |
| Prime Living | 2,40 | 2,38 |
| Bilgisayar Mühendisliği | 3,29 | 3,28 |
| Elektrik ve Elektronik Mühendisliği | 2,82 | 2,82 |
| Öğrenci İşleri | 5,10 | 5,09 |
| Merkezi Derslikler | 7,96 | 7,94 |
| CL Meydanı, platform üstü | 8,57 | 8,57 |
| Özay Oral Kütüphanesi | 9,60 | 9,58 |
| Koopbank | 5,40 | 5,28 |

CL Meydanı'nın tabanı 8,12 m'dedir. Modeldeki 45 cm platformla birlikte 8,57 m'ye ulaşır. `KampusKotu.Yukseklik` arazi yüzeyini verir. Basamak, platform veya çatı üzerindeki noktalar için çarpışma yüzeyini sorgula.

### Yeniden üretme

1. Bina tabanı veya yerleşim değiştiyse önce ilgili Blender betiğini çalıştır. Değişen bölgenin kurulumunu yukarıdaki sıraya göre tamamla. Zemin FBX'leri yatay üretilir.
2. Unity'de Play kapalıyken **KAOS > Arazi kotlarını yenile** komutunu çalıştır. Komut `kampus_deltadtm.csv` ile kampüs ve Salamis prefab'larını okuyup `Resources/KampusKotlari.bytes` dosyasını yazar. Normal bir açılışta bu işlemi tekrarlamak gerekmez.
3. Aynı komut kampüsün `Zemin`, `Zemin_Ek`, `Zemin_Cevre` ve Salamis'in `Zemin` modellerini yeniden içeri alır. Dört FBX'in .meta dosyasında `userData: KAOS/KampusKotu` kalmalı. İçe aktarım sonunda Ekor'un merdiven boşluğu için kesilen zemin de yenilenir.
4. Play'de meydan merdivenini, Ekor geçidini, otoparkları ve hem yakın hem uzak bina modellerini kontrol et. Yeni yapı kimlikleriyle değişen hedefler varsa `KampusKotUret.Ornekle` içindeki kontrol noktalarını güncelle.

`KampusKotUret` 2024'te yayımlanmış yüzeyi yerel metre koordinatlarına aktarır, eksi farkları sıfırlar ve 5 m aralıklı oyun ızgarasına örnekler. Bina ve çarpışma ağının alt kenarları, spor sahaları ve geçişler düz kalır. Komşu hücreler arası fark yumuşatılır. Tek eksende hedef sınır %11'dir. Çapraz bir yolun boyuna eğimi daha yüksek olabilir. Izgara 289 × 361 düğümden oluşur. Güneybatıdan başlayarak önce X artar, ardından Z artar. Değerler santimetre cinsinden önce düşük baytı yazılan 16 bit işaretsiz sayılardır.

`KampusZeminIceriAl` yüzeyi aynı üçgenlere böler. `KampusTaban` oyun başlarken sürüş ve yürüme yüzeyini kurar. `KampusCizer` bina köklerini, Salamis içlerini ve toplu çizilen bitki ve eşyaları konumlandırır. Bu öğeleri bir kez daha yükseltme.

### Binalardaki değişikliklerin dayanağı

- **Merkezi Derslikler ve CL Meydanı** — [DAÜ'nün Aralık 2026 fotoğrafları](https://www.emu.edu.tr/tr/haberler/dau-halkla-iliskiler-ve-reklamcilik-bolumu-ogrencilerinden-sosyal-sorumluluk-projeleri/1206/pid/5765) kafeteryanın cephesini, saçakları, tabelaları ve oturma alanını gösteriyor. Küçük parçaların ölçüleri görsel tahmin. Meydan heykelinin yatay ve çapraz parçaları da kaideye taşındı.
- **Mimarlık** — [Demirtaş'ın çalışmasındaki kesit](https://i-rep.emu.edu.tr/items/fb2391ae-16fa-4d15-8396-c4e29c10554a) ofis bloğundaki 3,06 m kat aralığı ve 11,88 m üst kot için kullanıldı. Pencere sıraları ve merdiven holleri buna göre düzenlendi.
- **Özay Oral Kütüphanesi** — [2020 çalışmasının 3.3 bölümü ve kesitleri](https://doi.org/10.3390/su12062253) üç eğrisel ışıklığın ve okuma salonunun referansı. Çatıdaki tesisatın ayrıntıları stilize edildi.

Aralık 2026'da kontrol edilen 107 taban kaydının OSM geometrisi önceki çizimlerle uyumluydu. Bu karşılaştırma bir binanın güncel cephesini, kat sayısını veya kullanımını kanıtlamaz. Ölçüsü ya da yeni konumu doğrulanamayan yapılarda önceki modeli koruduk. Arazi, 2026 tarihli bir kampüs lazer taramasının hassasiyetini sağlamaz.

### Dış geçitler ve Bilgisayar Mühendisliği

[2022 kampüs yürüyüşünde](https://www.youtube.com/watch?v=3_J4-2VQBiM&t=1228s) Sağlık Merkezi karşısında caddeyle alt avlu arasında taş merdiven görülüyor. Aynı kaydın [20:55–20:59 bölümünde](https://www.youtube.com/watch?v=3_J4-2VQBiM&t=1255s) beyaz saksı ve girişteki üç kısa rıht seçiliyor. [2023 cephe fotoğrafı](https://pr.emu.edu.tr/Documents/Bulletin/2023/5/12may2023.pdf#page=10) ve [2024 kapı önü](https://pr.emu.edu.tr/Documents/DAUdeGecenHafta/2024/12/20_Aralik_2024.pdf#page=6) aynı yapıyı gösteriyor. Google Street View veya 2026 tarihli saha ölçümü kullanılmadı.

| Bağlantı | Oyun geometrisi | Veri sınırı |
| --- | --- | --- |
| CMPE, cadde → avlu | 7 rıht, 1,12 m iniş. Yanında üç oturma kademesi. | İniş ve yön görüntüde, sayı ve yükseklik yaklaşık. Cadde eğimi sürüşe uyarlandı. |
| CMPE, avlu → kapı | İki tarafta üç kısa rıht, giriş döşemesi bina tabanından 32 cm yukarıda. | Eski eşik ve hareketli kapı kotu korundu. |
| Mimarlık | İki ayrı 1,12 m iniş, amfide oturma kademelerinden bağımsız orta yol. | İki hat OSM'de. Yükseklikler yaklaşık. |
| Kütüphane | Güneybatı yan yolunda 1,28 m kot farkı. | Yaya hattı OSM'de. Merkez merdivenden ayrı. |
| Batı bağlantısı | 3 m genişlikte yedi rıht ve yaklaşım yolu. | Genişlik, sayı ve yön OSM'den, 1,05 m kot farkı tahmini. |
| Kuzey–Güney üst geçidi | 15 + 15 m açıklık, 2,40 m genişliğinde tabliye, iki tarafta ikişer kol. | DAÜ tezinin 3.3 numaralı çizimi, KENT-AG ve OSM. 6 m oyun yüksekliği, rıht sayısı ve sahanlık dönüşleri mevcut yola uyarlandı. |

#### Yeniden üretim

1. Kaynak tablo `Assets/KAOS/Features/Kampus/Resources/YayaGecitleri.csv`. XZ dünya metresi. Başlangıç alt uç, bitiş üst uç. Rıht sayısı ile derinlik çarpımı kol uzunluğunu verir. Sıfır basamak, üst geçidin zemine oturduğu düz bölgedir. Oyun içinde yalnız yakın hücreler 5 metreden 50 santimetreye bölünür.
2. `ArtSource/kampus` içinden Blender ile `blender -b --factory-startup --python-exit-code 1 -P kampus_uret.py -- bolge_gecit.py --fbx <mutlak_yol>/Assets/KAOS/Features/Kampus/Models/Yaya/Gecitler.fbx` çalıştır. FBX meta dosyasındaki `KAOS/YayaGecitleri` işaretini koru. Yalnız BATI_YOLU arazi boyunca bükülür. Diğer parçalar iki mutlak kotu doğrudan bağlar. Bina_Muhendislik ve Acik modelleri sırasıyla bolge_muhendislik.py ve bolge_acik.py kaynaklarından gelir.
3. Peyzaj yenilendiğinde depo kökünden `python -B ArtSource/kampus/yaya_ac.py --yaz` çalıştır. İşlem aynı veriyle tekrarlandığında ek taşıma yapmaz. Kampüs ve çevre çim maskeleri ayrı sınırlara sahiptir.
4. Unity'de **KAOS → Arazi kotlarını yenile**, ardından **KAOS → Dış geçitleri kur**. Yalnız CSV'yi yenilemek önceki asfalt ağını önbellekte bırakabilir. Yeni prefab, KaosFeatures altından yüklenir. Bina gibi bir kez daha yükseltme.
5. Oyunda üst kotta (280, 262) dur, (271, 254) yönünde in, taş oturağın yanından (262, 245) üzerinden çiçekliğe yürü. İki yandan (255, 231) kapısına ulaşılabilmeli. Ana yolda asfalt, kaldırım, zemin ve basamak kenarlarında kopma olmamalı. F1, E93 ve DaVinci'nin yerleri Sağlık Merkezi otoparkına taşındı. Çevrimiçi yedek park yerleri korundu.
