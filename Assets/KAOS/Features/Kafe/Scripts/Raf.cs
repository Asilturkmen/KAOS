using UnityEngine;

namespace Kaos.Kafe
{
    /// <summary>Tükenmeyen eşya kaynağı: fincan tepsisi, cezveler, pasta vitrini. Aynı eşya geri konabilir.</summary>
    public class Raf : MonoBehaviour, IInteractable
    {
        [SerializeField] EsyaTuru tur;
        [SerializeField] string ad = "Fincan";

        public string Prompt => Kafe.ElBos ? $"{ad} al" : Kafe.Eldeki is { } e && e.Tur == tur && (!e.Yiyecek || e.Seviye >= 1f) ? "Geri koy" : null;

        public void Interact(KaosPlayer player)
        {
            if (Kafe.ElBos) Kafe.Instance.Ver(new Esya(tur));
            else if (Prompt != null) Kafe.Instance.Al();
        }
    }
}
