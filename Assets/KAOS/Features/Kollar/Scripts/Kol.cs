using UnityEngine;

namespace Kaos.Kollar
{
    /// <summary>Tek kol: omuzdan bileğe iki kemikli uzanma, bilekle birlikte burulan ön kol ve parmaklar.</summary>
    public class Kol
    {
        public static readonly string[] Parmaklar = { "index", "middle", "ring", "pinky", "thumb" };

        public readonly bool Sol;
        public readonly Transform El;
        readonly Transform ust, on;
        readonly Transform[] burma = new Transform[2], parmak = new Transform[15];
        readonly Quaternion ustYon, onYon, elYon;
        readonly Quaternion[] burmaYon = new Quaternion[2], parmakYerel = new Quaternion[15], parmakUst = new Quaternion[15];
        readonly Vector3 ustEksen, onEksen;
        readonly Quaternion[] simdi = new Quaternion[15];

        public float UstBoy { get; }
        public float OnBoy { get; }
        /// <summary>Elin durağan duruştaki yeri, bütün kavramalar buna göre hesaplanır.</summary>
        public Vector3 DuraganBilek { get; }

        /// <summary>Kök, modelin T duruşundaki köküdür; kurulurken modelin bozulmamış olması gerekir.</summary>
        public Kol(Transform kok, bool sol)
        {
            Sol = sol;
            var e = sol ? "_l" : "_r";
            Transform Bul(string ad)
            {
                foreach (var t in kok.GetComponentsInChildren<Transform>(true)) if (t.name == ad + e) return t;
                throw new MissingReferenceException("Kol kemiği yok: " + ad + e);
            }
            var ters = Quaternion.Inverse(kok.rotation);
            (ust, on, El) = (Bul("upperarm"), Bul("lowerarm"), Bul("hand"));
            (ustYon, onYon, elYon) = (ters * ust.rotation, ters * on.rotation, ters * El.rotation);
            Vector3 a = kok.InverseTransformPoint(ust.position), b = kok.InverseTransformPoint(on.position), c = kok.InverseTransformPoint(El.position);
            (UstBoy, OnBoy, DuraganBilek) = (Vector3.Distance(a, b), Vector3.Distance(b, c), c);
            (ustEksen, onEksen) = ((b - a).normalized, (c - b).normalized);
            for (var i = 0; i < 2; i++)
            {
                burma[i] = Bul("burma_" + (i + 1));
                burmaYon[i] = ters * burma[i].rotation;
            }
            for (var i = 0; i < 15; i++)
            {
                var t = parmak[i] = Bul(Parmaklar[i / 3] + "_0" + (i % 3 + 1));
                parmakYerel[i] = ters * t.rotation;
                parmakUst[i] = ters * t.parent.rotation;
                simdi[i] = Quaternion.identity;
            }
        }

        public Transform Parmak(int i) => parmak[i];

        /// <summary>Bileği hedefe götürür. yon: elin durağan duruşa göre dönmesi. dirsek: dirseğin itileceği yön.</summary>
        public void Uzan(Vector3 omuz, Vector3 bilek, Quaternion yon, Vector3 dirsek)
        {
            var d = bilek - omuz;
            var tam = (UstBoy + OnBoy) * 0.985f;
            if (d.magnitude > tam) omuz = bilek - d.normalized * tam;   // omuz uzanan kolla birlikte öne gelir
            d = bilek - omuz;
            var u = Mathf.Max(d.magnitude, 0.08f);
            var e = d / u;
            var acilim = Mathf.Clamp((UstBoy * UstBoy + u * u - OnBoy * OnBoy) / (2f * UstBoy * u), -1f, 1f);
            var yan = Vector3.ProjectOnPlane(dirsek, e).normalized;
            var dirsekYeri = omuz + e * (UstBoy * acilim) + yan * (UstBoy * Mathf.Sqrt(1f - acilim * acilim));

            // Dirsek menteşesi kolun düzlemine diktir. Bileğin dönmesinin bir kısmını ön kolun kökü, kalanını burulma kemikleri alır
            var mentese = Vector3.Cross(yan, e);
            var onDon = Cevir(onEksen, (bilek - dirsekYeri).normalized, mentese);
            var burulma = Burulma(Quaternion.Inverse(onDon) * yon, onEksen);
            var kokte = Mathf.Clamp(burulma * 0.35f, -45f, 45f);
            onDon *= Quaternion.AngleAxis(kokte, onEksen);
            burulma -= kokte;
            var ustDon = Cevir(ustEksen, (dirsekYeri - omuz).normalized, mentese) * Quaternion.AngleAxis(kokte * 0.5f, ustEksen);

            ust.SetPositionAndRotation(omuz, ustDon * ustYon);
            on.SetPositionAndRotation(dirsekYeri, onDon * onYon);
            for (var i = 0; i < 2; i++) burma[i].rotation = onDon * Quaternion.AngleAxis(burulma * (i == 0 ? 0.5f : 1f), onEksen) * burmaYon[i];
            El.SetPositionAndRotation(bilek, yon * elYon);
        }

        /// <summary>Parmakları verilen bükülmelere yumuşakça götürür; oran 1 ise hemen.</summary>
        public void Buk(Quaternion[] hedef, float oran)
        {
            for (var i = 0; i < 15; i++) BukTek(i, simdi[i] = Quaternion.Slerp(simdi[i], hedef[i], oran));
        }

        public void BukTek(int i, Quaternion r) => parmak[i].localRotation = Quaternion.Inverse(parmakUst[i]) * r * parmakYerel[i];

        public Quaternion Simdi(int i) => simdi[i];

        /// <summary>Durağan ekseni yeni yöne, T duruşundaki dirsek menteşesini (kol öne bükülür) yeni menteşeye çevirir.</summary>
        Quaternion Cevir(Vector3 durgun, Vector3 yeni, Vector3 mentese) =>
            Quaternion.LookRotation(yeni, mentese) * Quaternion.Inverse(Quaternion.LookRotation(durgun, Sol ? Vector3.up : Vector3.down));

        static float Burulma(Quaternion q, Vector3 eksen)
        {
            var v = new Vector3(q.x, q.y, q.z);
            return Mathf.DeltaAngle(0f, 2f * Mathf.Atan2(Vector3.Dot(v, eksen), q.w) * Mathf.Rad2Deg);
        }
    }
}
