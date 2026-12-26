using System.Collections.Generic;
using Kaos.Araclar;
using Kaos.Kampus;
using Kaos.Online;
using UnityEngine;

namespace Kaos.Garaj
{
    /// <summary>
    /// Park listesinde olmayan özel araç (F1, BMW 335i, F-16). Odadaki her oyuncuya bir tane düşer, biri çağırınca ötekininki gitmez.
    /// Araçları park yerine koyar, haritada gösterir, yanarsa yenisini getirir ve online eşitlemeye tanıtır.
    /// </summary>
    public class KisiselAraclar
    {
        readonly List<Arac> araclar = new();
        readonly List<Minimap.Minimap.Isaret> isaretler = new();
        readonly Vector4[] parklar;
        readonly float[] yanma;
        readonly Minimap.Simge simge;
        readonly Color renk;

        /// <param name="no">İlk aracın online numarası (F1 -1, E93 -2, F-16 -3). Yedekler trafiğin (-1000) altındaki numaraları alır.</param>
        /// <param name="yedekler">Öteki oyuncuların araçlarının park yerleri: konum ve yön (w).</param>
        public KisiselAraclar(Arac prefab, Transform ust, short no, Vector3 yer, float yon, Vector4[] yedekler, Minimap.Simge simge, Color renk)
        {
            (this.simge, this.renk) = (simge, renk);
            parklar = new Vector4[yedekler.Length + 1];
            parklar[0] = new Vector4(yer.x, yer.y, yer.z, yon);
            yedekler.CopyTo(parklar, 1);
            yanma = new float[parklar.Length];
            for (var i = 0; i < parklar.Length; i++)
            {
                var a = Object.Instantiate(prefab, ust);
                a.name = prefab.name;
                a.ParkYeri = i == 0 ? no : 2 * TrafikAraclari.Ilk + no * 10 - i;
                yanma[i] = -1f;
                araclar.Add(a);
                isaretler.Add(null);
                OzelAraclar.Sabit[(short)a.ParkYeri] = a;
                Koy(i);
            }
        }

        public void Birak()
        {
            for (var i = 0; i < araclar.Count; i++)
            {
                OzelAraclar.Sabit.Remove((short)araclar[i].ParkYeri);
                Goster(i, false);
            }
        }

        /// <summary>
        /// Garajdan çağrılınca gelecek araç: içinde olduğun, yoksa boştaki. Herkes aramaya kendi sırasından başlar, aynı anda
        /// çağıranlar aynı aracı almasın. Başkasının bıraktığı ancak hiç boş kalmayınca gelir.
        /// </summary>
        public Arac Sec()
        {
            if (araclar.Contains(Arac.Surulen)) return Arac.Surulen;
            var o = OnlineSistemi.Ornek;
            var bas = o != null && o.Bagli ? (int)(o.Kimligim % (ulong)araclar.Count) : 0;
            for (var tur = 0; tur < 2; tur++)
                for (var i = 0; i < araclar.Count; i++)
                {
                    var a = araclar[(bas + i) % araclar.Count];
                    if (!a.Mesgul && (tur > 0 || !AracDunya.Instance.Uzaktan.Contains(a))) return a;
                }
            return araclar[bas];
        }

        public void Guncelle()
        {
            var oyuncu = KaosPlayer.Local;
            if (oyuncu == null || AracDunya.Instance == null) return;
            for (var i = 0; i < araclar.Count; i++)
            {
                var a = araclar[i];
                var baskasinda = AracDunya.Instance.Uzaktan.Contains(a);
                Goster(i, i == 0 || a.Calindi || baskasinda);   // kullanılmayan yedekler haritayı doldurmasın
                // Başkasının yönettiği enkazı o yeniler; burada yenilenirse gelen paketle park yerinde bir daha patlar
                if (!a.Yandi || baskasinda) { yanma[i] = -1f; continue; }
                if (yanma[i] < 0f) yanma[i] = Time.time;
                // Oyuncu uzaktaysa 15, yanındaysa 60 saniye sonra: diğer araçlarla aynı kural
                var uzak = (oyuncu.transform.position - a.transform.position).sqrMagnitude > 900f;
                if (Time.time > yanma[i] + (uzak ? 15f : 60f)) Koy(i);
            }
        }

        void Goster(int i, bool goster)
        {
            if (goster == (isaretler[i] != null)) return;
            if (goster) isaretler[i] = Minimap.Minimap.Ekle(araclar[i].transform, simge, araclar[i].Ad, renk);
            else { Minimap.Minimap.Sil(isaretler[i]); isaretler[i] = null; }
        }

        void Koy(int i)
        {
            Vector3 yer = parklar[i];
            yer.y += KampusKotu.Yukseklik(yer);
            if (Physics.Raycast(yer + Vector3.up * 3f, Vector3.down, out var h, 6f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) && h.rigidbody == null) yer.y = h.point.y;
            araclar[i].Kur(null, yer, AracDunya.ZeminYonu(yer, Quaternion.Euler(0f, parklar[i].w, 0f)));
        }
    }
}
