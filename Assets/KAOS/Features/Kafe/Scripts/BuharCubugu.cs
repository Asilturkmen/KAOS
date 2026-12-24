using UnityEngine;

namespace Kaos.Kafe
{
    /// <summary>Süt buharlama: sürahi konunca ısınmaya başlar. Erken almak latte, geç almak cappuccino, çok geç almak yanık süttür.</summary>
    public class BuharCubugu : Yer
    {
        [SerializeField] AudioSource ses;
        [SerializeField] ParticleSystem buhar;
        [SerializeField] float dereceSaniye = 7.5f;

        bool Isitiyor => Esya is { Sut: > 0f };

        public override string Prompt
        {
            get
            {
                if (Esya != null) return Kafe.ElBos ? Isitiyor ? $"Sürahiyi al ({Durum()})" : "Sürahiyi al" : null;
                var elde = Kafe.Eldeki;
                if (elde == null) return Kafe.ElBos ? "Buhar çubuğu (sütlü sürahi ile gel)" : null;
                if (elde.Tur != EsyaTuru.Surahi) return null;
                return elde.Sut <= 0f ? "Önce süt koy" : "Sütü buharla";
            }
        }

        protected override bool Uyar(Esya esya) => esya.Tur == EsyaTuru.Surahi && esya.Sut > 0f;

        protected override void Konunca()
        {
            ses.Play();
            buhar.Play();
        }

        protected override void Alininca(Esya esya)
        {
            ses.Stop();
            buhar.Stop();
        }

        string Durum() => Esya.Derece switch
        {
            < 50f => "ısınıyor",
            < 55f => "az kaldı",
            < 65f => "latte için tam şimdi!",
            < 76f => "cappuccino için tam şimdi!",
            < Esya.YanikDerece => "yanıyor!",
            _ => "yandı",
        };

        void Update()
        {
            if (!Isitiyor) return;
            Esya.Derece = Mathf.Min(98f, Esya.Derece + dereceSaniye * Time.deltaTime);
            Esya.Kopuk = Mathf.InverseLerp(48f, 76f, Esya.Derece);
            ses.pitch = Mathf.Lerp(1.15f, 0.8f, Esya.Derece / 90f);
            Kafe.Instance.BalonGoster(transform.position + Vector3.up * 0.32f, $"{Esya.Derece:F0}°  {Durum()}", 5f);
        }
    }
}
