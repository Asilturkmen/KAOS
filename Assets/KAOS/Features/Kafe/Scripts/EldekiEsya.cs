using UnityEngine;

namespace Kaos.Kafe
{
    /// <summary>Eşyanın birinci şahıs elde duran hali: içme, yeme ve fal.</summary>
    public class EldekiEsya : HandItem
    {
        const float YudumSuresi = 1.1f;

        [SerializeField] EsyaGorunumu gorunum;
        [Tooltip("İçerken ağza gelen yer ve dönüş.")]
        [SerializeField] Vector3 agizPosition = new(0.02f, -0.10f, 0.25f);
        [SerializeField] Vector3 agizRotation = new(-38f, 0f, 0f);

        float yudum = 1f;
        bool yutuldu = true;
        bool kapandi;

        public Esya Esya { get; private set; }
        public EsyaTuru Tur => gorunum.Tur;
        public override string Hint => Esya == null || kapandi ? null : $"{Esya.Ad}   ·   {Esya.Ipucu}";

        public void Kur(Esya esya)
        {
            Esya = esya;
            gorunum.Kur(esya);
        }

        public override void Tick(HandInput input)
        {
            var dt = Time.deltaTime;
            if (input.FirePressed && yudum >= 1f) Kullan();
            if (yudum < 1f)
            {
                yudum = Mathf.Min(1f, yudum + dt / YudumSuresi);
                if (!yutuldu && yudum > 0.5f) Yut();
            }

            var agizda = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(1f - Mathf.Abs(yudum * 2f - 1f) * 1.35f + 0.35f)) * (yudum < 1f ? 1f : 0f);
            var egim = Esya is { Yiyecek: true } ? new Vector3(-12f, 0f, 0f) : agizRotation;
            PoseInHand(Vector3.Lerp(hipPosition, agizPosition, agizda), egim * agizda, 1f - agizda * 0.7f, dt);
        }

        void Kullan()
        {
            if (Esya == null || kapandi) return;
            if (Esya.Seviye > 0f && (Esya.Kap || Esya.Yiyecek))
            {
                yudum = 0f;
                yutuldu = false;
            }
            else if (Esya.Icildi && Esya.TurkKahvesi)
            {
                kapandi = true;
                // Yalnızca fincan ters döner, el yerinde kalır
                gorunum.transform.localPosition = -gorunum.transform.localPosition;
                gorunum.transform.localRotation = Quaternion.Euler(180f, 0f, 0f);
                Kafe.Instance.FalBak();
            }
        }

        void Yut()
        {
            yutuldu = true;
            Kafe.Instance.Cal(Esya.Yiyecek ? Kafe.Instance.isir : Kafe.Instance.yudum);
            var kucuk = Esya.Tur == EsyaTuru.TurkFincan || Esya.Icerik == Icecek.Espresso;
            Esya.Seviye -= Esya.Yiyecek ? (Esya.Tur == EsyaTuru.Kek ? 0.334f : 0.2f) : kucuk ? 0.34f : 0.25f;
            if (Esya.Seviye > 0.04f) return;

            Esya.Seviye = 0f;
            Esya.Icildi = true;
            Owner.Health.ResetHealth();
            if (Esya.Yiyecek)
            {
                Kafe.Instance.Mesaj("Afiyet olsun! Canın doldu.");
                Owner.Weapons.Release();
            }
            else
            {
                Kafe.Instance.Mesaj(Esya.TurkKahvesi ? "Kahven bitti, canın doldu. Bir de falına bak." : "Oh be! Canın doldu.");
            }
        }
    }
}
