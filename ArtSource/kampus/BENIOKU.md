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
| `kampus_agac.py`, `kampus_dokular.py`, `kampus_zemin_doku.py`, `kampus_harita_resmi.py` | Ağaçlar ve dokular |
| `kampus_osm.json`, `kampus_binalar.json` | Harita verisi, © OpenStreetMap contributors, ODbL 1.0 |

Pencere çerçevelerinin çizgileri `kampus_renk.CERCEVE` tablosundadır; doku (`Pencere.png`, alfa 0 = cam) ve 3B çıtalar aynı tablodan çıkar. `kampus_kit.SONRA[KOD]` bina bittikten sonra çağrılır; CMPE'nin içi böyle açılır.

Her yapı üç mesh olarak çıkar: `KOD` (yakın), `KOD_L1` (uzak, sade), `KOD_C` (çarpışma).

    blender -b --factory-startup -P kampus_uret.py -- bolge_meydan.py --fbx <mutlak yol>/Assets/KAOS/Features/Kampus/Models/Bina_Meydan.fbx

Yalnızca `kampus_zemin.py` için `numpy scipy shapely pillow` gerekir.
