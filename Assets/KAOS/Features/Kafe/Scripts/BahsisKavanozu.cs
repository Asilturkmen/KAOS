using UnityEngine;

namespace Kaos.Kafe
{
    public class BahsisKavanozu : MonoBehaviour, IInteractable
    {
        public string Prompt => $"Bahşiş: {Kafe.Instance.Bahsis} lira";

        public void Interact(KaosPlayer player) => Kafe.Instance.Mesaj(Kafe.Instance.Bahsis > 0 ? "Bahşişler güvende. Şimdilik." : "Kavanoz boş. Müşterilere kahve götür.");
    }
}
