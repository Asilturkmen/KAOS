using System;
using System.Collections.Generic;
using System.IO;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// Limitsiz Texas Hold'em, 6 kişilik, 10/20. Yan potlar, en az artırma ve kısa all-in'in bahsi yeniden açmaması kuralı vardır.
    /// Masada en az bir insan varken oyun döner; boş yerleri kurpiyenin oyuncuları (PokerBotu) dört kişiye tamamlar.
    /// </summary>
    public class Poker : Masa
    {
        public enum Bolum : byte { Bekle, Flopsuz, Flop, Turn, River, Acilis, Sonuc }
        public const byte Giris = 1, Cekil = 2, Gor = 3, Artir = 4;
        public const int Kucuk = 10, Buyuk = 20, EnAzGiris = 400, EnCokGiris = 4000, HedefKisi = 4;
        const float SiraSuresi = 30f, SokakArasi = 1.3f, SonucSuresi = 5.5f, ElArasi = 1.5f;

        public class Oyuncu : Koltuk
        {
            public int Yigin;
            /// <summary>Bu turda öne sürdüğü.</summary>
            public int Onunde;
            /// <summary>Bu elde toplam koyduğu.</summary>
            public int Toplam;
            public readonly byte[] El = { Kart.Kapali, Kart.Kapali };
            /// <summary>Bu elde kart aldı ve çekilmedi.</summary>
            public bool Elde;
            public bool KartVar;
            /// <summary>Son yaptığı, masada adının yanında görünür.</summary>
            public string Hareket = "";
            public int Kazanc;
            // yalnızca oyunu yürütende
            internal bool Oynadi, Gidiyor;
            internal int Bekleyen, Yatirilan;
            internal PokerBotu Bot;
            public bool BotMu => Kim is < 0 and > -100;
            public bool HepsiIcerde => Elde && Yigin == 0;
        }

        public readonly Oyuncu[] Oyuncular = { new(), new(), new(), new(), new(), new() };
        public readonly List<byte> Yer5 = new();
        public Bolum Durum;
        public int Dagitici = -1, Sira = -1;
        public int EnYuksek, SonArtis = Buyuk;
        /// <summary>Botlar otursun mu? Denemelerde kapatılır.</summary>
        public bool BotlarAcik = true;
        readonly Deste deste;
        double sonraki;
        bool acik;

        public Poker() => deste = new Deste(1, zar);
        public Deste Kartlar => deste;
        internal Zar Sans => zar;

        public override int KoltukSayisi => Oyuncular.Length;
        public override Koltuk Yer(int i) => Oyuncular[i];
        public bool ElVar => Durum is not Bolum.Bekle and not Bolum.Sonuc;
        public int Pot { get { var t = 0; foreach (var o in Oyuncular) t += o.Toplam; return t; } }

        // ------------------------------------------------------------ oturma
        // insan, botun yerine de oturabilir: bot elin sonunda kalkar
        protected override bool Oturabilir(int k) => !Oyuncular[k].Dolu && !Oyuncular[k].KartVar;

        protected override void Oturdu(int k)
        {
            var o = Oyuncular[k];
            o.Yigin = o.Onunde = o.Toplam = o.Bekleyen = o.Yatirilan = 0;
            o.Elde = o.KartVar = o.Gidiyor = false;
            o.Hareket = "";
        }

        public override void Kalk(long kim)
        {
            var i = Yeri(kim);
            if (i < 0) return;
            var o = Oyuncular[i];
            Degisti = true;
            if (ElVar && o.Elde)
            {
                // koyduğu ortada kalır, kalanı hemen alır; yeri el bitince boşalır
                o.Elde = false;
                o.Hareket = "Kalktı";
                o.Gidiyor = true;
                Hesapla(o);
                if (Sira == i) SiraGecir();
                else if (Eldekiler() <= 1) TurBitti();
                return;
            }
            Hesapla(o);
            if (ElVar && o.Toplam > 0) { o.Gidiyor = true; return; }
            Bosalt(o);
        }

        void Hesapla(Oyuncu o)
        {
            if (o.Kim >= 0 && (o.Yatirilan > 0 || o.Yigin + o.Bekleyen > 0)) Ode(o.Kim, o.Yigin + o.Bekleyen, o.Yatirilan);
            o.Yigin = o.Bekleyen = o.Yatirilan = 0;
            o.Kim = o.Kim >= 0 ? Ayrilan : o.Kim;
        }

        /// <summary>El bitene kadar koltuğu tutan, artık kimsenin olmayan kimlik.</summary>
        const long Ayrilan = long.MinValue + 1;

        static void Bosalt(Oyuncu o)
        {
            o.Kim = Bos;
            o.Ad = o.Hareket = "";
            o.Bot = null;
            o.Yigin = o.Onunde = o.Toplam = o.Kazanc = 0;
            o.Elde = o.KartVar = o.Gidiyor = false;
        }

        // ------------------------------------------------------------ hamleler
        public int GormekIcin(Oyuncu o) => Math.Min(EnYuksek - o.Onunde, o.Yigin);
        /// <summary>Artırınca önünde olması gereken en az çip.</summary>
        public int EnAzArtir(Oyuncu o) => Math.Min(EnYuksek + SonArtis, o.Onunde + o.Yigin);
        public int EnCokArtir(Oyuncu o) => o.Onunde + o.Yigin;
        /// <summary>Kısa all-in'den sonra sırası daha önce geçmiş olan yalnızca görebilir.</summary>
        public bool Artirabilir(Oyuncu o) => !o.Oynadi && o.Onunde + o.Yigin > EnYuksek && Rakipler(o) > 0;

        int Rakipler(Oyuncu o) { var n = 0; foreach (var x in Oyuncular) if (x != o && x.Elde && x.Yigin > 0) n++; return n; }

        public override void Komut(long kim, byte komut, int deger, int ek)
        {
            var i = Yeri(kim);
            var o = i >= 0 ? Oyuncular[i] : null;
            if (komut == Giris)
            {
                deger = Math.Max(0, deger);
                if (o == null || deger == 0 || o.Yigin + o.Bekleyen + deger > EnCokGiris || o.Yigin + o.Bekleyen + deger < EnAzGiris) { if (deger > 0) Ode(kim, deger, deger); return; }
                o.Yatirilan += deger;
                // el sürerken alınan çip sonraki elde masaya gelir
                if (ElVar && o.KartVar) o.Bekleyen += deger;
                else o.Yigin += deger;
                Degisti = true;
                return;
            }
            if (o == null || Sira != i || !ElVar) return;
            Oyna(i, komut, deger);
        }

        internal void Oyna(int i, byte komut, int deger)
        {
            var o = Oyuncular[i];
            switch (komut)
            {
                case Cekil when EnYuksek > o.Onunde:
                    o.Elde = false;
                    o.Hareket = "Çekildi";
                    break;
                case Artir when Artirabilir(o):
                    var hedef = Math.Min(Math.Max(deger, EnAzArtir(o)), EnCokArtir(o));
                    var artis = hedef - EnYuksek;
                    var ilk = EnYuksek == 0;
                    Koy(o, hedef - o.Onunde);
                    if (artis >= SonArtis)
                    {
                        SonArtis = artis;
                        foreach (var x in Oyuncular) x.Oynadi = false;
                    }
                    EnYuksek = hedef;
                    o.Hareket = o.Yigin == 0 ? $"Hepsi: {hedef}" : ilk ? $"Bahis: {hedef}" : $"Artırdı: {hedef}";
                    break;
                default:
                    var gor = GormekIcin(o);
                    Koy(o, gor);
                    o.Hareket = gor == 0 ? "Pas" : o.Yigin == 0 ? "Hepsiyle gördü" : "Gördü";
                    break;
            }
            o.Oynadi = true;
            Degisti = true;
            SiraGecir();
        }

        static void Koy(Oyuncu o, int n)
        {
            n = Math.Min(n, o.Yigin);
            o.Yigin -= n;
            o.Onunde += n;
            o.Toplam += n;
        }

        int Eldekiler() { var n = 0; foreach (var o in Oyuncular) if (o.Elde) n++; return n; }

        void SiraGecir()
        {
            if (Eldekiler() <= 1) { TurBitti(); return; }
            for (var k = 1; k <= Oyuncular.Length; k++)
            {
                var i = (Sira + k) % Oyuncular.Length;
                var o = Oyuncular[i];
                if (!o.Elde || o.Yigin == 0) continue;
                if (o.Onunde < EnYuksek || !o.Oynadi && Rakipler(o) > 0) { SiraVer(i); return; }
            }
            TurBitti();
        }

        void SiraVer(int i)
        {
            Sira = i;
            Bitis = Saat + SiraSuresi;
            sonraki = Saat + .8 + zar.Oran() * 1.2;   // bot düşünüyor
            Degisti = true;
        }

        void TurBitti()
        {
            Sira = -1;
            foreach (var o in Oyuncular) { o.Onunde = 0; o.Oynadi = false; if (o.Elde && !o.HepsiIcerde) o.Hareket = ""; }
            EnYuksek = 0;
            SonArtis = Buyuk;
            Degisti = true;
            if (Eldekiler() <= 1) { Bitir(false); return; }
            var oynayabilen = 0;
            foreach (var o in Oyuncular) if (o.Elde && o.Yigin > 0) oynayabilen++;
            acik = oynayabilen <= 1;   // artık bahis yok: eller açılır, kalan kartlar gelir
            sonraki = Saat + SokakArasi;
            Bitis = sonraki;
            if (Durum == Bolum.River) Durum = Bolum.Acilis;
        }

        void SonrakiSokak()
        {
            Durum++;
            deste.Cek();   // yakılan kart
            for (var i = Durum == Bolum.Flop ? 3 : 1; i > 0; i--) Yer5.Add(deste.Cek());
            Sira = Dagitici;
            SiraGecir();
        }

        // ------------------------------------------------------------ elin başı ve sonu
        public override void Adim()
        {
            switch (Durum)
            {
                case Bolum.Bekle:
                    if (Saat < sonraki) return;
                    sonraki = Saat + .5;
                    BotlariAyarla();
                    if (Hazir() >= 2 && InsanVar()) Basla();
                    return;
                case Bolum.Sonuc:
                    if (Saat >= Bitis) Topla();
                    return;
            }
            if (Sira < 0)
            {
                if (Saat < sonraki) return;
                if (Durum == Bolum.Acilis) Bitir(true);
                else SonrakiSokak();
                return;
            }
            var o = Oyuncular[Sira];
            if (o.Bot != null) { if (Saat >= sonraki) o.Bot.Oyna(this, Sira); }
            else if (Saat >= Bitis) Oyna(Sira, EnYuksek > o.Onunde ? Cekil : Gor, 0);
        }

        bool InsanVar() { foreach (var o in Oyuncular) if (o.Dolu && o.Kim >= 0 && o.Yigin > 0) return true; return !BotlarAcik; }
        int Hazir() { var n = 0; foreach (var o in Oyuncular) if (o.Dolu && o.Yigin > 0) n++; return n; }

        void BotlariAyarla()
        {
            if (!BotlarAcik) return;
            int insan = 0, bot = 0;
            foreach (var o in Oyuncular) if (o.BotMu) bot++; else if (o.Dolu) insan++;
            var gerek = insan == 0 ? 0 : Math.Max(0, HedefKisi - insan);
            for (var i = 0; i < Oyuncular.Length && bot > gerek; i++)
                if (Oyuncular[i].BotMu) { Bosalt(Oyuncular[i]); bot--; Degisti = true; }
            for (; bot < gerek; bot++)
            {
                var bos = new List<int>();
                for (var i = 0; i < Oyuncular.Length; i++) if (!Oyuncular[i].Dolu) bos.Add(i);
                if (bos.Count == 0) return;
                var o = Oyuncular[bos[zar.At(bos.Count)]];
                PokerBotu b;
                do b = PokerBotu.Hepsi[zar.At(PokerBotu.Hepsi.Length)]; while (Array.Exists(Oyuncular, x => x.Bot == b));
                Bosalt(o);
                o.Kim = b.Kimlik;
                o.Ad = b.Ad;
                o.Bot = b;
                o.Yigin = 1000 + 100 * zar.At(11);
                Degisti = true;
            }
        }

        int Siradaki(int i)
        {
            do i = (i + 1) % Oyuncular.Length; while (!Oyuncular[i].KartVar);
            return i;
        }

        void Basla()
        {
            deste.Karistir();
            ElKur();
        }

        /// <summary>Deste hazırken eli başlatır.</summary>
        public void ElKur()
        {
            Yer5.Clear();
            acik = false;
            foreach (var o in Oyuncular)
            {
                o.KartVar = o.Elde = o.Dolu && o.Yigin > 0;
                o.Onunde = o.Toplam = o.Kazanc = 0;
                o.Oynadi = false;
                o.Hareket = "";
            }
            Dagitici = Siradaki(Math.Max(Dagitici, 0));
            // iki kişide küçük kör dağıtıcıdadır ve flop'tan önce ilk o oynar
            var ikili = Eldekiler() == 2;
            var k = ikili ? Dagitici : Siradaki(Dagitici);
            var b = Siradaki(k);
            for (var tur = 0; tur < 2; tur++)
                for (int n = Eldekiler(), i = k; n > 0; n--, i = Siradaki(i)) Oyuncular[i].El[tur] = deste.Cek();
            Koy(Oyuncular[k], Kucuk);
            Koy(Oyuncular[b], Buyuk);
            Oyuncular[k].Hareket = "Küçük kör";
            Oyuncular[b].Hareket = "Büyük kör";
            EnYuksek = Buyuk;
            SonArtis = Buyuk;
            Durum = Bolum.Flopsuz;
            Sira = b;
            Degisti = true;
            SiraGecir();
        }

        void Bitir(bool acilis)
        {
            foreach (var (miktar, hak) in Potlar(Oyuncular))
            {
                var kazanan = hak;
                if (hak.Count > 1)
                {
                    var en = -1;
                    kazanan = new List<int>();
                    foreach (var i in hak)
                    {
                        var p = Puani(i);
                        if (p > en) { en = p; kazanan.Clear(); }
                        if (p == en) kazanan.Add(i);
                    }
                }
                // bölünmeyen çip dağıtıcının soluna en yakın olana
                kazanan.Sort((x, y) => Uzak(x).CompareTo(Uzak(y)));
                for (var j = 0; j < kazanan.Count; j++) Oyuncular[kazanan[j]].Kazanc += miktar / kazanan.Count + (j < miktar % kazanan.Count ? 1 : 0);
            }
            foreach (var o in Oyuncular)
            {
                o.Yigin += o.Kazanc;
                if (o.Kazanc > 0) o.Hareket = $"+{o.Kazanc}";
            }
            acik = acilis;
            Durum = Bolum.Sonuc;
            Bitis = Saat + (acilis ? SonucSuresi : 3.5f);
            Sira = -1;
            Degisti = true;
        }

        int Uzak(int i) => (i - Dagitici - 1 + Oyuncular.Length) % Oyuncular.Length;

        public int Puani(int i)
        {
            Span<byte> k = stackalloc byte[7];
            k[0] = Oyuncular[i].El[0];
            k[1] = Oyuncular[i].El[1];
            for (var j = 0; j < Yer5.Count; j++) k[j + 2] = Yer5[j];
            return PokerEli.Puan(k.Slice(0, 2 + Yer5.Count));
        }

        /// <summary>Ana pot ve yan potlar: her katman, o kadar koymuş ve çekilmemiş olanlarındır. Karşılıksız fazla, koyana döner.</summary>
        public static List<(int miktar, List<int> hak)> Potlar(IReadOnlyList<Oyuncu> o)
        {
            var sonuc = new List<(int miktar, List<int> hak)>();
            for (var alt = 0; ;)
            {
                var ust = int.MaxValue;
                foreach (var x in o) if (x.Toplam > alt) ust = Math.Min(ust, x.Toplam);
                if (ust == int.MaxValue) return sonuc;
                var miktar = 0;
                var hak = new List<int>();
                for (var i = 0; i < o.Count; i++)
                {
                    if (o[i].Toplam <= alt) continue;
                    miktar += ust - alt;
                    if (o[i].Elde) hak.Add(i);
                }
                alt = ust;
                // hakkı olanı kalmayan ya da hakları aynı olan katman bir öncekine eklenir
                if (sonuc.Count > 0 && (hak.Count == 0 || Ayni(sonuc[^1].hak, hak))) sonuc[^1] = (sonuc[^1].miktar + miktar, sonuc[^1].hak);
                else sonuc.Add((miktar, hak));
            }
        }

        static bool Ayni(List<int> a, List<int> b)
        {
            if (a.Count != b.Count) return false;
            for (var i = 0; i < a.Count; i++) if (a[i] != b[i]) return false;
            return true;
        }

        void Topla()
        {
            foreach (var o in Oyuncular)
            {
                o.Onunde = o.Toplam = o.Kazanc = 0;
                o.Elde = o.KartVar = false;
                o.El[0] = o.El[1] = Kart.Kapali;
                o.Hareket = "";
                o.Yigin += o.Bekleyen;
                o.Bekleyen = 0;
                if (o.Gidiyor || o.Kim == Ayrilan) Bosalt(o);
                // biten bot masadan kalkar, çok kazanan parasını alıp gider; yerine başkası oturur
                else if (o.BotMu && (o.Yigin < Buyuk * 5 || o.Yigin > 6000)) Bosalt(o);
            }
            Yer5.Clear();
            Durum = Bolum.Bekle;
            sonraki = Saat + ElArasi;
            Degisti = true;
        }

        // ------------------------------------------------------------ gönderme
        /// <summary>Kapalı kartlar yalnızca sahibine gönderilir; el açılınca herkese.</summary>
        public override void Yaz(BinaryWriter y, long kime)
        {
            y.Write((byte)Durum);
            y.Write((sbyte)Dagitici);
            y.Write((sbyte)Sira);
            y.Write(EnYuksek);
            y.Write(SonArtis);
            SureYaz(y);
            y.Write((byte)Yer5.Count);
            foreach (var k in Yer5) y.Write(k);
            foreach (var o in Oyuncular)
            {
                KoltukYaz(y, o);
                if (!o.Dolu) continue;
                y.Write(o.Yigin + o.Bekleyen);
                y.Write(o.Onunde);
                y.Write(o.Toplam);
                y.Write(o.Kazanc);
                y.Write((byte)((o.Elde ? 1 : 0) | (o.KartVar ? 2 : 0) | (o.Oynadi ? 4 : 0)));
                var goster = o.Kim == kime && o.KartVar || acik && o.Elde;
                y.Write(goster ? o.El[0] : Kart.Kapali);
                y.Write(goster ? o.El[1] : Kart.Kapali);
                y.Write(o.Hareket);
            }
        }

        public override void Oku(BinaryReader r)
        {
            Durum = (Bolum)r.ReadByte();
            Dagitici = r.ReadSByte();
            Sira = Math.Min((int)r.ReadSByte(), Oyuncular.Length - 1);
            EnYuksek = r.ReadInt32();
            SonArtis = r.ReadInt32();
            SureOku(r);
            Yer5.Clear();
            for (int n = r.ReadByte(), i = 0; i < n && i < 5; i++) Yer5.Add(r.ReadByte());
            foreach (var o in Oyuncular)
            {
                KoltukOku(r, o);
                if (!o.Dolu) { Bosalt(o); continue; }
                o.Yigin = r.ReadInt32();
                o.Onunde = r.ReadInt32();
                o.Toplam = r.ReadInt32();
                o.Kazanc = r.ReadInt32();
                var b = r.ReadByte();
                o.Elde = (b & 1) != 0;
                o.KartVar = (b & 2) != 0;
                o.Oynadi = (b & 4) != 0;
                o.El[0] = r.ReadByte();
                o.El[1] = r.ReadByte();
                o.Hareket = r.ReadString();
            }
        }
    }
}
