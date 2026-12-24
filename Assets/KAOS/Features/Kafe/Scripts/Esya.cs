using UnityEngine;

namespace Kaos.Kafe
{
    public enum EsyaTuru { Fincan, TurkFincan, Kol, Surahi, Cezve, Kruvasan, Kek }

    public enum Icecek { Bos, Su, SicakSut, Espresso, DubleEspresso, Americano, Latte, Cappuccino, TurkKahvesi }

    /// <summary>Kafedeki tek bir eşyanın durumu. Elden tezgâha geçerken aynı nesne taşınır, görünüm bundan çizilir.</summary>
    public class Esya
    {
        public const float YanikDerece = 80f;

        public readonly EsyaTuru Tur;

        // Fincanlar
        public int Shot;
        public bool Su;
        public float Sut;
        public bool TurkKahvesi;
        public int Seker;
        /// <summary>İçeceğin fincandaki seviyesi, 0-1. Yiyecekte kalan kısım.</summary>
        public float Seviye;
        /// <summary>Türk kahvesi veya süt köpüğünün güzelliği, 0-1.</summary>
        public float Kopuk;
        public LatteYuzeyi Yuzey;
        /// <summary>Latte art puanı, 0-100.</summary>
        public int Puan;
        public bool Icildi;

        // Espresso kolu
        public bool Toz;
        public bool Posa;

        // Sürahi ve cezve
        public float Derece = 5f;
        public bool Kahve;
        public float Kabarma;
        public bool Tasti;

        public Esya(EsyaTuru tur)
        {
            Tur = tur;
            if (Yiyecek) Seviye = 1f;
        }

        public bool Yiyecek => Tur is EsyaTuru.Kruvasan or EsyaTuru.Kek;
        public bool Kap => Tur is EsyaTuru.Fincan or EsyaTuru.TurkFincan;
        public bool BosKap => Kap && Icerik == Icecek.Bos;
        public bool SutHazir => Tur == EsyaTuru.Surahi && Sut > 0f && Derece >= 50f && Derece < YanikDerece;
        public bool CezveHazir => Tur == EsyaTuru.Cezve && Kahve && Su && Kabarma > 0.55f;
        public bool Temiz => !Kahve && !Su && Sut <= 0f && !Toz && !Posa && Seker == 0 && BosVeyaKapDegil && !Icildi;
        bool BosVeyaKapDegil => !Kap || BosKap;

        public Icecek Icerik
        {
            get
            {
                if (TurkKahvesi) return Icecek.TurkKahvesi;
                if (Sut > 0f && Shot > 0) return Kopuk > 0.6f ? Icecek.Cappuccino : Icecek.Latte;
                if (Sut > 0f) return Icecek.SicakSut;
                if (Shot > 0 && Su) return Icecek.Americano;
                if (Shot > 0) return Shot > 1 ? Icecek.DubleEspresso : Icecek.Espresso;
                return Su ? Icecek.Su : Icecek.Bos;
            }
        }

        public string Ad => Tur switch
        {
            EsyaTuru.Kol => Toz ? "Dolu kol" : Posa ? "Kullanılmış kol" : "Boş kol",
            EsyaTuru.Surahi => Sut <= 0f ? "Boş sürahi" : $"Süt ({Derece:F0}°)",
            EsyaTuru.Cezve => CezveHazir ? "Pişmiş kahve" : "Cezve",
            EsyaTuru.Kruvasan => "Kruvasan",
            EsyaTuru.Kek => "Çikolatalı pasta",
            _ => Seviye > 0f ? IcecekAdi(Icerik, Seker) : Icildi ? "Boş fincan" : Tur == EsyaTuru.TurkFincan ? "Küçük fincan" : "Fincan",
        };

        public static string IcecekAdi(Icecek icecek, int seker = 0) => icecek switch
        {
            Icecek.Su => "Sıcak su",
            Icecek.SicakSut => "Sıcak süt",
            Icecek.Espresso => "Espresso",
            Icecek.DubleEspresso => "Duble espresso",
            Icecek.Americano => "Americano",
            Icecek.Latte => "Latte",
            Icecek.Cappuccino => "Cappuccino",
            Icecek.TurkKahvesi => $"{SekerAdi(seker)} Türk kahvesi",
            _ => "Fincan",
        };

        public static string SekerAdi(int seker) => seker switch { 0 => "Sade", 1 => "Az şekerli", 2 => "Orta şekerli", _ => "Şekerli" };

        /// <summary>Elde tutarken ekranın altında çıkan ipucu: sıradaki adım.</summary>
        public string Ipucu
        {
            get
            {
                switch (Tur)
                {
                    case EsyaTuru.Kol:
                        return Toz ? "Kolu espresso makinesine tak" : "Kolu turuncu değirmene götür";
                    case EsyaTuru.Surahi:
                        if (Sut <= 0f) return "Süt şişesinden doldur";
                        if (Derece >= YanikDerece) return "Süt yandı! Evyeye dök, yeniden doldur";
                        return SutHazir ? "Espressolu fincana dök, latte art seni bekliyor" : "Makinenin buhar çubuğunda ısıt (latte 55-65°, cappuccino 65-75°)";
                    case EsyaTuru.Cezve:
                        if (CezveHazir) return "Küçük fincana dök";
                        if (!Su) return "Cezveye su koy";
                        return !Kahve ? "Kahve kavanozundan kahve ekle" : $"{SekerAdi(Seker)}. Şeker ekle veya cezveyi kuma göm";
                    case EsyaTuru.Kruvasan:
                    case EsyaTuru.Kek:
                        return "Sol tık: ye";
                }
                if (Seviye > 0f) return Icerik == Icecek.Espresso || Icerik == Icecek.DubleEspresso ? "Sol tık: iç   ·   Tezgâha koyup üstüne süt dökebilirsin" : "Sol tık: iç";
                if (Icildi) return Tur == EsyaTuru.TurkFincan && TurkKahvesi ? "Sol tık: fincanı kapat, falına bak" : "Evyeye veya rafa bırak";
                return Tur == EsyaTuru.TurkFincan ? "Tezgâha koy, cezveden Türk kahvesi dök" : "Espresso makinesinin altına koy";
            }
        }
    }
}
