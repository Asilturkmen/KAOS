using System;
using System.IO;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// Bir oyun masasının kuralları. Oyunu tek bilgisayar yürütür (online'da odayı kuran), Yaz ile çıkardığı hâli diğerleri
    /// kendi kopyalarına Oku ile alır. Unity'ye bağlı değildir. Çipler oyuncunun cüzdanındadır: bahis buraya gelmeden cüzdandan
    /// düşer, kazanç ve kabul edilmeyen bahis Ode ile geri gider.
    /// </summary>
    public abstract class Masa
    {
        public const long Bos = long.MinValue;

        public class Koltuk
        {
            public long Kim = Bos;
            public string Ad = "";
            public bool Dolu => Kim != Bos;
        }

        protected readonly Zar zar = new();
        /// <summary>Saniye. Sahibi her karede günceller.</summary>
        public double Saat;
        /// <summary>Şu anki bölümün ya da sıranın biteceği an.</summary>
        public double Bitis;
        /// <summary>Kime, ne kadar ödendi, bahsinin ne kadarı kapandı.</summary>
        public Action<long, int, int> Ode = (_, _, _) => { };
        /// <summary>Görünen bir şey değişti, herkese yeniden gönderilmeli.</summary>
        public bool Degisti;

        public float Kalan => (float)Math.Max(0, Bitis - Saat);
        public abstract int KoltukSayisi { get; }
        public abstract Koltuk Yer(int i);

        public int Yeri(long kim)
        {
            for (var i = 0; i < KoltukSayisi; i++) if (Yer(i).Kim == kim) return i;
            return -1;
        }

        public bool Otur(long kim, string ad, int koltuk)
        {
            if (koltuk < 0 || koltuk >= KoltukSayisi || Yeri(kim) >= 0 || !Oturabilir(koltuk)) return false;
            Yer(koltuk).Kim = kim;
            Yer(koltuk).Ad = ad;
            Oturdu(koltuk);
            Degisti = true;
            return true;
        }

        protected virtual bool Oturabilir(int koltuk) => !Yer(koltuk).Dolu;
        protected virtual void Oturdu(int koltuk) { }
        /// <summary>Oyuncu kalktı ya da bağlantısı koptu. Ortadaki bahsi elin sonunda ödenir.</summary>
        public abstract void Kalk(long kim);
        /// <summary>deger bahis içeriyorsa oyuncunun cüzdanından çoktan düşmüştür; kabul edilmezse iade edilir.</summary>
        public abstract void Komut(long kim, byte komut, int deger, int ek);
        public abstract void Adim();
        public abstract void Yaz(BinaryWriter y, long kime);
        public abstract void Oku(BinaryReader o);

        protected void SureYaz(BinaryWriter y) => y.Write(Kalan);
        protected void SureOku(BinaryReader o) => Bitis = Saat + Math.Min(Math.Max(o.ReadSingle(), 0f), 120f);
        protected static void KoltukYaz(BinaryWriter y, Koltuk k)
        {
            y.Write(k.Kim);
            if (k.Dolu) y.Write(k.Ad);
        }
        protected static void KoltukOku(BinaryReader o, Koltuk k)
        {
            k.Kim = o.ReadInt64();
            k.Ad = k.Dolu ? o.ReadString() : "";
        }
    }
}
