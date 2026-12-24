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

        /// <summary>Araca binince false, inince true yap. Kapalıyken hareket, çarpışma, silah, gövde ve kamera durur.</summary>
        public bool ControlEnabled
        {
            get => controlEnabled;
            set
            {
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
            Motor.Tick(MenuOpen ? new MoveInput { SpeedMultiplier = 1f } : ReadMove(keyboard));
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

            FindTarget();
            if (Target != null && !MenuOpen && keyboard[interactKey].wasPressedThisFrame) Target.Interact(this);
        }

        public void Teleport(Vector3 position, Quaternion rotation)
        {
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
            Target = Physics.Raycast(view.position, view.forward, out var hit, interactRange)
                ? hit.collider.GetComponentInParent<IInteractable>()
                : null;
        }
    }
}
