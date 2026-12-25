using System.Collections.Generic;
using Kaos.Araclar;
using UnityEngine;

namespace Kaos.Kopekler
{
    /// <summary>
    /// Tampona asılan köpeklerin araca etkisi. Kara köpek tek başına üç köpek sayılır. Bir iki köpek aracı yalnızca ağırlaştırır; üçü birden asılınca araç geri geri çekilmeye
    /// başlar ve son köpek ölene kadar sürer. Kuvveti, aracın fiziği hangi bilgisayardaysa o uygular.
    /// </summary>
    public sealed class KopekTamponu
    {
        public const int KancaSayisi = 5;
        public const float EnCokTutmaHizi = 10f;
        const int CekmeyeYeten = 3;
        const float AgizUzakligi = 0.78f;   // köpeğin ortasından dişine
        const float KopmaHizi = 14f;        // m/s, bir iki köpek bundan hızlı giden araçta tutunamaz

        static readonly float[] Yanlar = { 0f, -0.42f, 0.42f, -0.84f, 0.84f };
        static readonly float[] Hizlar = { 0f, 0.8f, 1.5f, 2.2f, 2.7f, 3.1f };
        static readonly Dictionary<Arac, Bounds> olculer = new();

        readonly Dictionary<Arac, int> asili = new();
        readonly HashSet<Arac> cekilen = new();
        readonly List<Arac> gecici = new();
        readonly RaycastHit[] vurus = new RaycastHit[12];

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla() => olculer.Clear();

        static Bounds Kutu(Arac a)
        {
            if (!olculer.TryGetValue(a, out var b)) olculer[a] = b = Av.Olc(a);
            return b;
        }

        public static bool Tutunur(Arac a) => a != null && a.gameObject.activeInHierarchy && a.Fizik != null && !a.Yandi && a.transform.up.y > 0.5f;

        static float Yan(Bounds b, int kanca) => Yanlar[kanca] * Mathf.Min(1f, (b.extents.x - 0.1f) / 0.84f) + b.center.x;

        /// <summary>Bu kancadaki köpeğin duracağı yer (tekerlek hizasında).</summary>
        public static Vector3 Yer(Arac a, int kanca, float olcek = 1f)
        {
            var b = Kutu(a);
            return a.transform.TransformPoint(new Vector3(Yan(b, kanca), b.min.y, b.min.z - AgizUzakligi * olcek));
        }

        /// <summary>Oraya giderken sıradaki ara nokta: aracın önündeyse önce yanından geçer.</summary>
        public static Vector3 Yol(Arac a, int kanca, Vector3 yer, float olcek)
        {
            var b = Kutu(a);
            var p = a.transform.InverseTransformPoint(yer);
            if (p.z < b.min.z - 0.35f) return Yer(a, kanca, olcek);
            var yan = (p.x < b.center.x ? -1f : 1f) * (b.extents.x + 1f) + b.center.x;
            var cikti = Mathf.Abs(p.x - b.center.x) > b.extents.x + 0.5f;
            return a.transform.TransformPoint(new Vector3(yan, b.min.y, cikti ? b.min.z - 1.4f : p.z));
        }

        public bool Cekiliyor(Arac a) => cekilen.Contains(a);

        public void Isle(IReadOnlyList<Kopek> kopekler, float dt)
        {
            asili.Clear();
            foreach (var k in kopekler)
                if (k.Durum == Kopek.Hal.Asili && Tutunur(k.Tampon)) asili[k.Tampon] = (asili.TryGetValue(k.Tampon, out var n) ? n : 0) + (k.Kara ? CekmeyeYeten : 1);

            gecici.Clear();
            foreach (var a in cekilen) if (a == null || !asili.ContainsKey(a)) gecici.Add(a);
            foreach (var a in gecici)
            {
                cekilen.Remove(a);
                if (a == null || a.Fizik == null) continue;
                a.Fizik.CekilmeHizi = a.Fizik.CekilmeGucu = 0f;
                if (Arac.Surulen != a && !a.Fizik.Govde.isKinematic) a.Fizik.Govde.interpolation = RigidbodyInterpolation.None;
            }

            foreach (var (a, n) in asili)
            {
                if (n >= CekmeyeYeten) cekilen.Add(a);
                var g = a.Fizik.Govde;
                if (cekilen.Contains(a))
                {
                    // arkası duvara dayanınca köpekler ezilmesin diye çekmez, yalnızca tutar
                    var hiz = Dayandi(a) ? 0.01f : Hizlar[Mathf.Min(n, Hizlar.Length - 1)];
                    a.Fizik.CekilmeHizi = hiz;
                    a.Fizik.CekilmeGucu = n >= CekmeyeYeten ? 45f : 9f * n;
                    if (!g.isKinematic) g.interpolation = RigidbodyInterpolation.Interpolate;
                    continue;
                }
                if (g.isKinematic) continue;
                var v = g.linearVelocity;
                if (v.sqrMagnitude > 0.3f) g.AddForce(-v.normalized * (1.1f * n), ForceMode.Acceleration);
            }

            foreach (var k in kopekler)
                if (k.Durum == Kopek.Hal.Asili && Kopekler.Ornek.Patron && k.Tampon != null && !cekilen.Contains(k.Tampon)
                    && k.Tampon.Fizik.Govde.linearVelocity.sqrMagnitude > KopmaHizi * KopmaHizi) k.TamponuBirak();
        }

        bool Dayandi(Arac a)
        {
            var b = Kutu(a);
            var bas = a.transform.TransformPoint(new Vector3(b.center.x, b.min.y + 0.95f, b.min.z + 0.6f));
            var n = Physics.SphereCastNonAlloc(bas, 0.35f, -a.transform.forward, vurus, 2.1f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++)
            {
                var c = vurus[i].collider;
                if (c.attachedRigidbody == a.Fizik.Govde || c is CharacterController || Kopekler.Ornek.KopekMi(c) || vurus[i].normal.y > 0.6f) continue;
                if (c.attachedRigidbody == null || c.attachedRigidbody.mass > 400f) return true;
            }
            return false;
        }
    }
}
