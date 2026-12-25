using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>Oyun masasındaki bir yer: E ile oturulur, hareket edince kalkılır.</summary>
    public class MasaKoltugu : MonoBehaviour, IInteractable
    {
        MasaYeri masa;
        int no;

        public void Kur(MasaYeri m, int i) => (masa, no) = (m, i);
        public string Prompt => masa != null ? masa.KoltukYazisi(no) : null;
        public void Interact(KaosPlayer player) => masa.OturmakIste(no);
    }
}
