using UnityEngine;

namespace Kaos.Kafe
{
    /// <summary>Üstüne eşya konan yer: tezgâh, masa, makinenin altı. Türeyenler ne kabul ettiğini ve konunca ne olduğunu söyler.</summary>
    public class Yer : MonoBehaviour, IInteractable
    {
        [Tooltip("Boş bırakılırsa her eşya konabilir.")]
        [SerializeField] protected EsyaTuru[] kabul = new EsyaTuru[0];
        [SerializeField] bool tabakli = true;
        [SerializeField] protected string bosYazi = "";
        [SerializeField] protected string koyYazi = "Bırak";
        [SerializeField] bool doluBaslar;
        [SerializeField] EsyaTuru baslangic;

        EsyaGorunumu gorunum;

        public Esya Esya { get; private set; }
        public EsyaGorunumu Gorunum => gorunum;
        /// <summary>Çalışırken dokunulamaz.</summary>
        public virtual bool Kilitli => false;

        void Start()
        {
            if (doluBaslar) Koy(new Esya(baslangic));
        }

        public virtual string Prompt
        {
            get
            {
                if (Kilitli) return null;
                var elde = Kafe.Eldeki;
                if (Esya == null) return elde == null ? (Kafe.ElBos ? bosYazi : null) : Uyar(elde) ? koyYazi : null;
                if (elde == null) return Kafe.ElBos ? $"Al: {Esya.Ad}" : null;
                return Birlestir(elde, false);
            }
        }

        public virtual void Interact(KaosPlayer player)
        {
            if (Kilitli) return;
            var elde = Kafe.Eldeki;
            if (Esya == null)
            {
                if (elde != null && Uyar(elde)) Koy(Kafe.Instance.Al());
            }
            else if (elde == null)
            {
                if (!Kafe.ElBos) return;
                Kafe.Instance.Ver(Cikar());
            }
            else Birlestir(elde, true);
        }

        protected virtual bool Uyar(Esya esya) => kabul.Length == 0 || System.Array.IndexOf(kabul, esya.Tur) >= 0;

        public void Koy(Esya esya)
        {
            Esya = esya;
            gorunum = Kafe.Instance.Goster(esya, transform, tabakli);
            Konunca();
        }

        public Esya Cikar()
        {
            var esya = Esya;
            Esya = null;
            if (gorunum != null) Destroy(gorunum.gameObject);
            Alininca(esya);
            return esya;
        }

        protected virtual void Konunca() { }
        protected virtual void Alininca(Esya esya) { }

        /// <summary>Eldekini buradakinin içine döker. yap kapalıysa yalnızca ne yapılacağını söyler.</summary>
        string Birlestir(Esya elde, bool yap)
        {
            if (elde.Tur == EsyaTuru.Surahi && Esya.Tur == EsyaTuru.Fincan && elde.Sut > 0f)
            {
                if (Esya.Sut > 0f || Esya.Icildi) return null;
                if (!elde.SutHazir) return elde.Derece < 50f ? "Süt daha soğuk, önce buharla" : "Süt yandı, bu olmaz";
                if (Esya.Su) return "Bu fincanda su var";
                if (yap) Kafe.Instance.LatteArt.Basla(this, elde);
                return Esya.Shot > 0 ? "Süt dök ve çiz" : "Süt dök (kahvesiz)";
            }
            if (elde.Tur == EsyaTuru.Cezve && Esya.Tur == EsyaTuru.TurkFincan && Esya.BosKap)
            {
                if (!elde.CezveHazir) return elde.Kahve && elde.Su ? "Kahve daha pişmedi, kuma göm" : null;
                if (yap) KahveDok(elde);
                return "Türk kahvesini dök";
            }
            return null;
        }

        void KahveDok(Esya cezve)
        {
            Esya.TurkKahvesi = true;
            Esya.Seker = cezve.Seker;
            Esya.Kopuk = cezve.Tasti ? 0.1f : Mathf.InverseLerp(0.5f, 0.9f, cezve.Kabarma);
            Esya.Seviye = cezve.Tasti ? 0.7f : 0.95f;
            Kafe.Instance.Cal(Kafe.Instance.dokme, 0.5f);
            Kafe.Instance.Al();
            Kafe.Instance.Ver(new Esya(EsyaTuru.Cezve));
            Kafe.Instance.Mesaj(Esya.Kopuk > 0.75f ? $"{Esya.Ad}, bol köpüklü! Ellerine sağlık." : Esya.Kopuk > 0.3f ? $"{Esya.Ad} hazır." : $"{Esya.Ad} hazır ama köpüğü kaçmış.");
        }
    }
}
