using UnityEngine;

namespace Kaos
{
    /// <summary>
    /// Tüm silahların temeli: tetik, atış hızı, şarjör, geri tepme, nişan ve elde duruş.
    /// Yeni silah türü için miras al ve sadece Shoot yaz (roket, lazer, uzaylı silahı...).
    /// </summary>
    public abstract class Weapon : MonoBehaviour
    {
        [Header("Genel")]
        [SerializeField] string displayName = "Silah";
        [SerializeField] bool automatic = true;
        [SerializeField] float shotsPerSecond = 10f;
        [SerializeField] int magazineSize = 30;
        [SerializeField] int startReserve = 120;
        [SerializeField] float reloadTime = 1.5f;

        [Header("Geri tepme (derece)")]
        [SerializeField] float recoilUp = 1.1f;
        [SerializeField] float recoilSide = 0.4f;
        [Tooltip("Silahın elde geri sıçraması (m/sn) ve namlunun kalkması (derece/sn).")]
        [SerializeField] float kickBack = 1.6f;
        [SerializeField] float kickUp = 110f;

        [Header("Duruş")]
        [SerializeField] Vector3 hipPosition = new(0.24f, -0.24f, 0.45f);
        [SerializeField] Vector3 aimPosition = new(0f, -0.12f, 0.35f);
        [SerializeField] float aimFov = 50f;

        [Header("Parçalar")]
        [SerializeField] protected Transform muzzle;
        [SerializeField] GameObject muzzleFlash;
        [Tooltip("Karakterin gövdesinin elinde görünecek model.")]
        [SerializeField] HeldModel bodyModel;
        [SerializeField] Transform magazine;
        [SerializeField] Transform supportHand;
        [SerializeField] Transform slide;
        [SerializeField] float slideTravel = 0.045f;
        [SerializeField] AudioClip shotSound;
        [SerializeField] AudioClip reloadSound;
        [SerializeField] AudioClip emptySound;

        float nextShot;
        float reloadEnds;
        float flashUntil;
        float aimBlend;
        float slideBlend;
        float reloadBlend;
        float slideBack;
        float raise;
        bool magazineIn;
        Spring swayPosition;
        Spring swayRotation;
        Spring kickPosition;
        Spring kickRotation;

        public string DisplayName => displayName;
        public int Ammo { get; private set; }
        public int Reserve { get; private set; }
        public int MagazineSize => magazineSize;
        public bool IsReloading { get; private set; }
        public bool IsAiming { get; private set; }
        public float AimFov => IsAiming ? aimFov : 0f;
        public KaosPlayer Owner { get; private set; }
        public HeldModel BodyModel => bodyModel;

        /// <summary>Tek atış. aim, kameranın ortasından çıkan ışındır.</summary>
        protected abstract void Shoot(Ray aim);

        public void Init(KaosPlayer owner)
        {
            Owner = owner;
            Refill();
        }

        public void Refill()
        {
            Ammo = magazineSize;
            Reserve = startReserve;
            IsReloading = false;
        }

        public void AddReserve(int amount) => Reserve += amount;

        public void Equip()
        {
            gameObject.SetActive(true);
            raise = 1f;
            nextShot = Mathf.Max(nextShot, Time.time + 0.2f);
            Pose(0f);
        }

        public void Unequip()
        {
            IsReloading = false;
            IsAiming = false;
            aimBlend = 0f;
            reloadBlend = 0f;
            if (muzzleFlash != null) muzzleFlash.SetActive(false);
            gameObject.SetActive(false);
        }

        public void Tick(bool firePressed, bool fireHeld, bool aimHeld, bool reloadPressed)
        {
            if (IsReloading && Time.time >= reloadEnds) FinishReload();
            IsAiming = aimHeld && !IsReloading && !Owner.Motor.IsSliding;

            if (reloadPressed) StartReload();
            if (automatic ? fireHeld : firePressed) TryFire(firePressed);

            Pose(Time.deltaTime);
        }

        void TryFire(bool pressed)
        {
            if (IsReloading || Time.time < nextShot) return;
            if (Ammo <= 0)
            {
                if (Reserve > 0) StartReload();
                else if (pressed) Owner.Sounds.Play(emptySound, 0.6f);
                return;
            }

            nextShot = Time.time + 1f / shotsPerSecond;
            Ammo--;
            var view = Owner.View.transform;
            Shoot(new Ray(view.position, view.forward));

            var control = IsAiming ? 0.6f : 1f;
            Owner.CameraRig.AddRecoil(recoilUp * control, Random.Range(-recoilSide, recoilSide) * control);
            kickPosition.Push(new Vector3(0f, 0.15f, -kickBack) * control);
            kickRotation.Push(new Vector3(-kickUp, Random.Range(-25f, 25f), Random.Range(-60f, 60f)) * control);
            slideBack = 1f;
            flashUntil = Time.time + 0.04f;
            Owner.Sounds.Play(shotSound, 0.7f, 0.06f);
        }

        void StartReload()
        {
            if (IsReloading || Ammo >= magazineSize || Reserve <= 0) return;
            IsReloading = true;
            magazineIn = false;
            reloadEnds = Time.time + reloadTime;
            Owner.Sounds.Play(reloadSound, 0.7f);
        }

        void FinishReload()
        {
            IsReloading = false;
            var amount = Mathf.Min(magazineSize - Ammo, Reserve);
            Ammo += amount;
            Reserve -= amount;
        }

        void Pose(float dt)
        {
            var rig = Owner.CameraRig;
            var motor = Owner.Motor;
            aimBlend = PlayerView.Damp(aimBlend, IsAiming ? 1f : 0f, 16f, dt);
            slideBlend = PlayerView.Damp(slideBlend, motor.IsSliding ? 1f : 0f, 13f, dt);
            reloadBlend = PlayerView.Damp(reloadBlend, IsReloading && Time.time < reloadEnds - 0.18f ? 1f : 0f, 11f, dt);
            raise = PlayerView.Damp(raise, 0f, 11f, dt);
            if (muzzleFlash != null) muzzleFlash.SetActive(Time.time < flashUntil);

            // Nişan alırken savrulma azalır, nişan noktası sabit kalır
            var loose = 1f - aimBlend * 0.9f;
            var velocity = Owner.transform.InverseTransformDirection(motor.Velocity);
            var look = Vector2.ClampMagnitude(rig.LookVelocity, 400f);
            var drag = new Vector3(-look.x * 0.00010f, -look.y * 0.00008f - Mathf.Clamp(velocity.y * 0.005f, -0.05f, 0.05f), 0f);
            var turn = new Vector3(look.y * 0.016f, look.x * 0.016f, -look.x * 0.012f - velocity.x * 0.5f);
            if (motor.IsGrounded) drag.y = -look.y * 0.00008f;
            swayPosition.Step(drag * loose, 13f, 0.65f, dt);
            swayRotation.Step(turn * loose, 13f, 0.65f, dt);
            kickPosition.Step(Vector3.zero, 26f, 0.55f, dt);
            kickRotation.Step(Vector3.zero, 24f, 0.5f, dt);

            var bob = rig.BobWeight * loose;
            var step = motor.StridePhase * Mathf.PI;
            var breathe = Mathf.Sin(Time.time * 1.8f) * 0.0025f * loose;
            var bobPosition = new Vector3(Mathf.Sin(step) * 0.011f, Mathf.Cos(step * 2f) * 0.007f, 0f) * bob + Vector3.up * breathe;
            var bobRotation = new Vector3(Mathf.Cos(step * 2f) * 0.6f, Mathf.Sin(step) * 0.9f, Mathf.Sin(step) * 1.4f) * bob;

            transform.localPosition = Vector3.Lerp(hipPosition, aimPosition, aimBlend)
                + swayPosition.Value + kickPosition.Value + bobPosition
                + new Vector3(-0.05f, -0.015f, 0f) * slideBlend
                + new Vector3(0f, 0.03f, 0f) * reloadBlend
                + new Vector3(0f, -0.28f, -0.05f) * raise;
            transform.localRotation = Quaternion.Euler(
                swayRotation.Value + kickRotation.Value * (1f - aimBlend * 0.7f) + bobRotation
                + new Vector3(0f, 0f, 16f) * slideBlend
                + new Vector3(-14f, 12f, -28f) * reloadBlend
                + new Vector3(38f, -12f, 10f) * raise);
            MoveParts(dt);
        }

        /// <summary>Şarjör ve destek eli değişim sırasında aşağı iner, sürgü atışta geri gider.</summary>
        void MoveParts(float dt)
        {
            var drop = 0f;
            if (IsReloading)
            {
                var t = Mathf.Clamp01(1f - (reloadEnds - Time.time) / reloadTime);
                drop = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.08f, 0.35f, t)) - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.45f, 0.68f, t));
                if (!magazineIn && t >= 0.68f)
                {
                    // Şarjör yerine otururken silah sarsılır
                    magazineIn = true;
                    kickPosition.Push(Vector3.up * 0.35f);
                    kickRotation.Push(new Vector3(-70f, 0f, 40f));
                }
            }
            if (magazine != null) magazine.localPosition = new Vector3(0f, -0.38f, -0.1f) * drop;
            if (supportHand != null) supportHand.localPosition = new Vector3(-0.04f, -0.34f, -0.14f) * drop;

            slideBack = PlayerView.Damp(slideBack, Ammo == 0 ? 1f : 0f, 28f, dt);
            if (slide != null) slide.localPosition = Vector3.back * (slideTravel * slideBack);
        }
    }
}
