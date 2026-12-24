using UnityEngine;

namespace Kaos.Kafe
{
    /// <summary>Bir eşyanın modeli: sıvı seviyesi, latte art, buhar, ısırıklar. Durumu Esya'dan okur.</summary>
    public class EsyaGorunumu : MonoBehaviour
    {
        static readonly int BaseColor = Shader.PropertyToID("_BaseColor");
        static readonly int BaseMap = Shader.PropertyToID("_BaseMap");
        static readonly int BaseMapSt = Shader.PropertyToID("_BaseMap_ST");

        [SerializeField] EsyaTuru tur;
        [Tooltip("Birim yarıçaplı sıvı diski.")]
        [SerializeField] Transform sivi;
        [Tooltip("Sıvının boş ve dolu haldeki yarıçapı ve yüksekliği: (yarıçap, y).")]
        [SerializeField] Vector2 dip;
        [SerializeField] Vector2 agiz;
        [SerializeField] GameObject toz;
        [SerializeField] GameObject tabak;
        [Tooltip("Isırdıkça sondan başa kaybolan parçalar.")]
        [SerializeField] GameObject[] parcalar;
        [SerializeField] ParticleSystem buhar;

        Renderer siviRenderer;
        MaterialPropertyBlock blok;

        public EsyaTuru Tur => tur;
        public Esya Esya { get; private set; }
        public Transform Sivi => sivi;

        void Awake()
        {
            if (sivi != null) siviRenderer = sivi.GetComponent<Renderer>();
            blok = new MaterialPropertyBlock();
        }

        public void Kur(Esya esya, bool tabakli = false)
        {
            Esya = esya;
            if (tabak != null) tabak.SetActive(tabakli);
            LateUpdate();
        }

        void LateUpdate()
        {
            if (Esya == null) return;
            if (toz != null) toz.SetActive(Esya.Toz || Esya.Posa);
            for (var i = 0; i < parcalar.Length; i++) parcalar[i].SetActive(Esya.Seviye * parcalar.Length > parcalar.Length - 1 - i + 0.01f);
            if (sivi != null) CizSivi();
        }

        void CizSivi()
        {
            var (seviye, renk) = Sivilar();
            sivi.gameObject.SetActive(seviye > 0.01f);
            if (seviye > 0.01f)
            {
                var yer = Vector2.Lerp(dip, agiz, seviye);
                sivi.localPosition = Vector3.up * yer.y;
                sivi.localScale = new Vector3(yer.x, 1f, yer.x);
                blok.Clear();
                blok.SetColor(BaseColor, renk);
                if (Esya.Yuzey != null)
                {
                    Esya.Yuzey.Guncelle();
                    blok.SetTexture(BaseMap, Esya.Yuzey.Doku);
                    blok.SetVector(BaseMapSt, new Vector4(0.5f, 0.5f, 0.5f, 0.5f));
                }
                siviRenderer.SetPropertyBlock(blok);
            }
            if (buhar == null) return;
            var tuten = seviye > 0.05f && (Esya.Kap || Esya.Derece > 45f);
            if (tuten != buhar.isEmitting)
            {
                if (tuten) buhar.Play();
                else buhar.Stop(true, ParticleSystemStopBehavior.StopEmitting);
            }
        }

        (float seviye, Color renk) Sivilar()
        {
            var krema = new Color(0.56f, 0.32f, 0.14f);
            var sut = new Color(0.98f, 0.95f, 0.88f);
            var su = new Color(0.66f, 0.80f, 0.84f);
            if (Esya.Tur == EsyaTuru.Surahi) return (Esya.Sut > 0f ? Esya.Sut * (0.55f + Esya.Kopuk * 0.35f) : 0f, Esya.Derece >= Esya.YanikDerece ? new Color(0.80f, 0.66f, 0.45f) : sut);
            if (Esya.Tur == EsyaTuru.Cezve)
            {
                var kopuk = Color.Lerp(new Color(0.20f, 0.10f, 0.05f), new Color(0.58f, 0.36f, 0.19f), Esya.Kabarma);
                return (Esya.Su ? 0.5f + Esya.Kabarma * 0.5f : Esya.Kahve ? 0.15f : 0f, Esya.Kahve ? kopuk : su);
            }
            return (Esya.Seviye, Esya.Icerik switch
            {
                _ when Esya.Yuzey != null => Color.white,
                Icecek.Su => su,
                Icecek.SicakSut => sut,
                Icecek.Americano => new Color(0.24f, 0.12f, 0.06f),
                Icecek.TurkKahvesi => Color.Lerp(new Color(0.17f, 0.08f, 0.04f), new Color(0.52f, 0.32f, 0.17f), Esya.Kopuk),
                _ => krema,
            });
        }
    }
}
