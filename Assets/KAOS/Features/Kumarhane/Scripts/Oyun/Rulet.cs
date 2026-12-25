using System;
using System.Collections.Generic;
using System.IO;

namespace Kaos.Kumarhane
{
    /// <summary>Tek sıfırlı Avrupa ruleti. Bütün bahislerde kasanın payı 1/37'dir (yüzde 2,7).</summary>
    public class Rulet : Masa
    {
        public enum Bolum : byte { Bahis, Donus, Sonuc }
        public const byte Bahis = 1, Geri = 2, Hazir = 3;
        // bahis yerleri: 0-36 tek sayı, sonrakiler dış bahisler
        public const int Kirmizi = 37, Siyah = 38, Tek = 39, Cift = 40, Dusuk = 41, Yuksek = 42, Duzine = 43, Sutun = 46, YerSayisi = 49;
        public const int EnAz = 10, SayiEnCok = 200, DisEnCok = 1000, EnCokBahis = 14;
        public const float DonusSuresi = 9f;
        const float BahisSuresi = 25f, SonucSuresi = 5f;

        /// <summary>Çarktaki sıra.</summary>
        public static readonly int[] Cark = { 0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26 };
        const ulong KirmiziMaske = 1UL << 1 | 1UL << 3 | 1UL << 5 | 1UL << 7 | 1UL << 9 | 1UL << 12 | 1UL << 14 | 1UL << 16 | 1UL << 18 | 1UL << 19 | 1UL << 21 | 1UL << 23 | 1UL << 25 | 1UL << 27 | 1UL << 30 | 1UL << 32 | 1UL << 34 | 1UL << 36;

        public struct Pul
        {
            public byte Koltuk, Yer;
            public int Miktar;
        }

        public class Oyuncu : Koltuk
        {
            public bool Hazir;
            /// <summary>Son turda ödenen, bahisler dahil.</summary>
            public int Odenen;
        }

        public readonly Oyuncu[] Oyuncular = { new(), new(), new(), new() };
        public readonly List<Pul> Pullar = new();
        public readonly List<byte> Gecmis = new();
        public Bolum Durum;
        /// <summary>Dönüş başlayınca belli olur, top oraya düşer.</summary>
        public byte Sonuc;
        /// <summary>Kaçıncı dönüş: görüntü her dönüşü bir kez başlatsın.</summary>
        public byte Tur;
        readonly long[] sahip = new long[4];

        public override int KoltukSayisi => Oyuncular.Length;
        public override Koltuk Yer(int i) => Oyuncular[i];
        protected override bool Oturabilir(int k) => !Oyuncular[k].Dolu && !Pullar.Exists(p => p.Koltuk == k);

        public static bool KirmiziMi(int sayi) => (KirmiziMaske >> sayi & 1) != 0;

        /// <summary>Bahis tutarsa bahis dahil kaç katı ödenir, tutmazsa 0.</summary>
        public static int Carpan(int yer, int sayi)
        {
            if (yer < 37) return yer == sayi ? 36 : 0;
            if (sayi == 0) return 0;
            return yer switch
            {
                Kirmizi => KirmiziMi(sayi) ? 2 : 0,
                Siyah => KirmiziMi(sayi) ? 0 : 2,
                Tek => sayi % 2 == 1 ? 2 : 0,
                Cift => sayi % 2 == 0 ? 2 : 0,
                Dusuk => sayi <= 18 ? 2 : 0,
                Yuksek => sayi > 18 ? 2 : 0,
                < Sutun => (sayi - 1) / 12 == yer - Duzine ? 3 : 0,
                _ => (sayi - 1) % 3 == yer - Sutun ? 3 : 0,
            };
        }

        public static string YerAdi(int yer) => yer switch
        {
            < 37 => yer.ToString(),
            Kirmizi => "Kırmızı",
            Siyah => "Siyah",
            Tek => "Tek",
            Cift => "Çift",
            Dusuk => "1-18",
            Yuksek => "19-36",
            < Sutun => $"{(yer - Duzine) * 12 + 1}-{(yer - Duzine) * 12 + 12}",
            _ => $"{yer - Sutun + 1}. sütun",
        };

        public static int EnCok(int yer) => yer < 37 ? SayiEnCok : DisEnCok;

        public int Konan(int koltuk)
        {
            var t = 0;
            foreach (var p in Pullar) if (p.Koltuk == koltuk) t += p.Miktar;
            return t;
        }

        public override void Kalk(long kim)
        {
            var i = Yeri(kim);
            if (i < 0) return;
            if (Durum == Bolum.Bahis) Iade(i);
            Oyuncular[i].Kim = Bos;
            Oyuncular[i].Hazir = false;
            Degisti = true;
        }

        void Iade(int i)
        {
            var t = Konan(i);
            if (t > 0) Ode(Oyuncular[i].Kim, t, t);
            Pullar.RemoveAll(p => p.Koltuk == i);
        }

        /// <summary>Bahis: deger miktar, ek yer.</summary>
        public override void Komut(long kim, byte komut, int deger, int ek)
        {
            var i = Yeri(kim);
            var para = komut == Bahis ? Math.Max(0, deger) : 0;
            if (i < 0 || !Uygula(i, komut, para, ek)) { if (para > 0) Ode(kim, para, para); }
            else Degisti = true;
        }

        bool Uygula(int i, byte komut, int para, int yer)
        {
            var o = Oyuncular[i];
            if (Durum != Bolum.Bahis) return false;
            switch (komut)
            {
                case Bahis:
                    if (o.Hazir || para < EnAz || yer < 0 || yer >= YerSayisi) return false;
                    var n = Pullar.FindIndex(p => p.Koltuk == i && p.Yer == yer);
                    var once = n >= 0 ? Pullar[n].Miktar : 0;
                    if (once + para > EnCok(yer) || n < 0 && Pullar.FindAll(p => p.Koltuk == i).Count >= EnCokBahis) return false;
                    if (Pullar.Count == 0) Bitis = Saat + BahisSuresi;
                    var pul = new Pul { Koltuk = (byte)i, Yer = (byte)yer, Miktar = once + para };
                    if (n >= 0) Pullar[n] = pul;
                    else Pullar.Add(pul);
                    return true;
                case Geri:
                    if (Konan(i) == 0) return false;
                    Iade(i);
                    o.Hazir = false;
                    return true;
                case Hazir:
                    if (Konan(i) == 0) return false;
                    o.Hazir = true;
                    return true;
            }
            return false;
        }

        public override void Adim()
        {
            if (Durum == Bolum.Bahis)
            {
                if (Pullar.Count == 0) return;
                var hepsi = true;
                for (var i = 0; i < Oyuncular.Length; i++) if (Oyuncular[i].Dolu && !Oyuncular[i].Hazir) hepsi = false;
                if (!hepsi && Saat < Bitis) return;
                Sonuc = (byte)zar.At(37);
                Tur++;
                for (var i = 0; i < Oyuncular.Length; i++) { sahip[i] = Oyuncular[i].Kim; Oyuncular[i].Odenen = 0; }
                Durum = Bolum.Donus;
                Bitis = Saat + DonusSuresi;
                Degisti = true;
            }
            else if (Saat >= Bitis)
            {
                Degisti = true;
                if (Durum == Bolum.Donus)
                {
                    Durum = Bolum.Sonuc;
                    Bitis = Saat + SonucSuresi;
                    Gecmis.Insert(0, Sonuc);
                    if (Gecmis.Count > 12) Gecmis.RemoveAt(12);
                    for (var i = 0; i < Oyuncular.Length; i++)
                    {
                        var konan = Konan(i);
                        if (konan == 0) continue;
                        var t = 0;
                        foreach (var p in Pullar) if (p.Koltuk == i) t += p.Miktar * Carpan(p.Yer, Sonuc);
                        Oyuncular[i].Odenen = t;
                        Ode(sahip[i], t, konan);
                    }
                    return;
                }
                Durum = Bolum.Bahis;
                Pullar.Clear();
                foreach (var o in Oyuncular) o.Hazir = false;
            }
        }

        public override void Yaz(BinaryWriter y, long kime)
        {
            y.Write((byte)Durum);
            y.Write(Sonuc);
            y.Write(Tur);
            SureYaz(y);
            y.Write((byte)Gecmis.Count);
            foreach (var g in Gecmis) y.Write(g);
            foreach (var o in Oyuncular) { KoltukYaz(y, o); y.Write(o.Hazir); y.Write(o.Odenen); }
            y.Write((byte)Pullar.Count);
            foreach (var p in Pullar) { y.Write((byte)(p.Koltuk << 6 | p.Yer)); y.Write((ushort)p.Miktar); }
        }

        public override void Oku(BinaryReader r)
        {
            Durum = (Bolum)r.ReadByte();
            Sonuc = (byte)Math.Min(r.ReadByte(), (byte)36);
            Tur = r.ReadByte();
            SureOku(r);
            Gecmis.Clear();
            for (int n = r.ReadByte(), i = 0; i < n; i++) Gecmis.Add(r.ReadByte());
            foreach (var o in Oyuncular) { KoltukOku(r, o); o.Hazir = r.ReadBoolean(); o.Odenen = r.ReadInt32(); }
            Pullar.Clear();
            for (int n = r.ReadByte(), i = 0; i < n; i++)
            {
                var b = r.ReadByte();
                var p = new Pul { Koltuk = (byte)(b >> 6), Yer = (byte)(b & 63), Miktar = r.ReadUInt16() };
                if (p.Yer < YerSayisi) Pullar.Add(p);
            }
        }
    }
}
