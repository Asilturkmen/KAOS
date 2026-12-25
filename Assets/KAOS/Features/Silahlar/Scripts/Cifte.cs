using UnityEngine;

namespace Kaos.Silahlar
{
    /// <summary>Kırma çifte: iki atış, sonra namlu kırılır, boş kovanlar fırlar, yenileri girer. Havadayken atış oyuncuyu geri iter.</summary>
    public class Cifte : HitscanWeapon
    {
        [SerializeField] Transform namlu;
        [SerializeField] Transform[] fisekler;
        [SerializeField] float iteme = 5.5f;

        Vector3[] yerler;
        Transform fisekEli, solEl;

        void Awake()
        {
            yerler = System.Array.ConvertAll(fisekler, f => f.localPosition);
            fisekEli = new GameObject("FisekEli").transform;
            fisekEli.SetParent(namlu, false);
            solEl = transform.Find("Kundak_SolEl");
        }

        protected override void Shoot(Ray aim)
        {
            // Sağ ve sol namlu sırayla
            muzzle.localPosition = new Vector3(Ammo % 2 == 1 ? 0.0118f : -0.0118f, muzzle.localPosition.y, muzzle.localPosition.z);
            base.Shoot(aim);
            if (!Owner.Motor.IsGrounded) Owner.Motor.AddVelocity(-aim.direction * iteme);
        }

        static float Yol(float t, float a, float b) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(a, b, t));

        public override void Tick(HandInput input)
        {
            base.Tick(input);
            var t = ReloadProgress;
            // Namluyu kıran sol el onunla birlikte döner
            var kir = Quaternion.Euler(40f * (Yol(t, 0.03f, 0.15f) - Yol(t, 0.76f, 0.86f)), 0f, 0f);
            namlu.localRotation = kir;
            solEl.SetLocalPositionAndRotation(namlu.localPosition - kir * namlu.localPosition, kir);
            for (var i = 0; i < fisekler.Length; i++)
            {
                var cik = Yol(t, 0.13f + i * 0.02f, 0.27f + i * 0.02f);
                // Sağ el fişeği kemerden getirir, yuvaya iter
                var getir = Yol(t, 0.28f + i * 0.22f, 0.39f + i * 0.22f);
                var gir = Yol(t, 0.39f + i * 0.22f, 0.47f + i * 0.22f);
                var f = fisekler[i];
                f.gameObject.SetActive(t > 0f && (cik < 1f || getir > 0f));
                // Çıkan geriye ve yukarı uçar, giren aynı yoldan yuvasına kayar
                f.localPosition = yerler[i] + (cik < 1f ? new Vector3(0.05f * (i * 2 - 1) * cik, 0.10f * cik, -0.26f * cik) : Vector3.Lerp(new Vector3(0.10f, -0.26f, -0.30f), new Vector3(0f, 0.012f, -0.10f), getir) * (1f - gir));
                f.localRotation = Quaternion.Euler(cik < 1f ? -160f * cik * cik : Mathf.Lerp(-50f, 6f, getir) * (1f - gir), 0f, 0f);
            }
            if (t <= 0f) return;
            var ikinci = Yol(t, 0.47f, 0.52f);
            fisekEli.SetPositionAndRotation(Vector3.Lerp(fisekler[0].position, fisekler[1].position, ikinci), Quaternion.Slerp(fisekler[0].rotation, fisekler[1].rotation, ikinci));
            if (t > 0.25f) Kollar.Kollar.Kavra(false, "Fisek_SagEl", fisekEli, Yol(t, 0.25f, 0.30f) - Yol(t, 0.70f, 0.78f));
        }
    }
}
