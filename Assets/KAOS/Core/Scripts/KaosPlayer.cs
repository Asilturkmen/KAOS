using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos
{
    /// <summary>
    /// Ortak birinci şahıs oyuncu: tuşları okur, hareket/kamera/silah parçalarını sırayla çalıştırır.
    /// WASD koş, Ctrl yürü, Shift kay, C eğil, Space zıpla, sol tık ateş, sağ tık nişan, R şarjör, H silahı sırta as, E kullan.
    /// </summary>
    [RequireComponent(typeof(CharacterController), typeof(Health))]
    [RequireComponent(typeof(PlayerMotor), typeof(PlayerView), typeof(PlayerWeapons))]
    [RequireComponent(typeof(PlayerSounds), typeof(CombatFx), typeof(KaosHud))]
    public class KaosPlayer : MonoBehaviour
    {
        [Header("Tuşlar")]
        [SerializeField] Key walkKey = Key.LeftCtrl;
        [SerializeField] Key slideKey = Key.LeftShift;
        [SerializeField] Key crouchKey = Key.C;
        [SerializeField] Key jumpKey = Key.Space;
        [SerializeField] Key reloadKey = Key.R;
        [SerializeField] Key interactKey = Key.E;
        [SerializeField] Key holsterKey = Key.H;

        [Header("Ayarlar")]
        [SerializeField] float interactRange = 3.5f;
        [SerializeField] float aimSpeedMultiplier = 0.55f;
        [SerializeField] KaosCharacter character;

        CharacterController body;
        bool controlEnabled = true;
        Transform seat;
        Vector3 standPosition;
        Vector3 bodyOffset;
        float deathTime = -1f;
        Vector3 deathView;
        GameObject lastSource;
        readonly System.Collections.Generic.List<Renderer> heldRenderers = new();

        public static KaosPlayer Local { get; private set; }
        /// <summary>Esc menüsü açık mı? Oyun durmaz, yalnızca oyuncu girdisi kesilir.</summary>
        public bool MenuOpen { get; private set; }

        public Camera View => CameraRig.Camera;
        public Health Health { get; private set; }
        public PlayerMotor Motor { get; private set; }
        public PlayerView CameraRig { get; private set; }
        public PlayerWeapons Weapons { get; private set; }
        public PlayerSounds Sounds { get; private set; }
        public CombatFx Fx { get; private set; }
        /// <summary>Oyuncunun gövdesi. Kendi kamerandan yalnızca bacakları ve gölgesi görünür.</summary>
        public KaosCharacter Character => character;
        /// <summary>Gövde değişti: ona bir şey takan ya da onu tutan özellik yenisini alsın.</summary>
        public event System.Action CharacterChanged;

        /// <summary>Oyuncunun gövdesini değiştirir (karakter seçimi). Eldeki, sırttaki ve takılı eşya yeni gövdeye geçer.</summary>
        public void SetCharacter(KaosCharacter prefab)
        {
            var old = character;
            var body = Instantiate(prefab, old.transform.parent);
            body.name = old.name;
            body.SelfDriven = false;
            body.transform.SetLocalPositionAndRotation(old.transform.localPosition, old.transform.localRotation);
            body.SetFirstPerson(old.FirstPerson);
            old.MoveAttached(body);
            character = body;
            body.gameObject.SetActive(old.gameObject.activeSelf);
            old.gameObject.SetActive(false);
            Destroy(old.gameObject);
            Weapons.RefreshBody();
            CharacterChanged?.Invoke();
        }

        /// <summary>Şu an bakılan ve E ile kullanılabilecek obje, yoksa null.</summary>
        public IInteractable Target { get; private set; }

        public bool IsSeated => seat != null;

        /// <summary>Ölünce yeniden doğana kadar geçen süre (sn); yaşıyorken 0.</summary>
        public float DeadFor => deathTime < 0f ? 0f : Time.time - deathTime;
        /// <summary>Ölüm ekranında görünen "seni kim öldürdü" yazısı, bilinmiyorsa null.</summary>
        public string KillerName { get; private set; }
        /// <summary>Bu süreden sonra Space ile hemen doğulur.</summary>
        public const float CanSkipAfter = 1.2f;
        const float RespawnDelay = 4f;

        /// <summary>Araca binince false, inince true yap. Kapalıyken hareket, çarpışma, silah, gövde ve kamera durur.</summary>
        public bool ControlEnabled
        {
            get => controlEnabled;
            set
            {
                LeaveSeat();
                controlEnabled = value;
                body.enabled = value;
                View.gameObject.SetActive(value);
                character.gameObject.SetActive(value);
                Motor.Stop();
                Target = null;
            }
        }

        void Awake()
        {
            Local = this;
            body = GetComponent<CharacterController>();
            Health = GetComponent<Health>();
            Motor = GetComponent<PlayerMotor>();
            CameraRig = GetComponent<PlayerView>();
            Weapons = GetComponent<PlayerWeapons>();
            Sounds = GetComponent<PlayerSounds>();
            Fx = GetComponent<CombatFx>();
            Health.Damaged += (_, source) => lastSource = source;
            Health.Died += Die;
            bodyOffset = character.transform.localPosition;
            character.SetFirstPerson(true);
        }

        void Start() => SetMenu(KaosMenu.AnaMenu);

        public void SetMenu(bool open)
        {
            MenuOpen = open;
            if (!open) KaosMenu.Kapandi();
            Cursor.lockState = open ? CursorLockMode.None : CursorLockMode.Locked;
            Cursor.visible = open;
        }

        void Update()
        {
            var keyboard = Keyboard.current;
            var mouse = Mouse.current;
            if (keyboard == null || mouse == null) return;

            // Fareyi geri kilitleyen tık ateş etmesin diye kilit durumu önce okunur
            var locked = Cursor.lockState == CursorLockMode.Locked;
            if (keyboard.escapeKey.wasPressedThisFrame) { if (!MenuOpen || !KaosMenu.Geri()) SetMenu(!MenuOpen); }
            else if (!MenuOpen && !locked && mouse.leftButton.wasPressedThisFrame) SetMenu(false);

            if (Health.IsDead)
            {
                TickDeath(keyboard);
                return;
            }
            if (deathTime >= 0f) EndDeath();   // canı başkası doldurdu (online tur başı gibi)
            if (!controlEnabled) return;

            if (locked) CameraRig.Look(mouse.delta.ReadValue());
            var move = MenuOpen ? new MoveInput { SpeedMultiplier = 1f } : ReadMove(keyboard);
            if (seat != null && (move.Move != Vector2.zero || move.JumpPressed || move.Crouch)) Stand();
            if (seat == null) Motor.Tick(move);
            else CameraRig.SeatedEye = character.Head.position.y - transform.position.y + 0.09f;
            if (transform.position.y < -40f) Respawn();
            CameraRig.Tick(Weapons.InHand != null ? Weapons.InHand.AimFov : 0f);
            Weapons.Tick(keyboard, mouse, locked && !MenuOpen, keyboard[reloadKey].wasPressedThisFrame, keyboard[holsterKey].wasPressedThisFrame);
            character.Pose(new CharacterPose
            {
                Velocity = Motor.Velocity,
                Grounded = Motor.IsGrounded,
                Crouching = Motor.IsCrouching,
                Sliding = Motor.IsSliding,
                LookPitch = CameraRig.Pitch,
                StridePhase = Motor.StridePhase,
            });

            if (seat != null) character.transform.SetPositionAndRotation(seat.position, seat.rotation);

            FindTarget();
            if (Target != null && !MenuOpen && keyboard[interactKey].wasPressedThisFrame) Target.Interact(this);
        }

        /// <summary>
        /// Oyuncunun kendi gövdesini atlayan ışın. Zıplarken fizik kapsülü kameradan bir adım geride kalır, düz Raycast o yüzden
        /// oyuncunun kendisine çarpabilir. Silah, bakış ve benzeri her şey bunu kullansın.
        /// </summary>
        public bool RaycastPastSelf(Vector3 origin, Vector3 direction, out RaycastHit hit, float range, QueryTriggerInteraction triggers = QueryTriggerInteraction.Ignore)
        {
            hit = default;
            // Bir ışın kendi gövdemize en çok bir kez çarpar: çoğu atışta tek, en kötü durumda iki ışın atılır
            var from = origin;
            for (var i = 0; i < 4; i++)
            {
                if (!Physics.Raycast(from, direction, out hit, range, ~0, triggers)) return false;
                if (!hit.collider.transform.IsChildOf(transform))
                {
                    hit.distance += Vector3.Distance(origin, from);
                    return true;
                }
                var step = hit.distance + 0.02f;
                from += direction.normalized * step;
                range -= step;
                if (range <= 0f) break;
            }
            hit = default;
            return false;
        }

        /// <summary>Oyuncuyu oturtur: koltuk, araçta yolcu yeri... Bakabilir ve elindekini kullanabilir, hareket edince kalkar.</summary>
        /// <param name="at">Karakterin kök noktası (ayak hizası) ve baktığı yön. Hareket ederse oyuncu da onunla gider.</param>
        public void Sit(Transform at, AnimationClip clip)
        {
            LeaveSeat();
            standPosition = transform.position;
            Motor.Stop();
            body.enabled = false;
            seat = at;
            transform.SetPositionAndRotation(at.position, at.rotation);
            transform.SetParent(at, true);
            CameraRig.Snap();
            character.Act(clip);
        }

        /// <summary>Oturduğu yerden kalkar, oturmadan önce durduğu yere döner.</summary>
        public void Stand()
        {
            if (seat != null) Teleport(standPosition, Quaternion.Euler(0f, transform.eulerAngles.y, 0f));
        }

        void LeaveSeat()
        {
            if (seat == null) return;
            seat = null;
            transform.SetParent(null, true);
            CameraRig.SeatedEye = 0f;
            character.Act(null);
            character.transform.SetLocalPositionAndRotation(bodyOffset, Quaternion.identity);
            body.enabled = controlEnabled;
        }

        public void Teleport(Vector3 position, Quaternion rotation)
        {
            LeaveSeat();
            var wasEnabled = body.enabled;
            body.enabled = false;
            transform.SetPositionAndRotation(position, rotation);
            body.enabled = wasEnabled;
            Motor.Stop();
            CameraRig.Snap();
        }

        MoveInput ReadMove(Keyboard k) => new()
        {
            Move = new Vector2(
                (k.dKey.isPressed ? 1f : 0f) - (k.aKey.isPressed ? 1f : 0f),
                (k.wKey.isPressed ? 1f : 0f) - (k.sKey.isPressed ? 1f : 0f)),
            Walk = k[walkKey].isPressed,
            Crouch = k[crouchKey].isPressed,
            JumpPressed = k[jumpKey].wasPressedThisFrame,
            SlidePressed = k[slideKey].wasPressedThisFrame,
            SlideHeld = k[slideKey].isPressed,
            SpeedMultiplier = Weapons.Current != null && Weapons.Current.IsAiming ? aimSpeedMultiplier : 1f,
        };

        void Die()
        {
            deathTime = Time.time;
            var killer = lastSource != null ? lastSource.GetComponentInParent<IKillerName>() : null;
            KillerName = killer?.KillerName;
            Stand();
            Motor.Stop();
            Target = null;
            deathView = Vector3.zero;
        }

        /// <summary>Yere yığılan gövde ve ona yukarıdan bakan kamera.</summary>
        void TickDeath(Keyboard keyboard)
        {
            if (deathTime < 0f) deathTime = Time.time;
            if (DeadFor >= RespawnDelay || DeadFor >= CanSkipAfter && !MenuOpen && keyboard[jumpKey].wasPressedThisFrame)
            {
                Respawn();
                return;
            }
            if (!controlEnabled) return;   // araçtaysa araç bırakana kadar onun kamerası durur
            if (body.enabled) Motor.Tick(new MoveInput { SpeedMultiplier = 1f });   // havada ölen yere düşsün

            var t = Mathf.SmoothStep(0f, 1f, DeadFor / 0.7f);
            character.SetFirstPerson(false);
            character.Pose(new CharacterPose { Grounded = true });
            character.transform.localPosition = bodyOffset + Vector3.up * (0.12f * t);
            character.transform.localRotation = Quaternion.Euler(-90f * Mathf.SmoothStep(0f, 1f, DeadFor / 0.5f), 0f, 0f);
            View.GetComponentsInChildren(true, heldRenderers);
            foreach (var r in heldRenderers) r.forceRenderingOff = true;

            var lying = transform.position + Vector3.up * 0.3f - transform.forward * 0.8f;
            var eye = transform.position + Vector3.up * 1.6f;
            var wanted = lying + Vector3.up * 2.4f + transform.forward * 1.9f + transform.right * 0.8f;
            var away = wanted - lying;
            if (RaycastPastSelf(lying, away.normalized, out var hit, away.magnitude)) wanted = lying + away.normalized * Mathf.Max(0.4f, hit.distance - 0.3f);
            if (deathView == Vector3.zero) deathView = eye;
            deathView = Vector3.Lerp(deathView, wanted, 1f - Mathf.Exp(-5f * Time.deltaTime));
            View.transform.SetPositionAndRotation(deathView, Quaternion.LookRotation(lying - deathView));
        }

        void EndDeath()
        {
            deathTime = -1f;
            lastSource = null;
            character.transform.SetLocalPositionAndRotation(bodyOffset, Quaternion.identity);
            character.SetFirstPerson(true);
            View.GetComponentsInChildren(true, heldRenderers);
            foreach (var r in heldRenderers) r.forceRenderingOff = false;
            CameraRig.Snap();
        }

        void Respawn()
        {
            if (deathTime >= 0f) EndDeath();
            Health.ResetHealth();
            Weapons.RefillAll();
            var spawn = KaosGame.Instance.RandomSpawn();
            Teleport(spawn.position, spawn.rotation);
        }

        void FindTarget()
        {
            var view = View.transform;
            Target = RaycastPastSelf(view.position, view.forward, out var hit, interactRange, QueryTriggerInteraction.UseGlobal)
                ? hit.collider.GetComponentInParent<IInteractable>()
                : null;
        }
    }
}
