using UnityEngine;

namespace Kaos.Kafe
{
    public enum MalzemeTuru { Sut, SicakSu, Su, Kahve, Seker, Evye }

    /// <summary>Eldeki eşyaya bir şey ekleyen yer: süt şişesi, su, kahve ve şeker kavanozu. Evye ise boşaltır.</summary>
    public class Malzeme : MonoBehaviour, IInteractable
    {
        [SerializeField] MalzemeTuru tur;
        [SerializeField] AudioClip ses;

        public string Prompt => Dene(false);

        public void Interact(KaosPlayer player)
        {
            if (Dene(true) != null && Kafe.Eldeki != null) Kafe.Instance.Cal(ses, 0.6f);
        }

        string Dene(bool yap)
        {
            var e = Kafe.Eldeki;
            if (e == null) return Kafe.ElBos ? BosEl() : null;
            switch (tur)
            {
                case MalzemeTuru.Sut when e.Tur == EsyaTuru.Surahi && e.Sut <= 0f:
                    if (yap) (e.Sut, e.Derece, e.Kopuk) = (1f, 5f, 0f);
                    return "Sürahiye süt koy";
                case MalzemeTuru.SicakSu when e.Tur == EsyaTuru.Fincan && !e.Su && e.Sut <= 0f && !e.Icildi:
                    if (yap)
                    {
                        e.Su = true;
                        e.Seviye = 0.85f;
                    }
                    return e.Shot > 0 ? "Sıcak su ekle (americano)" : "Sıcak su koy";
                case MalzemeTuru.Su when e.Tur == EsyaTuru.Cezve && !e.Su:
                    if (yap) e.Su = true;
                    return "Cezveye su koy";
                case MalzemeTuru.Kahve when e.Tur == EsyaTuru.Cezve && !e.Kahve:
                    if (yap) e.Kahve = true;
                    return "Cezveye kahve koy";
                case MalzemeTuru.Seker when e.Tur == EsyaTuru.Cezve && e.Seker < 3 && e.Kabarma <= 0f:
                    if (yap) e.Seker++;
                    return $"Şeker at ({Esya.SekerAdi(yap ? e.Seker : e.Seker + 1).ToLower()} olur)";
                case MalzemeTuru.Evye when !e.Temiz:
                    if (yap)
                    {
                        Kafe.Instance.Al();
                        if (!e.Yiyecek) Kafe.Instance.Ver(new Esya(e.Tur));
                    }
                    return e.Yiyecek ? "Çöpe at" : "Boşalt ve yıka";
                default:
                    return null;
            }
        }

        string BosEl() => tur switch
        {
            MalzemeTuru.Sut => "Süt (önce sürahiyi al)",
            MalzemeTuru.SicakSu => "Sıcak su (önce fincan al)",
            MalzemeTuru.Su => "Su (önce cezve al)",
            MalzemeTuru.Kahve => "Türk kahvesi (önce cezve al)",
            MalzemeTuru.Seker => "Şeker (önce cezve al)",
            _ => null,
        };
    }
}
