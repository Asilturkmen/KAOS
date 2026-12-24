# Agent notları

Bu projede çalışırken öğrenilen, koddan hemen anlaşılmayan şeyler. Kısa tut, işe yarayanı ekle.

## Kopyalanacak örnekler

| İstediğin | Bak |
|---|---|
| En basit özellik | `Features/_Ornek` |
| Bina, istasyon, eşya taşıma, oturma, NPC, kendi kamerası | `Features/Kafe` |
| Mermili silah | `Core/Weapons/Tufek.prefab` |
| Kodla model | `ArtSource/parca.py` (kit) + `ArtSource/kaos_kafe.py` (kullanımı) |

## Model üretmek (Blender)

- `ArtSource/parca.py` kutu, boru, torna, yazı, levha gibi parçaları Unity ölçüsünde (metre, y yukarı) yapar. Koca kafe 10 saniyede çıkar. Çalıştırma: `blender -b --factory-startup -P ArtSource/<dosya>.py -- <çıktı.fbx>`
- `nokta("Ad", x, y, z)` ile işaretlenen yerler `noktalar.txt` dosyasına yazılır. Unity tarafında ışık, koltuk, istasyon gibi şeyleri oradan yerleştir, elle koordinat yazma.
- `kati=True` ve `engel(...)` tek bir "Carpisma" mesh'i üretir. Unity'de ona `MeshCollider` ver, görsel mesh'lere collider koyma.
- Yuvarlak, organik şekiller için `ArtSource/yontu.py` (karakter bununla yapıldı).
- FBX'ten gelen malzemeleri kullanma. Aynı isimde `.mat` oluşturup ModelImporter'da remap et.
- `Karakter.fbx` için "Bake Axis Conversion" kapalı kalmalı, yoksa iskelet ters döner.

## El ve eşya

- Hazır kavramalar `Core/Models/Eller.fbx` içinde: `Bardak_SagEl`, `FincanKucuk_SagEl`, `Kulp_SagEl`, `Sap_SagEl`. Elin sıfır noktası tutulan yerin ortasıdır, eşyayı ona göre kaydır.
- Yenisi `ArtSource/kavramalar.py` içine eklenir, sonra `kaos_karakter.py` çalıştırılır.
- Eşyanın elden yere geçerken durumunu korumak için düz bir C# sınıfı taşı (örnek: `Kafe/Scripts/Esya.cs`), iki ayrı prefab yalnızca onu göstersin.

## Unity tuzakları

- `Physics.Raycast` trigger collider'a da çarpar: `IInteractable` kutusunu trigger yapınca oyuncu takılmaz ama E ile kullanılır.
- `ControlEnabled = false` oyuncunun kamerasını ve ses dinleyicisini kapatır. Kendi kamerana `AudioListener` koy.
- `KaosFeatures` prefab'ı kendi dönüşü ve konumuyla doğar. `Start` içinde `KaosPlayer.Local` hazırdır.
- Rastgele yer için `KaosGame.RandomPoint` kullan, kafenin üstüne düşmez.
- Konsoldaki `UnityEditor.Search.SearchDatabase` hatası Unity'nin kendi hatası, bizim değil.
- Kapalı mekânda ışık sızmasın diye küçük menzilli, gölgesiz nokta ışık yeterli (kafede 5,5 m).

## Test

- Unity açıkken komut satırından: `unity command script run --project-path <repo> --file X.cs --entry Sinif.Metot` (com.unity.pipeline paketi). Play modunda tuşa basmak için `InputSystem.AddDevice<Keyboard>()` ve `QueueStateEvent`.
- Hareket kodunu değiştirirsen ölç: koşma 8,5, yürüme 4,5, eğilme 3,0 m/s, zıplama 1,63 m, kayma yaklaşık 9,9 m. 25 ve 200 fps'te aynı çıkmalı.

## Kaynak ve lisans

- Dışarıdan alınan her dosyanın yanına `KAYNAK.txt` koy: nereden, hangi lisans. Yalnızca CC0 veya benzeri serbest lisans kullan. Repo herkese açık.
