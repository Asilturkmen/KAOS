using System;
using UnityEngine;

namespace Kaos.Soygun
{
    public enum MalTuru : byte { Tablo1, Tablo2, Tablo3, Heykel, Vazo, Kupa, Laptop, Kutu, Canta, Kulce, Kasa, Saat }
    public enum MalHali : byte { Yerinde, Tasinan, Yerde, Bagajda, Gitti }
    public enum KisiHali : byte { Serbest, Baygin, Hucrede }
    public enum KapiTuru : byte { Acik, Kilitli, Es, Acil, Kasa, Hucre }
    public enum GuvenlikHali : byte { Yok, Devriye, Suphe, Kovala, Kelepce, Baygin, Sersem }
    public enum GeceOlayi : byte { Sakin, EkDevriye, KameraBozuk, KartMasada, SergiGecesi }

    /// <summary>Bir mal türünün değişmeyen bilgisi.</summary>
    public readonly struct MalBilgisi
    {
        public readonly string Ad;
        public readonly int EnAz, EnCok;
        /// <summary>0: darbeden etkilenmez, 1: sert darbede değerinin yarısından fazlasını yitirir.</summary>
        public readonly float Kirilgan;
        /// <summary>Taşıyanın hızı bununla çarpılır.</summary>
        public readonly float Hiz;
        /// <summary>Bagajda kapladığı yer.</summary>
        public readonly int Yer;
        public bool IkiKisilik => Hiz < 0.5f;

        MalBilgisi(string ad, int enAz, int enCok, float kirilgan, float hiz, int yer = 1) { Ad = ad; EnAz = enAz; EnCok = enCok; Kirilgan = kirilgan; Hiz = hiz; Yer = yer; }

        static readonly MalBilgisi[] hepsi =
        {
            new("Tablo", 2000, 3000, 0.8f, 0.80f), new("Tablo", 2000, 3000, 0.8f, 0.80f), new("Tablo", 2000, 3000, 0.8f, 0.80f),
            new("Bronz heykel", 1400, 1900, 0.25f, 0.70f), new("Çini vazo", 900, 1400, 1f, 0.86f), new("Kupa", 400, 600, 0.1f, 0.95f),
            new("Laptop", 300, 400, 0.5f, 1f), new("Para kutusu", 500, 800, 0f, 0.95f), new("Para çantası", 1600, 2100, 0f, 0.82f),
            new("Altın külçeler", 2300, 2800, 0f, 0.60f), new("Çelik kasa", 3800, 4200, 0.35f, 0.42f, 2), new("Altın saat", 700, 1000, 0.4f, 1f),
        };
        public static MalBilgisi Al(MalTuru t) => hepsi[(int)t];
        public static int Sayi => hepsi.Length;
    }

    /// <summary>Kurulumun JSON'dan okuyup prefab'a yazdığı yerler. Hepsi binanın kendi ekseninde, y yukarı.</summary>
    [Serializable]
    public class SoygunPlani
    {
        [Serializable] public struct MalYeri { public Vector3 yer; public float yon; public string turler; }
        [Serializable] public struct KameraYeri { public string ad; public Vector3 yer; public float yon; }
        [Serializable] public struct Devriye { public int[] noktalar; }

        public MalYeri[] mallar, kartlar;
        public KameraYeri[] kameralar;
        public Vector3[] noktalar, lambalar;
        public string[] noktaAdlari;
        [Tooltip("İkişer ikişer: hangi nokta hangisine gider.")] public int[] yollar;
        public Devriye[] devriyeler;
        [Tooltip("İçerisi sayılan alanlar: x0, z0, x1, z1")] public Vector4[] odalar;
        public Vector3 hucre, ekran, alarm, birak;
        [Tooltip("Dünya konumu ve yönü (w) olarak alıcının bekleyebileceği yerler.")] public Vector4[] alicilar;
        public string[] aliciAdlari;
    }

    /// <summary>Bir gecenin çalınabilir malı: neyin nerede, kimde olduğu.</summary>
    public class Mal
    {
        public byte No, Yeri;
        public MalTuru Tur;
        public MalHali Hal;
        public ulong Tasiyan = Soygun.Kimse, Yardimci = Soygun.Kimse;
        public Vector3 Konum;
        public float Yon;
        public int Deger;
        public short Arac;
        // yalnızca patronda
        public bool Odullendi, Cikti;
        public float YerdeSaati;

        public GameObject Gorunus;
        public BoxCollider Kutu;
        public MalBilgisi Bilgi => MalBilgisi.Al(Tur);
        public bool Tasiniyor(ulong kim) => Hal == MalHali.Tasinan && (Tasiyan == kim || Yardimci == kim);
    }

    /// <summary>Soyguna göre bir oyuncu. Yer ve araç bilgisi her bilgisayarda ölçülür, gerisini patron yönetir.</summary>
    public class Kisi
    {
        public ulong Kimlik;
        public string Ad;
        public Vector3 Yer;
        public bool Egik, Olu, Arabada;
        public short AracNo;
        public Online.UzakOyuncu Uzak;

        public KisiHali Hal;
        public float Sure;
        /// <summary>Kelepçenin takılması ve kurtulma, 0-1.</summary>
        public float Kelepce, Kurtulma;
        /// <summary>Güvenliğin onu unutmasına kalan süre (sn). 0: aranmıyor.</summary>
        public float Aranma;
        public int Odul;
        public bool Ekip, Kart;

        // yalnızca patronda
        public float Hiz, Dokunulmaz, KelepceSaati = -9f, OmuzSaati, UzakSure;
        public ulong Kelepceleyen = Soygun.Kimse;
        public Vector3 SonGorulen, Onceki;
        public bool Yakalandi, OluyduK;
        public Vector3 Goz => Yer + Vector3.up * (Arabada ? 1.1f : Hal == KisiHali.Baygin ? 0.35f : Egik ? 0.95f : 1.45f);
    }

    /// <summary>E ile kullanılan her yer (pano, alıcı, ekranlar, mal...) için ortak kutu.</summary>
    public class Etkilesim : MonoBehaviour, IInteractable
    {
        public Func<string> Yazi;
        public Action Kullan;
        public string Prompt => Yazi?.Invoke();
        public void Interact(KaosPlayer player) => Kullan?.Invoke();

        public static Etkilesim Kur(GameObject o, Func<string> yazi, Action kullan)
        {
            var e = o.AddComponent<Etkilesim>();
            e.Yazi = yazi;
            e.Kullan = kullan;
            return e;
        }
    }
}
