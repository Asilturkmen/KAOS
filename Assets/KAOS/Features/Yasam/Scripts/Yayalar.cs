using System.Collections.Generic;
using Kaos.Araclar;
using Kaos.GeceGunduz;
using Kaos.Kampus;
using UnityEngine;

namespace Kaos.Yasam
{
    /// <summary>
    /// Kampüsün insanları. Sabit sayıda kişi vardır; oyuncudan uzaklaşan kaybolur ve ileride, görülmeyen bir yerde yeniden çıkar.
    /// Her bilgisayar kendi kalabalığını yürütür, ağdan geçmez.
    /// </summary>
    public class Yayalar : MonoBehaviour
    {
        [SerializeField] KaosCharacter yedek;
        [SerializeField] AnimationClip oturma, oturmaKonusma, konusma, kolBagli;
        [SerializeField, Range(0, 40)] int sayi = 18, hafifSayi = 7;

        const float Cik = 105f, Dogus = 88f, Yakin = 34f;

        public AnimationClip Oturma => oturma;
        public AnimationClip OturmaKonusma => oturmaKonusma;
        public AnimationClip Konusma => konusma;
        public AnimationClip KolBagli => kolBagli;
        /// <summary>Yakındaki hızlı araçlar: yayalar bunlardan kaçar.</summary>
        public readonly List<Arac> Hizli = new();
        public readonly List<Yaya> Hepsi = new();

        readonly List<Matrix4x4> banklar = new();
        readonly HashSet<int> dolu = new();
        Camera kam;
        float aracSaati, dogumSaati;
        int acilan;

        void Start()
        {
            transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            foreach (var k in FindObjectsByType<KampusCizer>()) foreach (var ad in new[] { "bank", "bankmavi" }) k.Yerler(ad, banklar, out _);
            CombatFx.Isabet += Ates;
        }

        void OnDestroy() => CombatFx.Isabet -= Ates;

        void Ates(Vector3 yer, Vector3 normal, Vector3 yon, Collider c)
        {
            foreach (var y in Hepsi) if (y.Durum != Yaya.Hal.Kapali && (y.transform.position - yer).sqrMagnitude < 26f * 26f) y.Kork(yer);
        }

        bool Gorunur(Vector3 p, float pay)
        {
            var v = kam.WorldToViewportPoint(p + Vector3.up);
            return v.z > -1f && v.x > -pay && v.x < 1f + pay && v.y > -pay && v.y < 1f + pay;
        }

        void Update()
        {
            if (!kam || !kam.isActiveAndEnabled) kam = Camera.main;
            if (!kam) return;
            var goz = kam.transform.position;
            var hafif = KaosSettings.LightGraphics;
            var istenen = Mathf.RoundToInt((hafif ? hafifSayi : sayi) * Mathf.Lerp(1f, 0.4f, Zaman.Gece));
            // insanlar açılışta birer birer yaratılır, takılma olmaz
            if (Hepsi.Count < istenen && Time.frameCount % 6 == 0)
            {
                var y = new GameObject("Yaya " + (acilan + 1)).AddComponent<Yaya>();
                y.transform.SetParent(transform, false);
                y.Kur(this, yedek, Insanlar.Insanlar.Siradaki());
                acilan++;
                Hepsi.Add(y);
            }
            if (Time.time > aracSaati)
            {
                aracSaati = Time.time + 0.4f;
                Hizli.Clear();
                foreach (var a in FindObjectsByType<Arac>())
                    if (a.Fizik && a.Fizik.Govde && !a.Fizik.Govde.isKinematic && a.Fizik.Govde.linearVelocity.sqrMagnitude > 9f && (a.transform.position - goz).sqrMagnitude < 90f * 90f) Hizli.Add(a);
            }
            var yuksek = goz.y - KampusKotu.Yukseklik(goz) > 60f;
            var acik = 0;
            foreach (var y in Hepsi)
            {
                if (y.Durum == Yaya.Hal.Kapali) continue;
                var u = (y.transform.position - goz).magnitude;
                acik++;
                if (u > Cik || acik > istenen && !Gorunur(y.transform.position, 0.1f)) { y.Kapat(); continue; }
                y.Isle(Time.deltaTime, u, Gorunur(y.transform.position, 0.1f));
            }
            if (yuksek || acik >= istenen || Time.time < dogumSaati) return;
            dogumSaati = Time.time + 0.12f;
            var bos = Hepsi.Find(y => y.Durum == Yaya.Hal.Kapali);
            if (bos) Dogur(bos, goz);
        }

        void Dogur(Yaya y, Vector3 goz)
        {
            var ilk = Time.timeSinceLevelLoad < 12f;
            var zar = Random.value;
            if (zar < 0.28f && banklar.Count > 0)
            {
                for (var i = 0; i < 40; i++)
                {
                    var b = Random.Range(0, banklar.Count);
                    var m = banklar[b];
                    var p = (Vector3)m.GetColumn(3);
                    var u = (p - goz).magnitude;
                    if (u > Dogus || u < 12f || Gorunur(p, 0.05f) && u < 60f && !ilk || Hepsi.Exists(q => q.Durum != Yaya.Hal.Kapali && (q.transform.position - p).sqrMagnitude < 4f)) continue;
                    y.Otur(p + Vector3.up * 0.02f, m.rotation.eulerAngles.y);
                    return;
                }
            }
            if (!YayaYolu.Nokta(goz, ilk ? 14f : 30f, Dogus, out var yer)) return;
            if (!ilk && Gorunur(yer, 0.05f) && (yer - goz).magnitude < 70f) return;
            if (zar > 0.80f)
            {
                var es = Hepsi.Find(q => q != y && q.Durum == Yaya.Hal.Kapali);
                if (es)
                {
                    var yan = Quaternion.Euler(0f, Random.value * 360f, 0f) * Vector3.forward * 0.55f;
                    y.Sohbet(yer - yan, y, true);
                    es.Sohbet(yer + yan, y, false);
                    y.Sohbet(yer - yan, es, false);
                    return;
                }
            }
            y.Gez(yer);
        }

        void LateUpdate()
        {
            if (!kam) return;
            var goz = kam.transform.position;
            for (var i = 0; i < Hepsi.Count; i++)
            {
                var y = Hepsi[i];
                if (y.Durum == Yaya.Hal.Kapali) continue;
                // arkada kalan çizilmez; gölgesi görünebilecek kadar yakınsa çizilir
                var u = (y.transform.position - goz).magnitude;
                y.Poz(u < 12f || Gorunur(y.transform.position, 0.12f), u < 18f ? 1 : u < 40f ? 2 : 4);
            }
        }
    }
}
