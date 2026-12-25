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

        void Awake() => yerler = System.Array.ConvertAll(fisekler, f => f.localPosition);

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
            namlu.localRotation = Quaternion.Euler(40f * (Yol(t, 0.03f, 0.15f) - Yol(t, 0.74f, 0.83f)), 0f, 0f);
            for (var i = 0; i < fisekler.Length; i++)
            {
                var cik = Yol(t, 0.13f + i * 0.02f, 0.27f + i * 0.02f);
                var gir = Yol(t, 0.38f + i * 0.13f, 0.50f + i * 0.13f);
                var f = fisekler[i];
                f.gameObject.SetActive(t > 0f && (cik < 1f || gir > 0f));
                // Çıkan geriye ve yukarı uçar, giren aynı yoldan yuvasına kayar
                f.localPosition = yerler[i] + (cik < 1f ? new Vector3(0.05f * (i * 2 - 1) * cik, 0.10f * cik, -0.26f * cik) : new Vector3(0f, 0.02f, -0.12f) * (1f - gir));
                f.localRotation = Quaternion.Euler(cik < 1f ? -160f * cik * cik : 14f * (1f - gir), 0f, 0f);
            }
        }
    }
}
