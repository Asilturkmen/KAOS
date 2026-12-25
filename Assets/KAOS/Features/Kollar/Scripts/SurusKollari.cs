using Kaos.Araclar;
using UnityEngine;

namespace Kaos.Kollar
{
    /// <summary>İçeriden sürerken direksiyonu tutan gerçekçi kollar. Sürücü gövdesinin eldivenli kolları bu sırada çizilmez.</summary>
    [DefaultExecutionOrder(910)]
    public class SurusKollari : MonoBehaviour
    {
        const float EnCokDonus = 58f;   // eller çemberle en çok bu kadar döner

        [SerializeField] GameObject model;
        [SerializeField] KavramaListesi kavramalar;
        [SerializeField, Tooltip("Omzun sürücünün gözüne göre yeri (sağ).")] Vector3 omuz = new(0.20f, -0.29f, 0f);

        readonly Kol[] kollar = new Kol[2];
        readonly Kavrama[] tutus = new Kavrama[2];
        Transform kok;
        SkinnedMeshRenderer cizim;
        Renderer eskiKollar;
        Arac arac;
        bool uygun;

        void Start()
        {
            kok = Instantiate(model, transform).transform;
            kok.name = "SurusKollari";
            for (var i = 0; i < 2; i++)
            {
                kollar[i] = new Kol(kok, i == 1);
                tutus[i] = kavramalar.Bul("", i == 1 ? "Direksiyon_SolEl" : "Direksiyon_SagEl");
            }
            cizim = kok.GetComponentInChildren<SkinnedMeshRenderer>();
            cizim.updateWhenOffscreen = true;
            cizim.enabled = false;
        }

        void LateUpdate()
        {
            var a = Arac.Surulen;
            if (a != arac) Degis(a);
            if (uygun && eskiKollar == null) KolBul();
            var acik = uygun && eskiKollar != null && eskiKollar.gameObject.activeInHierarchy && AracDunya.Instance.Kamera.Icerden;
            if (cizim.enabled != acik) cizim.enabled = acik;
            if (eskiKollar != null && eskiKollar.forceRenderingOff != acik) eskiKollar.forceRenderingOff = acik;
            if (!acik) return;

            var d = a.Direksiyon;
            var don = Mathf.Clamp(a.Fizik.DireksiyonAcisi * 5f, -EnCokDonus, EnCokDonus);
            var cember = d.parent.rotation * Quaternion.Euler(-a.DireksiyonEgimi, 0f, 0f) * Quaternion.AngleAxis(don, Vector3.up);
            var govde = a.transform.rotation;
            kok.position = a.Goz.position;
            for (var i = 0; i < 2; i++)
            {
                var yan = i == 1 ? -1f : 1f;
                var t = tutus[i];
                var bilek = d.position + cember * t.bilek;
                kollar[i].Uzan(a.Goz.position + govde * new Vector3(omuz.x * yan, omuz.y, omuz.z), bilek, cember * t.yon, govde * new Vector3(0.55f * yan, -1f, -0.15f));
            }
        }

        void Degis(Arac a)
        {
            if (eskiKollar != null) eskiKollar.forceRenderingOff = false;
            arac = a;
            eskiKollar = null;
            // Otobüsün çemberi büyük, F1'in (ezilmeyen araç) kendi pilotu var
            uygun = a != null && !a.YolcuKapisi && a.TryGetComponent<AracHasar>(out _) && tutus[0] != null && tutus[1] != null;
            if (!uygun) return;
            for (var i = 0; i < 2; i++) kollar[i].Buk(tutus[i].parmak, 1f);
            if (KaosPlayer.Local != null) Kollar.Boya(KaosPlayer.Local, cizim, new MaterialPropertyBlock());
        }

        void KolBul()
        {
            var s = arac.Surucu.GetComponentInChildren<AracSurucu>();
            if (s == null) return;
            foreach (var r in s.GetComponentsInChildren<Renderer>(true)) if (r.name == "Kollar") eskiKollar = r;
        }
    }
}
