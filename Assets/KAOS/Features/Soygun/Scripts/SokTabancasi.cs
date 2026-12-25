using UnityEngine;

namespace Kaos.Soygun
{
    /// <summary>Bekçinin şok tabancası: kısa menzilli, tek atımlık. Vurulan ölmez, yere yığılır. T ile çekilir ve kaldırılır.</summary>
    public class SokTabancasi : HandItem
    {
        public const float Menzil = 9f, Dolma = 8f;

        [SerializeField] Transform namlu;
        [SerializeField] AudioClip ses;

        float hazir;

        public static float HazirSaati { get; private set; }
        public Vector3 Namlu => namlu.position;
        public override string Hint => Time.time < HazirSaati ? $"Şok tabancası doluyor... {Mathf.CeilToInt(HazirSaati - Time.time)}" : "Sol tık: şok   ·   T: kaldır";
        public override float AimFov => nisan ? 55f : 0f;
        bool nisan;

        public override void Tick(HandInput input)
        {
            nisan = input.AimHeld;
            if (nisan) StayReady(0.2f);
            if (input.FirePressed && Time.time >= HazirSaati)
            {
                HazirSaati = Time.time + Dolma;
                Owner.Sounds.Play(ses, 0.8f);
                Owner.CameraRig.AddRecoil(1.4f, Random.Range(-0.4f, 0.4f));
                kickPosition.Push(Vector3.back * 1.2f);
                StayReady(1f);
                Soygun.Ornek.SokAt(new Ray(Owner.View.transform.position, Owner.View.transform.forward), namlu.position);
            }
            var bekle = Time.time < HazirSaati ? 1f : 0f;
            hazir = PlayerView.Damp(hazir, bekle, 6f, Time.deltaTime);
            PoseInHand(hipPosition + new Vector3(0f, -0.05f, -0.02f) * hazir, new Vector3(14f * hazir, 0f, 0f), nisan ? 0.4f : 1f, Time.deltaTime);
        }

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla() => HazirSaati = 0f;
    }
}
