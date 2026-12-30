using UnityEngine;

namespace Kaos
{
    /// <summary>
    /// Tüm silahların temeli: tetik, atış hızı, şarjör, öğrenilebilen geri tepme, nişan, koşudan ateşe geçiş.
    /// Elde duruş ve şarjör hareketi WeaponPose.cs, alev, kovan ve ses katmanları WeaponFx.cs içinde.
    /// Yeni silah türü için miras al ve sadece Shoot yaz (roket, lazer, uzaylı silahı...).
    /// </summary>
    public abstract partial class Weapon : HandItem
    {
        /// <summary>Şarjör değiştirme biçimi. Auto parçalardan anlar, None hareketi alt sınıf yapar.</summary>
        public enum ReloadStyle { Auto, None, Rifle, Pistol }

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

        [Header("His (sn)")]
        [Tooltip("Nişan almanın süresi.")]
        [SerializeField] float aimTime = 0.24f;
        [Tooltip("Koşarken indirilen silahın ateşe hazır olma süresi.")]
        [SerializeField] float sprintToFire = 0.18f;
        [SerializeField] float drawTime = 0.42f;
        [Tooltip("Şarjör boşken değiştirme bu kadar uzar (kurma hareketi).")]
        [SerializeField] float emptyReloadScale = 1.28f;
        [SerializeField] ReloadStyle reloadStyle = ReloadStyle.Auto;

        [Header("Parçalar")]
        [SerializeField] protected Transform muzzle;
        [SerializeField] GameObject muzzleFlash;
        [SerializeField] Transform magazine;
        [SerializeField] Transform supportHand;
        [SerializeField] Transform slide;
        [SerializeField] float slideTravel = 0.045f;
        [Tooltip("İsteğe bağlı hareketli parçalar: kurma kolu, tetik, kovan kapağı, horoz, şarjörün üstündeki fişek.")]
        [SerializeField] Transform chargingHandle;
        [SerializeField] Transform trigger;
        [SerializeField] Transform portCover;
        [SerializeField] Transform hammer;
        [SerializeField] Transform topRound;
        [SerializeField] AudioClip shotSound;
        [Tooltip("Aynı silahın başka atış kayıtları; seri atış tekdüze duyulmasın diye sırayla çalınır")]
        [SerializeField] AudioClip[] shotVariations;
        [SerializeField] AudioClip reloadSound;
        [SerializeField] AudioClip emptySound;

        float nextShot, reloadStarted, reloadLength = 1f, lastShot = -9f, buffered = -9f, seed;
        int streak;
        bool emptyReload, loaded;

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
        public float ReloadProgress => IsReloading ? Mathf.Clamp01((Time.time - reloadStarted) / reloadLength) : 0f;
        /// <summary>Son atıştan bu yana geçen saniye.</summary>
        public float SinceShot => Time.time - lastShot;
        /// <summary>Nişana ne kadar girdi, 0-1.</summary>
        public float Aim01 { get; private set; }
        /// <summary>Kalçadan atışın dağılma çarpanı: hareket, zıplama ve seri atış açar, eğilmek toplar.</summary>
        public float SpreadScale { get; private set; } = 1f;
        /// <summary>Şu anki dağılma (derece); nişangâh buna göre açılır.</summary>
        public virtual float SpreadDegrees => SpreadScale;
        public bool HasMagazineReload => Style is ReloadStyle.Rifle or ReloadStyle.Pistol;

        protected override bool OwnRunPose => HasMagazineReload || FiresBullets;

        ReloadStyle Style => reloadStyle != ReloadStyle.Auto ? reloadStyle : magazine == null ? ReloadStyle.None : slide != null && !automatic ? ReloadStyle.Pistol : ReloadStyle.Rifle;

        /// <summary>Tek atış. aim, kameranın ortasından çıkan ışındır.</summary>
        protected abstract void Shoot(Ray aim);

        public override void Init(KaosPlayer owner)
        {
            base.Init(owner);
            seed = Mathf.Abs(DisplayName.GetHashCode() % 997) * 0.37f;
            InitFx();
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
            nextShot = Mathf.Max(nextShot, Time.time + (FiresBullets ? drawTime * 0.62f : 0.2f));
            streak = 0;
            BeginDraw();
        }

        public override void Unequip()
        {
            IsReloading = false;
            IsAiming = false;
            Aim01 = 0f;
            ResetPose();
            base.Unequip();
        }

        public override void Tick(HandInput input)
        {
            var dt = Time.deltaTime;
            TickReload(input);
            var wantsAim = input.AimHeld && !Owner.Motor.IsSliding && !(IsReloading && HasMagazineReload && !loaded);
            if (FiresBullets && wantsAim != IsAiming) SoundLayer(wantsAim ? "nisan_ac" : "nisan_kapa", 0.35f);
            IsAiming = wantsAim && !(IsReloading && !HasMagazineReload);
            Aim01 = Mathf.MoveTowards(Aim01, IsAiming ? 1f : 0f, dt / Mathf.Max(0.05f, IsAiming ? aimTime : aimTime * 0.8f));

            if (input.ReloadPressed && !IsReloading)
            {
                StartReload();
                if (!IsReloading) BeginInspect();   // şarjör zaten doluysa silahına bakar
            }
            triggerPull = input.FireHeld && !IsReloading ? 1f : 0f;
            if (input.FirePressed) buffered = Time.time + 0.16f + sprint * sprintToFire;
            // Tetiğe koşarken ya da atışlar arasında basıldıysa unutulmaz, silah hazır olunca ateş eder
            if (automatic && input.FireHeld || Time.time < buffered) TryFire(input.FirePressed);
            if (Time.time - lastShot > 0.30f) streak = 0;

            var m = Owner.Motor;
            var spread = 0.75f + 0.75f * Mathf.InverseLerp(0.5f, m.RunSpeed, m.Speed) + (m.IsGrounded ? 0f : 1.1f) + Mathf.Min(1.1f, streak * 0.13f);
            if (m.IsCrouching) spread *= 0.72f;
            SpreadScale = PlayerView.Damp(SpreadScale, spread, spread > SpreadScale ? 26f : 9f, dt);

            Pose(dt);
            TickFx(dt);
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
            if (Ammo <= 0 && !IsReloading)
            {
                if (pressed) { SoundLayer(Family + "_bos", 0.6f, emptySound); kickRotation.Push(new Vector3(18f, 0f, 0f)); }
                if (Reserve > 0) StartReload();
                buffered = -9f;
                return;
            }
            StayReady(0.55f);   // koşuyorsa silah omuza kalkar
            if (Time.time < nextShot || Sprint01 > 0.22f) return;
            if (IsReloading)
            {
                // mermiler girdiyse kalan hareketi ateşle keser
                if (!loaded || Ammo <= 0) return;
                IsReloading = false;
            }

            buffered = -9f;
            // Seri atışta kare gecikmesi birikmez: hız her bilgisayarda aynıdır
            var gap = 1f / shotsPerSecond;
            nextShot = Time.time - nextShot < gap * 0.5f ? nextShot + gap : Time.time + gap;
            Ammo--;
            var view = Owner.View.transform;
            Shoot(new Ray(view.position, view.forward));
            Recoil();
            streak++;
            lastShot = Time.time;
            portOpen = true;
            FireFx();
        }

        /// <summary>
        /// Geri tepme iki ayrı şeydir. Nişanı kaydıran kısım her silahta hep aynı deseni çizer, oyuncu öğrenip fareyle bastırır.
        /// Silahın elde sıçraması ve kameranın irkilmesi yalnız histir, nişanı bozmaz ve nişan alınca küçülür.
        /// </summary>
        void Recoil()
        {
            var i = streak;
            var climb = i == 0 ? 1f : i < 4 ? 1.18f : i < 10 ? 0.92f : 0.66f;
            var side = Mathf.Sin(i * 0.52f + seed) * 0.95f + Mathf.Sin(i * 0.21f + seed * 1.7f) * 0.75f;
            if (i == 0) side *= 0.35f;
            var hold = Mathf.Lerp(1f, 0.72f, Aim01) * (Owner.Motor.IsCrouching ? 0.82f : 1f);
            var aim = new Vector2(recoilUp * climb + Random.Range(-0.08f, 0.08f) * recoilUp, recoilSide * side + Random.Range(-0.25f, 0.25f) * recoilSide) * hold;
            var feel = Mathf.Lerp(1f, 0.42f, Aim01);
            var heavy = Mathf.Clamp(kickBack, 0.6f, 4f);
            Owner.CameraRig.Kick(aim, new Vector3(-heavy * 5.2f, Random.Range(-1f, 1f) * heavy * 2.4f, Random.Range(-1f, 1f) * heavy * 7f) * Mathf.Lerp(1f, 0.55f, Aim01), heavy * Mathf.Lerp(0.55f, 1f, Aim01));
            kickPosition.Push(new Vector3(Random.Range(-0.12f, 0.12f), 0.10f, -1f) * (kickBack * 1.15f * Mathf.Lerp(1f, 0.62f, Aim01)));
            kickRotation.Push(new Vector3(-kickUp, side * 26f + Random.Range(-22f, 22f), Random.Range(-1f, 1f) * (40f + kickUp * 0.35f)) * feel);
            heave.Push(new Vector3(0f, 0.02f, -0.16f) * (heavy * feel));
            slideBack = 1f;
        }

        // ------------------------------------------------------------ şarjör
        protected void StartReload()
        {
            if (IsReloading || Ammo >= magazineSize || Reserve <= 0) return;
            IsReloading = true;
            loaded = false;
            emptyReload = Ammo == 0;
            reloadStarted = Time.time;
            reloadLength = reloadTime * (HasMagazineReload && emptyReload ? emptyReloadScale : 1f);
            BeginReload();
            if (!StagedReloadSounds) Owner.Sounds.Play(reloadSound, 0.7f);
        }

        void TickReload(HandInput input)
        {
            if (!IsReloading) return;
            var t = ReloadProgress;
            // Mermi, şarjör yuvaya oturunca sayılır: sonrası kesilebilir, öncesi kesilirse şarjör değişmemiştir
            if (!loaded && t >= (HasMagazineReload ? InsertAt : 1f)) Load();
            if (t >= 1f) IsReloading = false;
        }

        void Load()
        {
            loaded = true;
            // Mermi bitmeden değiştirilirse namludaki de sayılır: 30 + 1
            var want = magazineSize + (HasMagazineReload && !emptyReload ? 1 : 0);
            var amount = Mathf.Min(want - Ammo, Reserve);
            Ammo += amount;
            Reserve -= amount;
        }
    }
}
