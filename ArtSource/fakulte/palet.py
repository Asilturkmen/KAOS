"""İç mekân renkleri: ad -> (renk, desen). Desen köşe renginin alfasında taşınır, KaosIcMekan.shader okur.
0 düz, 1 karo zemin, 2 asma tavan, 3 duvar boyası, 4 kendi ışığı, 5 ahşap, 6 halı, 7 fayans, 8 parlak"""
RENK = dict(Beyaz=("f4f4f0", 0), KarmaZemin=("cfc6b4", 1), Tavan=("f2f1ec", 2), DuvarKor=("efe9da", 3), DuvarOda=("f1ede2", 3), DuvarLab=("e4ebf0", 3), DuvarMor=("e9e4f0", 3), DuvarYesil=("e4ede0", 3), DuvarSicak=("f3e6d2", 3), Hali=("5a6f8c", 6), HaliKoyu=("4a4f66", 6),
    HaliYesil=("5c7a68", 6), Ahsap=("b98a5a", 5), AhsapKoyu=("7a4f32", 5), AhsapAcik=("d9b88a", 5), AhsapZemin=("b48a60", 5), Fayans=("e6ecec", 7), FayansMavi=("7fa6bd", 7), Siyah=("23252b", 0), Koyu=("3a3e48", 0), Gri=("8d939e", 0), AcikGri=("c6cad0", 0), Metal=("b4bac4", 8), Krom=("d6dae0", 8), Mavi=("2f5fb0", 0),
    Lacivert=("1f335f", 0), Petrol=("2c7a80", 0), Turuncu=("e08038", 0), Sari=("ecb22c", 0), Kirmizi=("c8342c", 0), Yesil=("4f9a52", 0), Yaprak=("4c8f3e", 0), YaprakAcik=("77b052", 0), Toprak=("5a4030", 0), Saksi=("e8e2d6", 0), Krem=("efe4cc", 0), Mor=("7352a8", 0), Porselen=("fafbfb", 8), Ayna=("a9c0cc", 8), CamKoyu=("2a3846", 8),
    Isik=("fffaf0", 4), IsikYesil=("6cf59a", 4), IsikKirmizi=("ff5a48", 4), IsikMavi=("62b4ff", 4), Pervaz=("fafaf6", 0), Denizlik=("dcd8cc", 0), Supurgelik=("8a7c68", 0), Karton=("bd9562", 0), Mermer=("ded8cc", 8), Pas=("a7643a", 0))
import colorsys
def renk(ad):
    """Köşe rengi (0..1, sRGB) + desen."""
    h, d = RENK[ad]; return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (d * 16 / 255,)
