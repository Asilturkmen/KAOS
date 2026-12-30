using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos
{
    /// <summary>
    /// Oyuncunun elindekiler. Silah vermek: KaosPlayer.Local.Weapons.Add(silahPrefab).
    /// H silahları sırta kaldırır. Silah olmayan eşya taşımak: Carry(eşyaPrefab), bırakmak: Release().
    /// </summary>
    public class PlayerWeapons : MonoBehaviour
    {
        [SerializeField] Transform holder;
        [SerializeField] Weapon[] startingWeapons;
        [SerializeField] AudioClip holsterSound;

        readonly List<Weapon> weapons = new();
        KaosPlayer player;
        int lastIndex;
        bool drawAfterCarry;

        /// <summary>Silah birine hasar verdi. Parametre: öldü mü?</summary>
        public event Action<bool> HitConfirmed;

        /// <summary>Eldeki silah. Silahlar sırttayken veya başka eşya taşırken null.</summary>
        public Weapon Current { get; private set; }
        /// <summary>Taşınan eşya (fincan gibi), yoksa null.</summary>
        public HandItem Carried { get; private set; }
        /// <summary>Elde ne varsa: taşınan eşya veya silah, boşsa null.</summary>
        public HandItem InHand => Carried != null ? Carried : Current;
        public IReadOnlyList<Weapon> All => weapons;

        void Awake() => player = GetComponent<KaosPlayer>();

        void Start()
        {
            foreach (var weapon in startingWeapons) Add(weapon, false);
            if (Current == null && weapons.Count > 0) Equip(0);
        }

        /// <summary>Silahı ekler. Aynı isimde silah varsa onun yedek mermisini artırır.</summary>
        public Weapon Add(Weapon prefab, bool equip = true)
        {
            var index = weapons.FindIndex(w => w.DisplayName == prefab.DisplayName);
            if (index >= 0)
            {
                weapons[index].AddReserve(prefab.MagazineSize * 2);
            }
            else
            {
                var weapon = Instantiate(prefab, holder);
                weapon.Init(player);
                weapon.Unequip();
                weapons.Add(weapon);
                index = weapons.Count - 1;
            }
            if (equip) Equip(index);
            ShowOnBody();
            return weapons[index];
        }

        /// <summary>Silahı eline alır. Eşya taşırken çalışmaz, önce Release gerekir.</summary>
        public void Equip(int index)
        {
            if (Carried != null || index < 0 || index >= weapons.Count || weapons[index] == Current) return;
            if (Current != null) Current.Unequip();
            lastIndex = index;
            Current = weapons[index];
            Current.Equip();
            ShowOnBody();
        }

        /// <summary>Silahları sırta ve kalçaya kaldırır.</summary>
        public void Holster()
        {
            if (Current == null) return;
            Current.Unequip();
            Current = null;
            player.Sounds.Play(holsterSound, 0.5f, 0.05f);
            ShowOnBody();
        }

        /// <summary>Son kullanılan silahı geri çeker.</summary>
        public void Draw()
        {
            if (Current != null || Carried != null || weapons.Count == 0) return;
            player.Sounds.Play(holsterSound, 0.5f, 0.05f);
            Equip(lastIndex);
        }

        /// <summary>Eşyayı ele verir. Silah o sırada sırta gider, eşya bırakılınca geri gelir.</summary>
        public T Carry<T>(T prefab) where T : HandItem
        {
            var draw = Carried != null ? drawAfterCarry : Current != null;
            if (Carried != null) Destroy(Carried.gameObject);
            Holster();
            drawAfterCarry = draw;
            var item = Instantiate(prefab, holder);
            Carried = item;
            item.Init(player);
            item.Equip();
            ShowOnBody();
            return item;
        }

        /// <summary>Taşınan eşyayı elden siler. drawWeapon kapalıysa silah sırtta kalır.</summary>
        public void Release(bool drawWeapon = false)
        {
            if (Carried == null) return;
            Destroy(Carried.gameObject);
            Carried = null;
            ShowOnBody();
            if (drawWeapon && drawAfterCarry) Draw();
        }

        /// <summary>Gövde değişince eldeki ve sırttaki silahları yeni gövdeye verir.</summary>
        public void RefreshBody() => ShowOnBody();

        void ShowOnBody()
        {
            player.Character.Hold(InHand != null ? InHand.BodyModel : null);
            player.Character.Stow(weapons.Where(w => w != Current).Select(w => w.BodyModel));
        }

        public void RefillAll()
        {
            foreach (var weapon in weapons) weapon.Refill();
        }

        /// <summary>Kendi silahını yazan, isabet işaretinin çıkması için bunu çağırır.</summary>
        public void ReportHit(bool killed, bool head = false)
        {
            LastHitHead = head;
            HitConfirmed?.Invoke(killed);
        }

        /// <summary>Son isabet kafaya mıydı?</summary>
        public bool LastHitHead { get; private set; }

        public void Tick(Keyboard keyboard, Mouse mouse, bool canUse, bool reloadPressed, bool holsterPressed)
        {
            if (canUse && Carried == null)
            {
                Switch(keyboard, mouse);
                if (holsterPressed)
                {
                    if (Current != null) Holster();
                    else Draw();
                }
            }
            if (InHand == null) return;
            InHand.Tick(new HandInput
            {
                FirePressed = canUse && mouse.leftButton.wasPressedThisFrame,
                FireHeld = canUse && mouse.leftButton.isPressed,
                AimHeld = canUse && mouse.rightButton.isPressed,
                ReloadPressed = canUse && reloadPressed,
            });
        }

        void Switch(Keyboard keyboard, Mouse mouse)
        {
            for (var i = 0; i < Mathf.Min(9, weapons.Count); i++)
                if (keyboard[Key.Digit1 + i].wasPressedThisFrame) Equip(i);

            var scroll = mouse.scroll.ReadValue().y;
            if (weapons.Count == 0 || Mathf.Approximately(scroll, 0f)) return;
            var step = scroll > 0f ? -1 : 1;
            Equip(Current == null ? lastIndex : (lastIndex + step + weapons.Count) % weapons.Count);
        }
    }
}
