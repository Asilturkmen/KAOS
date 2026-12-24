using UnityEngine;

namespace Kaos.BinaIci
{
    /// <summary>Koltuk, sandalye ya da yatak kenarı: E ile oturulur.</summary>
    public class Otur : MonoBehaviour, IInteractable
    {
        [SerializeField] AnimationClip klip;

        public string Prompt => KaosPlayer.Local && KaosPlayer.Local.IsSeated ? null : "Otur";

        public void Interact(KaosPlayer player)
        {
            if (!player.IsSeated) player.Sit(transform, klip);
        }
    }
}
