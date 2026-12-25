using Kaos.Araclar;
using UnityEngine;

namespace Kaos.E93
{
    /// <summary>E93'ün kaputu ya da bagajı. Üstündeki görünmez kutuya bakıp E'ye basınca menteşesinden açılır, kapanır.</summary>
    public class E93Kapak : MonoBehaviour, IInteractable
    {
        [SerializeField] string isim;
        [SerializeField] Transform kapak;
        [SerializeField, Tooltip("Tam açıkken x ekseninde kaç derece döner.")] float aciklik;
        [SerializeField] AudioClip ac, kapa;

        E93Araba araba;
        float aci, hiz;

        public bool Acik { get; private set; }
        /// <summary>Tam kapalı değil: içi görünür.</summary>
        public bool Aralik => Acik || aci > 0f;
        public string Prompt => araba.KapakOynar ? isim + (Acik ? " - kapat" : " - aç") : null;

        void Awake() => araba = GetComponentInParent<E93Araba>();

        public void Interact(KaosPlayer player)
        {
            if (!araba.KapakOynar) return;
            Ayarla(!Acik);
            araba.Bildir();
        }

        public void Ayarla(bool acik)
        {
            if (acik == Acik) return;
            Acik = acik;
            hiz = 0f;
            enabled = true;
            if (acik) AracDunya.Instance.Ses.Cal(ac, transform.position);
        }

        /// <summary>hemen: hasar aldı, kapak sisteme bırakılır.</summary>
        public void Kapat(bool hemen)
        {
            Ayarla(false);
            if (!hemen) return;
            aci = 0f;
            enabled = false;
        }

        void Update()
        {
            // Açılırken amortisör yumuşakça iter, kapanırken ağırlığıyla düşer
            var hedef = Acik ? 1f : 0f;
            hiz = Mathf.MoveTowards(hiz, Acik ? Mathf.Lerp(2.4f, 0.35f, aci) : 3.6f, (Acik ? 6f : 4.5f) * Time.deltaTime);
            aci = Mathf.MoveTowards(aci, hedef, hiz * Time.deltaTime);
            kapak.localRotation = Quaternion.Euler(aciklik * aci, 0f, 0f);
            if (aci != hedef) return;
            if (!Acik) AracDunya.Instance.Ses.Cal(kapa, transform.position);
            enabled = false;
        }
    }
}
