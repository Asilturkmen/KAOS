using System.Collections.Generic;
using Kaos.Araclar;
using UnityEngine;

namespace Kaos.Silahlar
{
    /// <summary>Atılmış el bombası: seker, süresi dolunca patlar. Hasarı yalnızca atanın bilgisayarı verir, ötekiler görüntüyü oynatır.</summary>
    public class Bomba : MonoBehaviour
    {
        const float Fitil = 3.1f, Yaricap = 8.5f, EnCokHasar = 165f;

        [SerializeField] Rigidbody govde;
        [SerializeField] AudioSource ses;
        [SerializeField] AudioClip sekme, patlama;

        KaosPlayer atan;
        float patlar, sonSes;

        /// <param name="kim">Atan yerel oyuncu; başkasının bombasıysa null.</param>
        public void Firlat(KaosPlayer kim, Vector3 hiz, Vector3 donme)
        {
            atan = kim;
            patlar = Time.time + Fitil + (kim == null ? 0.6f : 0f);   // uzaktakinde patlama haberini bekler
            govde.linearVelocity = hiz;
            govde.angularVelocity = donme;
            if (kim == null) return;
            foreach (var c in kim.GetComponentsInChildren<Collider>())
                foreach (var b in GetComponentsInChildren<Collider>()) Physics.IgnoreCollision(b, c);
        }

        void OnCollisionEnter(Collision c)
        {
            var v = c.relativeVelocity.magnitude;
            if (v < 1f || Time.time < sonSes + 0.08f) return;
            sonSes = Time.time;
            ses.pitch = Random.Range(0.9f, 1.12f);
            ses.PlayOneShot(sekme, Mathf.Clamp01(v / 9f));
        }

        void Update()
        {
            if (Time.time >= patlar) Patla(transform.position);
        }

        public void Patla(Vector3 yer)
        {
            if (atan != null)
            {
                HasarVer(yer);
                Silahlar.PatlamaBildir(yer);
            }
            Goster(yer, patlama);
            Destroy(gameObject);
        }

        static void Goster(Vector3 yer, AudioClip klip)
        {
            if (AracDunya.Instance != null) AracDunya.Instance.Efekt.Patlat(yer + Vector3.up * 0.3f, 1.9f);
            var g = new GameObject("Bomba Sesi");
            g.transform.position = yer;
            var s = g.AddComponent<AudioSource>();
            (s.clip, s.spatialBlend, s.minDistance, s.maxDistance, s.rolloffMode) = (klip, 1f, 9f, 320f, AudioRolloffMode.Logarithmic);
            s.Play();
            Destroy(g, klip.length + 0.2f);
            var p = KaosPlayer.Local;
            if (p == null || !p.ControlEnabled) return;
            var u = Mathf.Clamp01(1f - Vector3.Distance(p.transform.position, yer) / 28f);
            if (u > 0f) p.CameraRig.AddRecoil(7f * u * u, Random.Range(-4f, 4f) * u);
        }

        void HasarVer(Vector3 yer)
        {
            var canlar = new HashSet<Health>();
            var govdeler = new HashSet<Rigidbody>();
            var kendi = false;
            foreach (var c in Physics.OverlapSphere(yer, Yaricap, ~0, QueryTriggerInteraction.Ignore))
            {
                if (c.transform.IsChildOf(transform)) continue;
                var u = Mathf.Clamp01(1f - Vector3.Distance(c.ClosestPointOnBounds(yer), yer) / Yaricap);
                var rb = c.attachedRigidbody;
                if (rb != null && !rb.isKinematic && govdeler.Add(rb)) rb.AddExplosionForce(c.GetComponentInParent<Arac>() != null ? 5f : 9f, yer, Yaricap, 0.8f, ForceMode.VelocityChange);
                var h = c.GetComponentInParent<Health>();
                if (h == null || h.IsDead || !canlar.Add(h)) continue;
                // Duvarın arkası korur
                var fark = c.bounds.center - yer;
                var duvar = Physics.Raycast(yer + Vector3.up * 0.15f, fark.normalized, out var on, fark.magnitude, ~0, QueryTriggerInteraction.Ignore)
                    && on.rigidbody == null && on.collider.GetComponentInParent<Health>() == null;
                h.TakeDamage(EnCokHasar * u * u * (duvar ? 0.2f : 1f), atan.gameObject);
                if (h == atan.Health) kendi = true;
                else atan.Weapons.ReportHit(h.IsDead);
            }
            if (!kendi) return;
            var it = atan.transform.position + Vector3.up - yer;
            atan.Motor.AddVelocity((it.normalized + Vector3.up * 0.6f) * (13f * Mathf.Clamp01(1f - it.magnitude / Yaricap)));
        }
    }
}
