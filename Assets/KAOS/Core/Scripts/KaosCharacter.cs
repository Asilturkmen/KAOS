using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos
{
    public struct CharacterPose
    {
        public Vector3 Velocity;
        public bool Grounded;
        public bool Crouching;
        public bool Sliding;
        public float LookPitch;
        /// <summary>Adım sayacı (her adımda 1 artar). Boşsa karakter kendisi hesaplar.</summary>
        public float? StridePhase;
    }

    /// <summary>
    /// KAOS karakterinin gövdesi ve kodla yapılan animasyonu. Ayaklar yere basarken kaymaz, eller silahı tutar.
    /// Başka karakterlerde de kullanılabilir: KaosKarakter prefab'ını koy, "Self Driven" açıkken hareketine bakıp yürür, koşar, düşer.
    /// </summary>
    public class KaosCharacter : MonoBehaviour
    {
        const float ThighLength = 0.415f;
        const float ShinLength = 0.505f;
        const float UpperArmLength = 0.245f;
        const float ForearmLength = 0.27f;
        const float StepReach = 0.95f;

        [Tooltip("Açıkken pozu objenin hareketinden çıkarır. Oyuncuda kapalıdır.")]
        [SerializeField] bool selfDriven = true;
        [SerializeField] float runSpeed = 8.5f;
        [SerializeField] Vector3 weaponPosition = new(0.13f, 0.25f, 0.17f);

        [Header("Parçalar")]
        [SerializeField] Transform hips;
        [SerializeField] Transform torso;
        [SerializeField] Transform head;
        [SerializeField] Transform armLeft;
        [SerializeField] Transform armRight;
        [SerializeField] Transform forearmLeft;
        [SerializeField] Transform forearmRight;
        [SerializeField] Transform thighLeft;
        [SerializeField] Transform thighRight;
        [SerializeField] Transform shinLeft;
        [SerializeField] Transform shinRight;

        HeldModel held;
        Spring landing;
        Vector3 hipsRest;
        Vector3 lastPosition;
        Vector3 lastVelocity;
        Vector3 lean;
        Vector3 moveDirection = Vector3.forward;
        float phase;
        float move;
        float crouch;
        float air;
        float slide;
        float armed;
        float fallSpeed;
        bool firstPerson;

        /// <summary>İki adımda alınan yol. Hızlandıkça adım uzar.</summary>
        public static float CycleLength(float speed) => 0.9f + speed * 0.42f;

        void Awake() => hipsRest = hips.localPosition;

        void OnEnable() => lastPosition = transform.position;

        void LateUpdate()
        {
            if (!selfDriven || Time.deltaTime <= 0f) return;
            var velocity = (transform.position - lastPosition) / Time.deltaTime;
            lastPosition = transform.position;
            Pose(new CharacterPose { Velocity = velocity, Grounded = Mathf.Abs(velocity.y) < 2f });
        }

        /// <summary>Kendi kameramızda gövde yalnızca gölge düşürür, bacaklar görünür kalır.</summary>
        public void SetFirstPerson(bool on)
        {
            firstPerson = on;
            foreach (var part in new[] { hips, torso, head, armLeft, armRight, forearmLeft, forearmRight })
                part.GetComponent<Renderer>().shadowCastingMode = BodyShadow;
        }

        /// <summary>Karakterin eline silah modeli verir. null verince eli boşalır.</summary>
        public void Hold(HeldModel prefab)
        {
            if (held != null) Destroy(held.gameObject);
            held = prefab != null ? Instantiate(prefab, torso) : null;
            if (held == null) return;
            foreach (var part in held.GetComponentsInChildren<Renderer>()) part.shadowCastingMode = BodyShadow;
        }

        ShadowCastingMode BodyShadow => firstPerson ? ShadowCastingMode.ShadowsOnly : ShadowCastingMode.On;

        public void Pose(CharacterPose pose)
        {
            var dt = Time.deltaTime;
            if (dt <= 0f) return;

            var local = transform.InverseTransformDirection(pose.Velocity);
            var flat = new Vector3(local.x, 0f, local.z);
            var speed = flat.magnitude;
            if (speed > 0.3f) moveDirection = Vector3.Slerp(moveDirection, flat / speed, 1f - Mathf.Exp(-14f * dt)).normalized;
            phase = pose.StridePhase ?? phase + speed * 2f / CycleLength(speed) * dt;

            move = PlayerView.Damp(move, Mathf.Clamp01(speed / 2f), 12f, dt);
            crouch = PlayerView.Damp(crouch, pose.Crouching ? 1f : 0f, 14f, dt);
            slide = PlayerView.Damp(slide, pose.Sliding ? 1f : 0f, 16f, dt);
            armed = PlayerView.Damp(armed, held != null ? 1f : 0f, 12f, dt);
            UpdateAir(pose, local.y, dt);
            UpdateLean(flat, dt);

            PoseSpine(pose, speed);
            PoseLeg(thighRight, shinRight, phase * 0.5f, speed, 1f);
            PoseLeg(thighLeft, shinLeft, phase * 0.5f + 0.5f, speed, -1f);
            PoseArms(pose, speed);
        }

        void UpdateAir(CharacterPose pose, float verticalSpeed, float dt)
        {
            var airborne = !pose.Grounded && !pose.Sliding;
            if (airborne) fallSpeed = Mathf.Max(0f, -verticalSpeed);
            else if (fallSpeed > 0f)
            {
                landing.Push(Vector3.down * Mathf.Min(fallSpeed * 0.45f, 6f));
                fallSpeed = 0f;
            }
            air = PlayerView.Damp(air, airborne ? 1f : 0f, 14f, dt);
            landing.Step(Vector3.zero, 14f, 0.75f, dt);
        }

        /// <summary>Hızlanırken öne, dururken arkaya, dönerken içe yatar.</summary>
        void UpdateLean(Vector3 velocity, float dt)
        {
            var acceleration = Vector3.ClampMagnitude((velocity - lastVelocity) / dt, 40f);
            lastVelocity = velocity;
            var target = velocity / runSpeed * 9f + acceleration * 0.22f;
            lean = Vector3.Lerp(lean, Vector3.ClampMagnitude(target, 20f), 1f - Mathf.Exp(-9f * dt));
        }

        void PoseSpine(CharacterPose pose, float speed)
        {
            var run = Mathf.Clamp01(speed / runSpeed);
            var sway = Mathf.Sin(phase * Mathf.PI) * move;
            var bounce = Mathf.Cos(phase * Mathf.PI * 2f) * move;
            var breathe = Mathf.Sin(Time.time * 1.8f) * (1f - move);

            var drop = Mathf.Lerp(0.015f + 0.075f * move, 0.40f, crouch) + bounce * 0.025f + breathe * 0.004f - Mathf.Clamp(landing.Value.y, -0.35f, 0.1f);
            drop = Mathf.Lerp(drop, 0.68f, slide);
            hips.localPosition = hipsRest + Vector3.down * drop + Vector3.right * (sway * 0.015f);

            // Kalça gidilen yöne biraz döner, gövde ileri bakmaya devam eder
            var side = moveDirection.x * (moveDirection.z < -0.2f ? -1f : 1f);
            var hipYaw = side * 28f * move * (1f - slide) - sway * 7f;
            var hipRotation = Quaternion.Euler(-22f * slide + 4f * run, hipYaw, -sway * 2.5f);
            hips.localRotation = hipRotation;

            var stance = 24f * armed;
            var forward = lean.z * (1f - slide) + 20f * crouch * (1f - slide) - 12f * slide + breathe * 0.8f + 6f * air + Mathf.Clamp(-landing.Value.y, 0f, 0.3f) * 60f;
            var torsoRotation = Quaternion.Euler(forward + pose.LookPitch * 0.18f, stance + sway * 9f * (1f - armed * 0.6f), -lean.x * 0.7f - 6f * slide);
            torso.localRotation = Quaternion.Inverse(hipRotation) * torsoRotation;

            var look = Quaternion.Euler(Mathf.Clamp(pose.LookPitch, -65f, 65f), 0f, -lean.x * 0.2f);
            head.localRotation = Quaternion.Inverse(torsoRotation) * look;
            if (held == null) return;
            held.transform.localPosition = weaponPosition + new Vector3(0f, bounce * 0.008f, 0f);
            held.transform.localRotation = Quaternion.Inverse(torsoRotation) * Quaternion.Euler(pose.LookPitch, 0f, 0f);
        }

        void PoseLeg(Transform thigh, Transform shin, float cycle, float speed, float side)
        {
            var length = CycleLength(speed);
            var stance = Mathf.Min(0.62f, StepReach / length);
            var travel = length * stance;
            cycle = Mathf.Repeat(cycle, 1f);

            float along, lift;
            if (cycle < stance)
            {
                // Ayak yerde: gövde ilerledikçe tam o kadar geri kalır, bu yüzden kaymaz
                along = travel * (0.5f - cycle / stance);
                lift = 0f;
            }
            else
            {
                var t = (cycle - stance) / (1f - stance);
                along = travel * Mathf.Lerp(-0.5f, 0.5f, Mathf.SmoothStep(0f, 1f, t));
                lift = Mathf.Sin(Mathf.Pow(t, 0.75f) * Mathf.PI) * Mathf.Lerp(0.10f, 0.36f, speed / runSpeed) * (1f - crouch * 0.25f);
            }

            var rest = new Vector3(side * 0.10f, 0f, side * 0.03f);
            var ground = rest + (moveDirection * along + Vector3.up * lift) * move + new Vector3(side * 0.05f, 0f, side * 0.12f) * (crouch * (1f - move));
            var falling = new Vector3(side * 0.12f, 0.22f + side * 0.14f, side * 0.20f - 0.02f);
            var sliding = side < 0f ? new Vector3(-0.19f, 0.34f, 1.0f) : new Vector3(0.15f, 0.06f, 0.42f);
            var foot = Vector3.Lerp(Vector3.Lerp(ground, falling, air), sliding, slide);
            var knee = Vector3.Slerp(new Vector3(side * 0.12f, 0f, 1f), new Vector3(side * 0.25f, 1f, 0.4f), slide);

            Reach(thigh, shin, ThighLength, ShinLength, InSpaceOf(hips, foot), hips.localRotation, knee);
        }

        void PoseArms(CharacterPose pose, float speed)
        {
            var run = Mathf.Clamp01(speed / runSpeed) * move;
            var swing = Mathf.Sin(phase * Mathf.PI) * Mathf.Lerp(0.10f, 0.30f, run) * move;
            FreeArm(armRight, forearmRight, -swing, run, 1f);
            FreeArm(armLeft, forearmLeft, swing, run, -1f);
            if (held == null) return;
            HoldWith(armRight, forearmRight, held.rightGrip, 1f);
            HoldWith(armLeft, forearmLeft, held.leftGrip, -1f);
        }

        void FreeArm(Transform upper, Transform lower, float swing, float run, float side)
        {
            var shoulder = upper.localPosition;
            var relaxed = new Vector3(side * 0.05f, -0.50f + Mathf.Abs(swing) * 0.2f, 0.03f + swing);
            var running = new Vector3(-side * 0.02f, -0.24f + swing * 0.25f, 0.16f + swing);
            var falling = new Vector3(side * 0.36f, -0.10f, 0.12f);
            var sliding = new Vector3(side * 0.30f, -0.30f, -0.18f);
            var hand = Vector3.Lerp(Vector3.Lerp(Vector3.Lerp(relaxed, running, run), falling, air), sliding, slide);
            Reach(upper, lower, UpperArmLength, ForearmLength, shoulder + hand, Quaternion.identity, new Vector3(side * 0.35f, -0.3f, -1f), true);
        }

        void HoldWith(Transform upper, Transform lower, Transform grip, float side)
        {
            var target = torso.InverseTransformPoint(grip.position);
            var freeUpper = upper.localRotation;
            var freeLower = lower.localRotation;
            Reach(upper, lower, UpperArmLength, ForearmLength, target, Quaternion.identity, new Vector3(side * 0.7f, -1f, -0.3f), true);
            upper.localRotation = Quaternion.Slerp(freeUpper, upper.localRotation, armed);
            lower.localRotation = Quaternion.Slerp(freeLower, lower.localRotation, armed);
        }

        /// <summary>Karakter uzayındaki noktayı parçanın yerel uzayına çevirir.</summary>
        Vector3 InSpaceOf(Transform part, Vector3 point) => part.InverseTransformPoint(transform.TransformPoint(point));

        /// <summary>
        /// İki kemikli uzuv: ucu hedefe götürür, dirsek/diz bend yönüne kırılır.
        /// target ve bend üst parçanın ebeveyn uzayındadır (bend, space ile karakter uzayından çevrilir).
        /// </summary>
        static void Reach(Transform upper, Transform lower, float a, float b, Vector3 target, Quaternion space, Vector3 bend, bool bendBack = false)
        {
            var root = upper.localPosition;
            var toTarget = target - root;
            var distance = Mathf.Clamp(toTarget.magnitude, Mathf.Abs(a - b) + 0.02f, a + b - 0.002f);
            var direction = toTarget.sqrMagnitude > 1e-6f ? toTarget.normalized : Vector3.down;
            var pole = Vector3.ProjectOnPlane(Quaternion.Inverse(space) * bend, direction).normalized;

            var cos = Mathf.Clamp((a * a + distance * distance - b * b) / (2f * a * distance), -1f, 1f);
            var joint = direction * (a * cos) + pole * (a * Mathf.Sqrt(1f - cos * cos));
            var end = direction * distance;

            // Parçaların duruşu -Y yönünde, önü +Z. Dirsek arkaya, diz öne kırılır
            var front = bendBack ? -pole : pole;
            var upperRotation = Limb(joint, front);
            upper.localRotation = upperRotation;
            lower.localRotation = Quaternion.Inverse(upperRotation) * Limb(end - joint, front);
        }

        static Quaternion Limb(Vector3 along, Vector3 front)
        {
            var up = -along.normalized;
            return Quaternion.LookRotation(Vector3.ProjectOnPlane(front, up), up);
        }
    }
}
