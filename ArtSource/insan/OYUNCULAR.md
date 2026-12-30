# KAOS oynanabilir karakterleri

Kaynaklar `Assets/KAOS/Features/Insanlar` altındaki dönüştürülmüş Rocketbox modelleri ve dokuları. Lisans ve atıf aynı klasördeki `KAYNAK.txt` dosyasında. Rıza için Business_Male_06, Deniz için Female_Adult_11, Baran için Male_Adult_04, Halil için Business_Male_04 kullanılır.

## Üretim

Proje kökünden Blender 5.3 ile çalıştırılır. İlk komutta tek ad verilirse yalnız o oyuncu yenilenir. İkinci komut oyuncuyu dosyadan geri alıp ön, arka, yüz ve katana pozlarını `Logs/Kareler/karakter` altına kaydeder. Son komut tüm karakterleri özgün kemiklerle karşılaştırır ve aynı ölçekte bir grup önizlemesi üretir.

```powershell
blender -b --factory-startup --python-exit-code 1 -P ArtSource/insan/oyuncu.py -- Riza Deniz Baran Halil
blender -b --factory-startup --python-exit-code 1 -P ArtSource/insan/oyuncu_bak.py -- Riza
blender -b --factory-startup --python-exit-code 1 -P ArtSource/insan/oyuncu_kontrol.py
```

Unity menüsünden **KAOS → Oyuncuları Kur** çalıştırıldığında `Editor/Oyuncu_Kur.cs` oyuncu prefab'larını kurar. Model ve doku klasörleri `Models/Oyuncular` ve `Textures/Oyuncular`. Adlar `Oyuncu_Riza`, `Oyuncu_Deniz`, `Oyuncu_Baran` ve `Oyuncu_Halil`. NPC listesi değişmez. Her oyuncuda bir Humanoid iskelet, üç ayrı SkinnedMeshRenderer, tek malzeme ve 2048 × 2048 renk atlası vardır. Baran'ın mesh ve iskeletine aynı 1,055 ölçeği uygulanır.

## Kollar ve üçgen sayıları

| Karakter | LOD0 | LOD1 | LOD2 | Kol | Ten | Birinci şahıs |
|---|---:|---:|---:|---|---|---|
| Rıza Kaptan | 21.262 | 9.779 | 4.252 | `#7A1B2E` | `#CA815C` | Kısa kol, krem şerit `#F6E2BB` |
| Deniz | 18.342 | 8.436 | 3.667 | `#E5A933` | `#BD8064` | Uzun, petrol şerit `#223737`, parmaksız eldiven |
| Baran | 19.708 | 9.064 | 3.941 | `#A1A3AA` | `#915634` | Uzun, turuncu bileklik `#FF892B` |
| Halil Usta | 19.993 | 9.196 | 3.996 | `#304763` | `#B47B5C` | Dirsek altına sıvalı, önkol açık |

Renkler sRGB'dir. `Kollar` yalnız kısa ve uzun arasında seçim yapıyorsa Rıza ve Halil için kısa, diğerleri için uzun en yakın seçenektir. Doku her oyuncunun `Oyuncu_<ad>_body_color.png` atlasındadır. Sol alttan piksel cinsinden kumaş alanının başlangıcı (1543, 1031), boyutu 498 × 1010. Yatay eksen kol çevresi, dikey eksen omuzdan bileğe gider. Dirsek ortadadır. Elin kaynak UV'leri (1536, 0) konumundaki 512 × 512 alana ölçeklenmiştir. Birinci şahıs kollarının kendi UV'leri farklıdır. Şerit, eldiven ve bileklik ayrıntıları üçüncü şahıs geometrisine bağlıdır.

## Doğrulama

Üçgen sayıları Blender'a geri alınmış modellerden gelir. `oyuncu_kontrol.py` kemik adlarını, ebeveynleri, konum ve yönleri, ağırlık toplamlarını, dört etki sınırını, UV ve malzeme sayısını denetler. Katana önizlemesinde oyunun SilahModelleri dosyası ve Blender'da verilmiş el pozu kullanılır. Unity kliplerini, kopma davranışını ve birinci şahıs görünümünü Play modunda ayrıca kontrol etmek gerekir.
