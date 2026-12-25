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
| `kampus_peyzaj.py` | Zemin karışımı (çim, kuru ot, toprak), ağaç ve çalıların türü ve yeri, elle dikilen köşeler. Bölge listeleri dosyanın başında |
| `kampus_peyzaj_ilk.npz` | `kampus_zemin.py`'nin ilk çıktısı. Peyzaj hep buradan başlar, o yüzden kaç kez çalışsa aynı sonucu verir |
| `kampus_zemin_ek.py` | Kaldırım ortasına sonradan konan çim yatakları ve patikalar (`Zemin_Ek.fbx`). Peyzaj da aynı listeyi okur |
| `kampus_yaprak.py`, `kampus_peyzaj_doku.py` | Yaprak dokusu (gerçek 3B yapraktan Blender'da pişirilir) / çim, toprak, bordür, kabuk dokuları |
| `kampus_agac.py`, `kampus_dokular.py`, `kampus_zemin_doku.py`, `kampus_harita_resmi.py` | Ağaçlar ve dokular |
| `kampus_osm.json`, `kampus_binalar.json` | Harita verisi, © OpenStreetMap contributors, ODbL 1.0 |

Pencere çerçevelerinin çizgileri `kampus_renk.CERCEVE` tablosundadır; doku (`Pencere.png`, alfa 0 = cam) ve 3B çıtalar aynı tablodan çıkar. `kampus_kit.SONRA[KOD]` bina bittikten sonra çağrılır; CMPE'nin içi böyle açılır (`../icler/cmpe_kabuk.py`, plan `../icler/cmpe_plan.py`).

Her yapı üç mesh olarak çıkar: `KOD` (yakın), `KOD_L1` (uzak, sade), `KOD_C` (çarpışma).

    blender -b --factory-startup -P kampus_uret.py -- bolge_meydan.py --fbx <mutlak yol>/Assets/KAOS/Features/Kampus/Models/Bina_Meydan.fbx

| `cevre_yol.py`, `kampus_cevre.py`, `bolge_cevre.py` | Kampüsün dışı: dağlara kadar toprak ve tarla, dışarı süren yollar, tünel ağızları (`Zemin_Cevre.fbx`, `Bina_Cevre.fbx`, `Cevre_Kontrol.png`, `OtCevre.bytes`) |
| `kampus_aktar.py` | Yol ya da kaldırım değişince yeni alanları peyzaja ve Salamis Yolu'na işler |

Yol ya da kaldırımı değiştirmek için sıra (`Z` geçici klasör, `örtü.npz` repoda yok, Asil'de):

    python kampus_zemin.py örtü.npz Z Z/Textures --zemin
    python kampus_aktar.py Z/sekil.pkl
    blender -b --factory-startup -P kampus_zemin_fbx.py -- Z/zemin.npz F/Kampus/Models/Zemin.fbx     # ardından kampus_zemin_kes.py
    python kampus_peyzaj.py F
    python ../salamis/salamis_zemin.py G F/SalamisYolu/Data     # ve FBX'i (salamis/BENIOKU.md)
    python ../salamis/salamis_yama.py G F
    python kampus_cevre.py Z/sekil.pkl G/sekil.pkl Z/cevre.npz F --bitki
    blender -b --factory-startup -P kampus_zemin_fbx.py -- Z/cevre.npz F/Kampus/Models/Zemin_Cevre.fbx
    python ../minimap/harita.py Z/sekil.pkl Z/harita Z/cevre.pkl     # Harita.png'yi Minimap/Textures'a kopyala, sonra salamis_yama.py --harita

`kampus_peyzaj.py` her çalıştığında dışarıdaki bitkiler silinir: ardından `salamis_yama.py` ve `kampus_cevre.py ... --bitki` de bir kez çalışmalı.

`--bitki` yola denk gelen ağaç, lamba, parmaklık gibi şeyleri de söker ve listesini yazar. "KAOS/Kampüsü Kur"u Play kapalıyken çalıştır: Play açıkken Unity yeni dosyayı içeri almaz, eski yerleşim kalır.

Peyzajı değiştirmek için sıra (`F` = `Assets/KAOS/Features`, `G` geçici klasör, yollar mutlak):

    python kampus_zemin_ek.py G/zemin_ek.npz                                   # yalnızca yatak ya da patika değiştiyse
    blender -b --factory-startup -P kampus_zemin_fbx.py -- G/zemin_ek.npz F/Kampus/Models/Zemin_Ek.fbx
    python kampus_peyzaj.py F
    python ../salamis/salamis_yama.py G F                                      # G: salamis_zemin.py'nin çıktı klasörü

Sonra Unity'de **KAOS > Kampüsü Kur**, ardından **KAOS > Salamis Yolu'nu Kur**. `kampus_zemin.py` yeniden çalışırsa bitki yerleşimini ve `Zemin_Kontrol.png`'yi eskisiyle ezer, peşinden `kampus_peyzaj.py` gerekir.

Yakındaki çim telleri (`CimCizer`) `Data/Ot.bytes` haritasından çizilir: "Hafif" ayarda 7 m, normalde 17 m çevrede.

`kampus_peyzaj.py` `scipy contourpy pillow shapely`, `kampus_zemin.py` `numpy scipy shapely pillow` gerekir.
