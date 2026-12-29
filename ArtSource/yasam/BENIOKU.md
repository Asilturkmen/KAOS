# KAOS hayvan modelleri

Üretim Blender 5.3 ile yapıldı. Atlas betiği sistem Python'unda NumPy ve OpenCV kullanır. Bütün ağlar ve dokular bu depodaki betiklerden üretilir. Dış varlık gerekmez.

## Üretim ve kontrol

Komutları depo kökünde çalıştır. Blender PATH üzerinde değilse kendi kurulum yolunu kullan.

```powershell
$hedef = "Logs/Kareler/Hayvan"
blender -b --factory-startup --python-exit-code 1 -P ArtSource/kopek/kopek.py -- $hedef
blender -b --factory-startup --python-exit-code 1 -P ArtSource/yasam/kedi.py -- $hedef
blender -b --factory-startup --python-exit-code 1 -P ArtSource/yasam/kuslar.py -- $hedef
foreach ($ad in "Kopek","Kedi","Kuslar") {
    python ArtSource/yasam/atlas.py $hedef $ad
    blender -b --factory-startup --python-exit-code 1 -P ArtSource/yasam/kontrol.py -- $hedef $ad
}
```

Tek hayvan üzerinde çalışırken yalnız onun üretimini, atlasını ve kontrolünü çalıştırabilirsin. FBX ve PNG dosyalarını birlikte yenile. UV yerleşimi modele bağlıdır. Çalışma klasöründeki NPZ dosyaları ara veridir. Kontrol için üretilen resimlerin adında tire var. Bunlar oyuna girmez.

Köpeğin önceki FBX dosyasını çalışma klasörüne `Asil.fbx` adıyla koyarsan kontrol betiği kemik adlarını, üst bağlantıları ve bağ pozunu da karşılaştırır. Köpek ve kedide kontrol komutuna son argüman olarak `lod` verirsen üç mesafe modelini ayrı görüntüler. Kedi kontrolü ayrıca her karede zemine olan mesafeyi ve kliplerin döngü sınırlarını sınar.

## Unity

Köpek dosyaları `Features/Kopekler`, kedi ve kuş dosyaları `Features/Yasam` altında. Her özellikte FBX dosyaları `Models`, PNG dosyaları `Textures` klasörüne girer. Kedi ve köpekte normal haritası +Y, parlaklık haritası lineer ve R metal, A pürüzsüzlük. Renkler sRGB. Dokular clamp ve mipmap açık. Köpeğin tek malzemeye indirilmesi ve LODGroup kurulumu için KAOS menüsündeki Köpekleri Kur komutunu kullan.

`Kedi.fbx` içinde KediGovde, KediOrta ve KediUzak aynı iskeleti ve tek malzemeyi kullanır. Üç renk seçeneği KediSari, KediGri ve KediSiyahBeyaz. Generic iskeletin kökü Kok sabittir. Hareket klipleri yerinde oynar. Tek kayıt 30 fps, ilk ve son kareler dahil. Otur ve Uzan bekleme pozlarıdır.

| Klip | İlk kare | Son kare |
|---|---:|---:|
| Yuru | 0 | 24 |
| Kos | 25 | 39 |
| Otur | 40 | 130 |
| Yalan | 131 | 203 |
| Uzan | 204 | 294 |
| Bakin | 295 | 415 |

`Kuslar.fbx` içinde GuvercinDuran, GuvercinUcan, KargaDuran ve KargaUcan ile her birinin Uzak son ekli sürümü bulunur. Tek atlas Kuslar.png kullanılır. Mesh doğrudan çizilebilsin diye eksen dönüşümü köşelere uygulanır. Köşe renklerini lineer olarak al. R açık kanatta çırpma ağırlığı, G baş hareketi ağırlığıdır. Duran modelin kökü zeminde, uçan modelin kökü kanat hizasındadır.
