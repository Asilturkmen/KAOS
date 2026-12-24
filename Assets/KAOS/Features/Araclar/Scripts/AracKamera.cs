using UnityEngine;
using UnityEngine.InputSystem;
using UnityEngine.Rendering.Universal;

namespace Kaos.Araclar
{
    /// <summary>
    /// Araç kamerası. Dışarıdan: hızlanınca geride kalır, frende yaklaşır, çarpınca sarsılır. İçeriden (C): sürücünün başı gaz,
    /// fren ve virajla savrulur, viraja doğru bakar, hızla titrer. Fareyle ikisinde de çevreye bakılır.
    /// </summary>
    [RequireComponent(typeof(Camera), typeof(AudioListener))]
    public class AracKamera : MonoBehaviour
    {
        const float DereceBasina = 0.1f;

        readonly RaycastHit[] vurus = new RaycastHit[12];
        Camera kam;
        Arac arac;
        bool icerden;
        float yon, yatay, dikey, fareSaati, uzak, sarsinti, gecis, donusBakisi, zaman;
        Vector3 basYer, gecikme, ivme, itme;
        Spring bas;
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
            yatay = dikey = sarsinti = donusBakisi = 0f;
            gecikme = ivme = itme = Vector3.zero;
            bas = default;
            yon = a.transform.eulerAngles.y;
            uzak = a.KameraUzakligi;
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
            yon = arac.transform.eulerAngles.y;
            AracDunya.Instance.SurucuGorunsun(!icerden);
        }

        public void Sars(float darbe)
        {
            sarsinti = Mathf.Min(1f, sarsinti + darbe * 0.09f);
            // Baş, aracın durduğu yöne doğru fırlar
            var fark = Vector3.ClampMagnitude((arac.Fizik.OncekiHiz - arac.Fizik.Govde.linearVelocity) * 0.08f, 1f);
            itme += fark * 0.55f;
            bas.Push(Quaternion.Inverse(arac.transform.rotation) * fark * 1.6f);
        }

        void LateUpdate()
        {
            if (arac == null) return;
            var dt = Time.deltaTime;
            if (dt <= 0f) return;
            Fare(dt);
            var hiz = arac.Fizik.Govde.linearVelocity;
            var surat = new Vector3(hiz.x, 0f, hiz.z).magnitude;
            var hizli = Mathf.Clamp01(surat / 38f);
            ivme = Vector3.Lerp(ivme, Vector3.ClampMagnitude(arac.Fizik.Ivme, 40f), 1f - Mathf.Exp(-12f * dt));
            itme = Vector3.Lerp(itme, Vector3.zero, 1f - Mathf.Exp(-9f * dt));
            sarsinti = Mathf.Max(0f, sarsinti - dt * 1.5f);
            Vector3 yer;
            Quaternion bakis;
            if (icerden) Iceriden(hizli, dt, out yer, out bakis);
            else Disaridan(hiz, surat, hizli, dt, out yer, out bakis);

            zaman += dt * 24f;
            var s = sarsinti * sarsinti;
            if (s > 0.0001f)
            {
                bakis *= Quaternion.Euler(Gurultu(0f) * 3.2f * s, Gurultu(7f) * 3.2f * s, Gurultu(13f) * 5.5f * s);
                yer += bakis * new Vector3(Gurultu(21f), Gurultu(31f), 0f) * ((icerden ? 0.03f : 0.24f) * s);
            }

            gecis = Mathf.Min(1f, gecis + dt / 0.75f);
            var g = Mathf.SmoothStep(0f, 1f, gecis);
            transform.SetPositionAndRotation(Vector3.Lerp(basYer, yer, g), Quaternion.Slerp(basYon, bakis, g));
            kam.nearClipPlane = icerden ? 0.04f : 0.12f;
            var fov = icerden ? KaosSettings.Fov + hizli * 10f : Mathf.Max(50f, KaosSettings.Fov - 16f) + hizli * 13f;
            kam.fieldOfView = PlayerView.Damp(kam.fieldOfView, fov, 4f, dt);
        }

        float Gurultu(float kanal) => Mathf.PerlinNoise(zaman, kanal) * 2f - 1f;

        void Disaridan(Vector3 hiz, float surat, float hizli, float dt, out Vector3 yer, out Quaternion bakis)
        {
            var t = arac.transform;
            // Aracın burnu ile gittiği yön arasına bakar ki drift görülsün. Takla atarken yön anlamsızdır, kamera savrulmaz
            var ileri = Vector3.ProjectOnPlane(t.forward, Vector3.up);
            var durgun = Mathf.Clamp01((ileri.magnitude - 0.4f) * 3f) * Mathf.Clamp01((t.up.y + 0.1f) * 2.5f);
            if (ileri.sqrMagnitude > 0.05f)
            {
                ileri.Normalize();
                var duz = new Vector3(hiz.x, 0f, hiz.z);
                var yonu = Vector3.Dot(duz, ileri) > 3f ? Vector3.Slerp(ileri, duz.normalized, 0.55f) : ileri;
                yon = Mathf.LerpAngle(yon, Mathf.Atan2(yonu.x, yonu.z) * Mathf.Rad2Deg, 1f - Mathf.Exp(-Mathf.Lerp(1.6f, 5.2f, Mathf.Clamp01(surat / 14f)) * durgun * dt));
            }
            var hedef = Vector3.ClampMagnitude(new Vector3(ivme.x, ivme.y * 0.35f, ivme.z) * -0.045f, 0.85f);
            gecikme = Vector3.Lerp(gecikme, hedef, 1f - Mathf.Exp(-5f * dt));
            bakis = Quaternion.Euler(10.5f - hizli * 3f + dikey, yon + yatay, 0f);
            var pivot = t.position + Vector3.up * (arac.KameraYuksekligi + 0.12f * hizli) + gecikme;
            var istenen = arac.KameraUzakligi + hizli * 0.7f;
            uzak = Mathf.Min(Mathf.Lerp(uzak, istenen, 1f - Mathf.Exp(-4f * dt)), Engel(pivot, bakis * Vector3.back, istenen));
            // Duvar dibinde çok yaklaşan kamera aracın içine girmesin diye yükselir
            yer = pivot + bakis * Vector3.back * uzak + Vector3.up * (Mathf.Max(0f, 2.2f - uzak) * 0.5f) + itme;
        }

        void Iceriden(float hizli, float dt, out Vector3 yer, out Quaternion bakis)
        {
            var t = arac.transform;
            var f = arac.Fizik;
            var yerel = Quaternion.Inverse(t.rotation) * ivme;
            var hedef = new Vector3(Mathf.Clamp(yerel.x * -0.0045f, -0.06f, 0.06f), Mathf.Clamp(yerel.y * -0.002f, -0.03f, 0.03f), Mathf.Clamp(yerel.z * -0.0055f, -0.05f, 0.07f));
            var o = Vector3.ClampMagnitude(bas.Step(hedef, 13f, 0.62f, dt), 0.13f);
            // Yol ve motor titreşimi hızla artar, yalnızca tekerler yerdeyken
            var titre = f.YerdekiTeker > 0 ? hizli * hizli * 0.0022f + (f.ElFreni && hizli > 0.1f ? 0.0015f : 0f) : 0f;
            o += new Vector3(Gurultu(41f) * 0.5f, Gurultu(47f), 0f) * titre;
            yer = arac.Goz.position + t.rotation * o;

            // Viraja ve kayarken gidilen yöne bakar
            var don = f.Hiz > 2f ? Mathf.Clamp(f.DireksiyonAcisi * 0.28f, -10f, 10f) * Mathf.Clamp01(f.Hiz / 8f) + Mathf.Clamp(f.KaymaAcisi, -60f, 60f) * 0.42f : 0f;
            donusBakisi = PlayerView.Damp(donusBakisi, don, 4.5f, dt);
            // Boyun ufku yarı yarıya düz tutar: gövde yatınca dünya devrilmez
            var duz = t.up.y > 0.5f && Vector3.ProjectOnPlane(t.forward, Vector3.up).sqrMagnitude > 0.1f ? Quaternion.LookRotation(Vector3.ProjectOnPlane(t.forward, Vector3.up)) : t.rotation;
            var govde = Quaternion.Slerp(t.rotation, duz, 0.5f * Mathf.InverseLerp(0.5f, 0.85f, t.up.y));
            bakis = govde * arac.Goz.localRotation * Quaternion.Euler(4f + dikey + o.z * 45f - o.y * 40f, yatay + donusBakisi, -o.x * 38f);
        }

        void Fare(float dt)
        {
            var fare = Mouse.current;
            if (fare != null && Cursor.lockState == CursorLockMode.Locked)
            {
                var d = fare.delta.ReadValue() * (DereceBasina * KaosSettings.Sensitivity);
                if (d.sqrMagnitude > 0.0001f) fareSaati = Time.time;
                yatay += d.x;
                dikey = Mathf.Clamp(dikey - d.y, icerden ? -60f : -32f, icerden ? 60f : 62f);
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
