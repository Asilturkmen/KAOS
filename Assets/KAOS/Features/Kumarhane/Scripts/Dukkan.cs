using System.Linq;
using Kaos.Araclar;
using Kaos.Online;
using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>Çiple alınanlar: altın silahlar, kıyafetler, altın araba. Alınan şey kalıcıdır.</summary>
    public class Dukkan : MonoBehaviour
    {
        const int Tabanca = 0, Tufek = 1, IlkKiyafet = 2, Araba = 5;
        static readonly int[] Fiyat = { 3000, 8000, 0, 0, 0, 15000 };

        [SerializeField] Weapon[] silahlar;
        [SerializeField] Arac arabaPrefab;
        [SerializeField] Material arabaBoyasi;
        [SerializeField, Tooltip("Arabanın bırakıldığı yerler, Ekor'un önünde. İlk boş olan seçilir.")] Transform[] parklar;

        Arac araba;
        Minimap.Minimap.Isaret isaret;
        bool silahVerildi;

        static int Ucret(int i) => i is >= IlkKiyafet and < Araba ? Kiyafet.Hepsi[i - IlkKiyafet + 1].fiyat : Fiyat[i];
        string Ad(int i) => i < IlkKiyafet ? silahlar[i].DisplayName : i < Araba ? Kiyafet.Hepsi[i - IlkKiyafet + 1].ad : arabaPrefab.Ad;

        void Awake()
        {
            foreach (var s in silahlar) UzakOyuncu.EkSilahlar[s.DisplayName] = s.BodyModel;
            OzelAraclar.Bul = no => Bul(no);
            OzelAraclar.Kur = (a, yer, yon) => a.Kur(arabaBoyasi, yer, yon);
        }

        void OnDestroy()
        {
            OzelAraclar.Bul = null;
            OzelAraclar.Kur = null;
            OzelAraclar.Benim = null;
        }

        /// <summary>Daha önce alınmış silahları oyuncuya verir.</summary>
        public void SilahlariVer(KaosPlayer p)
        {
            if (silahVerildi || p.Weapons.All.Count == 0) return;   // başlangıç silahları önce gelsin
            silahVerildi = true;
            for (var i = 0; i < silahlar.Length; i++) if (Cuzdan.Var(i)) p.Weapons.Add(silahlar[i], false);
            Kiyafet.Hepsi[Cuzdan.Kiyafet].Giydir(p);
        }

        public void Sec(int i, Gorevli g)
        {
            var p = KaosPlayer.Local;
            if (!Cuzdan.Var(i))
            {
                if (!Cuzdan.SatinAl(i, Ucret(i))) { g.Soyle($"{Ekran.Sayi(Ucret(i) - Cuzdan.Cip)} çipin eksik."); return; }
                if (i < IlkKiyafet)
                {
                    p.Weapons.Add(silahlar[i], false);
                    Kumarhane.Ornek.SilahlariGizle();
                    g.Soyle("Paketledim. Çıkışta elinde.");
                    return;
                }
            }
            else if (i < IlkKiyafet) { g.Soyle("Onu zaten aldın."); return; }

            if (i < Araba)
            {
                var k = i - IlkKiyafet + 1;
                var ayni = Cuzdan.Kiyafet == k;
                Cuzdan.Giy(ayni ? 0 : k);
                Kiyafet.Hepsi[Cuzdan.Kiyafet].Giydir(p);
                g.Soyle(ayni ? "Eskisi de fena değildi." : "Üstüne cuk oturdu!");
            }
            else g.Soyle(ArabayiGetir() ? "Araban kapının önünde." : "Önü dolu, birazdan tekrar dene.");
        }

        public void Ciz()
        {
            var r = new Rect(Ekran.En / 2f - 220f, 372f, 440f, 246f);
            Ekran.Kutu(r);
            Ekran.Yaz(new Rect(r.x, r.y + 6f, r.width, 30f), "GARDIROP", 22, Ekran.Altin, TextAnchor.MiddleCenter, true);
            for (var i = 0; i < Fiyat.Length; i++)
            {
                var var_ = Cuzdan.Var(i);
                var giyili = i is >= IlkKiyafet and < Araba && Cuzdan.Kiyafet == i - IlkKiyafet + 1;
                Tezgah.Satir(r, i, (i + 1).ToString(), Ad(i), var_ ? i >= IlkKiyafet : Cuzdan.Cip >= Ucret(i), !var_ ? $"{Ekran.Sayi(Ucret(i))} çip" : i < IlkKiyafet ? "Sende" : giyili ? "Çıkar" : i < Araba ? "Giy" : "Kapıya getir");
            }
        }

        // ------------------------------------------------------------ araba
        static short Numara => (short)(OzelAraclar.Ilk - (int)Kumarhane.Ornek.Ben);

        Arac Yarat(short no, Vector3 yer, Quaternion yon)
        {
            var a = Instantiate(arabaPrefab, yer, yon);
            a.name = arabaPrefab.Ad;
            a.ParkYeri = no;
            a.Kur(arabaBoyasi, yer, yon);
            return a;
        }

        Arac Bul(short no)
        {
            foreach (var a in FindObjectsByType<Arac>(FindObjectsSortMode.None)) if (a.ParkYeri == no) return a;
            return Yarat(no, parklar[0].position + Vector3.down * 0f, parklar[0].rotation);
        }

        bool ArabayiGetir()
        {
            if (araba != null && Arac.Surulen == araba) return true;
            foreach (var y in parklar)
            {
                var yer = y.position;
                if (Physics.Raycast(yer + Vector3.up * 2f, Vector3.down, out var h, 6f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) yer = h.point;
                if (Physics.OverlapBox(yer + Vector3.up * 1.1f, new Vector3(1f, 0.6f, 2.4f), y.rotation, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore).Any(c => araba == null || c.GetComponentInParent<Arac>() != araba)) continue;
                if (araba == null)
                {
                    araba = Yarat(Numara, yer, y.rotation);
                    isaret = Minimap.Minimap.Ekle(araba.transform, Minimap.Simge.Araba, araba.Ad, new Color(1f, 0.8f, 0.3f), true);
                }
                else araba.Kur(arabaBoyasi, yer, y.rotation);
                OzelAraclar.Benim = araba;
                return true;
            }
            return false;
        }

        /// <summary>Kimliğim değişti (odaya girdim ya da çıktım): arabam yeni numarasını alır, başkalarınınki kalkar.</summary>
        public void BaglantiDegisti()
        {
            foreach (var a in FindObjectsByType<Arac>(FindObjectsSortMode.None))
            {
                if (a.ParkYeri > OzelAraclar.Ilk || a.ParkYeri <= TrafikAraclari.Ilk || a == araba) continue;   // trafiktekiler kimsenin değil
                if (a == Arac.Surulen) a.In();
                Destroy(a.gameObject);
            }
            if (araba != null) araba.ParkYeri = Numara;
        }
    }
}
