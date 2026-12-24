using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.Araclar
{
    /// <summary>Sürücünün elleri: iki el direksiyonu tutar ve onunla döner. İçeriden bakarken yalnızca kollar ve bacaklar görünür.</summary>
    [DefaultExecutionOrder(60)]
    public class AracSurucu : MonoBehaviour
    {
        const float EnCokDonus = 58f;   // el çemberi bırakmadan bu kadar döner, fazlasında kayar

        class Kol
        {
            public Transform ust, alt, el;
            public float yan;
        }

        [SerializeField, Tooltip("İçeriden bakarken görüşü kapatan kol manşetinin yerine konur.")] Material gorunmez;

        Kol sag, sol;
        Renderer kollar;
        Material[] disMalzeme, icMalzeme;
        bool iceriden;

        void Awake()
        {
            var a = GetComponentInChildren<Animator>(true);
            sag = Yap(a, HumanBodyBones.RightUpperArm, HumanBodyBones.RightLowerArm, HumanBodyBones.RightHand, 1f);
            sol = Yap(a, HumanBodyBones.LeftUpperArm, HumanBodyBones.LeftLowerArm, HumanBodyBones.LeftHand, -1f);
            foreach (var r in GetComponentsInChildren<Renderer>(true)) if (r.name == "Kollar") kollar = r;
            if (kollar == null) return;
            disMalzeme = kollar.sharedMaterials;
            icMalzeme = System.Array.ConvertAll(disMalzeme, m => m.name.StartsWith("Krem") ? gorunmez : m);
        }

        static Kol Yap(Animator a, HumanBodyBones ust, HumanBodyBones alt, HumanBodyBones el, float yan) => new() { ust = a.GetBoneTransform(ust), alt = a.GetBoneTransform(alt), el = a.GetBoneTransform(el), yan = yan };

        void LateUpdate()
        {
            var a = Arac.Surulen;
            if (a == null) return;
            if (kollar != null)
            {
                if (kollar.shadowCastingMode != ShadowCastingMode.On) kollar.shadowCastingMode = ShadowCastingMode.On;
                if (iceriden != AracDunya.Instance.Kamera.Icerden) kollar.sharedMaterials = (iceriden = !iceriden) ? icMalzeme : disMalzeme;
            }
            var d = a.Direksiyon;
            // Çemberin düzlemi: direksiyonun kendi dönüşü çıkarılır ki el açısı sınırlanabilsin
            var don = Mathf.Clamp(a.Fizik.DireksiyonAcisi * 5f, -EnCokDonus, EnCokDonus);
            var duz = d.parent.rotation * Quaternion.Euler(-a.DireksiyonEgimi, 0f, 0f);
            Tut(sag, a, d.position, duz, don);
            Tut(sol, a, d.position, duz, don);
        }

        void Tut(Kol k, Arac a, Vector3 merkez, Quaternion duz, float don)
        {
            var eksen = duz * Vector3.up;
            var cevir = Quaternion.AngleAxis(don, eksen);
            // Dokuzu çeyrek geçe: çemberin iki yanı, avuç sürücü tarafında
            var kenar = duz * new Vector3(k.yan * a.DireksiyonYaricapi, 0f, 0.025f);
            var hedef = merkez + cevir * (kenar + eksen * 0.03f - duz * Vector3.forward * 0.02f + duz * Vector3.right * (k.yan * 0.03f));
            var elYonu = cevir * k.el.rotation;
            Uzan(k, hedef, transform.rotation * new Vector3(k.yan * 0.45f, -1f, -0.35f));
            k.el.rotation = elYonu;
        }

        /// <summary>İki kemikli kol: bileği hedefe götürür, dirsek verilen yöne kırılır.</summary>
        static void Uzan(Kol k, Vector3 hedef, Vector3 dirsek)
        {
            var bas = k.ust.position;
            float u = Vector3.Distance(bas, k.alt.position), b = Vector3.Distance(k.alt.position, k.el.position);
            var yol = hedef - bas;
            var boy = Mathf.Clamp(yol.magnitude, 0.05f, (u + b) * 0.999f);
            var yon = yol.normalized;
            var x = (u * u - b * b + boy * boy) / (2f * boy);
            var eklem = bas + yon * x + Vector3.ProjectOnPlane(dirsek, yon).normalized * Mathf.Sqrt(Mathf.Max(0f, u * u - x * x));
            k.ust.rotation = Quaternion.FromToRotation(k.alt.position - bas, eklem - bas) * k.ust.rotation;
            k.alt.rotation = Quaternion.FromToRotation(k.el.position - k.alt.position, bas + yon * boy - k.alt.position) * k.alt.rotation;
        }
    }
}
