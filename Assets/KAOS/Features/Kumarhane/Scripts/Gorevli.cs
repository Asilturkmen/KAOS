using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>Kumarhane çalışanı: krupiye, koruma, kasiyer, vestiyer. Yerinde durur, yaklaşana bir şey söyleyebilir.</summary>
    public class Gorevli : MonoBehaviour
    {
        public enum Is { Krupiye, Koruma }

        [SerializeField] Is gorev;
        [SerializeField] AnimationClip durus, isaret;

        KaosCharacter govde;
        string soz;
        float sozBiter, isaretBiter;

        void Start()
        {
            govde = Kumarhane.Ornek.Kisi(transform, durus, gorev == Is.Koruma ? Insanlar.Grup.Koruma : Insanlar.Grup.Krupiye);
            (gorev == Is.Koruma ? Kiyafet.Koruma : Kiyafet.Krupiye).Giydir(govde);
        }

        void Update()
        {
            if (isaretBiter > 0f && Time.time > isaretBiter)
            {
                isaretBiter = 0f;
                govde.Act(durus);
            }
        }

        /// <summary>Kart dağıtma, topu atma gibi kısa el hareketi.</summary>
        public void Isaret()
        {
            if (govde == null || !isActiveAndEnabled || isaretBiter > 0f) return;
            govde.Act(isaret);
            isaretBiter = Time.time + isaret.length * 0.9f;
        }

        public void Soyle(string s, float sure = 3f)
        {
            soz = s;
            sozBiter = Time.time + sure;
        }

        public void Ciz(Camera k)
        {
            if (govde != null && soz != null && Time.time < sozBiter && isActiveAndEnabled) Ekran.Balon(k, govde.Head.position + Vector3.up * 0.4f, soz, 9f);
        }
    }
}
