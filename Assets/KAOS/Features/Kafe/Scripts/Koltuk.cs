using UnityEngine;

namespace Kaos.Kafe
{
    /// <summary>Oturulan yer. Müşteri de aynı koltukları kullanır.</summary>
    public class Koltuk : MonoBehaviour, IInteractable
    {
        [Tooltip("Oturan karakterin kök noktası ve baktığı yön.")]
        [SerializeField] Transform oturus;
        [SerializeField] AnimationClip klip;

        public bool Dolu { get; set; }
        public Transform Oturus => oturus;
        public AnimationClip Klip => klip;

        public string Prompt => Dolu || KaosPlayer.Local.IsSeated ? null : "Otur";

        public void Interact(KaosPlayer player)
        {
            if (Prompt != null) player.Sit(oturus, klip);
        }
    }
}
