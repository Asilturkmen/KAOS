using System.IO;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// Kumarhanedeki bir masa. Kuralları Masa yürütür (yalnızca patronda: tek başına oynayan ya da odayı kuran), burada herkesin
    /// gördüğü kopya, tuşlar ve ekran vardır. Yerel eksen modelle aynıdır (ArtSource/ekor/kumar_masa.py): +x krupiye, z modelin y'si.
    /// </summary>
    public abstract class MasaYeri : MonoBehaviour
    {
        protected static readonly int[] Cipler = { 10, 50, 100, 500 };
        static int secili = 1;

        [SerializeField] protected Transform[] koltuklar;
        [SerializeField] protected Gorevli krupiye;

        protected Gosterge gosterge;
        Transform ust;
        bool oturuyor, kalkiyor;
        float istekSaati = -99f, kilit;

        public int No { get; private set; }
        public Masa Oyun { get; private set; }
        public Masa Gorunum { get; private set; }
        public bool Oturuyor => oturuyor;
        public virtual bool VipMi => false;
        protected static Kumarhane K => Kumarhane.Ornek;
        protected int Yerim => Gorunum.Yeri(K.Ben);
        protected int SeciliCip => Cipler[secili];
        /// <summary>Gönderilen hamlenin cevabı bekleniyor: aynı tuş iki kez sayılmasın.</summary>
        protected bool Kilitli => Time.unscaledTime < kilit;

        protected abstract Masa Yeni();
        protected abstract Vector3 Deste { get; }
        protected abstract float Yukseklik { get; }
        protected abstract void Diz();
        protected abstract void Girdi(Keyboard k, Mouse m);
        public abstract void Ciz();
        protected virtual void Oynat(float dt) { }
        protected virtual void Gizle() { }

        public void Kur(int no)
        {
            No = no;
            ust = new GameObject("Masanın Üstü").transform;
            ust.SetParent(transform, false);
            gosterge = new Gosterge(ust, Deste, K.KartMalzemesi, K.EsyaMalzemesi, K.PulModelleri);
            for (var i = 0; i < koltuklar.Length; i++) koltuklar[i].GetComponent<MasaKoltugu>().Kur(this, i);
            Sifirla();
        }

        /// <summary>Masayı baştan açar: bağlantı değişti, eski el artık yok.</summary>
        public void Sifirla()
        {
            if (oturuyor && KaosPlayer.Local != null) KaosPlayer.Local.Stand();
            oturuyor = kalkiyor = false;
            Oyun = Yeni();
            Gorunum = Yeni();
            Oyun.Ode = (kim, odenen, kapanan) => K.Ode(this, kim, odenen, kapanan);
            Oyun.Degisti = true;
            Cuzdan.Iade(No);
            Diz();
        }

        // ------------------------------------------------------------ patron
        public void Yurut(double saat)
        {
            Oyun.Saat = Gorunum.Saat = saat;
            if (!K.Patron) return;
            for (var i = 0; i < Oyun.KoltukSayisi; i++)
            {
                var kim = Oyun.Yer(i).Kim;
                if (kim > 0 && !K.Odada(kim)) Oyun.Kalk(kim);   // odadan çıktı
            }
            Oyun.Adim();
            if (!Oyun.Degisti) return;
            Oyun.Degisti = false;
            K.DurumGonder(this);
            DurumOku(DurumYaz(K.Ben), 0);
        }

        public byte[] DurumYaz(long kime)
        {
            using var s = new MemoryStream();
            using var y = new BinaryWriter(s);
            Oyun.Yaz(y, kime);
            y.Flush();
            return s.ToArray();
        }

        public void DurumOku(byte[] veri, int bas)
        {
            using var o = new BinaryReader(new MemoryStream(veri, bas, veri.Length - bas));
            Gorunum.Oku(o);
            kilit = 0f;
            Degisti();
            Diz();
        }

        protected virtual void Degisti() { }

        // ------------------------------------------------------------ oturma
        public string KoltukYazisi(int i)
        {
            if (oturuyor || KaosPlayer.Local.IsSeated) return null;
            var y = Gorunum.Yer(i);
            return y.Dolu ? y.Ad : Baslik;
        }

        protected abstract string Baslik { get; }

        public void OturmakIste(int i)
        {
            if (oturuyor || KaosPlayer.Local.IsSeated || Gorunum.Yer(i).Dolu || Time.unscaledTime < istekSaati + 0.5f) return;
            if (VipMi && !K.Vip.Benim) { K.Mesaj("Bu masa listedekilere özel."); return; }
            istekSaati = Time.unscaledTime;
            K.Otur(this, i);
        }

        void OturmayiIzle()
        {
            var p = KaosPlayer.Local;
            var yer = Yerim;
            if (yer < 0)
            {
                kalkiyor = false;
                if (oturuyor && System.Array.IndexOf(koltuklar, p.transform.parent) >= 0) p.Stand();
                oturuyor = false;
                return;
            }
            if (!oturuyor && !kalkiyor)
            {
                p.Sit(koltuklar[yer], K.OturmaKlibi);
                oturuyor = true;
                Oturdum();
            }
            else if (oturuyor && p.transform.parent != koltuklar[yer])
            {
                oturuyor = false;
                kalkiyor = true;
                K.Kalk(this);
            }
        }

        protected virtual void Oturdum() { }

        // ------------------------------------------------------------ her kare
        public void Guncelle(bool gorunur)
        {
            OturmayiIzle();
            if (ust.gameObject.activeSelf != gorunur) { ust.gameObject.SetActive(gorunur); if (!gorunur) Gizle(); }
            if (!gorunur) return;
            gosterge.Oynat(Time.deltaTime);
            Oynat(Time.deltaTime);
            var k = Keyboard.current;
            var m = Mouse.current;
            if (oturuyor && k != null && m != null && !KaosPlayer.Local.MenuOpen && Cursor.lockState == CursorLockMode.Locked) Girdi(k, m);
        }

        protected void Komut(byte komut, int deger = 0, int ek = 0) => K.Komut(this, komut, deger, ek);

        /// <summary>Oyunu ilerleten hamle: cevabı gelene kadar ikincisi gönderilmez.</summary>
        protected void Hamle(byte komut, int deger = 0)
        {
            if (Kilitli) return;
            kilit = Time.unscaledTime + 1f;
            Komut(komut, deger);
        }

        /// <summary>Çipi cüzdandan alıp gönderir.</summary>
        protected bool Koy(byte komut, int miktar, int ek = 0)
        {
            if (!Cuzdan.MasayaKoy(No, miktar))
            {
                K.Mesaj(Cuzdan.Cip == 0 ? "Çipin yok. Girişteki kasadan al." : "Bu kadar çipin yok.");
                return false;
            }
            Komut(komut, miktar, ek);
            return true;
        }

        protected static int Rakam(Keyboard k)
        {
            for (var i = 0; i < 9; i++) if (k[Key.Digit1 + i].wasPressedThisFrame || k[Key.Numpad1 + i].wasPressedThisFrame) return i + 1;
            return 0;
        }

        protected static int Teker(Mouse m)
        {
            var s = m.scroll.ReadValue().y;
            return s > 0.01f ? 1 : s < -0.01f ? -1 : 0;
        }

        protected static void CipSec(Keyboard k, Mouse m)
        {
            var r = Rakam(k);
            if (r is >= 1 and <= 4) secili = r - 1;
            secili = Mathf.Clamp(secili + Teker(m), 0, Cipler.Length - 1);
        }

        /// <summary>Nişangâhın masada gösterdiği nokta, yerel x ve z.</summary>
        protected bool Bakilan(out Vector2 p)
        {
            var g = KaosPlayer.Local.View.transform;
            var o = transform.InverseTransformPoint(g.position);
            var d = transform.InverseTransformDirection(g.forward);
            var t = d.y < -0.01f ? (Yukseklik - o.y) / d.y : -1f;
            p = new Vector2(o.x + d.x * t, o.z + d.z * t);
            return t is > 0f and < 4f;
        }

        // ------------------------------------------------------------ ekran
        protected static void Pano(string baslik, string alt, Color renk, float y = 560f)
        {
            var en = Mathf.Max(Ekran.Genislik(baslik, 22, true), Ekran.Genislik(alt, 15)) + 48f;
            var r = new Rect((Ekran.En - en) / 2f, y, en, alt.Length > 0 ? 62f : 40f);
            Ekran.Kutu(r);
            Ekran.Yaz(new Rect(r.x, r.y + 4f, en, 32f), baslik, 22, renk, TextAnchor.MiddleCenter, true);
            if (alt.Length > 0) Ekran.Yaz(new Rect(r.x, r.y + 34f, en, 22f), alt, 15, Ekran.Soluk, TextAnchor.MiddleCenter);
        }

        protected static void CipSecimi(float y)
        {
            var x = Ekran.En / 2f - 146f;
            for (var i = 0; i < Cipler.Length; i++, x += 74f)
            {
                var r = new Rect(x, y, 70f, 26f);
                Ekran.Boya(r, i == secili ? Ekran.Altin : new Color(0.07f, 0.045f, 0.05f, 0.8f), 6f);
                Ekran.Yaz(r, $"{i + 1}:  {Cipler[i]}", 15, i == secili ? new Color(0.1f, 0.06f, 0.05f) : Color.white, TextAnchor.MiddleCenter, i == secili);
            }
        }

        protected static string Sn(float kalan) => $"{Mathf.CeilToInt(kalan)} sn";
        protected void Etiket(Vector3 yerel, string s) => Ekran.Balon(KaosPlayer.Local.View, transform.TransformPoint(yerel), s, 6f);
        protected static Vector3 Yon(float aci) => new(Mathf.Cos(aci * Mathf.Deg2Rad), 0f, Mathf.Sin(aci * Mathf.Deg2Rad));
    }
}
