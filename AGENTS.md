# KAOS: agent rehberi

## Projenin amacı

KAOS, 4 arkadaşın birbirinden bağımsız geliştirdiği ortak bir Unity oyunu. Tek bir düz dünya var ve herkes kafasındaki şeyi ekliyor: biri araba, biri uzaylı, biri FPS silahı. Ortak bir tür, hikâye ya da tasarım planı yok. Birbiriyle alakasız şeylerin aynı dünyada çarpışması, yani kaos, oyunun kendisi.

Buna göre davran:

- Kullanıcının istediği özelliği ekle. "Oyunun konseptine uymuyor" diye itiraz etme veya kapsamı daraltma.
- Dünya düz: ortada kafe, çevresinde bire bir modellenmiş DAÜ kuzey kampüsü (`Features/Kampus`), dört yanda sınır dağları, aralarda boş çim var. İstenmeden bina, dağ, dekor ekleme.
- Oyun zayıf bilgisayarda da akmalı. Model, obje veya ışık eklemeden önce [docs/AGENT_NOTLARI.md](docs/AGENT_NOTLARI.md) içindeki "Hız" bölümünü oku.
- Başkasının özelliğini istenmeden silme, düzeltme veya yeniden yazma.

## Teknik

- Unity **6000.7.0f1**, URP, yeni Input System (`Keyboard.current`, `Mouse.current`). Eski `Input.GetKey` çalışmaz.
- Oyun tek başına da online da oynanır (`Features/Online`, Netcode for GameObjects + Unity Relay). Başka oyuncuların görmesi gereken bir şey yaparsan `OnlineSistemi.Ornek.OzelGonder` / `OzelGeldi` kullan. Kod değişince oyun sürümü değişir; farklı sürümler aynı odada buluşamaz.
- Görünüm: stilize, yumuşak hatlı, hafif çizgi film. Ortak renkler `Core/Models/Materials` içinde. Modeller `ArtSource/` içindeki betiklerle Blender'da üretilir.
- Kullanılan tuşlar: WASD, Ctrl, Shift, C, Space, R, E, H, M (büyük harita), B (üçüncü şahıs), V, Tab, F1 (garaj, araç çağırır), F2 (donanım menüsü), G (Kasnak Takımı giy, çıkar), 1-9, Esc, fare. Soygunda Z (yükü bırak, bagaja koy; bekçide çivili şerit), T (bekçinin şok tabancası), K (bekçi kapı kilidi), X (rüşvet miktarı), Y N (cevap). Takım giyiliyken Q ve E tek kanca, sağ tık iki kanca, havada Shift gaz. Katana eldeyken: sol tık basılı iaido, sağ tık savuşturma, F atılma, havada duvara yakın W koşma ve Space sekme. Araçta ayrıca L (far), F (otobüs kapısı, BMW 335i tavanı); H korna, C kamera, R düzelt olur. F-16'da: Q E dümen, J atlama, Shift art yakıcı, C basılı serbest bakış. Yeni özellikte bunlarla çakışan tuş seçme.
- Sahne: `Assets/KAOS/Map/KaosMap.unity`. Dünya 2000 x 2000 m, merkez `(0, 0, 0)`, zemin `y = 0`. Merkezin 18 m çevresinde kafe var. Rastgele yer seçerken `KaosGame.RandomPoint` kullan, bina ve kafenin içine düşmez.

```
Assets/KAOS/
  Core/              ortak kod (namespace Kaos)
  Map/               ortak sahne ve zemin
  Features/<Ad>/     her özelliğin kendi klasörü
  Features/_Ornek/   kopyalanacak çalışan örnek
```

## Özellik ekleme

1. Her şeyi `Assets/KAOS/Features/<Ad>/` içine koy, kodda `namespace Kaos.<Ad>` kullan.
2. Başlangıç prefab'ını `Features/<Ad>/Resources/KaosFeatures/<Ad>.prefab` olarak kaydet. `KaosGame` oyun başında bu prefab'ları kendiliğinden yükler, sahneye elle bir şey koyma.
3. Prefab dünyaya eklenince kendi yerini `Start` içinde seçsin, örneğin `KaosGame.RandomPoint(50f)`.

## Ortak kodu kullan, yenisini yazma

- `KaosPlayer.Local.Motor`: hareket. Oyuncuyu itmek için `AddVelocity(v)`, durum için `IsGrounded`, `IsSliding`, `Speed`. Transform'u elle oynatma, `Teleport` kullan.
- `KaosPlayer.Local.Weapons`: `Add(silahPrefab)` silah verir. Yerdeki silah için `WeaponPickup` kullan.
- `HandItem`: elde görünen her şeyin temeli (salınım, adım, eline alma hazır). Silah olmayan eşya taşımak için `Weapons.Carry(eşyaPrefab)`, bırakmak için `Weapons.Release()`. Taşırken silah kendiliğinden sırta gider. Oyuncu silahını `H` ile sırtına asar.
- `KaosPlayer.Local.Sit(nokta, klip)` / `Stand()`: oturma, araçta yolcu yeri. Nokta hareket ederse oyuncu da onunla gider.
- `Weapon`: silah temeli (şarjör, atış hızı, öğrenilebilen geri tepme, nişan, koşudan ateşe geçiş, aşamalı şarjör, kovan, alev hazır; duruş `WeaponPose.cs`, görüntü ve ses `WeaponFx.cs`). Ayarlar `SilahHisKur.cs` içinde, "KAOS/Silah hissini kur" yazar. Mermili silah için `HitscanWeapon` prefab'ını kopyala, farklı bir şey için miras alıp yalnızca `Shoot(Ray aim)` yaz ve isabette `Owner.Weapons.ReportHit(öldüMü)` çağır.
- `KaosCharacter` (`KaosKarakter.prefab`): iskeletli gövde. "Self Driven" açıkken herhangi bir objenin altında hareketine göre yürür, koşar. Eline eşya: `Hold(HeldModel)`, sırtına: `Stow(...)`, oturma, dans, konuşma gibi hareket: `Act(klip)`. Klipler `Core/Animations` içinde.
- `Kaos.Karakter`: oynanabilir karakterler (menüde "Karakter"). Tasarımlar bize ait, bilinen oyunların karakterleri eklenmez. Yenisi için `KarakterKur.Liste`, sonra "KAOS/Karakterleri kur". Gövde değişince `KaosPlayer.CharacterChanged` olayı gelir, `Character`'ı saklama, her seferinde oku.
- `Kaos.Insanlar`: gerçekçi NPC. `Insanlar.Yarat(yedek, üst, Insanlar.Siradaki())` 15 insandan birini `KaosCharacter` olarak verir.
- `Kaos.Silahlar`: yakın dövüş için `YakinSilah`, atılan patlayıcı için `ElBombasi` / `Bomba` örnek alınabilir.
- `Kaos.Silahlar.Yigilma.Baslat(karakter, hız, nokta, itme)`: ölen insanı fiziğe bırakır (ragdoll). `Kesme.Kes(karakter, uzuv, düzlem, savrulma)`: uzuv koparır. `Kan.Sicra / Leke / Kesik`: kan. `AgirCekim.Yap(ölçek, süre)`: kısa ağır çekim, online'da çalışmaz. Canı dolan karakter kendiliğinden bütünlenir.
- `PlayerMotor.SetVelocity` / `GravityScale`, `PlayerView.Shake` / `ExtraTilt` / `ExtraFov`, `Health.Filter` (gelen hasarı değiştirir): hareket ve his için ortak uçlar.
- `Kaos.Araclar`: haritadaki araçlar çalınıp sürülür. `Arac.Surulen` oyuncunun sürdüğü araçtır (yayaysa null). Aracı kodla sürmek için `arac.Sur(gaz, yön, elFreni)`, hasar için üstündeki `Health`. Çarpan araç ezilir ve parça döker (`AracHasar`). Yeni araç yapacaksan bu sistemi kullan.
- `Kaos.Garaj`: F1 tuşuyla açılan araç listesi. Yeni araç türü eklersen `GarajKur.Sira` listesine yaz ve menüden "KAOS/Garaj Kur" çalıştır, resmi kendisi çeker.
- `Kaos.F16`: uçan savaş jeti (garajda). Park etmiş, yalnızca çizilen araçları uzaktan vurmak için `AracDunya.ParktakiniYap` / `ParkBul` kullan.
- `Kaos.Kasnak`: halatla binadan binaya uçuran giyilebilir takım ve çift pala. `KasnakTakimi.Giyili` / `Ucuyor` durumu verir. Gövdeye takılan yeni bir şey için `KaosCharacter.Attach(...)` kullan.
- `Kaos.BinaIci`: içi gezilen binalar (Prime Living yurdu, Bilgisayar Mühendisliği). Yeni bina içi `ArtSource/icler/BENIOKU.md`'deki yolla eklenir; kapı için `Kapi`, oturulacak yer için `Otur`, asansör için `Asansor` hazır.
- `Kaos.Minimap`: haritada görünmesini istediğin şey için `Minimap.Ekle(...)`, kaldırmak için `Minimap.Sil(...)`.
- `Kaos.GeceGunduz.Zaman`: oyunun saati (`Saat`, 0-24) ve karanlık (`Gece`, 0-1). Geceye göre davranacak şey bunu okur.
- `Spring`: yaylı hareket hissi için hazır yapı.
- `KaosPlayer.Local`: oyuncu. Araca binince `ControlEnabled = false`, inince `Teleport(...)` ve `ControlEnabled = true`. `ControlEnabled` kapalıyken oyuncunun kamerası da kapanır, araç kendi kamerasını açmalı.
- `Kaos.Arayuz` / `Kaos.KaosMenu`: ortak tema ve menüler. `GUI.skin` temaya göre ayarlıdır, kendi stilini `GUI.skin`'den türet. Menüye sayfa için `KaosMenu.SayfaEkle(ad, çiz)`, ayar satırı için `KaosMenu.AyarEkle`.
- `IKillerName`: hasarı veren objeye eklersen ölüm ekranında adı yazar.
- `IInteractable`: E ile kullanılan objeler. Objede veya çocuğunda collider olmalı.
- `Health`: can taşıyan her şeye ekle, hasarı `TakeDamage(miktar, kaynak)` ile ver, ölümü `Died` olayından dinle. Özellikler birbirini tanımadan bu sayede etkileşir.

Model, ses, test ve sık düşülen hatalar için ipuçları: [docs/AGENT_NOTLARI.md](docs/AGENT_NOTLARI.md). İşe yarayan yeni bir şey öğrenirsen oraya ekle.

## Çakışmayı önleyen kurallar

- `KaosMap.unity`, `Core/`, `Packages/` ve `ProjectSettings/` ortaktır. Değiştirmen gerekiyorsa önce kullanıcıya söyle.
- `.meta` dosyalarını asset'iyle birlikte commit'le, `Library/` klasörünü asla ekleme.
- Özelliğin kendi branch'inde çalış, `main`'e PR ile gir.
- Model, doku ve sesler Git LFS ile tutulur (`git lfs install`).
- Bitirmeden önce Unity konsolunda kendi kodundan hata gelmediğini ve oyunun Play'de açıldığını kontrol et.
