# KAOS: agent rehberi

## Projenin amacı

KAOS, 4 arkadaşın birbirinden bağımsız geliştirdiği ortak bir Unity oyunu. Tek bir düz dünya var ve herkes kafasındaki şeyi ekliyor: biri araba, biri uzaylı, biri FPS silahı. Ortak bir tür, hikâye ya da tasarım planı yok. Birbiriyle alakasız şeylerin aynı dünyada çarpışması, yani kaos, oyunun kendisi.

Buna göre davran:

- Kullanıcının istediği özelliği ekle. "Oyunun konseptine uymuyor" diye itiraz etme veya kapsamı daraltma.
- Dünya bilerek boş ve düz. İstenmeden bina, dağ, dekor ekleme.
- Başkasının özelliğini istenmeden silme, düzeltme veya yeniden yazma.

## Teknik

- Unity **6000.7.0f1**, URP, yeni Input System (`Keyboard.current`, `Mouse.current`). Eski `Input.GetKey` çalışmaz.
- Oyun şu an tek kişilik, ağ kodu yok.
- Sahne: `Assets/KAOS/Map/KaosMap.unity`. Dünya 1500 x 1500 m, merkez `(0, 0, 0)`, zemin `y = 0`.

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

- `KaosPlayer.Local`: oyuncu. Araca binince `ControlEnabled = false`, inince `Teleport(...)` ve `ControlEnabled = true`. `ControlEnabled` kapalıyken oyuncunun kamerası da kapanır, araç kendi kamerasını açmalı.
- `IInteractable`: E ile kullanılan objeler. Objede veya çocuğunda collider olmalı.
- `Health`: can taşıyan her şeye ekle, hasarı `TakeDamage(miktar, kaynak)` ile ver, ölümü `Died` olayından dinle. Özellikler birbirini tanımadan bu sayede etkileşir.

## Çakışmayı önleyen kurallar

- `KaosMap.unity`, `Core/`, `Packages/` ve `ProjectSettings/` ortaktır. Değiştirmen gerekiyorsa önce kullanıcıya söyle.
- `.meta` dosyalarını asset'iyle birlikte commit'le, `Library/` klasörünü asla ekleme.
- Özelliğin kendi branch'inde çalış, `main`'e PR ile gir.
- Model, doku ve sesler Git LFS ile tutulur (`git lfs install`).
- Bitirmeden önce Unity konsolunda kendi kodundan hata gelmediğini ve oyunun Play'de açıldığını kontrol et.
