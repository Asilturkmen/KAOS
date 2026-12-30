using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Silahlar
{
    /// <summary>Ölen insanın gövdesini fiziğe bırakır (ragdoll). Kemik, çarpışma ve eklemler çalışırken kurulur, canı dolunca kaldırılır.</summary>
    public class Yigilma : MonoBehaviour
    {
        class Kemik { public Transform t; public Rigidbody r; public GameObject carp; public Joint e; }

        readonly List<Kemik> kemikler = new();
        readonly List<(Transform t, Vector3 p, Quaternion q)> duruslar = new();
        KaosCharacter karakter;
        Health can;
        float basladi, bakma;
        bool acik;

        public bool Acik => acik;

        /// <param name="hiz">Ölürken gövdenin hızı.</param>
        /// <param name="itme">nokta'ya en yakın kemiğe verilen ek hız.</param>
        public static Yigilma Baslat(KaosCharacter k, Vector3 hiz, Vector3 nokta = default, Vector3 itme = default)
        {
            if (!k || !k.TryGetComponent<Animator>(out var a) || !a.isHuman) return null;
            if (!k.TryGetComponent<Yigilma>(out var y)) y = k.gameObject.AddComponent<Yigilma>();
            y.Kur(k, a, hiz, nokta, itme);
            return y;
        }

        void Kur(KaosCharacter k, Animator a, Vector3 hiz, Vector3 nokta, Vector3 itme)
        {
            if (acik) { It(nokta, itme); return; }
            acik = true;
            karakter = k;
            can = GetComponentInParent<Health>();
            basladi = Time.time;
            k.enabled = false;
            duruslar.Clear();
            var kalca = a.GetBoneTransform(HumanBodyBones.Hips);
            foreach (var t in kalca.GetComponentsInChildren<Transform>()) duruslar.Add((t, t.localPosition, t.localRotation));

            Transform B(HumanBodyBones b) => a.GetBoneTransform(b);
            var gogus = B(HumanBodyBones.UpperChest) ? B(HumanBodyBones.UpperChest) : B(HumanBodyBones.Chest);
            var kk = Ekle(kalca, null, 13f);
            Kutu(kk, new Vector3(0.28f, 0.20f, 0.19f), Vector3.zero);
            var kg = Ekle(gogus, kk, 18f, 28f, 22f);
            Kutu(kg, new Vector3(0.32f, 0.36f, 0.21f), Vector3.down * 0.02f);
            var kf = Ekle(B(HumanBodyBones.Head), kg, 5f, 45f, 35f);
            var s = kf.carp.AddComponent<SphereCollider>();
            (s.radius, s.center) = (0.105f, kf.carp.transform.InverseTransformPoint(kf.t.position + transform.up * 0.08f));
            void Uzuv(HumanBodyBones ust, HumanBodyBones alt, HumanBodyBones uc, Kemik baba, float r, float kutle, float ac, float ac2)
            {
                var u = Ekle(B(ust), baba, kutle, ac, ac);
                Kapsul(u, B(alt).position, r);
                var l = Ekle(B(alt), u, kutle * 0.65f, ac2, 12f);
                Kapsul(l, B(uc).position + (B(uc).position - B(alt).position).normalized * 0.08f, r * 0.82f);
            }
            Uzuv(HumanBodyBones.RightUpperArm, HumanBodyBones.RightLowerArm, HumanBodyBones.RightHand, kg, 0.048f, 2.4f, 65f, 70f);
            Uzuv(HumanBodyBones.LeftUpperArm, HumanBodyBones.LeftLowerArm, HumanBodyBones.LeftHand, kg, 0.048f, 2.4f, 65f, 70f);
            Uzuv(HumanBodyBones.RightUpperLeg, HumanBodyBones.RightLowerLeg, HumanBodyBones.RightFoot, kk, 0.075f, 7f, 50f, 60f);
            Uzuv(HumanBodyBones.LeftUpperLeg, HumanBodyBones.LeftLowerLeg, HumanBodyBones.LeftFoot, kk, 0.075f, 7f, 50f, 60f);
            foreach (var x in kemikler) x.r.linearVelocity = hiz + Random.insideUnitSphere * 0.25f;
            It(nokta, itme);
        }

        void It(Vector3 nokta, Vector3 itme)
        {
            if (itme == default || kemikler.Count == 0) return;
            Kemik en = null;
            var u = float.MaxValue;
            foreach (var k in kemikler) { if (!k.r) continue; var d = (k.r.worldCenterOfMass - nokta).sqrMagnitude; if (d < u) (u, en) = (d, k); }
            if (en != null) en.r.AddForce(itme, ForceMode.VelocityChange);
            if (kemikler[0].r) kemikler[0].r.AddForce(itme * 0.35f, ForceMode.VelocityChange);
        }

        Kemik Ekle(Transform t, Kemik baba, float kutle, float a1 = 0f, float a2 = 0f)
        {
            var k = new Kemik { t = t, r = t.gameObject.AddComponent<Rigidbody>() };
            (k.r.mass, k.r.linearDamping, k.r.angularDamping, k.r.interpolation) = (kutle, 0.08f, 0.9f, RigidbodyInterpolation.Interpolate);
            (k.r.maxDepenetrationVelocity, k.r.solverIterations) = (3f, 10);
            k.carp = new GameObject("Yığılma") { layer = t.gameObject.layer };
            k.carp.transform.SetParent(t, false);
            k.carp.transform.rotation = transform.rotation;
            if (baba != null)
            {
                var e = t.gameObject.AddComponent<ConfigurableJoint>();
                e.connectedBody = baba.r;
                e.axis = t.InverseTransformDirection(transform.right);
                e.secondaryAxis = t.InverseTransformDirection(transform.up);
                e.xMotion = e.yMotion = e.zMotion = ConfigurableJointMotion.Locked;
                e.angularXMotion = e.angularYMotion = e.angularZMotion = ConfigurableJointMotion.Limited;
                e.lowAngularXLimit = new SoftJointLimit { limit = -a1 };
                e.highAngularXLimit = new SoftJointLimit { limit = a1 };
                e.angularYLimit = e.angularZLimit = new SoftJointLimit { limit = a2 };
                e.projectionMode = JointProjectionMode.PositionAndRotation;
                e.rotationDriveMode = RotationDriveMode.Slerp;
                e.slerpDrive = new JointDrive { positionDamper = kutle * 0.6f, maximumForce = 1000f };   // kaslar bir anda boşalmaz
                k.e = e;
            }
            kemikler.Add(k);
            return k;
        }

        static void Kutu(Kemik k, Vector3 boy, Vector3 kayma) { var b = k.carp.AddComponent<BoxCollider>(); (b.size, b.center) = (boy, kayma); }

        static void Kapsul(Kemik k, Vector3 uc, float r)
        {
            var d = uc - k.t.position;
            k.carp.transform.SetPositionAndRotation(k.t.position + d * 0.5f, Quaternion.LookRotation(d));
            var c = k.carp.AddComponent<CapsuleCollider>();
            (c.direction, c.radius, c.height) = (2, r, d.magnitude);
        }

        /// <summary>Kopan uzvun kemiklerini fizikten çıkarır.</summary>
        public static void Birak(KaosCharacter k, Transform kok)
        {
            if (!k || !k.TryGetComponent<Yigilma>(out var y) || !y.acik) return;
            for (var i = y.kemikler.Count - 1; i >= 0; i--)
            {
                if (!y.kemikler[i].t.IsChildOf(kok)) continue;
                y.Sok(y.kemikler[i]);
                y.kemikler.RemoveAt(i);
            }
        }

        void Sok(Kemik k)
        {
            if (k.e) Destroy(k.e);
            if (k.carp) Destroy(k.carp);
            if (k.r) { k.r.isKinematic = true; Destroy(k.r); }
        }

        void Update()
        {
            if (!acik || Time.time < bakma) return;
            bakma = Time.time + 0.2f;
            if (can && !can.IsDead) { Kaldir(); return; }
            // durulan gövde fiziği bırakır, işlemci harcamaz
            if (Time.time < basladi + 5f || kemikler.Count == 0 || !kemikler[0].r) return;
            foreach (var k in kemikler) if (k.r && k.r.linearVelocity.sqrMagnitude > 0.02f) return;
            foreach (var k in kemikler) Sok(k);
            kemikler.Clear();
        }

        public void Kaldir()
        {
            if (!acik) return;
            acik = false;
            foreach (var k in kemikler) Sok(k);
            kemikler.Clear();
            foreach (var (t, p, q) in duruslar) if (t) t.SetLocalPositionAndRotation(p, q);
            if (karakter) karakter.enabled = true;
        }
    }
}
