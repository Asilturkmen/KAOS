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
| Sol tık / Sağ tık | Ateş / Nişan |
| R, 1-9, tekerlek | Şarjör, silah değiştir |
| H | Silahını sırtına as, geri çek |
| E | Kullan |
| Esc | Menü: fare hassasiyeti ve görüş açısı (kendi bilgisayarında saklanır) |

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

2000 x 2000 m düz çim zemin, dört yanı sınır dağlarıyla çevrili. Merkez `(0, 0, 0)`, zemin `y = 0`.

Tam ortada **KAOS Kahve** var: espresso makinesi, değirmen, buhar çubuğu, kumda Türk kahvesi, latte art, pasta vitrini, radyo ve sipariş veren müşteriler. Tarifler tezgâhın arkasındaki tahtada yazıyor. Kahve içmek canını doldurur.

Agent'lar için teknik ipuçları: [docs/AGENT_NOTLARI.md](docs/AGENT_NOTLARI.md)
