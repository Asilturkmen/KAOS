using System.Collections.Generic;
using Kaos.Araclar;
using Kaos.Silahlar;
using UnityEngine;

namespace Kaos.Kasnak
{
    /// <summary>İki elde birer pala. Sol tık sırayla üç vuruş yapar; ne kadar hızlı uçuyorsan o kadar sert keser.</summary>
    public class CiftPala : HandItem
    {
        [SerializeField] Transform sag, sol;
        [SerializeField] AudioClip savurma, isabet;
        [SerializeField] float hasar = 42f;

        readonly Collider[] cevre = new Collider[48];
        readonly HashSet<Object> vurulan = new();
        Savurus vurus;
        float gecen = 10f, dur, sonSavurma, kos, ucus;
        int sira;
        bool istek, carpti;

        /// <summary>Uçarken görüş açısı hızla açılır.</summary>
        public override float AimFov => KaosSettings.Fov + KasnakTakimi.GorusEki;

        public override void Tick(HandInput input)
        {
            var dt = Time.deltaTime;
            if (input.FirePressed) istek = true;
            if ((vurus == null || gecen > vurus.Sure * 0.68f) && (istek || input.FireHeld)) Basla();
            dur -= dt;
            if (dur <= 0f) gecen += dt;
            // Keskin an kısa bir pencere: yanından uçarak geçerken de değer
            if (vurus != null && gecen >= vurus.VurusAni - 0.05f && gecen <= vurus.VurusAni + 0.10f) Kes();

            var m = Owner.Motor;
            var vuruyor = vurus != null && gecen < vurus.Sure;
            StayReady(0.2f);
            ucus = PlayerView.Damp(ucus, KasnakTakimi.Ucuyor ? 1f : 0f, 7f, dt);
            kos = PlayerView.Damp(kos, m.IsGrounded && !m.IsSliding ? Mathf.InverseLerp(5f, 7.5f, m.Speed) : 0f, 8f, dt);
            PoseInHand(Vector3.zero, Vector3.zero, vuruyor ? 0.5f : 0.8f, dt);
            Koy(sag, false);
            Koy(sol, true);
            PalaHareket.GovdeyeUygula(Owner.Character, kos, ucus, vurus, gecen);
        }

        void Koy(Transform el, bool solMu)
        {
            var (yer, yon) = PalaHareket.Goz(solMu, kos, ucus, Owner.Motor.StridePhase, vurus, gecen);
            el.SetLocalPositionAndRotation(yer, yon);
        }

        void Basla()
        {
            istek = carpti = false;
            if (Time.time - sonSavurma > 1.3f) sira = 0;
            sonSavurma = Time.time;
            var no = sira++ % PalaHareket.VurusSayisi;
            vurus = PalaHareket.Al(no);
            gecen = 0f;
            vurulan.Clear();
            Owner.Sounds.Play(savurma, 0.75f, 0.12f);
            KasnakAg.VurusBildir(no);
        }

        void Kes()
        {
            var goz = Owner.View.transform;
            var hiz = Owner.Motor.Velocity;
            var guc = 1f + Mathf.Clamp(hiz.magnitude - 9f, 0f, 32f) / 16f;
            var bas = goz.position - Vector3.up * 0.3f + goz.forward * 0.7f;
            var n = Physics.OverlapCapsuleNonAlloc(bas, bas + goz.forward * 1.0f + hiz * 0.05f, 1.25f, cevre, ~0, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++)
            {
                var c = cevre[i];
                if (c.transform.IsChildOf(Owner.transform)) continue;
                var can = c.GetComponentInParent<Health>();
                var govde = c.attachedRigidbody;
                if (can == null && govde == null || can == Owner.Health) continue;
                if (!vurulan.Add(can != null ? can : govde)) continue;
                var yer = c.ClosestPointOnBounds(bas);
                var fark = yer - goz.position;
                if (fark.magnitude > 0.6f && Owner.RaycastPastSelf(goz.position, fark.normalized, out var ara, fark.magnitude - 0.25f)
                    && ara.collider != c && ara.rigidbody == null && ara.collider.GetComponentInParent<Health>() == null) continue;   // duvarın arkası
                var yon = (goz.forward + hiz * 0.03f).normalized;
                var arac = c.GetComponentInParent<Arac>();
                if (arac != null && arac.TryGetComponent<AracHasar>(out var h)) h.Vur(arac.transform.InverseTransformPoint(yer), arac.transform.InverseTransformDirection(yon), 0.25f * guc);
                else if (arac == null && govde != null && !govde.isKinematic) govde.AddForceAtPosition((yon + Vector3.up * 0.3f) * (3.5f * guc), yer, ForceMode.VelocityChange);
                if (can != null && !can.IsDead)
                {
                    can.TakeDamage(hasar * guc, Owner.gameObject);
                    Owner.Weapons.ReportHit(can.IsDead);
                }
                Owner.Fx.Impact(yer, -yon, 10);
                if (carpti) continue;
                carpti = true;
                dur = KasnakTakimi.Ucuyor ? 0.02f : 0.05f;
                Owner.Sounds.Play(isabet, 0.9f, 0.1f);
                Owner.CameraRig.AddRecoil(0.8f, Random.Range(-1f, 1f));
            }
        }
    }
}
