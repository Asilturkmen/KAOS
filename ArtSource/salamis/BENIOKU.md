# Salamis Yolu nasıl üretiliyor

Crown Hotel - çember - Okka arasındaki doğu yakası. Kampüsün kitini (`ArtSource/kampus/kampus_kit.py`) ve malzemelerini kullanır, koordinat düzeni aynıdır (kampüs metresi, oyunda +303 / +120).

| Dosya | Ne yapar |
|---|---|
| `salamis_osm.json` | Bina tabanları ve sokaklar, © OpenStreetMap contributors, ODbL 1.0 |
| `salamis_plan.py` | Numaralı bina planı, haritadaki yanlış tabanların düzeltmesi, Crash büfesinin yeri |
| `salamis_binalar.py` | Binalar ve tabelalar, her biri `@bina("KOD")`. Dükkân adı değişince burası düzenlenir |
| `salamis_zemin.py` | Eksik asfalt, kaldırım, arsa, okulun çit hattı, lamba, ağaç; doğudaki boş arazi (`KIR`, karışımı `Dis_Kontrol.png`) |
| `salamis_esya.py` | Okul çiti, çiçeklik, sokak direği gibi tekrar eden eşyalar |
| `ic_kit.py`, `salamis_odalar.py`, `salamis_icler.py` | Dükkânların içi: mobilya kiti, oda oda yerleşim, ışığı pişirip `Icler.fbx`'i yazan betik |
| `salamis_yama.py` | Yeni binaların içinde kalan kampüs ağaçlarını siler, haritayı boyar |

Sıra (`G` geçici klasör, `F` = `Assets/KAOS/Features`, yollar mutlak):

    python salamis_zemin.py G F/SalamisYolu/Data
    blender -b --factory-startup -P ../kampus/kampus_zemin_fbx.py -- G/zemin.npz F/SalamisYolu/Models/Zemin.fbx
    blender -b --factory-startup -P ../kampus/kampus_uret.py -- salamis_binalar.py --fbx F/SalamisYolu/Models/Binalar.fbx
    blender -b --factory-startup -P ../kampus/kampus_uret.py -- salamis_esya.py --fbx F/SalamisYolu/Models/Esyalar.fbx
    blender -b --factory-startup -P salamis_icler.py -- --ara G/ic --oda ODA,ODA --fbx F/SalamisYolu/Models/Icler.fbx
    python ../kampus/kampus_peyzaj.py F
    python salamis_yama.py G F --harita

Sonra Unity'de **KAOS > Salamis Yolu'nu Kur**. Yalnızca bina değiştiyse bina satırı ve kurulum yeter; iç mekânda yalnızca adı verilen odalar yeniden pişer.

Kampüsün zemini ya da harita dokusu yeniden üretilirse `salamis_yama.py` da yeniden çalıştırılmalı.

Ön sıradaki binalar 2019 sokak görüntüsüne ve işletmelerin fotoğraflarına bakılarak, kat sayıları göz kararı yapıldı. Arka sıradaki `A..` binalarının tabanı gerçek, görünüşü uydurma.

Caddeye bakan yapıların balkon, tente, tabela, klima gibi parçaları `salamis_binalar.py` içindeki "cadde cephe takımı"ndan gelir (`govde`, `bal`, `camli`, `markiz`, `dukkan_kati`, `yan_cephe`). Yeni yapıda önce bunları kullan. Boş duran dükkânların adları (Terzi, Fırın, Kasap...) ve yan girişlerdeki apartman adları uydurma.
