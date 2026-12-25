using Kaos.Araclar;
using UnityEngine;

namespace Kaos.F16
{
    /// <summary>Uçağın kamerası: ortak araç kamerasını F-16'dayken devralır. Dışarıdan bakılan yöne, içeriden (C) kokpitten bakar.</summary>
    [RequireComponent(typeof(F16Ucus)), DefaultExecutionOrder(70)]
    public class F16Kamera : MonoBehaviour
    {
        const float Uzaklik = 16.5f, Yukselik = 3.4f;

        readonly RaycastHit[] vurus = new RaycastHit[8];
        F16Ucus ucus;
        AracKamera kamera;
        Quaternion bakis;
        Vector3 basYer;
        Quaternion basYon;
        float gecis, geri, sarsinti;

        void Awake() => ucus = GetComponent<F16Ucus>();

        public void Sars(float miktar) => sarsinti = Mathf.Min(1f, sarsinti + miktar);

        void OnDisable() => Birak();

        void Birak()
        {
            if (kamera != null) kamera.enabled = true;
            kamera = null;
        }

        void LateUpdate()
        {
            if (Arac.Surulen != ucus.Arac) { Birak(); return; }
            if (kamera == null)
            {
                kamera = AracDunya.Instance.Kamera;
                kamera.enabled = false;
                basYer = kamera.transform.position;
                basYon = kamera.transform.rotation;
                bakis = ucus.Bakis;
                gecis = geri = sarsinti = 0f;
            }
            var dt = Time.deltaTime;
            if (dt <= 0f) return;
            var hizli = Mathf.InverseLerp(40f, 185f, ucus.Hiz);
            bakis = ucus.Bakis;
            geri = Mathf.Lerp(geri, (ucus.Yakici ? 3.2f : 0f) + (ucus.Rokette ? 4f : 0f) + hizli * 2f, 1f - Mathf.Exp(-2.5f * dt));
            sarsinti = Mathf.Max(0f, sarsinti - dt * 1.4f);
            Vector3 yer;
            Quaternion yon;
            if (kamera.Icerden)
            {
                yer = ucus.Arac.Goz.position;
                // Baş, burundan en çok 110 derece döner ve ufku yarı yarıya düz tutar
                var ileri = Vector3.RotateTowards(transform.forward, bakis * Vector3.forward, 110f * Mathf.Deg2Rad, 0f);
                yon = Quaternion.LookRotation(ileri, Vector3.Slerp(Vector3.up, transform.up, 0.85f));
            }
            else
            {
                yon = bakis;
                var orta = transform.position + Vector3.up * 2.4f;
                var arka = bakis * new Vector3(0f, Yukselik, -(Uzaklik + geri));
                var boy = arka.magnitude;
                var n = Physics.SphereCastNonAlloc(orta, 0.4f, arka / boy, vurus, boy, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
                for (var i = 0; i < n; i++) if (vurus[i].rigidbody == null && vurus[i].distance > 0.01f) boy = Mathf.Min(boy, vurus[i].distance);
                yer = orta + arka.normalized * Mathf.Max(boy, 7f);
                if (yer.y < 0.6f) yer.y = 0.6f;
            }
            var s = sarsinti * sarsinti + (ucus.Yakici ? 0.02f : 0f) + (ucus.Rokette ? 0.15f : 0f);
            float G(float k) => (Mathf.PerlinNoise(Time.time * 23f, k) * 2f - 1f) * s;
            yon *= Quaternion.Euler(G(1f) * 3f, G(5f) * 3f, G(9f) * 4f);
            gecis = Mathf.Min(1f, gecis + dt / 0.8f);
            var g = Mathf.SmoothStep(0f, 1f, gecis);
            kamera.transform.SetPositionAndRotation(Vector3.Lerp(basYer, yer, g), Quaternion.Slerp(basYon, yon, g));
            var kam = kamera.Kam;
            kam.nearClipPlane = kamera.Icerden ? 0.05f : 0.3f;
            kam.fieldOfView = PlayerView.Damp(kam.fieldOfView, (kamera.Icerden ? KaosSettings.Fov : Mathf.Max(55f, KaosSettings.Fov - 12f)) + hizli * 12f, 4f, dt);
        }
    }
}
