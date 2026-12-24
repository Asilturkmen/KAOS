using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

namespace Kaos.Araclar
{
    /// <summary>Araç kamerası: arkadan yumuşak takip, fareyle çevreye bakma, C ile içeriden görünüş.</summary>
    [RequireComponent(typeof(Camera), typeof(AudioListener))]
    public class AracKamera : MonoBehaviour
    {
        const float DereceBasina = 0.1f;

        readonly RaycastHit[] vurus = new RaycastHit[12];
        Camera kam;
        Arac arac;
        bool icerden;
        float yon, yatay, dikey, fareSaati, uzak, sarsinti, gecis;
        Vector3 basYer, pivot;
        Quaternion basYon;

        public Camera Kam => kam;
        public bool Icerden => icerden;

        void Awake()
        {
            kam = GetComponent<Camera>();
            gameObject.SetActive(false);
        }

        /// <summary>Kamerayı oyuncunun göz noktasından alıp aracın arkasına kaydırır.</summary>
        public void Basla(Arac a, Vector3 yer, Quaternion bakis, Camera ornek)
        {
            kam.CopyFrom(ornek);
            var e = ornek.GetUniversalAdditionalCameraData();
            var b = kam.GetUniversalAdditionalCameraData();
            b.renderPostProcessing = e.renderPostProcessing;
            b.antialiasing = e.antialiasing;
            b.antialiasingQuality = e.antialiasingQuality;
            b.volumeLayerMask = e.volumeLayerMask;
            b.renderShadows = e.renderShadows;
            kam.nearClipPlane = 0.12f;
            arac = a;
            basYer = yer;
            basYon = bakis;
            gecis = 0f;
            yatay = dikey = sarsinti = 0f;
            yon = a.transform.eulerAngles.y;
            uzak = a.KameraUzakligi;
            pivot = Pivot();
            transform.SetPositionAndRotation(yer, bakis);
            gameObject.SetActive(true);
        }

        public void Bitir()
        {
            arac = null;
            gameObject.SetActive(false);
        }

        public void Degistir()
        {
            icerden = !icerden;
            yatay = dikey = 0f;
            AracDunya.Instance.SurucuGorunsun(!icerden);
        }

        public void Sars(float darbe) => sarsinti = Mathf.Min(1f, sarsinti + darbe * 0.09f);

        Vector3 Pivot() => arac.transform.position + Vector3.up * arac.KameraYuksekligi;

        void LateUpdate()
        {
            if (arac == null) return;
            var dt = Time.deltaTime;
            Fare(dt);
            var hiz = arac.Fizik.Govde.linearVelocity;
            var surat = hiz.magnitude;
            Vector3 yer;
            Quaternion bakis;
            if (icerden)
            {
                yer = arac.Goz.position;
                bakis = arac.transform.rotation * Quaternion.Euler(dikey, yatay, 0f);
            }
            else
            {
                // Aracın burnu ile gittiği yön arasına bakar, kayarken yol görünür kalır
                var hedef = arac.transform.eulerAngles.y;
                if (surat > 4f && arac.Fizik.Hiz > 0f) hedef += Mathf.Clamp(arac.Fizik.KaymaAcisi, -40f, 40f) * 0.55f;
                yon = Mathf.LerpAngle(yon, hedef, 1f - Mathf.Exp(-(3.2f + surat * 0.05f) * dt));
                pivot = Vector3.Lerp(pivot, Pivot(), 1f - Mathf.Exp(-22f * dt));
                bakis = Quaternion.Euler(11f + dikey, yon + yatay, 0f);
                var istenen = arac.KameraUzakligi * (1f + Mathf.Min(surat, 45f) * 0.004f);
                uzak = Mathf.Min(Mathf.Lerp(uzak, istenen, 1f - Mathf.Exp(-5f * dt)), Engel(pivot, bakis * Vector3.back, istenen));
                yer = pivot + bakis * Vector3.back * uzak;
            }
            sarsinti = Mathf.MoveTowards(sarsinti, 0f, dt * 2.2f);
            var s = sarsinti * sarsinti;
            if (s > 0f) bakis *= Quaternion.Euler((Mathf.PerlinNoise(Time.time * 24f, 0f) - 0.5f) * 9f * s, (Mathf.PerlinNoise(0f, Time.time * 24f) - 0.5f) * 9f * s, (Mathf.PerlinNoise(Time.time * 24f, 7f) - 0.5f) * 7f * s);

            gecis = Mathf.Min(1f, gecis + dt / 0.75f);
            var g = Mathf.SmoothStep(0f, 1f, gecis);
            transform.SetPositionAndRotation(Vector3.Lerp(basYer, yer, g), Quaternion.Slerp(basYon, bakis, g));
            var fov = icerden ? KaosSettings.Fov : Mathf.Max(50f, KaosSettings.Fov - 16f) + Mathf.Min(surat, 45f) * 0.36f;
            kam.fieldOfView = PlayerView.Damp(kam.fieldOfView, fov, 6f, dt);
        }

        void Fare(float dt)
        {
            var fare = Mouse.current;
            if (fare != null && Cursor.lockState == CursorLockMode.Locked)
            {
                var d = fare.delta.ReadValue() * (DereceBasina * KaosSettings.Sensitivity);
                if (d.sqrMagnitude > 0.0001f) fareSaati = Time.time;
                yatay += d.x;
                dikey = Mathf.Clamp(dikey - d.y, icerden ? -60f : -14f, icerden ? 60f : 62f);
                if (icerden) yatay = Mathf.Clamp(yatay, -150f, 150f);
            }
            yatay = Mathf.Repeat(yatay + 180f, 360f) - 180f;
            // Fare bırakılınca ve araç giderken kamera kendiliğinden öne döner
            if (Time.time < fareSaati + 1.4f || Mathf.Abs(arac.Fizik.Hiz) < 3f) return;
            yatay = PlayerView.Damp(yatay, 0f, 2.6f, dt);
            dikey = PlayerView.Damp(dikey, 0f, 2.6f, dt);
        }

        float Engel(Vector3 bas, Vector3 dogrultu, float istenen)
        {
            var n = Physics.SphereCastNonAlloc(bas, 0.28f, dogrultu, vurus, istenen, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++)
                if (vurus[i].rigidbody == null && vurus[i].distance > 0.01f && vurus[i].distance < istenen) istenen = vurus[i].distance;
            return Mathf.Max(istenen, 1.2f);
        }
    }
}
