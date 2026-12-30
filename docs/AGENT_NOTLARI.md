# Agent notları

Bu projede çalışırken öğrenilen, koddan hemen anlaşılmayan şeyler. Kısa tut, işe yarayanı ekle.

## Kopyalanacak örnekler

| İstediğin | Bak |
|---|---|
| En basit özellik | `Features/_Ornek` |
| Bina, istasyon, eşya taşıma, oturma, NPC, kendi kamerası | `Features/Kafe` |
| Çok sayıda ağaç/eşya, uzak model, büyük alan | `Features/Kampus` |
| Sürülen araç, yay ve lastik fiziği, araç kamerası | `Features/Araclar` |
| Gezilen bina içi, kapı, asansör, oda oda çizim, önceden hesaplanmış ışık | `Features/BinaIci` |
| Mermili silah | `Core/Weapons/Tufek.prefab` |
| Kodla model | `ArtSource/parca.py` (kit) + `ArtSource/kaos_kafe.py` (kullanımı) |

## Model üretmek (Blender)

- `ArtSource/parca.py` kutu, boru, torna, yazı, levha gibi parçaları Unity ölçüsünde (metre, y yukarı) yapar. Koca kafe 10 saniyede çıkar. Çalıştırma: `blender -b --factory-startup -P ArtSource/<dosya>.py -- <çıktı.fbx>`
- `nokta("Ad", x, y, z)` ile işaretlenen yerler `noktalar.txt` dosyasına yazılır. Unity tarafında ışık, koltuk, istasyon gibi şeyleri oradan yerleştir, elle koordinat yazma.
- `kati=True` ve `engel(...)` tek bir "Carpisma" mesh'i üretir. Unity'de ona `MeshCollider` ver, görsel mesh'lere collider koyma.
- Yuvarlak, organik şekiller için `ArtSource/yontu.py` (karakter bununla yapıldı).
- FBX'ten gelen malzemeleri kullanma. Aynı isimde `.mat` oluşturup ModelImporter'da remap et.
- `Karakter.fbx` için "Bake Axis Conversion" kapalı kalmalı, yoksa iskelet ters döner.
- Blender yazılarında `curve.offset` verme, "A"nın orta çizgisini siler. Kalın yazıda `recalc_face_normals` da "K" gibi harfleri ters çevirebiliyor, yüzleri kendin çevir (`parca.yazi`).
- Uzak modeli (LOD) elle yazıyorsan taşıyıcı ince parçaları da koy, yoksa lamba başı havada kalır.

## Kampüs (DAÜ kuzey kampüsü)

- Kampüs metrelerini Unity'ye `X = x + 303`, `Z = y + 120` ile çevir (x doğu, y kuzey). XZ konumları CL Meydanı (540, -191), Bilgisayar Mühendisliği (248, 226), kütüphane (552, -296), stadyum (-73, 113), kafe (0, 0).
- Sabit XZ noktasında arazi yüksekliğini `Kaos.Kampus.KampusKotu.Yukseklik(x, z)` ile al. `KaosGame.RandomPoint` ve doğma noktaları kotu zaten içerir. Platform, kat ve merdivende gerçek çarpışma yüzeyini kullan.
- `KampusCizer` yakın ve uzak modeli çarpışmayla birlikte taşır. `KaosGame`, Ekor yüklendikten sonra ve ilk park ışınlarından önce `KampusTaban.Kur()` çağırır. Bina tabanı veya zemin değişince ilgili kurulumun ardından Play kapalıyken **KAOS > Arazi kotlarını yenile** komutunu çalıştır.
- Kuzeydoğu (X > 450, Z > 300), batı (X < -430) ve güneybatı (X < 100, Z < -450) seyrek ağaçlı ve binasız alanlardır. Yer seçerken eğimi de kontrol et. Dünya kenarına giden yolların ucunda tünel ağzı durur (`ArtSource/kampus/cevre_yol.py`).
- İçi gezilen binalar: Bilgisayar Mühendisliği ve Prime Living (`Features/BinaIci`). Ötekilerin yalnızca dışı var, çarpışmalı. Üstlerine, çatılarına obje koyabilirsin; `Physics.Raycast` ile yüksekliği bul.
- Yollar asfalt, kenarlarında 11-14 cm kaldırım var. Araba yapan: tekerlek yarıçapını buna göre seç.
- Prefab'ı elle düzenleme. Üretim adımları: `ArtSource/kampus/BENIOKU.md`, sonra Unity'de **KAOS > Kampüsü Kur**.
- Ağaç ve eşyalar GameObject değil, `KampusCizer` toplu çiziyor. Çarpışmaları `Kampus/Bitki ve Esya/Carpismalar` altında oyun başlayınca kurulur.

- Camların arkasındaki odalar geometri değil: `KampusCam.shader` duvarı, lambayı, perdeyi bakış açısından hesaplar. Pencereyi `kampus_kit._pencere` ile koyarsan çerçevesi ve odası kendiliğinden gelir.
- `saksi()` ve `tas_saksi()` ile yapılan çiçekliklere bitkiyi `kampus_zemin.py` diker: önce `--iz` ile `kampus_iz.json`'u yenile.

## Salamis Yolu

- Kampüsün doğusundaki caddede XZ konumları Crown Hotel (654, 23), çember (776, -200) ve Okka (893, -409). `ArtSource/salamis/BENIOKU.md` adımlarının ardından **KAOS > Salamis Yolu'nu Kur** komutunu çalıştır.
- Kampüs zemini veya harita dokusu yeniden üretilirse ardından `salamis_yama.py` çalıştırılır, yoksa binaların içinden ağaç çıkar.
- Dükkânların içi gerçek geometridir, ışığı köşe rengine pişmiştir (`Kaos/SalamisIc`): sahneye ışık eklemeden aydınlık görünür. Oda eklemek için `salamis_odalar.py`.

## Kampüs peyzajı

- Çim, toprak, ağaç türü ve yeri `ArtSource/kampus/kampus_peyzaj.py`'den çıkar; sahnede ya da `Yerlesim.bytes`'ta elle değiştirilen bitki bir sonraki üretimde silinir. Sıra `ArtSource/kampus/BENIOKU.md`'de.
- Yakındaki çim telleri `CimCizer` ile yalnızca kameranın çevresinde çizilir. Yeni bir kamera eklersen `Camera.main` olmalı, yoksa ot ve ağaç o kamerada görünmez.
- Tek satıra yazılmış shader bloğunda `//` satırın geri kalanını da susturur, `/* */` kullan.
- Oyun açıkken betik derlenirse karakter kodu sürekli `NullReferenceException` yazar. Hata değil, oyunu durdurup yeniden başlat.

## Bina içleri (Prime Living, Bilgisayar Mühendisliği)

- Üretim: `ArtSource/icler/BENIOKU.md`, sonra Unity'de **KAOS > Bina İçlerini Kur**. Prefab'ı elle düzenleme, bir sonraki kurulumda silinir.
- `Kaos.BinaIci.Bina` neyin çizileceğine karar verir: koridor yalnızca binadayken, oda yalnızca kapısı aralıkken veya içindeyken. Uzaktayken maliyeti sıfıra yakındır.
- Prime Living'de tek kat vardır, oyuncunun katına taşınır. Bir kata kalıcı obje koyacaksan `Bina.Kat`'a bakıp kendin aç kapa. Fakültede üç kat da yerinde durur.
- Fakültede kapı levhalarındaki numaralar bölümün kendi sayfalarından, odaların binadaki yeri tahmindir (`cmpe_plan.py` başındaki not).

## Fakülte (Asil'in ilk iç mekânı, şu an yüklenmiyor)

- Başlangıç prefab'ı `Features/Fakulte/Prefabs/Fakulte.prefab` içinde bekliyor: `Resources/KaosFeatures/` altına geri taşınırsa yüklenir ama yeni iç mekânla üst üste biner. Oturan öğrenciler ve kullanılabilir bilgisayar kodu burada.
- `Kaos/IcCam` ve `Kaos/IcYazi` gölgelendiricilerini `SalamisYolu` ile `BinaIci` de kullanıyor, klasörü silmeden önce taşı.

- Betikler `ArtSource/fakulte`. Sıra: `koridor.py`, `doku.py`, `mobilya.py`, kampüsün `bolge_muhendislik.py`'si (`pencere.json`'u yazar), `ic.py`; sonra Unity'de **KAOS > Fakülteyi Kur**. Oda eklemek için `plan.py`.
- İç mekân yalnızca bina 38 m içindeyken, oda yalnızca kapısı aralıkken veya içindeyken çizilir. Odanın eşyaları ilk girişte tek mesh'te birleşir.
- Çok parçalı düz yüzey "graybox" görünür. İşe yarayan çözümler: 3B pencere çerçevesi, subasman ve harpuşta, derz çizgisi, kalıplanmış sandalye (`mobilya.kabuk`), rafta kutu yerine gerçek kitap ve koli.

## Araçlar

- Modeller `ArtSource/arac` içinde. `aktar.py` ile FBX'i yenilersen malzeme sırası değişebilir: ardından mutlaka **KAOS > Araçları Kur** çalıştır, yoksa cam ile gövde rengi karışır.
- Sürüş ArabaSumo'dan uyarlandı (`AracFizik`). `ortakSurus` açık araçlar aynı ayarı kullanır, kuvvetler ağırlıkla ölçeklenir; otobüs, DA VINCI ve F1 kendi sayılarıyla gider. Sayıları değiştirirsen ölç, Sedan'ın değerleri: 0-100 4,4 sn, son hız 185 km/s, 54 km/s virajda 1,25 g ve 8 derece yatma, 0,25 sn el freni ile 40 derece drift.
- El freni aniden çekilince arkayı savuran itki `SavurmaGucu` ve `SavurmaHizi`. Basılı tutunca araç kendi etrafında döner, bilerek böyle.
- Hasar `AracHasar` (ezik, cam, kopan parça, teker), enkaz `Enkaz`. Eşikler `Direncler` tablosunda. Kopan parça için FBX'te `<Model>_<Ad>` mesh'i ve `.txt`'de `Parca_<Ad>` pivotu gerekir, şimdilik yalnızca Sedan ve Spor'da var. Diğerlerinde ezilme, cam, sürücü kapısı ve teker çalışır.
- Araç kamerasını betikle çekerken `Camera.Render()` bir önceki karenin yerini gösterir. `targetTexture` verip iki kare bekle. Unity penceresi odakta değilken oyun menüyü açar ve tuşlar kesilir, testte aracı `Arac.Sur(...)` ile sür.
- Aracı dışarıdan çekmek için `AracFizik.CekilmeHizi` ve `CekilmeGucu` (köpekler böyle yapar, `KopekTamponu`). Çekilirken fren ve el freni tutmaz. Kuvveti yalnızca aracın fiziği kimdeyse (`Govde.isKinematic` kapalı) o verir.
- Aracı havaya atmak için `Arac.Firlat(hız, dönme, kazasızSüre)`: süre boyunca kaza canını azaltmaz. Yalnızca ezik istersen `AracHasar.Vur(...)`, cana dokunmaz (kara köpek ikisini birlikte kullanır).
- Motor sesi `MotorKatmanlari` asset'inden gelir: aynı motorun farklı devir kayıtları birlikte çalar, `AracSes` düzeylerini karıştırır. Kayıtlar `ArtSource/arac/motor_kayit.py` ile kesilir, sonra **KAOS > Araç Seslerini Kur**. Kaynaklar `Araclar/KAYNAK.txt` içinde.
- Sesi Play'de `AudioListener.GetOutputData` ile ölç. Editörün sesi kısıksa (Mute Audio) sonuç -170 dB çıkar.
- Park yerleri `ArtSource/arac/park.py`'den gelir, `KampusCizer` araç çizmez.

### BMW 335i (E93) ve garaj

- Model `ArtSource/e93/` içinde: `doku.py` (sistem Python'u, yazı ve renk atlası) sonra `blender -b --factory-startup -P ArtSource/e93/e93.py` (FBX), en son Unity menüsünden "KAOS/E93 Kur". Üçünü oyun kapalıyken ve bu sırayla çalıştır: malzeme sırası her aktarımda değişebilir, prefab yenilenmezse kapı yanlış renkte çıkar.
- Kendi malzemesi olan araç için `AracKur.Ozellik.malzeme` ve `TekKur(ad, klasor)`. Özel araçtan (F1, E93, F-16) her oyuncuya bir tane düşer: `Garaj/KisiselAraclar.cs` kopyaları park yerine koyar, `OzelAraclar.Sabit` sözlüğüne numarasıyla yazar (ilk araç -1, -2, -3; yedekler -2011'den aşağı) ve garaj hangisinin geleceğini `Sec()` ile bulur.
- Tavanın yolu `E93Tavan.Yol` içindeki pozlardır; parça merkezleri `e93.py` içindeki `piv` ile aynı olmalı. Tavan açıkken uzak model yerine yakın model çizilir.
- Sürücü görüşündeki eller `Kollar/SurusKollari.cs`: tutuş E93'ün çemberine göre hesaplanır, bütün araçlarda kullanılır (otobüs ve F1 hariç).
- Garajdan çağrılan sıradan araç yeni bir obje değil, haritadaki uzak bir park yerinin aracıdır (`AracDunya.Cagir`). Bu yüzden online'da kendi numarasıyla eşitlenir. Sahiplik için özel mesaj 151, E93 kapak ve tavanı için 150 kullanılır.
- `AracHasar.Vur` yeri ve yönü aracın kendi ekseninde, şiddeti 0-1 ister. Dünya koordinatı verirsen araç paramparça olur.

### F-16
- Model, doku ve ses: `ArtSource/f16/{f16,doku,sesler}.py`. Prefab: menüden "KAOS/F16 Kur", ardından "KAOS/Garaj Kur". İkisini de Play kapalıyken çalıştır; Play'de çalışırsa kod yeniden yüklenir ve oyun bozulur.
- Yerde ortak araç fiziği sürer, havada `F16Ucus` hızı ve dönüşü kendisi verir. Kumanda War Thunder'daki fareyle nişan gibidir: `Nisan` dairenin yönü, `Bakis` onu gecikmeyle izleyen kamera, uçak burnunu `Nisan`'a kendisi getirir.
- `Arac.OzelSurus`: kendi göstergesi ve kamerası olan araç. `Arac.CikisKapali`: E ile inilmez.
- Atlayan oyuncu uçağın üstüne ışınlanır ve birkaç saniye uçakla çarpışmaz; yoksa arkadan gelen uçak oyuncuyu öldürür.
- Uzaktaki park araçlarının çarpışması yoktur, yalnızca çizimdir. Uzaktan vuran silah önce `AracDunya.ParktakiniYap(yer, yarıçap)` çağırmalı.
- `CombatFx.Tracer` izi yaya için incedir, uzak kameradan görünmez; uçakta `F16Dunya.Izler` kullanılır.
- Ağ paketi ilk baytı 152 (yalnızca atış görüntüsü).

### Kasnak Takımı

- Model ve dokular `ArtSource/kasnak/kasnak.py` ile üretilir (Blender, tek atlas, 2048), sesler `sesler.py` ile. Sonra Play kapalıyken "KAOS/Kasnak Kur".
- Uçuş motorun hızını değiştirir: tam hız vermek için önce `Motor.Stop()`, sonra `Motor.AddVelocity(v)`.
- Takılma üç yerde olur, üçü de `KasnakTakimi` içinde çözüldü: kancanın dibi, çatı korkuluğu, köşenin arkasında kalan halat. Ayar değiştirirsen birkaç bina arasında 9 saniye uçup 5 m/s altında geçen süreyi ölç.
- Kılıçla koşu pozu `Silahlar/Savurus.cs` (`KosuDurusu`) içindedir, adımla eşleşmek için `KaosCharacter.StridePhase` okur.

## Gece ve gündüz

- Saat `Kaos.GeceGunduz.Zaman.Saat` (0-24), karanlık `Zaman.Gece` (0 gündüz, 1 gece). Testte `Zaman.Ayarla(22f)`.
- Gece ışıkları `GeceIsiklari` içinde: yalnızca oyuncuya en yakın 8 lamba (Hafif modda 3) gerçek `Light`, ötekiler ve pencereler shader ile çizilir. Yüzlerce lamba bu sayede kareyi yavaşlatmaz, her lambaya ayrı `Light` koyma.
- Güneşi, gökyüzünü ve ortam ışığını `Gokyuzu` yönetir. Kurulum: `GeceGunduzKur.Kur()`.

## Hız (önemli)

Oyun zayıf bilgisayarda da akmalı. Kendi özelliğini eklerken:

- Modelin 2 bin üçgenden büyükse FBX ayarında **Generate Mesh LODs** kutusunu işaretle, uzakta kendiliğinden sadeleşir (çok malzemeli modelde çalışmaz, o zaman `LODGroup` koy).
- Uzaktan görünmeyen küçük parçaları `LODGroup` ile kapat (örnek: `Kafe.Awake`).
- Aynı şeyden yüzlerce varsa GameObject açma, `Graphics.RenderMeshInstanced` kullan (örnek: `KampusCizer`).
- Gölge, objeyi birkaç kez daha çizdirir. Bardak, iç mekân eşyası, oturan karakter gibi gölgesi seçilmeyen parçalarda kapat (kafede üçgeni dörtte bir azalttı).
- Büyük, uzak objede gölge düşürmeyi kapat. Gölge mesafesi 50 m.
- Malzeme sayısı üçgenden pahalıdır: tek palet dokusu (kampüsteki `Duvar`) onlarca malzemenin yerini tutar.
- Esc menüsündeki "Görüntü: Hafif" seçeneği `Mobile` kalite düzeyini açar, orada da dene.

## El ve eşya

- Hazır kavramalar `Core/Models/Eller.fbx` içinde: `Bardak_SagEl`, `FincanKucuk_SagEl`, `Kulp_SagEl`, `Sap_SagEl`. Elin sıfır noktası tutulan yerin ortasıdır, eşyayı ona göre kaydır.
- Yenisi `ArtSource/kavramalar.py` içine eklenir, sonra `kaos_karakter.py` çalıştırılır.
- Silah modelleri `ArtSource/kaos_silahlar.py` ile üretilir. FBX malzemeleri kendiliğinden bağlanmaz: prefab'daki renderer'lara `Core/Models/Materials/Silah*.mat` aynı sırayla verilir. Poz değişince `Kavramalar.json`'daki bilek ve parmak değerleri `_Dis` prefab'larına aktarılır. Karakterin kolu 45 cm'dir: sol el tüfekte göğüsten 45 cm'den ileri konursa yetişmez.
- Oyuncudan çıkan ışın için `Physics.Raycast` değil `KaosPlayer.Local.RaycastPastSelf` kullan. Zıplarken fizik kapsülü kameradan geride kalır, düz ışın oyuncunun kendisini vurur.
- Eşyanın elden yere geçerken durumunu korumak için düz bir C# sınıfı taşı (örnek: `Kafe/Scripts/Esya.cs`), iki ayrı prefab yalnızca onu göstersin.

- Katana, balyoz, el bombası, keskin nişancı ve çifte: modeller `ArtSource/silahlar/silahlar.py`, el pozları `eller.py`, sesler `sesler.py`, prefab'lar menüden "KAOS/Silahları kur". Kurulum prefab'ları baştan yazar, ayarı `SilahKur.cs` içinde değiştir.
- Uç yönüyle duran silahta (katana gibi) poz `Savurus.cs` içinde el yeri + ucun baktığı yön olarak yazılır; keskin taraf harekete göre döner.
- Yeni insan: Rocketbox FBX'i `ArtSource/insan/insan.py ... tek=1` ile çevrilir, dokusuyla `Features/Insanlar` içine konur, "KAOS/İnsanları kur" çalıştırılır. Doku adı `<Kişi>_<body|head|opacity>_<color|normal>`. `KaosCharacter`'daki "Relaxed" sıradan insan duruşu verir.

- Birinci şahıs kolları `Features/Kollar`: eşya prefab'ındaki `_SagEl` / `_SolEl` mesh'leri artık yalnız "el burada" işaretidir, oyunda gizlenir ve yerine bükülen gerçek kollar gelir. Yeni eşya ekleyince menüden "KAOS/Kolları kur": avucu yüzeye oturtur, parmakları değene kadar kapatır. Yeni el adı `KolKur.Tablo`'ya eklenir. Eli oynarken başka yere götürmek için `Kollar.Kavra(...)`.

### Katana

- Mantık `Silahlar/Scripts/Katana/`: `Katana.cs` (kombo, iaido, savuşturma, ekran), `KatanaParkur.cs` (duvar, atılma, saplama), `Kesme.cs`, `Yigilma.cs`, `Kan.cs`, `KatanaIzi.cs`. Hareketler `Savurus.Kombo` tablosunda; sıra değişirse `Katana` içindeki numaralar da değişir.
- Kesilecek insanın ağı okunur olmalı (`isReadable`), iskeleti insansı olmalı. Kesik kemik ağırlığına göre ayrılır, ağırlığı dağınık modelde kenar yırtılır.
- Sesler `Silahlar/Resources/KaosKatana` altından ada göre yüklenir (`savur_1`, `savur_2`...). Dosya yoksa eski savurma sesi çalar.
- Deneme: `KatanaDene.Kombo`, `.Duvar`, `.Kosu` gerçek fare ve tuş girdisiyle oynar.

### Silah sesleri

- Atış, şarjör ve patlama sesleri CC0 gerçek kayıtlardır; `ArtSource/silahlar/gercek_sesler.py` keser, sıkıştırır ve animasyonun anlarına oturtur. Kaynaklar `Features/Silahlar/KAYNAK.txt` içinde.
- Aynı silahın birden çok atış kaydı `Weapon` içindeki `shotVariations` listesine konur, sırayla çalınır.
- Seri ateşli silahta kuyruğu kısık tut: 10 atış/sn üst üste binince ses 1'i aşıp cızırdar. Betikle 30 atışı toplayıp tepeyi ölç.
- Editörde ses kapalıysa (Game penceresindeki Mute) `AudioListener.GetOutputData` hep 0 döner.

## Unity tuzakları

- Build'i `-screen-fullscreen 0` ya da `-screen-width` ile açarsan Unity bunu oyuncunun kayıtlı ayarı yapar (`HKCU\Software\DefaultCompany\KAOS`); oyun sonra hep pencereli açılır. Denemeden sonra `Screenmanager` değerlerini sil.

- Basamak çıkan karakterin kapsülü 0,4 m yükselir: kapı üstü çarpışması zeminden 2,6 m'nin altındaysa eşikte takılır.
- Kodla parlayan malzeme yaparken `_EMISSION` yetmez, `globalIlluminationFlags = RealtimeDirectEmission` de ver. Yoksa Unity projeyi açarken parlamayı siler.
- `Physics.Raycast` trigger collider'a da çarpar: `IInteractable` kutusunu trigger yapınca oyuncu takılmaz ama E ile kullanılır.
- `ControlEnabled = false` oyuncunun kamerasını ve ses dinleyicisini kapatır. Kendi kamerana `AudioListener` koy.
- `KaosFeatures` prefab'ı kendi dönüşü ve konumuyla doğar. `Start` içinde `KaosPlayer.Local` hazırdır.
- Rastgele yer için `KaosGame.RandomPoint` kullan, kafenin ve binaların içine düşmez.
- Konsoldaki `UnityEditor.Search.SearchDatabase` hatası Unity'nin kendi hatası, bizim değil.
- Kapalı mekânda ışık sızmasın diye küçük menzilli, gölgesiz nokta ışık yeterli (kafede 5,5 m).
- Oyunu derlemek (Build) `Assets/Settings` ve `ProjectSettings` içindeki birkaç dosyayı kendiliğinden değiştirir. Commit'ten önce `git status` ile bak, bilerek yapmadıklarını geri al.

## Test

- Unity açıkken komut satırından: `unity command script run --project-path <repo> --file X.cs --entry Sinif.Metot` (com.unity.pipeline paketi). Play modunda tuşa basmak için `InputSystem.AddDevice<Keyboard>()` ve `QueueStateEvent`.
- Hareket kodunu değiştirirsen ölç: koşma 8,5, yürüme 4,5, eğilme 3,0 m/s, zıplama 1,63 m, kayma yaklaşık 9,9 m. 25 ve 200 fps'te aynı çıkmalı.

## Kaynak ve lisans

- Dışarıdan alınan her dosyanın yanına `KAYNAK.txt` koy: nereden, hangi lisans. Yalnızca CC0 veya benzeri serbest lisans kullan. Repo herkese açık.

- Aracı yapay zekâyla sürerken `arac.Fizik.Suruluyor = true` yap; kapalıyken AracFizik freni basılı tutar ve `Arac.Sur` motor kapalı sayıp frenler. Örnek: `Features/Bmw`.

### Dış geçitlerde kot kontrolü

CMPE önündeki yaya geçidi ve avlu iki ayrı kotta. Bina girişindeki üç rıhtın üst ucu kapı eşiğinde biter. Araziyi değiştirirken yalnız görsele bakmak, asfaltın altından çıkan zemini veya havada kalan çarpışmayı kaçırabilir. YayaGecitleri.csv değiştiğinde Blender modeliyle birlikte dört zemin modelinin içe aktarımını da yenile. Uygulama sırası ve deneme rotası [kampüs rehberinde](../ArtSource/kampus/BENIOKU.md). Batı yolunu hem Ot.bytes hem OtCevre.bytes etkiler.

## Ortak görünüm, ses ve yaşam (30 Aralık 2026)

- Dünya yüzeyleri `Kaos/Yuzey` kullanır (`Features/Gorunum/Shaders`). Yeni yüzey eklerken `GorunumKur.Tablo`'ya ad, tür ve parlaklık yaz, **KAOS > Görünümü Kur** çalıştır. Kampüs ya da Salamis malzemeleri yeniden kurulunca bunu da çalıştır.
- Ortak hesaplar `KaosOrtak.hlsl` içinde: `KaosArazi` (yerin kotu), `KaosAciklik` (göğün ne kadar göründüğü), `KaosGunes` (bulut gölgesiyle güneş), `KaosIsikla`. Kendi gölgelendiricin dış dünyada duracaksa `GetMainLight` yerine `KaosGunes` çağır.
- Unity'nin sisi kapalıdır; uzaklık rengini `Hava.shader` tek geçişte verir. Saydam gölgelendirici uzaklaştıkça kendini söndürmeli.
- Taranmış yüzeyler `ArtSource/gorsel/dokular.py` ile gelir (CC0). Dosya `<Ad>.jpg` renk, `<Ad>_NR.jpg` kabartma (RG) ve pürüz (B).
- Bina yerleşimi değişince Play'deyken `ArtSource/gorsel/dunya.cs` ve `agaclar.cs`, ardından `dunya_ao.py` ve `ot_yasak.py`; Play kapalıyken **Zemin haritasını çıkar** ve **Vitrin yerlerini çıkar**.
- Önce/sonra karesi: `sh ArtSource/gorsel/dongu.sh <klasör> [süzgeç]` derler, oyunu açar, sabit açılardan çeker. Bütün binalar: `Binalar.cs`, eşya ve insanlar: `Yakin.cs`.
- Play açıkken `u.sh script run --file ArtSource/gorsel/<Betik>.cs --entry <Sınıf.Metot>` ile çalışan denemeler: `Regresyon.cs` (araç, silah, kapı, asansör çalışıyor mu), `Cizim.cs` (hangi özellik kaç parça çiziyor), `Bak.cs` (istediğin noktadan resim), `Hayvan.cs`, `Kus.cs`, `Oyuncu.cs`, `HasarDene.cs`, `TrafikDene.cs`.
- **Pakette dene:** `Paket.cs` geliştirme paketi çıkarır, `KAOS.exe -kaosDene <klasör>` sessiz açılıp iki kalitede gezer, kare süresini ve hataları `rapor.txt`'ye yazar, kapanır (`PaketDenemesi`). `-force-device-index 1` ile gömülü ekran kartında da denenir. Paketleme `Assets/Settings` ve `ProjectSettings` içinde 8 dosyayı değiştirir, commit'leme, geri al.
- `Kaos.Yasam`: `Yayalar`, `Kediler` (iskeletli, çarpışmasız), `Kuslar` (tek toplu çizim, kanadı `Kus.shader` çırpar). Kaldırımda yer bulmak için `YayaYolu.Nokta`. Hepsi `CombatFx.Isabet` olayını dinleyip silah sesinden kaçar.
- Kampüs dokuları artık `.jpg`. Kurulum betiğinde `.png` adıyla doku yüklersen null gelir ve zemin bembeyaz olur.
- Ot haritası: kampüs `Ot.bytes`, dışı `OtCevre.bytes`. `kampus_cevre.py` yeniden çalışırsa ardından `python ArtSource/gorsel/ot_bosluk.py`, yoksa Salamis tarafı otsuz kalır.
- Bina içine kapı ya da düğme eklersen `Bina` onları 70 m'den uzakta kendiliğinden kapatır; camlı kapılar cephede göründüğü için hariç.
- Çalışırken yüklenen malzeme `Resources` altında durmalı. `Shader.Find` editörde çalışır, paketlenen oyunda null döner.
- Sesler: dosyayı `Features/Ses/Audio/<Kategori>/` içine koy, **KAOS > Ortak Sesi Kur**. Kaynağın mikser grubunu `SesSistemi` kendisi bağlar.
- Köşe gölgelendiricisinde `SAMPLE_TEXTURE2D` derlenmez, `_LOD` kullan.
- Yayalar (`Features/Yasam`) yol ağını zemin haritasından okur: kaldırım ucuz, yol pahalı, çim yasak.

## Silah hissi

- Geri tepme iki parçadır: `PlayerView.Kick` içindeki `aim` nişanı kaydırır ve ateş kesilince geri döner, `shove` yalnız irkilmedir. Fareyi ters çekmek önce tepmeyi siler, ateşten sonra nişan aşağı kaçmaz.
- Şarjör hareketi `WeaponPose.cs` içindeki tablolardır (zaman 0-1, yer, dönüş). Mermi, şarjör yuvaya oturunca sayılır; sonrası ateşle kesilebilir. Dolu değişim namludaki mermiyi korur (30 + 1).
- Adım sesleri `Resources/KaosSilah/<ad>_<no>.wav` adıyla kendiliğinden bulunur: `tufek_sarjorcik`, `tabanca_birak`, `kuyruk_sokak`, `isabet`... Dosya yoksa eski tek parça ses çalar.
- Deneme: `ArtSource/gorsel/SilahDene.cs` (`Olc`, `Isabet`, `Kosu` sayı verir, `Kareler` resim çeker), kareleri `sayfa.py` tek sayfaya toplar. Kare çekerken `Time.captureDeltaTime` kullan, yoksa ekran görüntüsü zamanı kaydırır.
