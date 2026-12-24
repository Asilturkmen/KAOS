using UnityEngine;

namespace Kaos.Kafe
{
    /// <summary>Kahve değirmeni: boş kolu takınca öğütür.</summary>
    public class Degirmen : Yer
    {
        const float Sure = 2.2f;

        [SerializeField] AudioSource ses;
        [SerializeField] ParticleSystem tozlar;

        float kalan;

        public override bool Kilitli => kalan > 0f;

        protected override void Konunca()
        {
            Esya.Posa = false;
            if (Esya.Toz) return;
            kalan = Sure;
            ses.Play();
            tozlar.Play();
        }

        void Update()
        {
            if (kalan <= 0f) return;
            kalan -= Time.deltaTime;
            var titre = kalan > 0f ? Random.insideUnitCircle * 0.0012f : Vector2.zero;
            Gorunum.transform.localPosition = new Vector3(titre.x, titre.y, 0f);
            if (kalan < Sure * 0.6f) Esya.Toz = true;
            if (kalan > 0f) return;
            ses.Stop();
            tozlar.Stop();
        }
    }
}
