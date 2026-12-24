using UnityEngine;

namespace Kaos
{
    /// <summary>Yerdeki silah. Collider'lı bir objeye ekle, silah prefab'ını ver, E ile alınır.</summary>
    public class WeaponPickup : MonoBehaviour, IInteractable
    {
        [SerializeField] Weapon weapon;

        public string Prompt => $"{weapon.DisplayName} al";

        public void Interact(KaosPlayer player)
        {
            player.Weapons.Add(weapon);
            Destroy(gameObject);
        }
    }
}
