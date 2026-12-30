using System;
using UnityEngine;

namespace Kaos
{
    public struct MoveInput
    {
        public Vector2 Move;
        public bool Walk;
        public bool Crouch;
        public bool JumpPressed;
        public bool SlidePressed;
        public bool SlideHeld;
        public float SpeedMultiplier;
    }

    /// <summary>Koşma, yürüme, eğilme, zıplama ve kayma. KaosPlayer her kare Tick çağırır.</summary>
    [RequireComponent(typeof(CharacterController))]
    public class PlayerMotor : MonoBehaviour
    {
        const float SkinOffset = 0.05f;

        [Header("Hız (m/sn)")]
        [SerializeField] float runSpeed = 8.5f;
        [SerializeField] float walkSpeed = 4.5f;
        [SerializeField] float crouchSpeed = 3f;
        [SerializeField] float groundAcceleration = 70f;
        [SerializeField] float airAcceleration = 20f;
        [Tooltip("Koşu hızının üstündeki fazla hız bu yavaşlıkta erir, kayarak zıplama akıcı kalır.")]
        [SerializeField] float overspeedFriction = 18f;

        [Header("Kayma")]
        [SerializeField] float slideSpeed = 15f;
        [SerializeField] float slideFriction = 10f;
        [SerializeField] float slideEndSpeed = 5f;
        [SerializeField] float slideSteering = 50f;
        [SerializeField] float slideCooldown = 0.25f;
        [SerializeField] float slideMaxSpeed = 24f;

        [Header("Zıplama")]
        [SerializeField] float jumpHeight = 1.6f;
        [SerializeField] float gravity = -22f;
        [SerializeField] float coyoteTime = 0.1f;
        [SerializeField] float inputBuffer = 0.15f;

        [Header("Boy")]
        [SerializeField] float standHeight = 1.8f;
        [SerializeField] float crouchHeight = 1.1f;
        [SerializeField] float standStep = 0.4f;
        [SerializeField] float crouchStep = 0.1f;
        [SerializeField] float pushForce = 2f;

        CharacterController body;
        Vector3 horizontal;
        float verticalSpeed;
        float lastGrounded = -1f;
        float jumpUntil = -1f;
        float slideUntil = -1f;
        float nextSlide;
        Vector3 groundNormal = Vector3.up;
        Vector3 wallNormal;

        public event Action SlideStarted;
        /// <summary>Yere iniş. Parametre düşüş hızı (m/sn).</summary>
        public event Action<float> Landed;
        /// <summary>Her adımda bir kez.</summary>
        public event Action Stepped;

        public bool IsGrounded { get; private set; }
        public bool IsSliding { get; private set; }
        public bool IsCrouching { get; private set; }
        public Vector3 Velocity => horizontal + Vector3.up * verticalSpeed;
        public float Speed => horizontal.magnitude;
        public float RunSpeed => runSpeed;
        /// <summary>Eğimden dolayı olan dikey hız: yokuş yukarı artı, aşağı eksi.</summary>
        public float SlopeSpeed => -(horizontal.x * groundNormal.x + horizontal.z * groundNormal.z) / Mathf.Max(0.3f, groundNormal.y);
        /// <summary>Adım sayacı, her adımda 1 artar. Kamera, silah, ses ve gövde aynı sayacı kullanır.</summary>
        public float StridePhase { get; private set; }
        public float EyeHeight => body.height - 0.15f;

        void Awake() => body = GetComponent<CharacterController>();

        /// <summary>Dışarıdan itme: patlama, zıplama tahtası, rüzgâr...</summary>
        public void AddVelocity(Vector3 velocity)
        {
            horizontal += new Vector3(velocity.x, 0f, velocity.z);
            if (velocity.y > 0f) verticalSpeed = Mathf.Max(0f, verticalSpeed);
            verticalSpeed += velocity.y;
            IsSliding = false;
        }

        /// <summary>Hızı doğrudan verir: atılma, duvardan sekme, yere çakılma.</summary>
        public void SetVelocity(Vector3 velocity)
        {
            horizontal = new Vector3(velocity.x, 0f, velocity.z);
            verticalSpeed = velocity.y;
            IsSliding = false;
        }

        /// <summary>Yerçekimi çarpanı. Duvarda koşarken küçülür; kullanan, işi bitince 1'e döndürür.</summary>
        public float GravityScale { get; set; } = 1f;

        public void Stop()
        {
            horizontal = Vector3.zero;
            verticalSpeed = 0f;
            IsSliding = false;
        }

        public void Tick(MoveInput input)
        {
            var dt = Time.deltaTime;
            if (dt <= 0f || !body.enabled) return;

            UpdateGrounded();
            if (input.JumpPressed) jumpUntil = Time.time + inputBuffer;
            // Havada basılı tutulan kayma tuşu inişte kaymayı başlatır
            if (input.SlidePressed || (input.SlideHeld && !IsGrounded && Time.time <= slideUntil)) slideUntil = Time.time + inputBuffer;

            var wish = transform.TransformDirection(Vector3.ClampMagnitude(new Vector3(input.Move.x, 0f, input.Move.y), 1f));
            TryStartSlide(wish);
            if (IsSliding) Slide(wish, dt);
            else Walk(wish, input, dt);

            UpdateHeight(input.Crouch, dt);
            TryJump();
            Stride(dt);

            // Hızın kare başı ve sonu ortalaması: zıplama boyu kare hızına bağlı olmaz
            wallNormal = Vector3.zero;
            var before = verticalSpeed;
            verticalSpeed += gravity * GravityScale * dt;
            var flags = body.Move((horizontal + Vector3.up * ((before + verticalSpeed) * 0.5f)) * dt);
            if ((flags & CollisionFlags.Above) != 0) verticalSpeed = Mathf.Min(0f, verticalSpeed);
            if (wallNormal != Vector3.zero) LoseSpeedAgainstWall();
        }

        void UpdateGrounded()
        {
            var grounded = body.isGrounded && verticalSpeed <= 0f;
            if (grounded)
            {
                if (!IsGrounded) Landed?.Invoke(-verticalSpeed);
                lastGrounded = Time.time;
                groundNormal = FindGroundNormal();
                // Eğimi takip et, üstüne biraz bastır ki tepe ve çukurlarda yerden kopmasın
                verticalSpeed = Mathf.Min(0f, SlopeSpeed) - 2f - Speed * 0.35f;
            }
            else if (IsGrounded && verticalSpeed < 0f)
            {
                // Yokuş yukarı giderken rampadan çıkınca uç, düz kenardan düşerken sıfırdan başla
                verticalSpeed = Mathf.Max(0f, SlopeSpeed);
                groundNormal = Vector3.up;
            }
            IsGrounded = grounded;
        }

        void TryStartSlide(Vector3 wish)
        {
            if (IsSliding || !IsGrounded || Time.time > slideUntil || Time.time < nextSlide || Speed < 2f) return;
            var direction = wish.sqrMagnitude > 0.01f ? wish.normalized : horizontal.normalized;
            horizontal = direction * Mathf.Max(Speed, slideSpeed);
            slideUntil = -1f;
            IsSliding = true;
            SlideStarted?.Invoke();
        }

        void Slide(Vector3 wish, float dt)
        {
            if (wish.sqrMagnitude > 0.01f)
                horizontal = Vector3.RotateTowards(horizontal, wish.normalized * Speed, slideSteering * Mathf.Deg2Rad * dt, 0f);
            if (IsGrounded)
            {
                horizontal = Vector3.MoveTowards(horizontal, Vector3.zero, slideFriction * dt);
                // Yokuş aşağı hızlan, yokuş yukarı yavaşla
                var downhill = Vector3.ProjectOnPlane(Vector3.down, groundNormal);
                horizontal += new Vector3(downhill.x, 0f, downhill.z) * (-gravity * dt);
                horizontal = Vector3.ClampMagnitude(horizontal, slideMaxSpeed);
            }
            if (Speed <= slideEndSpeed) EndSlide();
        }

        void EndSlide()
        {
            IsSliding = false;
            nextSlide = Time.time + slideCooldown;
        }

        void Walk(Vector3 wish, MoveInput input, float dt)
        {
            var speed = (IsCrouching ? crouchSpeed : input.Walk ? walkSpeed : runSpeed) * input.SpeedMultiplier;
            if (IsGrounded)
            {
                var rate = Speed > runSpeed + 0.1f && wish.sqrMagnitude > 0.01f ? overspeedFriction : groundAcceleration;
                horizontal = Vector3.MoveTowards(horizontal, wish * speed, rate * dt);
            }
            else if (wish.sqrMagnitude > 0.01f)
            {
                // Havada kazanılmış hız korunur (kayarak zıplama)
                horizontal = Vector3.MoveTowards(horizontal, wish * Mathf.Max(speed, Speed), airAcceleration * dt);
            }
        }

        void Stride(float dt)
        {
            if (!IsGrounded || IsSliding || Speed < 0.3f) return;
            var before = Mathf.FloorToInt(StridePhase);
            StridePhase += Speed * 2f / KaosCharacter.CycleLength(Speed) * dt;
            if (Mathf.FloorToInt(StridePhase) != before) Stepped?.Invoke();
        }

        Vector3 FindGroundNormal()
        {
            var origin = transform.position + Vector3.up * (body.radius + SkinOffset);
            if (Physics.Raycast(origin, Vector3.down, out var center, body.radius + 0.5f, ~0, QueryTriggerInteraction.Ignore)) return center.normal;
            return Physics.SphereCast(origin, body.radius * 0.9f, Vector3.down, out var hit, 0.4f, ~0, QueryTriggerInteraction.Ignore)
                ? hit.normal
                : Vector3.up;
        }

        void TryJump()
        {
            if (Time.time > jumpUntil || Time.time > lastGrounded + coyoteTime || !CanStand()) return;
            if (IsSliding) EndSlide();
            verticalSpeed = Mathf.Sqrt(-2f * gravity * jumpHeight);
            jumpUntil = -1f;
            lastGrounded = -1f;
            IsGrounded = false;
        }

        void UpdateHeight(bool crouchHeld, float dt)
        {
            IsCrouching = !IsSliding && (crouchHeld || !CanStand());
            var low = IsSliding || IsCrouching;
            var target = low ? crouchHeight : standHeight;
            // Büyük basamak payı, eğilince alçak tavanın kenarına takılmaya yol açar
            body.stepOffset = low ? crouchStep : standStep;
            body.height = Mathf.MoveTowards(body.height, target, 6f * dt);
            body.center = new Vector3(0f, body.height / 2f + SkinOffset, 0f);
        }

        bool CanStand()
        {
            var missing = standHeight - body.height;
            if (missing < 0.01f) return true;
            var radius = body.radius * 0.95f;
            var origin = transform.position + Vector3.up * (body.height + SkinOffset - body.radius);
            return !Physics.SphereCast(origin, radius, Vector3.up, out _, missing + 0.05f, ~0, QueryTriggerInteraction.Ignore);
        }

        void LoseSpeedAgainstWall()
        {
            // Basamak çıkılırken de duvar teması gelir, gerçekten yavaşladıysak say
            var actual = new Vector3(body.velocity.x, 0f, body.velocity.z);
            var into = Vector3.Dot(horizontal, wallNormal);
            if (into < 0f && actual.magnitude < Speed * 0.9f) horizontal -= wallNormal * into;
        }

        void OnControllerColliderHit(ControllerColliderHit hit)
        {
            var other = hit.rigidbody;
            if (hit.normal.y > -0.2f && hit.normal.y < 0.6f && (other == null || other.isKinematic))
                wallNormal = new Vector3(hit.normal.x, 0f, hit.normal.z).normalized;
            if (other == null || other.isKinematic || hit.moveDirection.y < -0.3f) return;
            var direction = new Vector3(hit.moveDirection.x, 0f, hit.moveDirection.z);
            other.AddForceAtPosition(direction * (pushForce * Speed * Time.deltaTime * 10f), hit.point, ForceMode.Impulse);
        }
    }
}
