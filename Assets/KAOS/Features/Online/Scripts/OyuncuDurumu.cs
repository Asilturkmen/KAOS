using System;
using Kaos.Araclar;
using Unity.Netcode;
using UnityEngine;

namespace Kaos.Online
{
    /// <summary>Bir oyuncunun ağdan giden anlık hâli: yeri, bakışı, hareketi, canı, elindeki ve adı.</summary>
    public struct OyuncuDurumu
    {
        [Flags]
        public enum Bayrak : byte { Yok = 0, Yerde = 1, Egik = 2, Kayiyor = 4, Oturuyor = 8, Suruyor = 16, Hazir = 32 }

        public const int EnUzunAd = 16;

        public Vector3 Yer;
        public Vector3 Hiz;
        public float Yon;
        public float Egim;
        public float Can;
        public Bayrak Bayraklar;
        /// <summary>Sürdüğü aracın numarası (bkz. OnlineAraclar), yalnızca Suruyor açıkken anlamlı.</summary>
        public short AracNo;
        /// <summary>Her atışta bir artar.</summary>
        public byte Atis;
        public string Silah;
        public string Ad;

        public bool Var(Bayrak b) => (Bayraklar & b) != 0;

        /// <summary>Bu bilgisayardaki oyuncunun şu anki hâli.</summary>
        public static OyuncuDurumu Yerel(string ad, bool hazir, byte atis)
        {
            var oyuncu = KaosPlayer.Local;
            var d = new OyuncuDurumu { Ad = ad, Atis = atis, Can = oyuncu.Health.Current, Silah = "", Bayraklar = hazir ? Bayrak.Hazir : Bayrak.Yok };
            var arac = Arac.Surulen;
            if (arac != null)
            {
                d.Yer = arac.Surucu.position;
                d.Hiz = arac.Fizik.Govde.linearVelocity;
                d.Yon = arac.Surucu.eulerAngles.y;
                d.AracNo = (short)arac.ParkYeri;
                d.Bayraklar |= Bayrak.Suruyor | Bayrak.Yerde;
                return d;
            }

            var motor = oyuncu.Motor;
            if (motor.IsGrounded) d.Bayraklar |= Bayrak.Yerde;
            if (motor.IsCrouching) d.Bayraklar |= Bayrak.Egik;
            if (motor.IsSliding) d.Bayraklar |= Bayrak.Kayiyor;
            if (oyuncu.IsSeated) d.Bayraklar |= Bayrak.Oturuyor | Bayrak.Yerde;
            var govde = oyuncu.IsSeated ? oyuncu.Character.transform : oyuncu.transform;
            d.Yer = govde.position;
            d.Hiz = oyuncu.IsSeated ? Vector3.zero : motor.Velocity;
            d.Yon = govde.eulerAngles.y;
            d.Egim = oyuncu.CameraRig.Pitch;
            if (oyuncu.Weapons.Current != null) d.Silah = oyuncu.Weapons.Current.DisplayName;
            return d;
        }

        public void Yaz(FastBufferWriter yazici)
        {
            yazici.WriteValueSafe(Yer);
            yazici.WriteValueSafe(Hiz);
            yazici.WriteValueSafe(Yon);
            yazici.WriteValueSafe(Egim);
            yazici.WriteValueSafe(Can);
            yazici.WriteValueSafe((byte)Bayraklar);
            yazici.WriteValueSafe(AracNo);
            yazici.WriteValueSafe(Atis);
            yazici.WriteValueSafe(Silah.Length > 32 ? Silah.Substring(0, 32) : Silah);
            yazici.WriteValueSafe(AdDuzelt(Ad));
        }

        /// <summary>Paketi okur. İçinde bozuk sayı varsa false döner.</summary>
        public static bool Oku(FastBufferReader okuyucu, out OyuncuDurumu d)
        {
            d = default;
            okuyucu.ReadValueSafe(out d.Yer);
            okuyucu.ReadValueSafe(out d.Hiz);
            okuyucu.ReadValueSafe(out d.Yon);
            okuyucu.ReadValueSafe(out d.Egim);
            okuyucu.ReadValueSafe(out d.Can);
            okuyucu.ReadValueSafe(out byte b);
            okuyucu.ReadValueSafe(out d.AracNo);
            okuyucu.ReadValueSafe(out d.Atis);
            okuyucu.ReadValueSafe(out d.Silah);
            okuyucu.ReadValueSafe(out d.Ad);
            d.Bayraklar = (Bayrak)b;
            d.Ad = AdDuzelt(d.Ad);
            return Saglam(d.Yer) && Saglam(d.Hiz) && Saglam(d.Yon) && Saglam(d.Egim) && Saglam(d.Can);
        }

        /// <summary>Adı kısaltır ve yazı biçimi etiketlerini (&lt;size&gt; gibi) etkisizleştirir.</summary>
        public static string AdDuzelt(string ad, int enUzun = EnUzunAd)
        {
            ad = (ad ?? "").Replace("<", "").Replace(">", "").Replace("\n", " ").Trim();
            if (ad.Length > enUzun) ad = ad.Substring(0, enUzun);
            return ad.Length == 0 ? "Oyuncu" : ad;
        }

        public static bool Saglam(float x) => !float.IsNaN(x) && Mathf.Abs(x) < 100000f;
        public static bool Saglam(Vector3 v) => Saglam(v.x) && Saglam(v.y) && Saglam(v.z);
    }
}
