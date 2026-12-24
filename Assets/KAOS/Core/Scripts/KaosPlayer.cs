using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos
{
    /// <summary>Ortak yürüyen oyuncu. WASD, Shift koş, Space zıpla, E kullan, Esc fareyi bırak.</summary>
    [RequireComponent(typeof(CharacterController), typeof(Health))]
    public class KaosPlayer : MonoBehaviour
    {
        [SerializeField] Camera view;
        [SerializeField] float walkSpeed = 6f;
        [SerializeField] float runSpeed = 11f;
        [SerializeField] float jumpHeight = 1.6f;
        [SerializeField] float gravity = -22f;
        [SerializeField] float lookSensitivity = 0.12f;
        [SerializeField] float interactRange = 3.5f;

        CharacterController body;
        IInteractable target;
        float pitch;
        float verticalSpeed;
        bool controlEnabled = true;

        public static KaosPlayer Local { get; private set; }
        public Camera View => view;
        public Health Health { get; private set; }

        /// <summary>Araca binince false, inince true yap. Kapalıyken yürüme, çarpışma ve kamera durur.</summary>
        public bool ControlEnabled
        {
            get => controlEnabled;
            set
            {
                controlEnabled = value;
                body.enabled = value;
                view.gameObject.SetActive(value);
                verticalSpeed = 0f;
                target = null;
            }
        }

        void Awake()
        {
            Local = this;
            body = GetComponent<CharacterController>();
            Health = GetComponent<Health>();
            Health.Died += Respawn;
        }

        void Start() => Cursor.lockState = CursorLockMode.Locked;

        void Update()
        {
            var keyboard = Keyboard.current;
            var mouse = Mouse.current;
            if (keyboard == null || mouse == null) return;

            if (keyboard.escapeKey.wasPressedThisFrame) Cursor.lockState = CursorLockMode.None;
            else if (mouse.leftButton.wasPressedThisFrame) Cursor.lockState = CursorLockMode.Locked;

            if (!controlEnabled) return;

            if (Cursor.lockState == CursorLockMode.Locked) Look(mouse.delta.ReadValue());
            Move(keyboard);
            if (transform.position.y < -40f) Respawn();
            FindTarget();
            if (target != null && keyboard.eKey.wasPressedThisFrame) target.Interact(this);
        }

        public void Teleport(Vector3 position, Quaternion rotation)
        {
            var wasEnabled = body.enabled;
            body.enabled = false;
            transform.SetPositionAndRotation(position, rotation);
            body.enabled = wasEnabled;
            verticalSpeed = 0f;
        }

        void Respawn()
        {
            Health.ResetHealth();
            var spawn = KaosGame.Instance.RandomSpawn();
            Teleport(spawn.position, spawn.rotation);
        }

        void Look(Vector2 delta)
        {
            delta *= lookSensitivity;
            transform.Rotate(0f, delta.x, 0f);
            pitch = Mathf.Clamp(pitch - delta.y, -88f, 88f);
            view.transform.localRotation = Quaternion.Euler(pitch, 0f, 0f);
        }

        void Move(Keyboard k)
        {
            var x = (k.dKey.isPressed ? 1f : 0f) - (k.aKey.isPressed ? 1f : 0f);
            var z = (k.wKey.isPressed ? 1f : 0f) - (k.sKey.isPressed ? 1f : 0f);
            var direction = transform.TransformDirection(Vector3.ClampMagnitude(new Vector3(x, 0f, z), 1f));

            if (body.isGrounded)
                verticalSpeed = k.spaceKey.wasPressedThisFrame ? Mathf.Sqrt(-2f * gravity * jumpHeight) : -2f;
            verticalSpeed += gravity * Time.deltaTime;

            var speed = k.leftShiftKey.isPressed ? runSpeed : walkSpeed;
            body.Move((direction * speed + Vector3.up * verticalSpeed) * Time.deltaTime);
        }

        void FindTarget()
        {
            target = Physics.Raycast(view.transform.position, view.transform.forward, out var hit, interactRange)
                ? hit.collider.GetComponentInParent<IInteractable>()
                : null;
        }

        void OnGUI()
        {
            if (!controlEnabled) return;
            var center = new Vector2(Screen.width, Screen.height) / 2f;
            GUI.DrawTexture(new Rect(center.x - 2f, center.y - 2f, 4f, 4f), Texture2D.whiteTexture);
            if (target != null) GUI.Label(new Rect(center.x + 14f, center.y - 10f, 400f, 24f), $"[E] {target.Prompt}");
        }
    }
}
