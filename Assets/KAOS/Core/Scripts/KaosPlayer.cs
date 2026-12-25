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
        /// <summary>Şu an bakılan ve E ile kullanılabilecek obje, yoksa null.</summary>
        public IInteractable Target { get; private set; }

        public bool IsSeated => seat != null;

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
            Health.Died += Respawn;
            bodyOffset = character.transform.localPosition;
            character.SetFirstPerson(true);
        }

        void Start() => SetMenu(false);

        public void SetMenu(bool open)
        {
            MenuOpen = open;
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
            if (keyboard.escapeKey.wasPressedThisFrame) SetMenu(!MenuOpen);
            else if (!MenuOpen && !locked && mouse.leftButton.wasPressedThisFrame) SetMenu(false);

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

        void Respawn()
        {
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
