using UnityEngine;

namespace Kaos.Kafe
{
    /// <summary>Kızgın kumda cezve yeri. Köpük kabarır, taşmadan alınmalıdır.</summary>
    public class KumOcagi : Yer
    {
        const float Isinma = 5f;
        const float Kabarma = 5f;
        const float Bekleme = 2.6f;

        [SerializeField] AudioSource ses;
        [SerializeField] ParticleSystem buhar;

        float sure;

        bool Pisiyor => Esya is { Su: true, Kahve: true };

        protected override void Konunca()
        {
            sure = Esya.Kabarma > 0f ? Isinma + Esya.Kabarma * Kabarma : 0f;
            // Cezve kuma biraz gömülür
            Gorunum.transform.localPosition = Vector3.down * 0.006f;
            if (!Pisiyor) Kafe.Instance.Mesaj(Esya.Su ? "Cezvede kahve yok." : "Cezve boş, önce su ve kahve koy.");
        }

        protected override void Alininca(Esya esya)
        {
            ses.Stop();
            buhar.Stop();
        }

        string Durum() => sure < Isinma ? "ısınıyor" : Esya.Tasti ? "taştı!" : Esya.Kabarma < 0.55f ? "kabarıyor" : Esya.Kabarma < 0.8f ? "köpürüyor" : "köpürdü, hemen al!";

        void Update()
        {
            if (!Pisiyor) return;
            sure += Time.deltaTime;
            if (sure > Isinma * 0.5f && !ses.isPlaying) ses.Play();
            ses.volume = Mathf.Lerp(0.15f, 0.7f, Esya.Kabarma);
            if (!Esya.Tasti)
            {
                Esya.Kabarma = Mathf.Clamp01((sure - Isinma) / Kabarma);
                Esya.Derece = Mathf.Lerp(20f, 96f, sure / (Isinma + Kabarma));
                if (sure > Isinma + Kabarma + Bekleme)
                {
                    Esya.Tasti = true;
                    Esya.Kabarma = 0.6f;
                    buhar.Play();
                    Kafe.Instance.Mesaj("Kahve taştı! Yine de içilir.");
                }
            }
            Kafe.Instance.BalonGoster(transform.position + Vector3.up * 0.24f, Durum(), 5f);
        }
    }
}
