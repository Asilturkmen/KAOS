using UnityEngine;

namespace Kaos.Kafe
{
    /// <summary>Espresso makinesinin bir grubu: üstte kol, altta fincan, önde düğme.</summary>
    public class EspressoGrubu : MonoBehaviour, IInteractable
    {
        const float Sure = 4.5f;

        [SerializeField] GrupYeri kol;
        [SerializeField] GrupYeri tepsi;
        [SerializeField] AudioSource ses;
        [Tooltip("Kolun iki ağzından akan kahve, birim boyda.")]
        [SerializeField] Transform akis;

        float gecen = -1f;
        float baslangic;

        public bool Calisiyor => gecen >= 0f;
        public GrupYeri Tepsi => tepsi;
        public bool KahveHazir => tepsi.Esya is { Shot: > 0 } && kol.Esya is not { Toz: true };

        void Start()
        {
            kol.Grup = tepsi.Grup = this;
            akis.gameObject.SetActive(false);
        }

        public string Prompt
        {
            get
            {
                if (Calisiyor) return null;
                if (kol.Esya == null) return "Önce kolu tak";
                if (!kol.Esya.Toz) return "Kolda taze kahve yok, değirmende doldur";
                if (tepsi.Esya == null) return "Önce altına fincan koy";
                return Engel(tepsi.Esya) ?? (tepsi.Esya.Shot > 0 ? "Bir shot daha çek" : "Espresso çek");
            }
        }

        static string Engel(Esya fincan) => fincan.Icildi ? "Fincan kirli, yıka" : fincan.Sut > 0f || fincan.Shot > 1 ? "Bu fincan dolu" : null;

        public void Interact(KaosPlayer player)
        {
            if (Calisiyor || kol.Esya is not { Toz: true } || tepsi.Esya == null || Engel(tepsi.Esya) != null) return;
            Kafe.Instance.Cal(Kafe.Instance.tik);
            gecen = 0f;
            baslangic = tepsi.Esya.Seviye;
            ses.Play();
        }

        void Update()
        {
            if (!Calisiyor) return;
            gecen += Time.deltaTime;
            var t = Mathf.InverseLerp(0.7f, Sure, gecen);
            if (t > 0f)
            {
                var fincan = tepsi.Esya;
                if (!akis.gameObject.activeSelf) fincan.Shot++;
                fincan.Seviye = Mathf.Lerp(baslangic, Mathf.Min(0.95f, baslangic + (fincan.Su ? 0.1f : 0.3f)), t);
                akis.gameObject.SetActive(true);
                var ust = kol.transform.position.y - 0.03f;
                var alt = tepsi.Gorunum.Sivi.position.y;
                akis.position = new Vector3(akis.position.x, alt, akis.position.z);
                var incelme = Mathf.Lerp(1f, 0.55f, t) * (1f + Mathf.Sin(Time.time * 31f) * 0.08f);
                akis.localScale = new Vector3(incelme, ust - alt, incelme);
            }
            if (gecen < Sure) return;
            gecen = -1f;
            ses.Stop();
            akis.gameObject.SetActive(false);
            kol.Esya.Toz = false;
            kol.Esya.Posa = true;
            Kafe.Instance.Mesaj(tepsi.Esya.Icerik == Icecek.Americano ? "Americano hazır." : tepsi.Esya.Shot > 1 ? "Duble espresso hazır." : "Espresso hazır. Sütü buharlayıp latte de yapabilirsin.");
        }
    }
}
