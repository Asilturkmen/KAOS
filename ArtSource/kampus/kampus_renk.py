"""Kampüs kitinin ortak renk ve doku tablosu. Yeni renk gerekiyorsa listenin SONUNA ekle, sırayı bozma (sıra dokudaki yer demek)."""
RENK = dict(
    Beyaz=(238, 236, 230), BeyazKirli=(222, 219, 209), Krem=(233, 222, 198), Bej=(215, 197, 167), BejTas=(203, 187, 160), GriAcik=(201, 203, 204), Gri=(166, 169, 172), GriKoyu=(96, 100, 106),
    Antrasit=(58, 62, 69), Siyah=(36, 37, 41), Turuncu=(224, 120, 52), Somon=(226, 143, 106), Hardal=(223, 167, 62), Sari=(245, 209, 44), Mavi=(30, 114, 192), MaviKoyu=(26, 54, 112),
    MaviAcik=(126, 174, 208), Kirmizi=(192, 46, 42), Bordo=(122, 42, 46), Kiremit=(180, 86, 64), Pembe=(226, 174, 162), Seftali=(216, 152, 128), SariYesil=(208, 207, 152), YesilAcik=(150, 186, 128),
    Yesil=(56, 112, 72), Kahve=(112, 80, 58), Ahsap=(154, 108, 70), Turkuaz=(64, 162, 170), Beton=(180, 176, 168), BetonKoyu=(140, 136, 130), Metal=(152, 156, 161), Altin=(200, 164, 84),
    KahveKoyu=(74, 54, 44), Lacivert=(20, 34, 74), SariAcik=(240, 224, 160), Mor=(120, 70, 140), ZeytinYesil=(142, 150, 94), MaviGri=(116, 133, 156), MaviOkul=(24, 80, 158), TuruncuAcik=(228, 160, 98), PanelKahve=(186, 157, 130), Bakir=(196, 150, 122), BordoCati=(138, 84, 82),
)
SUTUN = 8  # palet 8 x 8 kutu
# Pencere dokusu 4 x 4 kutu, sıra: soldan sağa, yukarıdan aşağıya
PENCERE = ["ikili", "ikili_perde", "dortlu", "dar", "izgara", "uclu", "serit", "camduvar", "camkapi", "kapi", "parmaklik", "vitrin", "balkon", "dar_uzun", "koyu", "kucuk"]
# Metre ölçüsünde döşenen malzemeler (renk yerine bunların adı da verilebilir)
DOSEME = ["Kiremit_Cati", "KoyuKiremit_Cati", "DuzCati", "TasKaplama", "Tugla", "Trapez", "Parke", "TasDoseme", "Su", "Harita"]
