using UnityEngine;

namespace Kaos.Kafe
{
    public class Radyo : MonoBehaviour, IInteractable
    {
        [SerializeField] AudioSource muzik;

        public string Prompt => muzik.isPlaying ? "Müziği kapat" : "Müziği aç";

        public void Interact(KaosPlayer player)
        {
            Kafe.Instance.Cal(Kafe.Instance.tik);
            if (muzik.isPlaying) muzik.Pause();
            else muzik.Play();
        }
    }
}
