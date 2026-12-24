using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos
{
    /// <summary>Oyuncunun silahları. Silah vermek: KaosPlayer.Local.Weapons.Add(silahPrefab)</summary>
    public class PlayerWeapons : MonoBehaviour
    {
        [SerializeField] Transform holder;
        [SerializeField] Weapon[] startingWeapons;

        readonly List<Weapon> weapons = new();
        KaosPlayer player;

        /// <summary>Silah birine hasar verdi. Parametre: öldü mü?</summary>
        public event Action<bool> HitConfirmed;

        public Weapon Current { get; private set; }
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
            return weapons[index];
        }

        public void Equip(int index)
        {
            if (index < 0 || index >= weapons.Count || weapons[index] == Current) return;
            if (Current != null) Current.Unequip();
            Current = weapons[index];
            Current.Equip();
            player.Character.Hold(Current.BodyModel);
        }

        public void RefillAll()
        {
            foreach (var weapon in weapons) weapon.Refill();
        }

        /// <summary>Kendi silahını yazan, isabet işaretinin çıkması için bunu çağırır.</summary>
        public void ReportHit(bool killed) => HitConfirmed?.Invoke(killed);

        public void Tick(Keyboard keyboard, Mouse mouse, bool canUse, bool reloadPressed)
        {
            if (canUse) Switch(keyboard, mouse);
            if (Current == null) return;
            Current.Tick(
                canUse && mouse.leftButton.wasPressedThisFrame,
                canUse && mouse.leftButton.isPressed,
                canUse && mouse.rightButton.isPressed,
                canUse && reloadPressed);
        }

        void Switch(Keyboard keyboard, Mouse mouse)
        {
            for (var i = 0; i < Mathf.Min(9, weapons.Count); i++)
                if (keyboard[Key.Digit1 + i].wasPressedThisFrame) Equip(i);

            var scroll = mouse.scroll.ReadValue().y;
            if (weapons.Count < 2 || Mathf.Approximately(scroll, 0f)) return;
            var step = scroll > 0f ? -1 : 1;
            Equip((weapons.IndexOf(Current) + step + weapons.Count) % weapons.Count);
        }
    }
}
