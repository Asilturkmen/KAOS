# KAOS

Tek ortak harita, herkes kafasındakini ekliyor: araba, uzaylı, silah, ne olursa.

## Kurulum

1. Unity Hub'dan **6000.7.0f1** sürümünü kur (herkes aynı sürümü kullanmalı).
2. Bir kere `git lfs install` çalıştır, sonra repoyu klonla.
3. Projeyi aç, `Assets/KAOS/Map/KaosMap.unity` sahnesini aç, Play'e bas.

Kontroller: **WASD** yürü, **Shift** koş, **Space** zıpla, **E** kullan, **Esc** fareyi bırak.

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
| `IInteractable` | E ile kullanılan her şey. Objede collider olmalı |
| `Health` | Ortak can. `TakeDamage(miktar, kaynak)`, `Died` olayı. Silah uzaylıyı, uzaylı oyuncuyu bununla vurur |
| `KaosGame.RandomPoint(50f)` | Merkezden en fazla 50 m uzakta rastgele zemin noktası |

## Harita

1500 x 1500 m dümdüz çim zemin, başka hiçbir şey yok. Merkez `(0, 0, 0)`, zemin `y = 0`. Kenardan düşen oyuncu merkezde yeniden doğar.
