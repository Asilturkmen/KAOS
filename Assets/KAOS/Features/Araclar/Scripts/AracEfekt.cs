using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Araclar
{
    /// <summary>Lastik izi ve dumanı, hasarlı araçtan çıkan duman, alev ve patlama. Tüm araçlar aynı parçacıkları paylaşır.</summary>
    public class AracEfekt : MonoBehaviour
    {
        [SerializeField] ParticleSystem duman;
        [SerializeField] ParticleSystem alev;
        [SerializeField] TrailRenderer iz;
        [SerializeField] Light parlama;

        readonly TrailRenderer[] izler = new TrailRenderer[4];
        readonly List<Arac> hasarli = new();
        Arac sonArac;
        float dumanSaati;
        float parlamaBitis, yanginGucu;
        bool yanginIsigi;

        void Awake()
        {
            for (var i = 0; i < izler.Length; i++) izler[i] = i == 0 ? iz : Instantiate(iz, iz.transform.parent);
            foreach (var t in izler) t.emitting = false;
            parlama.enabled = false;
        }

        /// <summary>Canı azalan aracı izler, dumanını çıkarır.</summary>
        public void Izle(Arac a) { if (!hasarli.Contains(a)) hasarli.Add(a); }

        void LateUpdate()
        {
            var a = Arac.Surulen;
            if (a != sonArac) { foreach (var t in izler) { t.emitting = false; } sonArac = a; }
            var tik = Time.time > dumanSaati;
            if (tik) dumanSaati = Time.time + 0.035f;
            if (a != null)
            {
                var hiz = a.Fizik.Govde.linearVelocity;
                for (var i = 0; i < 4 && i < a.Fizik.Tekerler.Length; i++)
                {
                    var t = a.Fizik.Tekerler[i];
                    var kayiyor = t.yerde && t.kayma > 2f;
                    var iz = izler[i];
                    if (kayiyor && !iz.emitting) { iz.transform.position = t.temas + t.normal * 0.02f; iz.emitting = true; }
                    else if (!kayiyor) iz.emitting = false;
                    if (t.yerde) iz.transform.SetPositionAndRotation(t.temas + t.normal * 0.02f, Quaternion.LookRotation(t.normal, a.transform.forward));
                    if (tik && kayiyor && t.kayma > 3f) Puskurt(duman, t.temas + Vector3.up * 0.15f, hiz * 0.18f + Vector3.up * 0.5f + Random.insideUnitSphere * 0.5f, Random.Range(0.7f, 1.2f), new Color(0.86f, 0.86f, 0.88f, Mathf.Clamp01(t.kayma / 14f) * 0.5f), 1.1f);
                }
            }
            if (parlama.enabled) { parlama.intensity = yanginIsigi ? yanginGucu : Mathf.Max(0f, parlamaBitis - Time.time) * 900f; if (Time.time > parlamaBitis) parlama.enabled = yanginIsigi = false; }
            if (!tik) return;
            for (var i = hasarli.Count - 1; i >= 0; i--)
            {
                var h = hasarli[i];
                if (h == null || !h.gameObject.activeInHierarchy || h.Yandi || h.Can.Current > h.Can.Max * 0.6f) { hasarli.RemoveAt(i); continue; }
                var oran = h.Can.Current / h.Can.Max;
                if (h.Yaniyor)
                {
                    // alev kaputtan başlar, süre bittikçe gövdeyi sarar
                    var sar = 1f - h.PatlamayaKalan / 4.5f; var tk = h.Fizik.Tekerler; var yuk = h.Goz.localPosition.y;
                    for (var j = 0; j < 2 + (int)(sar * 5f); j++)
                    {
                        var yk = h.transform.TransformPoint(tk[0].nokta.x * Random.Range(-1f, 1f), yuk * Random.Range(0.3f, 0.85f), Mathf.Lerp(tk[0].nokta.z, tk[^1].nokta.z, Random.value * sar));
                        Puskurt(alev, yk, Vector3.up * Random.Range(1.6f, 3.4f) + h.Fizik.Govde.linearVelocity * 0.7f + Random.insideUnitSphere * 0.7f, Random.Range(0.6f, 1.2f + sar), Color.white, Random.Range(0.4f, 0.75f));
                    }
                    Puskurt(duman, h.transform.TransformPoint(0f, yuk * 1.1f, tk[0].nokta.z * 0.7f), Vector3.up * 3.2f + Random.insideUnitSphere * 0.6f, Random.Range(1.2f, 2.2f), new Color(0.06f, 0.055f, 0.05f, 0.72f), 3.4f);
                    if (!parlama.enabled || yanginIsigi)
                    {
                        yanginIsigi = true; parlama.enabled = true; parlamaBitis = Time.time + 0.1f;
                        parlama.transform.position = h.transform.position + Vector3.up * 2f;
                        yanginGucu = Random.Range(45f, 85f) * (0.5f + sar);
                    }
                    continue;
                }
                if (Random.value > 0.55f) continue;
                var kaput = h.transform.TransformPoint(h.Fizik.Tekerler[0].nokta.x * Random.Range(-0.5f, 0.5f), h.Goz.localPosition.y * 0.78f, h.Fizik.Tekerler[0].nokta.z);
                var ton = Mathf.Lerp(0.05f, 0.8f, oran / 0.6f);
                Puskurt(duman, kaput, Vector3.up * 1.7f + h.Fizik.Govde.linearVelocity * 0.3f + Random.insideUnitSphere * 0.4f, Random.Range(0.6f, 1.1f), new Color(ton, ton, ton, 0.55f), 2f);
                if (oran < 0.25f) Puskurt(alev, kaput, Vector3.up * 1.6f + h.Fizik.Govde.linearVelocity * 0.6f + Random.insideUnitSphere * 0.5f, Random.Range(0.5f, 1f), Color.white, 0.5f);
            }
        }

        static void Puskurt(ParticleSystem p, Vector3 yer, Vector3 hiz, float boy, Color renk, float omur)
        {
            p.Emit(new ParticleSystem.EmitParams { position = yer, velocity = hiz, startSize = boy, startColor = renk, startLifetime = omur * Random.Range(0.8f, 1.2f), rotation = Random.Range(0f, 360f) }, 1);
        }

        /// <summary>Sert çarpmada vurulan yerden kalkan toz. siddet 0-1.</summary>
        public void Toz(Vector3 yer, Vector3 hiz, float siddet)
        {
            var n = Mathf.RoundToInt(Mathf.Lerp(3f, 11f, siddet));
            for (var i = 0; i < n; i++) Puskurt(duman, yer + Random.insideUnitSphere * 0.5f, hiz * 0.25f + Random.insideUnitSphere * 2.2f + Vector3.up * 0.9f, Random.Range(0.7f, 1.5f) * (0.6f + siddet), new Color(0.62f, 0.6f, 0.56f, 0.38f), 1.1f);
        }

        public void Patlat(Vector3 yer, float boy)
        {
            for (var i = 0; i < 34; i++) Puskurt(alev, yer + Random.insideUnitSphere * boy * 0.4f, Random.onUnitSphere * Random.Range(2f, 9f) + Vector3.up * 3f, Random.Range(1.4f, 3.2f), Color.white, 0.6f);
            for (var i = 0; i < 26; i++) Puskurt(duman, yer + Random.insideUnitSphere * boy * 0.5f, Random.onUnitSphere * Random.Range(1f, 5f) + Vector3.up * 4f, Random.Range(2f, 4.2f), new Color(0.09f, 0.08f, 0.08f, 0.8f), 3f);
            for (var i = 0; i < 22; i++) Puskurt(alev, yer, Random.onUnitSphere * Random.Range(9f, 19f) + Vector3.up * 5f, Random.Range(0.25f, 0.6f), new Color(1f, 0.85f, 0.6f), 0.9f);   // saçılan kor
            for (var i = 0; i < 14; i++) Puskurt(duman, yer + Vector3.up * i * 0.5f, Vector3.up * Random.Range(3f, 7f) + Random.insideUnitSphere, Random.Range(2.6f, 4.6f), new Color(0.05f, 0.045f, 0.045f, 0.85f), Random.Range(4f, 6f));   // yükselen sütun
            if (Gorunum.KursunIzleri.Ornek && Physics.Raycast(yer, Vector3.down, out var z, 4f, ~0, QueryTriggerInteraction.Ignore) && !z.rigidbody) Gorunum.KursunIzleri.Ornek.Koy(Gorunum.IzTuru.Yanik, z.point, z.normal, boy * 3.2f);
            yanginIsigi = false;
            parlama.transform.position = yer + Vector3.up * 2f;
            parlama.enabled = true;
            parlamaBitis = Time.time + 0.35f;
        }
    }
}
