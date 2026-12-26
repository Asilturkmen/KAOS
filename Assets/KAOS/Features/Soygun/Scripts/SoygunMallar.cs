using System.Collections.Generic;
using Kaos.Araclar;
using UnityEngine;

namespace Kaos.Soygun
{
    /// <summary>Çalınan malın yolculuğu: yerinden alınır, elde taşınır, bagaja konur, darbede değer yitirir, alıcıya satılır.</summary>
    public partial class Soygun
    {
        // ------------------------------------------------------------ gecenin malları (patron)
        void MallariDagit()
        {
            MallariSil();
            var bos = new Dictionary<string, List<int>>();
            for (var i = 0; i < plan.mallar.Length; i++)
                foreach (var t in plan.mallar[i].turler.Split(' ')) { if (!bos.TryGetValue(t, out var l)) bos[t] = l = new List<int>(); l.Add(i); }
            var dolu = new HashSet<int>();
            void Koy(MalTuru tur, string yer, float olasilik, float deger = 1f)
            {
                if (Random.value > olasilik || !bos.TryGetValue(yer, out var l)) return;
                var uygun = l.FindAll(i => !dolu.Contains(i));
                if (uygun.Count == 0) return;
                var y = uygun[Random.Range(0, uygun.Count)];
                dolu.Add(y);
                var b = MalBilgisi.Al(tur);
                mallar.Add(new Mal { No = (byte)mallar.Count, Yeri = (byte)y, Tur = tur, Deger = Mathf.RoundToInt(Random.Range(b.EnAz, b.EnCok) * deger / 50f) * 50 });
            }
            var sergi = Olay == GeceOlayi.SergiGecesi;
            var ilk = Random.Range(0, 3);
            Koy((MalTuru)ilk, "tablo", 1f, sergi ? 1.4f : 1f);
            Koy((MalTuru)((ilk + 1) % 3), "tablo", sergi ? 1f : 0.45f);
            Koy(MalTuru.Heykel, "heykel", 0.6f);
            Koy(MalTuru.Vazo, "vazo", 0.55f);
            Koy(MalTuru.Kupa, "kupa", 0.6f);
            Koy(MalTuru.Laptop, "laptop", 1f);
            Koy(MalTuru.Laptop, "laptop", 0.4f);
            Koy(MalTuru.Kutu, "kutu", 0.8f);
            Koy(MalTuru.Saat, "saat", 0.6f);
            Koy(Random.value < 0.6f ? MalTuru.Canta : MalTuru.Kulce, "canta", 1f);
            Koy(MalTuru.Kasa, "kasa", 0.6f);
            foreach (var m in mallar) Yerlestir(m);
        }

        void Yerlestir(Mal m)
        {
            var y = plan.mallar[m.Yeri];
            m.Hal = MalHali.Yerinde;
            m.Tasiyan = m.Yardimci = Kimse;
            m.Konum = transform.TransformPoint(y.yer);
            m.Yon = transform.eulerAngles.y + y.yon;
        }

        void MallariSil()
        {
            foreach (var m in mallar) if (m.Gorunus != null) Destroy(m.Gorunus);
            mallar.Clear();
        }

        public Mal TasinanMali(ulong kim)
        {
            foreach (var m in mallar) if (m.Tasiniyor(kim)) return m;
            return null;
        }

        void MaliAl(Kisi k, int no, bool serbest, bool bekci)
        {
            if (!serbest || no >= mallar.Count || k.Arabada) return;
            var m = mallar[no];
            if ((m.Konum - k.Yer).sqrMagnitude > 5.5f * 5.5f) return;
            if (bekci)
            {
                if (m.Hal != MalHali.Yerde) return;
                if ((m.Konum - transform.TransformPoint(plan.mallar[m.Yeri].yer)).sqrMagnitude > 6f * 6f && !m.Odullendi)
                {
                    m.Odullendi = true;   // her mal gecede bir kez para eder
                    Yay(Ol.Odeme, k.Kimlik, (byte)OdemeTuru.Geri, Mathf.RoundToInt(m.Deger * GeriOrani / 10f) * 10);
                }
                Yerlestir(m);
                return;
            }
            if (TasinanMali(k.Kimlik) != null) return;
            if (m.Hal == MalHali.Tasinan)
            {
                if (m.Bilgi.IkiKisilik && m.Yardimci == Kimse) m.Yardimci = k.Kimlik;
                return;
            }
            if (m.Hal != MalHali.Yerinde && m.Hal != MalHali.Yerde || !GeceAcik && m.Hal == MalHali.Yerinde) return;
            m.Hal = MalHali.Tasinan;
            m.Tasiyan = k.Kimlik;
            m.Yardimci = Kimse;
            m.Cikti = true;
            k.Ekip = true;
        }

        void MaliBirak(Kisi k, bool dusurdu)
        {
            var m = TasinanMali(k.Kimlik);
            if (m == null) return;
            if (m.Yardimci == k.Kimlik) { m.Yardimci = Kimse; return; }
            if (m.Yardimci != Kimse && !dusurdu)
            {
                m.Tasiyan = m.Yardimci;   // öteki taşımaya devam eder
                m.Yardimci = Kimse;
                return;
            }
            YereKoy(m, k.Yer + transform.up * 0.2f);
            if (!dusurdu || m.Bilgi.Kirilgan <= 0f) return;
            Hasarla(m, 0.35f);
        }

        void YereKoy(Mal m, Vector3 yer)
        {
            var bas = yer + Vector3.up * 0.9f;
            var zemin = yer;
            var n = Physics.RaycastNonAlloc(bas, Vector3.down, zeminVurus, 30f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            var en = float.MaxValue;
            for (var i = 0; i < n; i++)
            {
                var h = zeminVurus[i];
                if (h.distance >= en || h.collider is CharacterController || h.collider.attachedRigidbody != null) continue;
                en = h.distance;
                zemin = h.point;
            }
            m.Hal = MalHali.Yerde;
            m.Tasiyan = m.Yardimci = Kimse;
            m.Konum = zemin;
            m.YerdeSaati = Time.time;
            Yay(Ol.Ses, Kimse, (byte)SesNo.Birak, v: zemin);
        }
        readonly RaycastHit[] zeminVurus = new RaycastHit[16];

        /// <summary>Darbe sertliği 0-1. Değer dörtte birin altına inmez.</summary>
        void Hasarla(Mal m, float siddet)
        {
            var b = m.Bilgi;
            var yeni = Mathf.Max(Mathf.RoundToInt(b.EnAz * 0.25f), Mathf.RoundToInt(m.Deger * (1f - b.Kirilgan * Mathf.Clamp01(siddet) * 0.45f) / 10f) * 10);
            if (yeni >= m.Deger) return;
            var fark = m.Deger - yeni;
            m.Deger = yeni;
            Yay(Ol.Hasarlandi, Kimse, m.No, fark, v: m.Konum);
        }

        // ------------------------------------------------------------ bagaj
        /// <summary>F1 ve uçak gibi özel sürüşlülerin bagajı yoktur; -1 numarasız araçtır.</summary>
        static bool BagajVar(Arac a) => a != null && !a.OzelSurus && a.ParkYeri != -1 && !a.TryGetComponent<F1.F1Pilot>(out _);

        /// <summary>Park araçları, dükkândan alınan araba, trafik ve haritada tek olanlar.</summary>
        static List<Arac> BagajliAraclar()
        {
            bagajlilar.Clear();
            void Ekle(Arac a) { if (BagajVar(a) && a.gameObject.activeInHierarchy && !bagajlilar.Contains(a)) bagajlilar.Add(a); }
            if (AracDunya.Instance != null) foreach (var a in AracDunya.Instance.Gercekler) Ekle(a);
            if (Online.TrafikAraclari.Hepsi != null) foreach (var a in Online.TrafikAraclari.Hepsi) Ekle(a);
            foreach (var a in Online.OzelAraclar.Sabit.Values) Ekle(a);
            Ekle(Online.OzelAraclar.Benim);
            Ekle(Arac.Surulen);
            return bagajlilar;
        }
        static readonly List<Arac> bagajlilar = new();

        /// <summary>Numaradan araç: yakındaki gerçek araçlar ya da odadaki kayıt.</summary>
        public Arac AracBul(short no)
        {
            if (no == -1) return null;
            foreach (var a in BagajliAraclar()) if (a.ParkYeri == no) return a;
            return ag != null && ag.Bagli ? ag.AracBul(no) : null;
        }

        public int BagajDolu(short arac)
        {
            var n = 0;
            foreach (var m in mallar) if (m.Hal == MalHali.Bagajda && m.Arac == arac) n += m.Bilgi.Yer;
            return n;
        }

        void BagajaKoy(Kisi k, short arac)
        {
            var m = TasinanMali(k.Kimlik);
            if (m == null) return;
            if (arac == -1) { MaliBirak(k, false); return; }   // bagajı olmayan araca binildi
            if (BagajDolu(arac) + m.Bilgi.Yer > BagajYeri) { Yay(Ol.BagajDolu, k.Kimlik); if (k.Arabada) MaliBirak(k, false); return; }
            m.Hal = MalHali.Bagajda;
            m.Arac = arac;
            m.Tasiyan = m.Yardimci = Kimse;
            m.Konum = k.Yer;
            m.YerdeSaati = Time.time;
            Yay(Ol.Ses, Kimse, (byte)SesNo.KapiKapat, v: k.Yer);
        }

        void BagajdanAl(Kisi k, short arac)
        {
            if (k.Arabada || TasinanMali(k.Kimlik) != null) return;
            foreach (var m in mallar)
            {
                if (m.Hal != MalHali.Bagajda || m.Arac != arac || (m.Konum - k.Yer).sqrMagnitude > 7f * 7f) continue;
                if (k.Kimlik == Bekci) { YereKoy(m, k.Yer); return; }
                m.Hal = MalHali.Tasinan;
                m.Tasiyan = k.Kimlik;
                k.Ekip = true;
                return;
            }
        }

        void AracDarbesi(short arac, float siddet)
        {
            if (siddet < 0.12f || Time.time < darbeSaati) return;
            darbeSaati = Time.time + 0.4f;
            foreach (var m in mallar) if (m.Hal == MalHali.Bagajda && m.Arac == arac) Hasarla(m, siddet);
        }

        void MallariYonet(float dt)
        {
            foreach (var m in mallar)
            {
                if (m.Hal == MalHali.Tasinan)
                {
                    var k = Bul(m.Tasiyan);
                    if (k == null) { YereKoy(m, m.Konum); continue; }
                    m.Konum = k.Yer;
                    var y = m.Yardimci == Kimse ? null : Bul(m.Yardimci);
                    if (m.Yardimci != Kimse && (y == null || (y.Yer - k.Yer).sqrMagnitude > 3.6f * 3.6f || y.Arabada)) m.Yardimci = Kimse;
                    if (k.Yer.y < -20f) Yerlestir(m);
                }
                else if (m.Hal == MalHali.Bagajda)
                {
                    var a = AracBul(m.Arac);
                    if (a != null) { m.Konum = a.transform.position; m.YerdeSaati = Time.time; }
                    if (a != null && a.Yandi)
                    {
                        m.Deger = Mathf.Max(100, Mathf.RoundToInt(m.Deger * 0.4f / 10f) * 10);
                        YereKoy(m, a.transform.position + a.transform.right * 2.2f - a.transform.forward * 1.5f + Vector3.up * 0.5f);
                    }
                    else if (a == null && Time.time > m.YerdeSaati + 5f) YereKoy(m, m.Konum + Vector3.up * 0.3f);   // araç haritadan kalktı
                }
                else if (m.Hal == MalHali.Yerde && GeceAcik && Time.time > m.YerdeSaati + 40f && Icerde(m.Konum))
                {
                    // binada unutulan malı güvenlik yerine koyar
                    var yakin = false;
                    foreach (var k in kisiler) yakin |= k.Kimlik != Bekci && !k.Olu && k.Hal != KisiHali.Hucrede && (k.Yer - m.Konum).sqrMagnitude < 18f * 18f;
                    if (yakin) m.YerdeSaati = Time.time; else Yerlestir(m);
                }
            }
        }

        // ------------------------------------------------------------ satış
        public Vector3 AliciYeri
        {
            get
            {
                Vector3 p = plan.alicilar[AliciNo];
                return p + Vector3.up * Kampus.KampusKotu.Yukseklik(p);
            }
        }

        public int SatilikToplam(ulong kim, List<Mal> liste = null)
        {
            var t = 0;
            foreach (var m in mallar)
            {
                var olur = m.Hal == MalHali.Tasinan && m.Tasiyan == kim || m.Hal is MalHali.Bagajda or MalHali.Yerde && (m.Konum - AliciYeri).sqrMagnitude < 12f * 12f;
                if (!olur) continue;
                t += m.Deger;
                liste?.Add(m);
            }
            return t;
        }

        void Sat(Kisi k)
        {
            if ((k.Yer - AliciYeri).sqrMagnitude > 7f * 7f) return;
            var liste = new List<Mal>();
            var toplam = SatilikToplam(k.Kimlik, liste);
            if (toplam <= 0) return;
            foreach (var m in liste) { m.Hal = MalHali.Gitti; m.Tasiyan = m.Yardimci = Kimse; }
            Satilan += toplam;
            k.Ekip = true;
            var ekip = kisiler.FindAll(e => e.Ekip && e.Kimlik != Bekci);
            foreach (var e in ekip) { e.Aranma = 0f; Yay(Ol.Odeme, e.Kimlik, (byte)OdemeTuru.Satis, toplam / ekip.Count, (ulong)ekip.Count); }
        }
    }
}
