# Kollar V2

`Assets/KAOS/Features/Kollar/Models/KollarV2.fbx` dosyası tek iskelet, 40 kemik ve altı SkinnedMeshRenderer içerir. İki elin ortak gövdesi `TenV2` ve aşağıdaki kıyafetlerden biri görünür olmalı. Modeli doğrudan sahneye atınca beş kıyafetin hepsi üst üste gelir. Aynı görünürlük kuralını birinci şahıs, sürüş ve silah değiştirme sırasında iki renderer'a da uygulayın.

| Kıyafet adı | Ayrıntı | İki kolun toplam üçgeni |
|---|---|---:|
| Riza | Altın saat, bordo örgü bileklik ve ince bilezik | 22.820 |
| Deniz | Hardal rüzgârlık, lastikli manşet ve yarım eldiven | 29.156 |
| Baran | Gri uzun kol, mor-turuncu bant, yüzük | 23.396 |
| Halil | Sıvalı lacivert tulum ve ten maskesinden yağ lekesi | 22.380 |
| Kaoscu | Turuncu mont, bilek ve eklem koruyucuları, ince eldiven dokusu | 23.948 |

Tam dosya 43.892, ortak gövde 19.452 üçgen. Tek detay seviyesi. En çok dört kemik etkisi. Üst kol, ön kol, iki burulma kemiği, bilek ve 15 parmak kemiği her iki tarafta da mevcut modelle ortak. Düzeltici kemik eklenmedi. Parmak arası yüzeyler avuçla birleşiktir. Tırnaklar kapalı geometri olarak son boğuma bağlıdır.

## Malzeme bağlantıları

Doku kökü `Assets/KAOS/Features/Kollar/Textures/V2/`. FBX'teki isimleri kullanın. Modelde ayrı kıyafetler olduğundan `GetComponentInChildren<SkinnedMeshRenderer>()` sırası güvenilir değildir. `KolKur.AvucYuzeyi` hesabı için doğrudan `TenV2` seçilmeli. İçe aktarımda malzeme sırası gerekiyorsa kaynakta isimleri koruyun. TenV2 gövdesinin tek materyal yuvası var.

| Doku | İçe aktarma | Kullanım |
|---|---|---|
| TenV2.png | 4096, sRGB | TenV2 taban rengi, yaklaşık orta ton `#C58E70` |
| TenNormalV2.png | 4096, Normal Map | Teğet uzayı +Y, yazılımda ek yeşil kanal çevirmesi yok |
| TenMaskeV2.png | 4096, sRGB kapalı | R pürüzsüzlük, G geçirgenlik, B Halil'in yağ maskesi |
| DokumaV2.png | 2048, sRGB | DokumaV2 ve MetalV2 için ortak atlas |
| DokumaNormalV2.png | 2048, Normal Map | Kumaş örgüsü, dikiş, deri ve fırçalanmış metal |
| DokumaMaskeV2.png | 2048, sRGB kapalı | R pürüzsüzlük, G metalik |
| EldivenV2.png | 2048, sRGB | Kaosçu için TenV2 yuvasında alternatif yüzey |
| EldivenNormalV2.png | 2048, Normal Map | Kaosçu eldiveninin teğet uzayı normali |

Tenin renk çarpanını, hedef ten ve taban orta tonunu aynı renk uzayında bölerek elde edin. Halil'de B kanalına göre kahverengi-siyah yağ rengiyle karıştırın. Diğerlerinde B kanalını yok sayın. G kanalını arkadan gelen ışık ve bakış açısıyla birlikte kullanın. Kaosçu'da ten geçirgenliğini ve yağ maskesini kapatın. İnce eldiven vücut ağını kullanır. Ayrı Kaoscu ağında mont, manşet ve el sırtı koruması bulunur. Blender önizlemesi kendi ışığını ve malzemesini kullanır. Oyundaki shader geçişi bu paketin dışında.

## Kavramalar

`ArtSource/kollar_v2/KavramalarV2.json` içindeki `liste`, 10 adet `Kavrama` nesnesi içerir. Bir sarmalayıcıyla Unity'de okuyup aynı ada sahip girdileri değiştirerek mevcut listeyle birleştirin. Eski kayıtlar ve varsayılan tutuşlar korunur. Yeni pozlar oyun kodunun adları açıkça seçmesiyle devreye girer. `Kol.BukTek` durağan kök uzayına göre dönüş bekler. Buradaki quaternion'lar xyzw sırasındadır. Her elde işaret, orta, yüzük, serçe ve başparmağa üçer tane düşer.

```csharp
[System.Serializable]
class PozPaketi { public Kaos.Kollar.Kavrama[] liste; }
// Editör kurulumunda
var ekler = JsonUtility.FromJson<PozPaketi>(
    System.IO.File.ReadAllText("ArtSource/kollar_v2/KavramalarV2.json")).liste;
```

| Anahtar | Referans Transform | Kullanım |
|---|---|---|
| Tufek_Duz_SagEl | Tufek_SagEl | Gövde boyunca uzanan işaret parmağı |
| Tufek_Tetik_SagEl | Tufek_SagEl | Tetik pozuna kapanmış işaret parmağı |
| Tufek_Yan_SolEl | Tufek_SolEl | Yandan tutuş, başparmak üstte |
| Tufek_Alt_SolEl | Tufek_SolEl | Alttan tutuş |
| Tabanca_SagEl_V2 | Tabanca_SagEl | Tabanca kabzası |
| Tabanca_SolEl_V2 | Tabanca_SolEl | İkinci el desteği, başparmak ileride |
| Tufek_Sarjor_V2_SolEl | Tufek_Sarjor | Tüfek şarjörüyle hareket eder |
| Tabanca_Sarjor_V2_SolEl | Tabanca_Sarjor | Tabanca şarjörüyle hareket eder |
| Tufek_Kurma_SolEl | Tufek_Govde | Kurma temas pozu |
| Tabanca_Surgu_SolEl | Tabanca_Surgu | Sürgüyle birlikte hareket eder |

Tüfek modelinde kurma kolu ayrı bir Transform olarak gelmiyor. Poz Tufek_Govde yerel uzayında. Hareket verilecekse başlangıçta gövdeyle aynı koordinat sisteminde bir yardımcı Transform kullanın. Tüfekte V2 tetik pozları arasında işaret parmağının üç dönüşünü harmanlarken mevcut ek tetik bükümünü ayrıca uygulamak parmağı gereğinden fazla büker. Poz dosyasındaki bilek konumları metre cinsinden. Dirsek vektörü konum bilgisi taşımaz.

## Tekrar üretme

Proje kökünden çalıştırılır. Kaynak iskelet ve eski tutuşlar yalnız okunur. `atlas.py` için Python, numpy ve opencv-python gerekir. Blender tarafında 5.3 kullanıldı. Önce test etmek için model üretimini ayrı bir çalışma kopyasında çalıştırabilirsiniz.

```powershell
python ArtSource/kollar_v2/atlas.py
python ArtSource/kollar_v2/pozlar.py
blender -b --factory-startup --python-exit-code 1 -P ArtSource/kollar_v2/model.py
blender -b --factory-startup --python-exit-code 1 -P ArtSource/kollar_v2/kontrol.py
blender -b --factory-startup --python-exit-code 1 -P ArtSource/kollar_v2/bak.py -- acik yumruk tufek tabanca Riza Deniz Baran Halil Kaoscu duz tetik alt
```

`kontrol.py` iki FBX'i yeniden alır. Kemiklerin ad, ebeveyn, konum ve yönlerini, üçgen sınırını, sağ-sol ağırlıkları, UV sınırlarını, kapalı ten yüzeyini, doku boyutlarını ve JSON dönüşlerini sınar. `bak.py` çıktıları `Logs/Kareler/eller/` altındadır. `hizli` seçeneği yarım çözünürlükte ara görüntü yazar. Hareket sırasında model temasları, silah geçişleri ve karakter renkleri Unity Play testinde ayrıca kontrol edilmelidir.
