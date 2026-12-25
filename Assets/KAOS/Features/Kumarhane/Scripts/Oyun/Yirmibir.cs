using System;
using System.Collections.Generic;
using System.IO;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// 21 masası: altı deste, krupiye her 17'de durur, 21 (as ve onluk) 3'e 2 öder, ilk iki kartta ikiye katlanır, eş kartlar
    /// dört ele kadar bölünür, bölünen aslara birer kart gelir. Kusursuz oynayana karşı kasanın payı yaklaşık binde 4'tür.
    /// </summary>
    public class Yirmibir : Masa
    {
        public enum Bolum : byte { Bahis, Dagitim, Oyun, Krupiye, Sonuc }
        public const byte Bahis = 1, Geri = 2, Hazir = 3, Cek = 4, Dur = 5, Katla = 6, Bol = 7;
        public const int EnAz = 10, EnCok = 1000, EnCokEl = 4;
        const float BahisSuresi = 15f, SiraSuresi = 25f, KartArasi = .38f, KrupiyeArasi = .85f, SonucSuresi = 5f;

        public class El
        {
            public readonly List<byte> Kartlar = new();
            public int Bahis;
            public bool Bitti;
            /// <summary>Sonuç bölümünde ödenen çip, bahis dahil.</summary>
            public int Odenen;
        }

        public class Oyuncu : Koltuk
        {
            public readonly List<El> Eller = new();
            /// <summary>Kartlar dağıtılmadan önce konan.</summary>
            public int Bahis;
            public bool Hazir;
            /// <summary>Kalkan oyuncunun eli sonuna kadar bu kimlikle ödenir.</summary>
            public long Sahip = Bos;
        }

        public readonly Oyuncu[] Oyuncular = { new(), new(), new(), new() };
        public readonly List<byte> Krupiye = new();
        public Bolum Durum;
        public int Sira = -1, SiradakiEl;
        readonly Deste deste;
        double sonraki;
        int dagitilan;

        public Yirmibir() => deste = new Deste(6, zar);
        /// <summary>Yalnızca denemeler için.</summary>
        public Deste Kartlar => deste;

        public override int KoltukSayisi => Oyuncular.Length;
        public override Koltuk Yer(int i) => Oyuncular[i];
        protected override bool Oturabilir(int k) => !Oyuncular[k].Dolu && Oyuncular[k].Eller.Count == 0;

        // ------------------------------------------------------------ sayma
        /// <summary>Elin toplamı. yumusak: as 11 sayılıyor.</summary>
        public static int Topla(IReadOnlyList<byte> el, out bool yumusak)
        {
            int t = 0, as_ = 0;
            foreach (var k in el)
            {
                if (k == Kart.Kapali) continue;
                var d = Deger(k);
                t += d;
                if (d == 1) as_++;
            }
            yumusak = as_ > 0 && t <= 11;
            return yumusak ? t + 10 : t;
        }

        /// <summary>As 1, resimler 10.</summary>
        public static int Deger(byte k) => Kart.Deger(k) == 12 ? 1 : Math.Min(Kart.Deger(k) + 2, 10);
        public static int Topla(IReadOnlyList<byte> el) => Topla(el, out _);
        public static bool Dogal(IReadOnlyList<byte> el) => el.Count == 2 && Topla(el) == 21;

        public El Oynayan => Durum == Bolum.Oyun && Sira >= 0 && SiradakiEl < Oyuncular[Sira].Eller.Count ? Oyuncular[Sira].Eller[SiradakiEl] : null;
        public static bool Katlanir(Oyuncu o, El e) => e != null && e.Kartlar.Count == 2 && !e.Bitti;
        public static bool Bolunur(Oyuncu o, El e) => e != null && e.Kartlar.Count == 2 && !e.Bitti && o.Eller.Count < EnCokEl && Deger(e.Kartlar[0]) == Deger(e.Kartlar[1]);

        // ------------------------------------------------------------ oyuncular
        public override void Kalk(long kim)
        {
            var i = Yeri(kim);
            if (i < 0) return;
            var o = Oyuncular[i];
            if (Durum == Bolum.Bahis && o.Bahis > 0) { Ode(kim, o.Bahis, o.Bahis); o.Bahis = 0; }
            o.Kim = Bos;
            o.Hazir = false;
            if (Durum is Bolum.Dagitim or Bolum.Oyun) foreach (var e in o.Eller) e.Bitti = true;
            if (Durum == Bolum.Oyun && Sira == i) Ilerle();
            Degisti = true;
        }

        public override void Komut(long kim, byte komut, int deger, int ek)
        {
            var i = Yeri(kim);
            var o = i >= 0 ? Oyuncular[i] : null;
            var para = komut is Bahis or Katla or Bol ? Math.Max(0, deger) : 0;
            if (o == null || !Uygula(i, o, komut, para)) { if (para > 0) Ode(kim, para, para); }
            else Degisti = true;
        }

        bool Uygula(int i, Oyuncu o, byte komut, int para)
        {
            switch (komut)
            {
                case Bahis:
                    if (Durum != Bolum.Bahis || o.Hazir || para < EnAz || o.Bahis + para > EnCok) return false;
                    if (!BahisVar()) Bitis = Saat + BahisSuresi;
                    o.Bahis += para;
                    return true;
                case Geri:
                    if (Durum != Bolum.Bahis || o.Bahis == 0) return false;
                    Ode(o.Kim, o.Bahis, o.Bahis);
                    o.Bahis = 0;
                    o.Hazir = false;
                    return true;
                case Hazir:
                    if (Durum != Bolum.Bahis || o.Bahis == 0) return false;
                    o.Hazir = true;
                    return true;
            }
            var e = Sira == i ? Oynayan : null;
            if (e == null || e.Bitti) return false;
            switch (komut)
            {
                case Cek:
                    KartVer(e);
                    break;
                case Dur:
                    e.Bitti = true;
                    break;
                case Katla:
                    if (!Katlanir(o, e) || para != e.Bahis) return false;
                    e.Bahis += para;
                    KartVer(e);
                    e.Bitti = true;
                    break;
                case Bol:
                    if (!Bolunur(o, e) || para != e.Bahis) return false;
                    var yeni = new El { Bahis = para };
                    yeni.Kartlar.Add(e.Kartlar[1]);
                    e.Kartlar.RemoveAt(1);
                    o.Eller.Insert(SiradakiEl + 1, yeni);
                    var aslar = Deger(e.Kartlar[0]) == 1;
                    KartVer(e);
                    KartVer(yeni);
                    if (aslar) e.Bitti = yeni.Bitti = true;
                    break;
                default: return false;
            }
            Bitis = Saat + SiraSuresi;
            if (e.Bitti) Ilerle();
            return true;
        }

        void KartVer(El e)
        {
            e.Kartlar.Add(deste.Cek());
            if (Topla(e.Kartlar) >= 21) e.Bitti = true;
        }

        bool BahisVar() { foreach (var o in Oyuncular) if (o.Bahis > 0) return true; return false; }

        // ------------------------------------------------------------ akış
        public override void Adim()
        {
            switch (Durum)
            {
                case Bolum.Bahis:
                    if (!BahisVar()) return;
                    var hepsi = true;
                    foreach (var o in Oyuncular) if (o.Dolu && !o.Hazir) hepsi = false;
                    if (hepsi || Saat >= Bitis) Basla();
                    break;
                case Bolum.Dagitim:
                    if (Saat >= sonraki) Dagit();
                    break;
                case Bolum.Oyun:
                    if (Saat < Bitis) return;
                    if (Oynayan != null) Oynayan.Bitti = true;
                    Ilerle();
                    break;
                case Bolum.Krupiye:
                    if (Saat >= sonraki) KrupiyeOyna();
                    break;
                case Bolum.Sonuc:
                    if (Saat >= Bitis) Topla();
                    break;
            }
        }

        void Basla()
        {
            if (deste.Kullanilan > .75f) deste.Karistir();
            Krupiye.Clear();
            foreach (var o in Oyuncular)
            {
                o.Eller.Clear();
                if (o.Bahis == 0) continue;
                o.Eller.Add(new El { Bahis = o.Bahis });
                o.Sahip = o.Kim;
                o.Bahis = 0;
            }
            Durum = Bolum.Dagitim;
            dagitilan = 0;
            sonraki = Saat;
            Degisti = true;
        }

        /// <summary>Kartlar tek tek, iki tur döner; krupiyenin ikinci kartı kapalıdır.</summary>
        void Dagit()
        {
            var alan = new List<List<byte>>();
            foreach (var o in Oyuncular) if (o.Eller.Count > 0) alan.Add(o.Eller[0].Kartlar);
            alan.Add(Krupiye);
            if (dagitilan < alan.Count * 2)
            {
                alan[dagitilan % alan.Count].Add(deste.Cek());
                dagitilan++;
                sonraki = Saat + KartArasi;
                Degisti = true;
                return;
            }
            Degisti = true;
            Durum = Bolum.Oyun;
            foreach (var o in Oyuncular)
                foreach (var e in o.Eller) if (!o.Dolu || Dogal(e.Kartlar)) e.Bitti = true;
            Sira = 0;
            SiradakiEl = 0;
            // krupiye as ya da onlukla açtıysa kapalı kartına bakar; 21'i varsa el hemen biter
            if (Dogal(Krupiye)) KrupiyeyeGec();
            else Ilerle();
        }

        void Ilerle()
        {
            for (; Sira < Oyuncular.Length; Sira++, SiradakiEl = 0)
                for (; SiradakiEl < Oyuncular[Sira].Eller.Count; SiradakiEl++)
                    if (!Oyuncular[Sira].Eller[SiradakiEl].Bitti) { Bitis = Saat + SiraSuresi; return; }
            KrupiyeyeGec();
        }

        void KrupiyeyeGec()
        {
            Sira = -1;
            Durum = Bolum.Krupiye;
            sonraki = Saat + KrupiyeArasi;
            Degisti = true;
        }

        void KrupiyeOyna()
        {
            Degisti = true;
            var gerek = false;   // herkes battıysa ya da 21 yaptıysa krupiye çekmez
            foreach (var o in Oyuncular) foreach (var e in o.Eller) if (Topla(e.Kartlar) <= 21 && !(o.Eller.Count == 1 && Dogal(e.Kartlar))) gerek = true;
            if (gerek && Topla(Krupiye) < 17)
            {
                Krupiye.Add(deste.Cek());
                sonraki = Saat + KrupiyeArasi;
                return;
            }
            Durum = Bolum.Sonuc;
            Bitis = Saat + SonucSuresi;
            foreach (var o in Oyuncular)
            {
                int odenen = 0, kapanan = 0;
                foreach (var e in o.Eller)
                {
                    e.Odenen = Odeme(e, o.Eller.Count == 1);
                    odenen += e.Odenen;
                    kapanan += e.Bahis;
                }
                if (kapanan > 0) Ode(o.Sahip, odenen, kapanan);
            }
        }

        int Odeme(El e, bool tekEl)
        {
            int t = Topla(e.Kartlar), k = Topla(Krupiye);
            bool dogal = tekEl && Dogal(e.Kartlar), kDogal = Dogal(Krupiye);
            if (t > 21) return 0;
            if (dogal || kDogal) return dogal && kDogal ? e.Bahis : dogal ? e.Bahis + (e.Bahis * 3 + 1) / 2 : 0;
            return k > 21 || t > k ? e.Bahis * 2 : t == k ? e.Bahis : 0;
        }

        void Topla()
        {
            Krupiye.Clear();
            foreach (var o in Oyuncular) { o.Eller.Clear(); o.Hazir = false; o.Sahip = Bos; }
            Durum = Bolum.Bahis;
            Degisti = true;
        }

        // ------------------------------------------------------------ gönderme
        public override void Yaz(BinaryWriter y, long kime)
        {
            y.Write((byte)Durum);
            y.Write((sbyte)Sira);
            y.Write((byte)SiradakiEl);
            SureYaz(y);
            y.Write((byte)Krupiye.Count);
            for (var i = 0; i < Krupiye.Count; i++) y.Write(i == 1 && Durum < Bolum.Krupiye ? Kart.Kapali : Krupiye[i]);
            foreach (var o in Oyuncular)
            {
                KoltukYaz(y, o);
                y.Write(o.Bahis);
                y.Write(o.Hazir);
                y.Write((byte)o.Eller.Count);
                foreach (var e in o.Eller)
                {
                    y.Write(e.Bahis);
                    y.Write(e.Odenen);
                    y.Write(e.Bitti);
                    y.Write((byte)e.Kartlar.Count);
                    foreach (var k in e.Kartlar) y.Write(k);
                }
            }
        }

        public override void Oku(BinaryReader r)
        {
            Durum = (Bolum)r.ReadByte();
            Sira = Math.Min((int)r.ReadSByte(), Oyuncular.Length - 1);
            SiradakiEl = r.ReadByte();
            SureOku(r);
            Krupiye.Clear();
            for (int n = r.ReadByte(), i = 0; i < n; i++) Krupiye.Add(r.ReadByte());
            foreach (var o in Oyuncular)
            {
                KoltukOku(r, o);
                o.Bahis = r.ReadInt32();
                o.Hazir = r.ReadBoolean();
                o.Eller.Clear();
                for (int n = r.ReadByte(), i = 0; i < n; i++)
                {
                    var e = new El { Bahis = r.ReadInt32(), Odenen = r.ReadInt32(), Bitti = r.ReadBoolean() };
                    for (int m = r.ReadByte(), j = 0; j < m; j++) e.Kartlar.Add(r.ReadByte());
                    o.Eller.Add(e);
                }
            }
        }
    }
}
