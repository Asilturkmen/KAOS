using Kaos.Minimap;
using UnityEngine;

namespace Kaos.SalamisYolu
{
    /// <summary>
    /// Salamis Yolu'nun doğu yakası: Crown Hotel'den çembere, çemberden Okka'ya. Modeller ve yerleşim ArtSource/salamis ile üretilir,
    /// prefab'ı KAOS > Salamis Yolu'nu Kur kurar. Burada yalnızca bilinen mekânlar haritaya işlenir.
    /// </summary>
    public class SalamisYolu : MonoBehaviour
    {
        [System.Serializable] public struct Mekan { public string ad; public Vector3 yer; public Simge simge; }

        [SerializeField] Mekan[] mekanlar;

        void Start()
        {
            foreach (var m in mekanlar) Minimap.Minimap.Ekle(m.yer, m.simge, m.ad);
        }
    }
}
