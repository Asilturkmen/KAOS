using UnityEngine;

namespace Kaos.BinaIci
{
    /// <summary>Çağırma (-1) ya da kat düğmesi.</summary>
    public class AsansorDugmesi : MonoBehaviour, IInteractable
    {
        [SerializeField] Asansor asansor;
        [SerializeField] int kat = -1;

        public string Prompt => asansor.Yazi(kat);
        public void Interact(KaosPlayer player) => asansor.Bas(kat);
    }
}
