# KAOS

Tek ortak harita, herkes kafasındakini ekliyor: araba, uzaylı, silah, ne olursa.

## Kurulum

1. Unity Hub'dan **6000.7.0f1** sürümünü kur (herkes aynı sürümü kullanmalı).
2. Bir kere `git lfs install` çalıştır, sonra repoyu klonla.
3. Projeyi aç, `Assets/KAOS/Map/KaosMap.unity` sahnesini aç, Play'e bas.

## Kontroller

| Tuş | Ne yapar |
|---|---|
| WASD | Koş |
| Ctrl (basılı) | Yavaş yürü |
| Shift | Kay. Havada basılı tutarsan inince kayarsın, kayarken zıplarsan hızın korunur |
| C (basılı) | Eğil |
| Space | Zıpla |
| Sol tık / Sağ tık | Ateş / Nişan (katana, balyoz ve el bombasında özel vuruş) |
| R, 1-9, tekerlek | Şarjör, silah değiştir |
| H | Silahını sırtına as, geri çek |
| E | Kullan |
| M | Büyük harita |
| F1 | Garaj: resimli listeden araç seç, önüne gelsin |
| B | Üçüncü şahıs görünümü |
| V (basılı) | Online'da konuş. Uzaklaştıkça ses kısılır |
| Tab (basılı) | Online'da skor |
| Esc | Menü: fare hassasiyeti, görüş açısı, görüntü kalitesi (kendi bilgisayarında saklanır). Oyun kasarsa görüntüyü **Hafif** yap |

Araçta (yanına gidip **E** ile çal, yine **E** ile in):

| Tuş | Ne yapar |
|---|---|
| W / S, A / D | Gaz, fren ve geri, direksiyon |
| Space | El freni (virajda kısa basıp gaza dön: drift) |
| C | Kamera |
| H | Korna |
| L | Farlar |
| F | Otobüsün kapıları |
| R | Aracı düzelt |

## Kendi özelliğini ekle

Harita sahnesine dokunmana gerek yok. Oyun başlayınca `Resources/KaosFeatures` klasörlerindeki bütün prefab'lar otomatik yüklenir.

1. `Assets/KAOS/Features/` altında kendi klasörünü aç, örneğin `Araba`.
2. Kodunu, modelini, materyalini, her şeyini oraya koy.
3. Başlangıç prefab'ını `Features/Araba/Resources/KaosFeatures/Araba.prefab` olarak kaydet.
4. Play'e bas, özelliğin haritada.

Çalışan örnek: `Features/_Ornek` (merkezin yakınında E ile zıplayan kırmızı küp). İstemezseniz klasörü silin.

## Çakışmamak için kurallar

- Sadece kendi `Features/<Adın>` klasöründe çalış.
- `KaosMap.unity`, `Core/`, `Packages/` ve `ProjectSettings/` ortaktır. Değiştirmeden önce gruba yaz.
- Kendi branch'inde çalış (`araba`, `uzayli`...), bitince `main`'e PR aç.
- `.meta` dosyalarını her zaman birlikte commit'le.
- Kodunu kendi namespace'ine koy (`namespace Kaos.Araba`), sınıf adları çakışmasın.

## Ortak kod (`Assets/KAOS/Core`)

| Ne | Ne işe yarar |
|---|---|
| `KaosPlayer.Local` | Oyuncu. Araca binince `ControlEnabled = false`, inince `Teleport(...)` ve `ControlEnabled = true` |
| `KaosPlayer.Local.Motor.AddVelocity(v)` | Oyuncuyu it: patlama, zıplama tahtası |
| `KaosPlayer.Local.Weapons.Add(silahPrefab)` | Oyuncuya silah ver |
| `WeaponPickup` | Yerden E ile alınan silah |
| `HitscanWeapon` / `Weapon` | Yeni silah: `Core/Weapons/Tufek.prefab`'ı kendi klasörüne kopyalayıp değerleri değiştir, ya da `Weapon`'dan miras alıp `Shoot` yaz |
| `KaosKarakter.prefab` | Animasyonlu karakter. Sahneye koyup hareket ettirince kendisi yürür, koşar |
| `IInteractable` | E ile kullanılan her şey. Objede collider olmalı |
| `Health` | Ortak can. `TakeDamage(miktar, kaynak)`, `Died` olayı. Silah uzaylıyı, uzaylı oyuncuyu bununla vurur |
| `KaosGame.RandomPoint(50f)` | Merkezden en fazla 50 m uzakta rastgele zemin noktası |

## Harita

2000 x 2000 m düz zemin, dört yanı sınır dağlarıyla çevrili. Merkez `(0, 0, 0)`, zemin `y = 0`.

Tam ortada **KAOS Kahve** var: espresso makinesi, değirmen, buhar çubuğu, kumda Türk kahvesi, latte art, pasta vitrini, radyo ve sipariş veren müşteriler. Tarifler tezgâhın arkasındaki tahtada yazıyor. Kahve içmek canını doldurur.

Kafenin çevresinde **Doğu Akdeniz Üniversitesi'nin kuzey kampüsü** var, gerçek ölçülerinde: mühendislik binaları, CL meydanı, kütüphane, rektörlük, fakülteler, yurtlar, stadyum, spor sahaları, yollar, otoparklar ve ağaçlar. Otoparklardaki araçlar, DAÜ otobüsleri dahil, sürülebilir.

Oyun **Bilgisayar / Yazılım Mühendisliği**'nin önünde başlıyor. İçine girilen yerler:

- **Bilgisayar Mühendisliği:** üç kat, 91 oda: ofisler, derslikler, laboratuvarlar, amfi, kantin. Oda numaraları bölümün kendi sayfalarından, odaların binadaki yeri ise tahmin.
- **Prime Living yurdu:** lobi, asansörler, koridorlar, odalar, cam köprüler.
- **Salamis Yolu'ndaki dükkânlar:** Q Bar, Barcode ve komşuları. Cadde kampüsün doğusunda, Crown Hotel'den çembere, oradan Okka'ya uzanıyor.

Kapılar **E** ile açılır, sandalyelere **E** ile oturulur. Öteki binaların yalnızca dışı var. Birkaç yer:

| Yer | Konum (x, z) |
|---|---|
| Stadyum | -73, 113 |
| Bilgisayar Mühendisliği | 248, 226 |
| CL meydanı | 540, -191 |
| Kütüphane | 552, -296 |
| Rektörlük | 293, -187 |
| Crown Hotel (Salamis Yolu) | 654, 23 |
| Çember | 776, -200 |
| Prime Living | -114, 762 |

### F1 arabası

Oyuna başlayınca tam önünde, DA VINCI'nin yanında duruyor; haritada yıldızla görünür.

- Araba alçak: "E" yazısının çıkması için yanına gidip biraz aşağı bak.
- **T** ile yanına çağırırsın. Patladıysa yenisi gelir, sığacak yer yoksa uyarı çıkar.
- Çağırmazsan patlayan araba kendiliğinden ilk yerine döner: uzaktaysan 15, yanındaysan 60 saniye sonra.
- Unity 6000.7.1f1 ile denendi, 6000.7.0f1 ile henüz denenmedi. Sorun görürsen Mert'e yaz.

### BMW 335i Cabrio (E93)

F1 arabasının yanında duran siyah BMW, gerçek bir arabadan modellendi: çalışan kadranlar ve aynalar, motor, bagaj, deri kabin. Kaputu ve bagajı `E` ile açılır. Sürerken `F` çelik tavanı açıp kapatır (50 km/s altında, 14 saniye). Aynalar zayıf bilgisayarda kapalı başlar, Ayarlar'dan açılır.

### Gece ve gündüz

Oyun sabah 10'da başlar. Gündüz 16, gece 8 dakika sürer. Hava kararınca sokak lambaları ve pencereler yanar. Online'da herkes aynı saattedir.

### Ekor Vista ve kumarhane

Ekor Vista'nın altındaki tünelden kumarhaneye inilir: yirmi bir, poker, rulet, çip dükkânı, VIP. Dışarıda Sivas kangalları kovalar. Arabadaysan arka tampona asılırlar: üçü birden asılınca araba geri geri çekilir, inip hepsini vurana kadar bırakmazlar.

Yakınlarda tek başına gezen iri **kara köpek** de var. Arabayı tek başına tutup havaya savurur: kaporta içine çöker ama arabanın canı azalmaz, patlamaz. Bir kez savurunca yuvasına döner ve bir dakika kimseye dokunmaz. Kendisi de zor ölür.

Sahnede sazcı söyler, dansöz oynar. Yedi şarkı sırayla çalar. Şarkılar hazır kayıt değildir; sözü, ezgisi ve sesi `ArtSource/sazci/sarkilar.py` ile üretilir.

### Ölüm, online sürüm ve 618

- Ölünce kimin öldürdüğü yazar; Space ile (ya da birkaç saniye sonra kendiliğinden) yeniden doğarsın.
- Online oynayacak herkes aynı sürümde olmalı: menüdeki "Oyun sürümü" yazısı tutmuyorsa odaya girilmez.
- Prime Living 6. kat A618'de biri bekliyor. Sesi `ArtSource/oda618/ses.py` ile üretilir.
- Kampüste müzik açmış BMW'ler gezer; E ile çalınabilirler.

### Silahlar ve insanlar

| Silah | Sol tık | Sağ tık |
|---|---|---|
| Keskin Nişancı | Tek atış, sonra sürgü çekilir | Dürbün |
| Çifte | İki atış; havadayken seni geri iter | Nişan |
| Katana | Üç vuruşluk seri | İleri atılıp saplama |
| Balyoz | Ağır vuruş, arabayı ezer ve iter | Yere vurma: çevredeki her şeyi savurur |
| El Bombası | Uzağa at | Basılıyken sol tık: yakına yuvarla |

NPC'ler (kafe müşterileri, BMW sürücüleri, kumarhane) 15 gerçekçi insandan seçilir: `Features/Insanlar`.

### Menü

Oyun ana menüyle açılır; Esc duraklatma menüsüdür (Online, Ayarlar, Kontroller). Oyun dünyası menüdeyken de akar.

### Boş alanlar

Geniş boş çimler kuzeydoğuda (x > 450, z > 300), batıda (x < -430) ve güneybatıda (x < 100, z < -450).

Yol ve bina yerleri: © [OpenStreetMap katkıcıları](https://www.openstreetmap.org/copyright), ODbL. Kampüsü yeniden üretmek için: [ArtSource/kampus/BENIOKU.md](ArtSource/kampus/BENIOKU.md).

F1 arabasının üstündeki logolar (Red Bull, Oracle, Ford, Mobil 1 ve diğerleri) sahiplerinin markasıdır, serbest lisanslı değildir: [KAYNAK.txt](Assets/KAOS/Features/F1/KAYNAK.txt).

Gerçekçi insanlar [Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox) (MIT), silah taramaları [Poly Haven](https://polyhaven.com) (CC0): [insanlar](Assets/KAOS/Features/Insanlar/KAYNAK.txt), [silahlar](Assets/KAOS/Features/Silahlar/KAYNAK.txt).

Kampüste gezen BMW'lerin adı, ön ızgarası ve amblemi BMW AG'nin markasıdır, serbest lisanslı değildir. İçlerinden gelen müzik özgündür (`ArtSource/bmw/muzik.py`).

Agent'lar için teknik ipuçları: [docs/AGENT_NOTLARI.md](docs/AGENT_NOTLARI.md)
