using System.Collections.Generic;
using Kaos.Araclar;
using UnityEngine;

namespace Kaos.F16
{
    /// <summary>Havadaki füze ya da bomba. Hasarı yalnızca atanın bilgisayarı verir, ötekilerde yalnızca görüntüdür.</summary>
    public class F16Muhimmat : MonoBehaviour
    {
        public const float YerCekimi = 14f;

        [SerializeField] bool gudumlu;
        [SerializeField] float yaricap = 11f, hasar = 420f;
        [SerializeField] TrailRenderer iz;
        [SerializeField] GameObject alev;
        [SerializeField] AudioClip patlama;

        readonly RaycastHit[] vurus = new RaycastHit[8];
        KaosPlayer atan;
        Rigidbody ucak;
        Transform hedef;
        Vector3 hiz, nereye;
        float dogdu;

        /// <param name="kim">Atan yerel oyuncu; başkasınınsa null.</param>
        public void Firlat(KaosPlayer kim, Rigidbody atanUcak, Vector3 ilkHiz, Vector3 yer, Transform izlenen)
        {
            (atan, ucak, hiz, nereye, hedef, dogdu) = (kim, atanUcak, ilkHiz, yer, izlenen, Time.time);
        }

        void Update()
        {
            var dt = Time.deltaTime;
            var gecen = Time.time - dogdu;
            if (gudumlu)
            {
                if (hedef != null) nereye = hedef.position + Vector3.up * 0.8f;
                var surat = Mathf.MoveTowards(hiz.magnitude, 330f, 190f * dt);
                var yon = hiz.normalized;
                if (gecen > 0.12f) yon = Vector3.RotateTowards(yon, (nereye - transform.position).normalized, Mathf.Lerp(1.2f, 4.5f, gecen) * dt, 0f);
                hiz = yon * surat;
            }
            else hiz += Vector3.down * (YerCekimi * dt);
            var adim = hiz * dt;
            var boy = adim.magnitude;
            if (boy > 0f && Degdi(adim / boy, boy, out var nokta)) { Patla(nokta); return; }
            transform.SetPositionAndRotation(transform.position + adim, Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(hiz), 1f - Mathf.Exp(-(gudumlu ? 14f : 3f) * dt)));
            // hedefin dibinden geçerken de patlar
            if (gudumlu && gecen > 0.3f && (nereye - transform.position).sqrMagnitude < 9f) { Patla(transform.position); return; }
            if (gecen > (gudumlu ? 8f : 25f) || transform.position.y < -20f) Patla(transform.position);
        }

        bool Degdi(Vector3 yon, float boy, out Vector3 nokta)
        {
            nokta = default;
            var en = float.MaxValue;
            var n = Physics.RaycastNonAlloc(transform.position, yon, vurus, boy + 1.2f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++)
            {
                if (ucak != null && vurus[i].rigidbody == ucak || vurus[i].distance >= en) continue;
                en = vurus[i].distance;
                nokta = vurus[i].point + vurus[i].normal * 0.2f;
            }
            return en < float.MaxValue;
        }

        void Patla(Vector3 yer)
        {
            enabled = false;
            if (atan != null) HasarVer(yer);
            var e = AracDunya.Instance != null ? AracDunya.Instance.Efekt : null;
            if (e != null) for (var i = 0; i < (gudumlu ? 2 : 6); i++)
            {
                var d = Random.insideUnitCircle * (i == 0 ? 0f : yaricap * 0.32f);
                e.Patlat(yer + new Vector3(d.x, 0.6f + (i % 3) * 1.3f, d.y), yaricap * 0.45f);
            }
            var g = new GameObject("F16 Patlama");
            g.transform.position = yer;
            var s = g.AddComponent<AudioSource>();
            (s.clip, s.spatialBlend, s.minDistance, s.maxDistance, s.rolloffMode, s.pitch) = (patlama, 1f, gudumlu ? 45f : 70f, 1800f, AudioRolloffMode.Logarithmic, gudumlu ? 1.1f : 0.85f);
            s.Play();
            Destroy(g, patlama.length / s.pitch + 0.2f);
            // İz havada kalıp kendiliğinden sönsün
            if (iz != null) { iz.transform.SetParent(null, true); iz.emitting = false; Destroy(iz.gameObject, iz.time + 0.1f); }
            Destroy(gameObject);
        }

        void HasarVer(Vector3 yer)
        {
            AracDunya.Instance.ParktakileriYap(yer, yaricap * 0.8f);
            Physics.SyncTransforms();
            var canlar = new HashSet<Health>();
            var govdeler = new HashSet<Rigidbody>();
            foreach (var c in Physics.OverlapSphere(yer, yaricap, ~0, QueryTriggerInteraction.Ignore))
            {
                var u = Mathf.Clamp01(1f - Vector3.Distance(c.ClosestPointOnBounds(yer), yer) / yaricap);
                var rb = c.attachedRigidbody;
                if (rb != null && rb != ucak && !rb.isKinematic && govdeler.Add(rb)) rb.AddExplosionForce(gudumlu ? 9f : 14f, yer, yaricap, 1.2f, ForceMode.VelocityChange);
                var h = c.GetComponentInParent<Health>();
                if (h == null || h.IsDead || !canlar.Add(h)) continue;
                h.TakeDamage(hasar * Mathf.Sqrt(u), atan.gameObject);
                if (h != atan.Health) atan.Weapons.ReportHit(h.IsDead);
            }
        }
    }
}
