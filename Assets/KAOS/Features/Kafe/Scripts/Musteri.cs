using UnityEngine;

namespace Kaos.Kafe
{
    /// <summary>Koltukta oturan müşteri: sipariş verir, doğru kahve gelince bahşiş bırakır, içince yenisini ister.</summary>
    public class Musteri : MonoBehaviour, IInteractable
    {
        [SerializeField] KaosCharacter karakter;
        [SerializeField] AnimationClip konusma;
        [Tooltip("Gelen kahvenin duracağı masa noktası.")]
        [SerializeField] Yer masa;
        [SerializeField] Koltuk koltuk;
        [SerializeField] Color montRengi = Color.white;
        [SerializeField] Renderer[] montlar;

        static readonly Icecek[] Icecekler = { Icecek.Espresso, Icecek.Latte, Icecek.Latte, Icecek.Cappuccino, Icecek.TurkKahvesi, Icecek.TurkKahvesi, Icecek.Americano };

        Icecek istek;
        int istekSeker;
        bool kruvasanIster;
        bool bekliyor;
        float sonraki;
        string soz;
        float sozBiter;

        void Start()
        {
            transform.SetPositionAndRotation(koltuk.Oturus.position, koltuk.Oturus.rotation);
            koltuk.Dolu = true;
            karakter = Insanlar.Insanlar.Degistir(karakter, Insanlar.Insanlar.Siradaki());
            karakter.Act(koltuk.Klip);
            foreach (var mont in montlar)
                for (var i = 0; i < mont.sharedMaterials.Length; i++)
                {
                    if (mont.sharedMaterials[i].name != "Mont") continue;
                    var blok = new MaterialPropertyBlock();
                    blok.SetColor("_BaseColor", montRengi);
                    mont.SetPropertyBlock(blok, i);
                }
            sonraki = Time.time + Random.Range(2f, 10f);
        }

        string Siparis => kruvasanIster ? "Kruvasan" : Esya.IcecekAdi(istek, istekSeker);

        public string Prompt => !bekliyor ? null : Kafe.Eldeki is { } e && (e.Kap && e.Seviye > 0f || e.Yiyecek) ? $"Ver: {e.Ad}" : $"Siparişi: {Siparis}";

        void Update()
        {
            if (!bekliyor && Time.time > sonraki) SiparisVer();
            if (bekliyor && Time.time > sozBiter) soz = $"{Siparis} alabilir miyim?";
            else if (!bekliyor && Time.time > sozBiter) soz = null;
            if (soz != null) Kafe.Instance.BalonGoster(karakter.Head.position + Vector3.up * 0.42f, soz);
        }

        void SiparisVer()
        {
            bekliyor = true;
            kruvasanIster = Random.value < 0.15f;
            istek = Icecekler[Random.Range(0, Icecekler.Length)];
            istekSeker = istek == Icecek.TurkKahvesi && !kruvasanIster ? Random.Range(0, 3) : 0;
            if (masa.Esya != null) masa.Cikar();
            karakter.Act(konusma);
        }

        public void Interact(KaosPlayer player)
        {
            if (!bekliyor) return;
            var elde = Kafe.Eldeki;
            if (elde == null || !(elde.Kap && elde.Seviye > 0f || elde.Yiyecek)) return;

            var dogru = kruvasanIster ? elde.Tur == EsyaTuru.Kruvasan : elde.Kap && Ayni(elde.Icerik, istek);
            if (!dogru)
            {
                Soyle($"Bu {elde.Ad.ToLower()}, ben {Siparis.ToLower()} istemiştim.", 4f);
                return;
            }
            if (masa.Esya != null)
            {
                Soyle("Masada yer yok ki!", 3f);
                return;
            }

            var bahsis = 5;
            var yorum = "Eline sağlık!";
            if (istek == Icecek.TurkKahvesi && !kruvasanIster)
            {
                if (elde.Seker != istekSeker) (bahsis, yorum) = (2, "Şekeri tutmamış ama olsun, eline sağlık.");
                else if (elde.Kopuk > 0.75f) (bahsis, yorum) = (15, "Şu köpüğe bak! Kız istemeye mi geldik?");
                else if (elde.Kopuk < 0.2f) (bahsis, yorum) = (3, "Köpüğü yok ama içeriz artık.");
            }
            else if (elde.Yuzey != null)
            {
                if (elde.Puan >= 75) (bahsis, yorum) = (20, "Üstündeki sanat eseri mi? İçmeye kıyamam!");
                else if (elde.Puan >= 45) (bahsis, yorum) = (12, "Çok güzel çizmişsin!");
                else (bahsis, yorum) = (6, "Bu desen... bulut mu? Neyse, güzel kokuyor.");
            }
            masa.Koy(Kafe.Instance.Al());
            Kafe.Instance.BahsisVer(bahsis);
            Soyle($"{yorum} (+{bahsis} bahşiş)", 6f);
            bekliyor = false;
            sonraki = Time.time + Random.Range(35f, 60f);
            karakter.Act(koltuk.Klip);
        }

        static bool Ayni(Icecek gelen, Icecek istenen) => gelen == istenen || gelen == Icecek.DubleEspresso && istenen == Icecek.Espresso;

        void Soyle(string yazi, float sure)
        {
            soz = yazi;
            sozBiter = Time.time + sure;
        }
    }
}
