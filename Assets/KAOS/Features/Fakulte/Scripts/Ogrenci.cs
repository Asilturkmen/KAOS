using UnityEngine;

namespace Kaos.Fakulte
{
    /// <summary>Fakültedeki öğrenci veya hoca: oturur, ders anlatır ya da koridorda yürür. E ile konuşur.</summary>
    public class Ogrenci : MonoBehaviour, IInteractable
    {
        static readonly string[] Sozler =
        {
            "Bu kod dün çalışıyordu...", "Noktalı virgül yüzünden üç saatim gitti.", "Bende derleniyor, hocada derlenmiyor.", "Proje grubunda tek çalışan benim.", "Dışarıdaki otobüsü kim çaldı?",
            "Finaller yaklaşıyor, kafede kahve var mı?", "Az önce koridordan uzaylı mı geçti?", "Ring otobüsünü yine kaçırdım.", "Hata bende değil, derleyicide.", "Son commit'te ne yazdığımı ben de bilmiyorum.",
            "Şarj aletin var mı?", "Yoklama alındı mı?", "Bir saniye, güncelleme yüklüyor.", "Ödevi yapay zekâya yaptırdım, o da bana sordu.", "Bu merdivenler her gün uzuyor.",
        };
        static readonly string[] HocaSozleri =
        {
            "Ödev cuma akşamı teslim. Uzatma yok.", "Bu sınavda çıkar, benden duymadın.", "Geç kaldın ama gir bakalım.", "Kapıyı kapat, klima çalışıyor.", "Soru yoksa herkes anladı sayıyorum.", "Derste silah yok, laboratuvarda belki.",
        };

        [SerializeField] KaosCharacter karakter;
        [SerializeField] CapsuleCollider govde;
        [SerializeField] Renderer[] montlar;
        [SerializeField] int[] montSirasi;
        [SerializeField] AnimationClip oturma, oturmaKonusma, anlatma, bekleme;

        Koltuk koltuk;
        Vector3[] yol;
        int durak;
        int adim = 1;
        float hiz;
        string soz;
        float sozBiter;

        public Bolge Bolge { get; private set; }
        public bool Hoca { get; private set; }
        public string Prompt => Time.time < sozBiter ? null : "Konuş";

        void Awake() => karakter = Insanlar.Insanlar.Degistir(karakter, Insanlar.Insanlar.Siradaki());

        public void Boya(Color renk)
        {
            var blok = new MaterialPropertyBlock();
            blok.SetColor("_BaseColor", renk);
            for (var i = 0; i < montlar.Length; i++) montlar[i].SetPropertyBlock(blok, montSirasi[i]);
        }

        public void Oturt(Bolge bolge, Koltuk k, bool konusuyor)
        {
            Birak();
            Bolge = bolge;
            koltuk = k;
            k.Dolu = true;
            Yerles(k.Yer, k.Aci);
            karakter.Act(konusuyor ? oturmaKonusma : oturma);
            (govde.center, govde.height) = (new Vector3(0f, 0.72f, -0.12f), 1.35f);
        }

        public void Durdur(Bolge bolge, Vector3 yer, float aci, bool hoca)
        {
            Birak();
            Bolge = bolge;
            Hoca = hoca;
            Yerles(yer, aci);
            karakter.Act(hoca || Random.value < 0.6f ? anlatma : bekleme);
            Ayakta();
        }

        /// <summary>Noktalar arasında gidip gelir.</summary>
        public void Yurut(Bolge bolge, Vector3[] noktalar, int ilk)
        {
            Birak();
            Bolge = bolge;
            yol = noktalar;
            durak = ilk;
            Yerles(noktalar[ilk], 0f);
            karakter.Act(null);
            Ayakta();
        }

        void Ayakta() => (govde.center, govde.height) = (new Vector3(0f, 0.92f, 0f), 1.8f);

        void Yerles(Vector3 yer, float aci)
        {
            transform.SetLocalPositionAndRotation(yer, Quaternion.Euler(0f, aci, 0f));
            gameObject.SetActive(true);
        }

        public void Birak()
        {
            if (koltuk != null) koltuk.Dolu = false;
            koltuk = null;
            Bolge = null;
            yol = null;
            Hoca = false;
            sozBiter = 0f;
            gameObject.SetActive(false);
        }

        public void Interact(KaosPlayer player)
        {
            if (Time.time < sozBiter) return;
            var liste = Hoca ? HocaSozleri : Sozler;
            soz = liste[Random.Range(0, liste.Length)];
            sozBiter = Time.time + 4f;
        }

        void Update()
        {
            if (Time.time < sozBiter) Bolge.Fakulte.Balon(karakter.Head.position + Vector3.up * 0.4f, soz);
            if (yol == null) return;
            var hedef = yol[durak];
            var fark = hedef - transform.localPosition;
            fark.y = 0f;
            if (fark.magnitude < 0.3f)
            {
                if (durak + adim < 0 || durak + adim >= yol.Length) adim = -adim;
                durak += adim;
                return;
            }
            var yon = fark.normalized;
            var oyuncu = transform.parent.InverseTransformPoint(KaosPlayer.Local.transform.position) - transform.localPosition;
            var onunde = Mathf.Abs(oyuncu.y) < 1.5f && new Vector2(oyuncu.x, oyuncu.z).magnitude < 1.4f && Vector3.Dot(oyuncu, yon) > -0.2f;
            hiz = Mathf.MoveTowards(hiz, onunde || Time.time < sozBiter ? 0f : 1.35f, 3f * Time.deltaTime);
            var bak = Time.time < sozBiter ? new Vector3(oyuncu.x, 0f, oyuncu.z) : yon;
            transform.localRotation = Quaternion.RotateTowards(transform.localRotation, Quaternion.LookRotation(bak), 240f * Time.deltaTime);
            transform.localPosition += yon * (hiz * Time.deltaTime);
        }
    }
}
