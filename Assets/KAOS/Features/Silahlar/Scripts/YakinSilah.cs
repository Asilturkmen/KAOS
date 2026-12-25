using System.Collections.Generic;
using Kaos.Araclar;
using UnityEngine;

namespace Kaos.Silahlar
{
    /// <summary>Katana ve balyoz. Sol tık savurur (vuruşlar sırayla değişir), sağ tık özel vuruş: katana atılır, balyoz yeri döver.</summary>
    public class YakinSilah : Weapon
    {
        [Header("Yakın dövüş")]
        [SerializeField] bool balyoz;
        [SerializeField] float hasar = 45f;
        [SerializeField] float menzil = 2.4f;
        [SerializeField] float itme = 4f;
        [SerializeField] float ozelBekleme = 1.3f;
        [SerializeField] AudioClip savurma, vurus;

        readonly RaycastHit[] isabet = new RaycastHit[24];
        readonly Collider[] cevre = new Collider[64];
        readonly HashSet<Object> vurulan = new();
        Savurus savurus;
        int sira;
        float gecen = 10f, dur, ozelSaati, sonSavurma;
        bool vurdu = true, ozel, istek;
        Transform solEl;
        float kos;

        public bool Balyoz => balyoz;
        public override bool FiresBullets => false;
        public override bool ShowsAmmo => false;
        protected override void Shoot(Ray aim) { }

        public override void Equip()
        {
            base.Equip();
            gecen = 10f;
            vurdu = true;
            istek = false;
        }

        public override void Tick(HandInput input)
        {
            var dt = Time.deltaTime;
            var bitti = savurus == null || gecen >= savurus.Sure;
            if (input.FirePressed) istek = true;
            if (bitti || gecen > savurus.Sure * 0.72f)
            {
                if (input.AimHeld && Time.time > ozelSaati) Basla(true);
                else if (istek || input.FireHeld) Basla(false);
            }

            dur -= dt;
            if (dur <= 0f) gecen += dt;   // çarpınca silah bir an takılır
            if (!vurdu && gecen >= savurus.VurusAni)
            {
                vurdu = true;
                Vur();
            }

            var d = Savurus.Durus(balyoz, savurus, gecen);
            if (!balyoz) Kos(ref d, dt);
            PoseInHand(d.yer, d.yon.eulerAngles, 1f, dt);
            if (!balyoz) SolEliAyir();
            Savurus.GovdeyeUygula(Owner.Character.Held, balyoz, savurus, gecen);
        }

        /// <summary>Koşarken kılıç tek elle yanda taşınır; durunca ya da savurunca iki elle tutulur.</summary>
        void Kos(ref (Vector3 yer, Quaternion yon) d, float dt)
        {
            StayReady(0.2f);   // ortak koşu duruşu tüfek içindir, kılıç kendininkini kullanır
            var m = Owner.Motor;
            var savuruyor = savurus != null && gecen < savurus.Sure;
            var hedef = savuruyor || !m.IsGrounded || m.IsSliding ? 0f : Mathf.InverseLerp(5f, 7.5f, m.Speed);
            kos = PlayerView.Damp(kos, hedef, savuruyor ? 28f : 8f, dt);
            var k = Savurus.KosuDurusu(m.StridePhase);
            d = (Vector3.Lerp(d.yer, k.yer, kos), Quaternion.Slerp(d.yon, k.yon, kos));
        }

        void SolEliAyir()
        {
            if (solEl == null) solEl = transform.Find("Kabza_SolEl");
            if (solEl == null || solEl.childCount == 0) return;
            solEl.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
            if (kos < 0.002f) return;
            var kam = Owner.View.transform;
            var k = Savurus.KosuSolEl(Owner.Motor.StridePhase);
            var yon = Quaternion.Slerp(solEl.rotation, kam.rotation * k.yon, kos);
            var tutus = Vector3.Lerp(solEl.GetChild(0).position, kam.TransformPoint(k.yer), kos);
            solEl.SetPositionAndRotation(tutus - yon * solEl.GetChild(0).localPosition, yon);
        }

        void Basla(bool ozelMi)
        {
            istek = false;
            ozel = ozelMi;
            if (Time.time - sonSavurma > 1.4f) sira = 0;
            var no = ozel ? Savurus.Ozel : sira++ % Savurus.Ozel;
            sonSavurma = Time.time;
            savurus = Savurus.Al(balyoz, no);
            gecen = 0f;
            vurdu = false;
            Owner.Sounds.Play(savurma, 0.8f, 0.08f);
            Silahlar.SavurusBildir(balyoz, no);
            if (!ozel) return;
            ozelSaati = Time.time + ozelBekleme;
            var on = Vector3.ProjectOnPlane(Owner.View.transform.forward, Vector3.up).normalized;
            Owner.Motor.AddVelocity(balyoz ? Vector3.up * 5f + on * 2f : on * 15f);
        }

        void Vur()
        {
            var goz = Owner.View.transform;
            vurulan.Clear();
            var guc = ozel ? 1.7f : 1f;
            Owner.CameraRig.AddRecoil(balyoz ? -1.6f : -0.5f, (sira % 2 == 0 ? 1f : -1f) * (balyoz ? 1.2f : 0.7f));
            if (ozel && balyoz)
            {
                YeriDov();
                return;
            }

            var n = Physics.SphereCastNonAlloc(goz.position - goz.forward * 0.2f, balyoz ? 0.5f : 0.42f, goz.forward, isabet, menzil, ~0, QueryTriggerInteraction.Ignore);
            var yakin = float.MaxValue;
            RaycastHit yuzey = default;
            var canli = false;
            for (var i = 0; i < n; i++)
            {
                var h = isabet[i];
                if (h.collider.transform.IsChildOf(Owner.transform)) continue;
                if (h.distance <= 0f) (h.point, h.normal) = (h.collider.ClosestPointOnBounds(goz.position + goz.forward * 0.8f), -goz.forward);
                if (Arada(goz.position, h)) continue;
                if (Isabet(h.collider, h.point, goz.forward, guc)) canli = true;
                if (h.distance < yakin) (yakin, yuzey) = (h.distance, h);
            }
            if (yakin == float.MaxValue) return;
            Carpti(yuzey.point, yuzey.normal, canli ? 0.075f : 0.05f);
        }

        /// <summary>Duvarın arkasındaki şeye vurulmasın.</summary>
        bool Arada(Vector3 goz, RaycastHit h)
        {
            var fark = h.point - goz;
            return fark.magnitude > 0.5f && Owner.RaycastPastSelf(goz, fark.normalized, out var on, fark.magnitude - 0.25f)
                && on.collider != h.collider && on.rigidbody == null && on.collider.GetComponentInParent<Health>() == null;
        }

        void Carpti(Vector3 yer, Vector3 normal, float takilma)
        {
            dur = balyoz ? takilma * 1.6f : takilma;
            Owner.Sounds.Play(vurus, 0.95f, 0.07f);
            Owner.Fx.Impact(yer, normal, balyoz ? 16 : 10);
            Owner.CameraRig.AddRecoil(balyoz ? 2.6f : 0.9f, Random.Range(-1f, 1f));
            kickPosition.Push(new Vector3(0f, 0.2f, -0.9f));
        }

        /// <returns>Canı olan bir şeye değdiyse true.</returns>
        bool Isabet(Collider c, Vector3 yer, Vector3 yon, float guc)
        {
            var can = c.GetComponentInParent<Health>();
            var govde = c.attachedRigidbody;
            var anahtar = can != null ? can : govde != null ? govde : (Object)c;
            if (can == Owner.Health || !vurulan.Add(anahtar)) return false;

            var arac = c.GetComponentInParent<Arac>();
            if (arac != null)
            {
                var hasarli = arac.GetComponent<AracHasar>();
                if (hasarli != null) hasarli.Vur(arac.transform.InverseTransformPoint(yer), arac.transform.InverseTransformDirection(yon), (balyoz ? 0.75f : 0.25f) * guc);
                if (balyoz && govde != null && !govde.isKinematic) govde.AddForceAtPosition((yon + Vector3.up * 0.35f) * (itme * 0.35f * guc), yer, ForceMode.VelocityChange);
            }
            else if (govde != null && !govde.isKinematic) govde.AddForceAtPosition((yon + Vector3.up * 0.3f) * (itme * guc), yer, ForceMode.VelocityChange);

            if (can == null || can.IsDead) return false;
            can.TakeDamage(hasar * guc, Owner.gameObject);
            Owner.Weapons.ReportHit(can.IsDead);
            return true;
        }

        void YeriDov()
        {
            const float Yaricap = 5.5f;
            var on = Vector3.ProjectOnPlane(Owner.View.transform.forward, Vector3.up).normalized;
            var yer = Owner.transform.position + on * 1.3f + Vector3.up * 0.1f;
            var n = Physics.OverlapSphereNonAlloc(yer, Yaricap, cevre, ~0, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++)
            {
                var c = cevre[i];
                if (c.transform.IsChildOf(Owner.transform)) continue;
                if (c.attachedRigidbody == null && c.GetComponentInParent<Health>() == null) continue;
                var p = c.ClosestPointOnBounds(yer);
                var u = Mathf.Clamp01(1f - Vector3.Distance(p, yer) / Yaricap);
                var yon = Vector3.ProjectOnPlane(c.bounds.center - yer, Vector3.up).normalized + Vector3.up * 1.4f;
                Isabet(c, p, yon.normalized, 0.4f + 1.3f * u);
            }
            for (var i = 0; i < 14; i++) AracDunya.Instance?.Efekt.Toz(yer + Quaternion.Euler(0f, i * 25.7f, 0f) * Vector3.forward * 0.9f, Quaternion.Euler(0f, i * 25.7f, 0f) * Vector3.forward * 4f, 1f);
            Carpti(yer, Vector3.up, 0.06f);
            Owner.CameraRig.AddRecoil(4f, Random.Range(-2f, 2f));
        }
    }
}
