# Gezilen bina içleri nasıl üretiliyor

Prime Living yurdu ve Bilgisayar Mühendisliği fakültesi. Her şey koddan çıkar: Blender odaları kurar, Cycles ışığı köşelere pişirir, Unity yerleştirir. Sahneye ışık eklenmez, doku dosyası yoktur (desenleri `Kaos/SalamisIc` çizer).

| Dosya | Ne yapar |
|---|---|
| `bina_kit.py` | `Parca`: delikli duvar (`dv`), döşeme, pencere, yatak, dolap, banyo, kapı kanadı. Dükkânların `ic_kit.py`'si üstüne kuruludur |
| `prime.py`, `prime_lobi.py` | Prime Living. Katlar aynı olduğu için tek kat üretilir, oyunda oyuncunun katına taşınır (`tasinir`) |
| `cmpe_plan.py` | Fakültenin planı: koridor, oda, kapı, dış kapı. Tek başına çalışınca çakışma denetimi yapar, plan resmini ve `cmpe_koridor.json`'u yazar |
| `cmpe_kabuk.py` | Kampüs kabuğunda bu plana göre delik açar, pencerelerin yerini `cmpe_pencere.json`'a yazar (`bolge_muhendislik.py` çağırır) |
| `cmpe.py`, `cmpe_zemin.py`, `cmpe_ortak.py`, `cmpe_esya.py` | Üst kat odaları / zemin kat odaları / koridor, merdiven, kapı, yerleşim / eşyalar. Üç kat da yerinde durur |
| `uret.py` | Parçaları pişirir, FBX ve yerleşim JSON'u yazar |
| `sesler.py` | Asansör sesleri |

Sıra (yollar mutlak, `G` geçici klasör, `B` = `Assets/KAOS/Features/BinaIci`):

    python cmpe_plan.py G/plan.png                                                       # yalnızca fakültenin planı değiştiyse, ardından:
    blender -b --factory-startup -P ../kampus/kampus_uret.py -- bolge_muhendislik.py --fbx .../Kampus/Models/Bina_Muhendislik.fbx
    blender -b --factory-startup -P uret.py -- cmpe --ara G --parca KOR0,DERS_KE --say 96   # değişen parçalar; birkaç Blender yan yana çalışabilir
    blender -b --factory-startup -P uret.py -- cmpe --ara G --fbx B/Models/Cmpe.fbx --json B/Data/Cmpe.json

Sonra Unity'de **KAOS > Kampüsü Kur** (kabuk değiştiyse) ve **KAOS > Bina İçlerini Kur**. Pişen parçalar `G` içinde durur: klasör boşsa `--fbx`'ten önce hepsi yeniden pişirilmelidir (yaklaşık 4 dakika).

Yeni bina: `PARCA`, `YOL` (her odada yürünecek yol, denetim için) ve `yerlesim()` veren bir modül yaz, `uret.py`'ye adını ver. `BinaIciKur` klasördeki bütün JSON'ları kurar.

## Öğrenilenler

- Oyuncu 0,8 m genişliğinde. Kapı en az 0,9 m, eşyalar arası yol en az 1 m olmalı. Sandalyeye çarpışma verme, oyuncu üstüne çıkıyor ya da takılıyor.
- Işık yüzün köşelerinde ölçülür. Bir duvar şeridinin bütün köşeleri pervaz, süpürgelik ya da denizlik arkasında kalırsa şerit simsiyah olur; `dv` bu yüzden kenarların dışına ek köşe koyar.
- Her parça tek başına pişer, komşu parçanın lambasını görmez. İki parçaya bölünen hacimde (merdiven boşluğu) karşı tarafın ışığını `lamba` ile taklit et.
- Kabuk tek yüzlüdür: içeriden bakınca görünmez, bu yüzden pencere deliğinden dışarısı görünür. İç duvarın dışında kalan yeri kapatmayı unutma.
