using UnityEngine;

namespace Kaos
{
    /// <summary>Birinci şahıs kamera: bakış, geri tepme, adım sallanması, iniş, kayma ve yana yatma.</summary>
    public class PlayerView : MonoBehaviour
    {
        const float DegreesPerPixel = 0.1f;

        [SerializeField] Camera cam;
        [SerializeField] float slideFovBoost = 12f;
        [SerializeField] float slideTilt = 5f;
        [SerializeField] float strafeTilt = 1.4f;
        [SerializeField] float bobAmount = 0.028f;
        [SerializeField] float landingKick = 0.35f;
        [SerializeField] float recoilRecovery = 8f;

        PlayerMotor motor;
        Spring landing;
        float pitch;
        float tilt;
        float eyeHeight;
        float stepSmooth;
        float lastY;
        bool wasGrounded;
        Vector2 recoilTarget;
        Vector2 recoil;
        Vector2 lookThisFrame;

        public Camera Camera => cam;
        public float Pitch => pitch;
        /// <summary>Otururken göz yüksekliği, ayaktayken 0.</summary>
        public float SeatedEye { get; set; }
        public float BobWeight { get; private set; }
        /// <summary>Bakışın dönüş hızı (derece/sn), yumuşatılmış. Silah savrulması bunu kullanır.</summary>
        public Vector2 LookVelocity { get; private set; }

        void Awake()
        {
            motor = GetComponent<PlayerMotor>();
            motor.Landed += fallSpeed => landing.Push(Vector3.down * Mathf.Min(fallSpeed * landingKick, 7f));
            eyeHeight = motor.EyeHeight;
            lastY = transform.position.y;
        }

        float shake;

        /// <summary>Kamerayı sarsar, 1 güçlü bir darbedir. Kendiliğinden söner.</summary>
        public void Shake(float amount) => shake = Mathf.Max(shake, amount);
        /// <summary>Kameraya eklenen yana yatma (derece) ve görüş açısı. Veren, işi bitince sıfırlar.</summary>
        public float ExtraTilt { get; set; }
        public float ExtraFov { get; set; }

        public void AddRecoil(float up, float side) => recoilTarget += new Vector2(up, side);

        /// <summary>Işınlanınca birikmiş kamera yumuşatmasını sıfırlar.</summary>
        public void Snap()
        {
            lastY = transform.position.y;
            stepSmooth = 0f;
            landing = default;
        }

        public void Look(Vector2 mouseDelta)
        {
            // Yakınlaşınca aynı oranda yavaşla, nişanlı ve nişansız his aynı kalsın
            var zoom = Mathf.Min(1f, Mathf.Tan(cam.fieldOfView * 0.5f * Mathf.Deg2Rad) / Mathf.Tan(KaosSettings.Fov * 0.5f * Mathf.Deg2Rad));
            lookThisFrame = mouseDelta * (DegreesPerPixel * KaosSettings.Sensitivity * zoom);
            transform.Rotate(0f, lookThisFrame.x, 0f);
            pitch = Mathf.Clamp(pitch - lookThisFrame.y, -88f, 88f);
        }

        /// <param name="aimFov">Nişan alınıyorsa istenen görüş açısı, alınmıyorsa 0.</param>
        public void Tick(float aimFov)
        {
            var dt = Time.deltaTime;
            if (dt <= 0f) return;

            LookVelocity = Vector2.Lerp(LookVelocity, lookThisFrame / dt, 1f - Mathf.Exp(-18f * dt));
            lookThisFrame = Vector2.zero;

            var walking = motor.IsGrounded && !motor.IsSliding ? Mathf.Clamp01(motor.Speed / motor.RunSpeed) : 0f;
            BobWeight = Damp(BobWeight, walking, 10f, dt);
            eyeHeight = Damp(eyeHeight, SeatedEye > 0f ? SeatedEye : motor.EyeHeight, SeatedEye > 0f ? 9f : 22f, dt);
            SmoothSteps(dt);
            landing.Step(Vector3.zero, 15f, 0.7f, dt);

            var strafe = transform.InverseTransformDirection(motor.Velocity).x / motor.RunSpeed;
            tilt = Damp(tilt, (motor.IsSliding ? slideTilt : 0f) - Mathf.Clamp(strafe, -1f, 1f) * strafeTilt + ExtraTilt, 9f, dt);

            recoilTarget = Vector2.Lerp(recoilTarget, Vector2.zero, 1f - Mathf.Exp(-recoilRecovery * dt));
            recoil = Vector2.Lerp(recoil, recoilTarget, 1f - Mathf.Exp(-35f * dt));

            var fov = aimFov > 0f ? aimFov : KaosSettings.Fov + ExtraFov + (motor.IsSliding ? slideFovBoost : 0f);
            cam.fieldOfView = Damp(cam.fieldOfView, fov, aimFov > 0f ? 18f : 11f, dt);

            var amount = bobAmount * BobWeight * (aimFov > 0f ? 0.35f : 1f);
            var bobX = Mathf.Sin(motor.StridePhase * Mathf.PI) * amount * 0.6f;
            var bobY = -Mathf.Cos(motor.StridePhase * Mathf.PI * 2f) * amount * 0.7f;
            cam.transform.localPosition = new Vector3(bobX, eyeHeight + bobY + landing.Value.y - stepSmooth, 0f);
            shake = Mathf.Max(0f, shake - Time.unscaledDeltaTime * (1.2f + shake * 4f));
            var s = shake * shake * 3.2f;
            var n = Time.unscaledTime * 24f;
            var jolt = new Vector3(Mathf.PerlinNoise(n, 0.3f) - 0.5f, Mathf.PerlinNoise(0.7f, n) - 0.5f, Mathf.PerlinNoise(n, n) - 0.5f) * (2f * s);
            cam.transform.localRotation = Quaternion.Euler(Mathf.Clamp(pitch - recoil.x - landing.Value.y * 14f + jolt.x, -89f, 89f), recoil.y + jolt.y, tilt + jolt.z * 1.5f);
        }

        /// <summary>Basamakta karakter bir karede yükselir, kamera onu yumuşak takip eder.</summary>
        void SmoothSteps(float dt)
        {
            var y = transform.position.y;
            var jump = y - lastY - motor.SlopeSpeed * dt;
            lastY = y;
            if (motor.IsGrounded && wasGrounded && Mathf.Abs(jump) > 0.008f && Mathf.Abs(jump) < 0.6f) stepSmooth += jump;
            wasGrounded = motor.IsGrounded;
            stepSmooth = Damp(stepSmooth, 0f, 14f, dt);
        }

        public static float Damp(float from, float to, float rate, float dt) => Mathf.Lerp(from, to, 1f - Mathf.Exp(-rate * dt));
    }
}
