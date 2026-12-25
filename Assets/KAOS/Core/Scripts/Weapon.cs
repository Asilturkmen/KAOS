using UnityEngine;

namespace Kaos
{
    /// <summary>
    /// Tüm silahların temeli: tetik, atış hızı, şarjör, geri tepme, nişan ve elde duruş.
    /// Yeni silah türü için miras al ve sadece Shoot yaz (roket, lazer, uzaylı silahı...).
    /// </summary>
    public abstract class Weapon : HandItem
    {
        [Header("Atış")]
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

        [Header("Nişan")]
        [SerializeField] Vector3 aimPosition = new(0f, -0.12f, 0.35f);
        [SerializeField] float aimFov = 50f;

        [Header("Parçalar")]
        [SerializeField] protected Transform muzzle;
        [SerializeField] GameObject muzzleFlash;
        [SerializeField] Transform magazine;
        [SerializeField] Transform supportHand;
        [SerializeField] Transform slide;
        [SerializeField] float slideTravel = 0.045f;
        [SerializeField] AudioClip shotSound;
        [Tooltip("Aynı silahın başka atış kayıtları; seri atış tekdüze duyulmasın diye sırayla çalınır")]
        [SerializeField] AudioClip[] shotVariations;
        [SerializeField] AudioClip reloadSound;
        [SerializeField] AudioClip emptySound;

        float nextShot;
        float reloadEnds;
        float flashUntil;
        float aimBlend;
        float reloadBlend;
        float slideBack;
        bool magazineIn;

        public int Ammo { get; private set; }
        public int Reserve { get; private set; }
        public int MagazineSize => magazineSize;
        public bool IsReloading { get; private set; }
        public bool IsAiming { get; private set; }
        public override float AimFov => IsAiming ? aimFov : 0f;
        /// <summary>Mermi atar mı? Kapalıysa online oyunda atış izi ve sesi gösterilmez.</summary>
        public virtual bool FiresBullets => true;
        /// <summary>Ekranda sayı görünsün mü? Yakın dövüş silahında kapalıdır.</summary>
        public virtual bool ShowsAmmo => true;
        /// <summary>Şarjör değiştirmenin neresinde: 0-1, değiştirmiyorsa 0.</summary>
        public float ReloadProgress => IsReloading ? Mathf.Clamp01(1f - (reloadEnds - Time.time) / reloadTime) : 0f;

        /// <summary>Tek atış. aim, kameranın ortasından çıkan ışındır.</summary>
        protected abstract void Shoot(Ray aim);

        public override void Init(KaosPlayer owner)
        {
            base.Init(owner);
            Refill();
        }

        public void Refill()
        {
            Ammo = magazineSize;
            Reserve = startReserve;
            IsReloading = false;
        }

        public void AddReserve(int amount) => Reserve += amount;

        public override void Equip()
        {
            base.Equip();
            nextShot = Mathf.Max(nextShot, Time.time + 0.2f);
        }

        public override void Unequip()
        {
            IsReloading = false;
            IsAiming = false;
            aimBlend = 0f;
            reloadBlend = 0f;
            if (muzzleFlash != null) muzzleFlash.SetActive(false);
            base.Unequip();
        }

        public override void Tick(HandInput input)
        {
            if (IsReloading && Time.time >= reloadEnds) FinishReload();
            IsAiming = input.AimHeld && !IsReloading && !Owner.Motor.IsSliding;

            if (input.ReloadPressed) StartReload();
            if (automatic ? input.FireHeld : input.FirePressed) TryFire(input.FirePressed);

            Pose(Time.deltaTime);
        }

        int shotIndex;

        /// <summary>Sıradaki atış sesi. Online oyunda uzak oyuncunun silahı da buradan alır.</summary>
        public AudioClip ShotSound
        {
            get
            {
                if (shotVariations == null || shotVariations.Length == 0) return shotSound;
                shotIndex = (shotIndex + Random.Range(1, shotVariations.Length + 1)) % (shotVariations.Length + 1);
                return shotIndex == 0 ? shotSound : shotVariations[shotIndex - 1];
            }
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
            StayReady(0.7f);
            flashUntil = Time.time + 0.04f;
            Owner.Sounds.Play(ShotSound, 0.7f, 0.035f);
        }

        protected void StartReload()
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
            if (IsReloading || IsAiming) StayReady(0.2f);
            aimBlend = PlayerView.Damp(aimBlend, IsAiming ? 1f : 0f, 16f, dt);
            reloadBlend = PlayerView.Damp(reloadBlend, IsReloading && Time.time < reloadEnds - 0.18f ? 1f : 0f, 11f, dt);
            if (muzzleFlash != null) muzzleFlash.SetActive(Time.time < flashUntil);

            // Nişan alırken savrulma azalır, nişan noktası sabit kalır
            PoseInHand(
                Vector3.Lerp(hipPosition, aimPosition, aimBlend) + new Vector3(-0.06f, 0.055f, 0.02f) * reloadBlend,
                new Vector3(-14f, 12f, -28f) * reloadBlend - kickRotation.Value * (aimBlend * 0.7f),
                1f - aimBlend * 0.9f, dt);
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
