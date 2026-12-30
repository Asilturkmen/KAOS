"""Kampüs kitinin ortak renk ve doku tablosu. Yeni renk gerekiyorsa listenin SONUNA ekle, sırayı bozma (sıra dokudaki yer demek)."""
RENK = dict(
    Beyaz=(238, 236, 230), BeyazKirli=(222, 219, 209), Krem=(233, 222, 198), Bej=(215, 197, 167), BejTas=(203, 187, 160), GriAcik=(201, 203, 204), Gri=(166, 169, 172), GriKoyu=(96, 100, 106),
    Antrasit=(58, 62, 69), Siyah=(36, 37, 41), Turuncu=(224, 120, 52), Somon=(226, 143, 106), Hardal=(223, 167, 62), Sari=(245, 209, 44), Mavi=(30, 114, 192), MaviKoyu=(26, 54, 112),
    MaviAcik=(126, 174, 208), Kirmizi=(192, 46, 42), Bordo=(122, 42, 46), Kiremit=(180, 86, 64), Pembe=(226, 174, 162), Seftali=(216, 152, 128), SariYesil=(208, 207, 152), YesilAcik=(150, 186, 128),
    Yesil=(56, 112, 72), Kahve=(112, 80, 58), Ahsap=(154, 108, 70), Turkuaz=(64, 162, 170), Beton=(180, 176, 168), BetonKoyu=(140, 136, 130), Metal=(152, 156, 161), Altin=(200, 164, 84),
    KahveKoyu=(74, 54, 44), Lacivert=(20, 34, 74), SariAcik=(240, 224, 160), Mor=(120, 70, 140), ZeytinYesil=(142, 150, 94), MaviGri=(116, 133, 156), MaviOkul=(24, 80, 158), TuruncuAcik=(228, 160, 98), PanelKahve=(186, 157, 130), Bakir=(196, 150, 122), BordoCati=(138, 84, 82), YesilKoyu=(30, 58, 44), Kil=(204, 142, 114), GriMavi=(138, 146, 156), AhsapAcik=(176, 128, 84), TuglaMor=(150, 96, 86), MorMavi=(66, 74, 176), LeylakGri=(152, 150, 160), TuruncuKoyu=(194, 86, 54), GriOrta=(118, 121, 127), MaviSoluk=(170, 194, 212), SeftaliAcik=(214, 176, 148), NovelKahve=(132, 76, 52),
    KoyuArduvaz=(84, 99, 114), BuzMavi=(200, 220, 234), CatiYesil=(110, 156, 96), TuruncuKil=(212, 126, 76), SeftaliSoluk=(232, 198, 168), YesilBej=(212, 210, 180),  # yurtlar, fotoğraftan ölçüldü (30 Aralık 2026)
)
SUTUN = 8  # palet 8 x 8 kutu
# Pencere dokusu 4 x 4 kutu, sıra: soldan sağa, yukarıdan aşağıya
PENCERE = ["ikili", "ikili_perde", "dortlu", "dar", "izgara", "uclu", "serit", "camduvar", "camkapi", "kapi", "parmaklik", "vitrin", "balkon", "dar_uzun", "koyu", "kucuk"]
# Metre ölçüsünde döşenen malzemeler (renk yerine bunların adı da verilebilir)
DOSEME = ["Kiremit_Cati", "KoyuKiremit_Cati", "DuzCati", "TasKaplama", "Tugla", "Trapez", "Parke", "TasDoseme", "Su", "Harita"]
# Çerçeve çizgileri: tip -> (dikey çizgiler 0..1, yatay çizgiler yukarıdan 0..1, kalınlık (kutu = 1024), renk). Doku da 3B çerçeve de bunu okur.
CERCEVE = dict(ikili=([0, .5, 1], [0, 1], 44, "Beyaz"), ikili_perde=([0, .5, 1], [0, 1], 44, "Beyaz"), dortlu=([0, .5, 1], [0, .34, 1], 46, "Beyaz"), dar=([0, 1], [0, .3, 1], 70, "Beyaz"), izgara=([0, .25, .5, .75, 1], [0, .25, .5, .75, 1], 30, "Beyaz"),
    uclu=([0, .333, .667, 1], [0, .3, 1], 34, "Beyaz"), serit=([0, .25, .5, .75, 1], [0, 1], 26, "Gri"), camduvar=([0, .5, 1], [0, .28, 1], 22, "Antrasit"), camkapi=([0, .5, 1], [0, .24, 1], 40, "GriAcik"), parmaklik=([0, .5, 1], [0, 1], 44, "Beyaz"),
    vitrin=([0, 1], [0, .2, 1], 26, "Antrasit"), balkon=([0, .5, 1], [0, 1], 52, "Beyaz"), dar_uzun=([0, 1], [0, .33, .66, 1], 80, "Beyaz"), koyu=([0, .5, 1], [0, .5, 1], 26, "Antrasit"), kucuk=([0, 1], [0, 1], 110, "Beyaz"))
