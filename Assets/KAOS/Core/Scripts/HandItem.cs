using UnityEngine;

namespace Kaos
{
    public struct HandInput
    {
        public bool FirePressed;
        public bool FireHeld;
        public bool AimHeld;
        public bool ReloadPressed;
    }

    /// <summary>
    /// Oyuncunun elinde görünen her şeyin temeli (silah, fincan, fener...). Elde salınma, adım sallanması ve eline alma hareketi hazırdır.
    /// Yeni eşya için miras al, Tick içinde girdiyi kullan ve PoseInHand çağır.
    /// </summary>
    public abstract class HandItem : MonoBehaviour
    {
        [Header("Genel")]
        [SerializeField] string displayName = "Eşya";
        [Tooltip("Karakterin gövdesinin elinde görünecek model.")]
        [SerializeField] HeldModel bodyModel;

        [Header("Duruş")]
        [SerializeField] protected Vector3 hipPosition = new(0.24f, -0.24f, 0.45f);

        protected Spring kickPosition;
        protected Spring kickRotation;
        Spring swayPosition;
        Spring swayRotation;
        float slideBlend;
        float raise;
        float run;
        float calmUntil;
        float fallSpeed;

        public string DisplayName => displayName;
        public HeldModel BodyModel => bodyModel;
        public KaosPlayer Owner { get; private set; }
        /// <summary>Eldeyken ekranın altında görünen ipucu, yoksa null.</summary>
        public virtual string Hint => null;
        /// <summary>Yakınlaşırken istenen görüş açısı, yoksa 0.</summary>
        public virtual float AimFov => 0f;

        public virtual void Init(KaosPlayer owner) => Owner = owner;

        public virtual void Equip()
        {
            gameObject.SetActive(true);
            raise = 1f;
            PoseInHand(hipPosition, Vector3.zero, 1f, 0f);
        }

        public virtual void Unequip() => gameObject.SetActive(false);

        public abstract void Tick(HandInput input);

        /// <summary>Bir süredir ateş edilmedi, silah koşu duruşuna inebilir.</summary>
        protected bool Calm => Time.time > calmUntil;
        /// <summary>Kendi çekme hareketi olan eşya, hazır kalkış hareketini atlar.</summary>
        protected void SkipRaise() => raise = 0f;
        /// <summary>Koşu duruşunu kendisi veren eşya bunu açar.</summary>
        protected virtual bool OwnRunPose => false;

        /// <summary>Bu süre boyunca koşarken bile eşya ileri doğrultulu durur (ateş ettikten sonra gibi).</summary>
        protected void StayReady(float seconds) => calmUntil = Mathf.Max(calmUntil, Time.time + seconds);

        /// <summary>Eşyayı eldeki yerine koyar. loose: 1 serbest salınım, 0'a yakın sabit (nişan).</summary>
        protected void PoseInHand(Vector3 position, Vector3 rotation, float loose, float dt)
        {
            var rig = Owner.CameraRig;
            var motor = Owner.Motor;
            slideBlend = PlayerView.Damp(slideBlend, motor.IsSliding ? 1f : 0f, 13f, dt);
            raise = PlayerView.Damp(raise, 0f, 11f, dt);

            var velocity = Owner.transform.InverseTransformDirection(motor.Velocity);
            var look = Vector2.ClampMagnitude(rig.LookVelocity, 400f);
            var drag = new Vector3(-look.x * 0.00010f, -look.y * 0.00008f - Mathf.Clamp(velocity.y * 0.005f, -0.05f, 0.05f), 0f);
            var turn = new Vector3(look.y * 0.016f, look.x * 0.016f, -look.x * 0.012f - velocity.x * 0.5f);
            if (motor.IsGrounded) drag.y = -look.y * 0.00008f;
            swayPosition.Step(drag * loose, 13f, 0.65f, dt);
            swayRotation.Step(turn * loose, 13f, 0.65f, dt);
            kickPosition.Step(Vector3.zero, 26f, 0.55f, dt);
            kickRotation.Step(Vector3.zero, 24f, 0.5f, dt);

            // Koşarken eşya göğse çekilip yana yatar, yere inince ağırlığıyla çöker
            var running = !OwnRunPose && motor.IsGrounded && !motor.IsSliding && Time.time > calmUntil ? Mathf.InverseLerp(5f, 8f, motor.Speed) * loose : 0f;
            run = PlayerView.Damp(run, running, running > run ? 5f : 12f, dt);
            if (motor.IsGrounded && fallSpeed < -4f) kickPosition.Push(new Vector3(0f, Mathf.Max(fallSpeed, -16f) * 0.06f, 0f));
            fallSpeed = motor.IsGrounded ? 0f : velocity.y;

            var bob = rig.BobWeight * loose;
            var step = motor.StridePhase * Mathf.PI;
            var breathe = Mathf.Sin(Time.time * 1.8f) * 0.0025f * loose;
            var bobPosition = new Vector3(Mathf.Sin(step) * 0.011f, Mathf.Cos(step * 2f) * 0.007f, 0f) * bob + Vector3.up * breathe;
            var bobRotation = new Vector3(Mathf.Cos(step * 2f) * 0.6f, Mathf.Sin(step) * 0.9f, Mathf.Sin(step) * 1.4f) * bob;

            transform.localPosition = position + swayPosition.Value + kickPosition.Value + bobPosition
                + new Vector3(-0.05f, -0.015f, 0f) * slideBlend
                + new Vector3(-0.035f, -0.03f, -0.03f) * run
                + new Vector3(0f, -0.28f, -0.05f) * raise;
            transform.localRotation = Quaternion.Euler(rotation + swayRotation.Value + kickRotation.Value + bobRotation
                + new Vector3(0f, 0f, 16f) * slideBlend
                + new Vector3(7f, -15f, 9f) * run
                + new Vector3(38f, -12f, 10f) * raise);
        }
    }
}
