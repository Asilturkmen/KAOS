using UnityEngine;

namespace Kaos.BinaIci
{
    /// <summary>Menteşesi kendi noktasında olan kapı kanadı. E ile açan kişiden uzağa açılır, kimse kalmayınca kapanır.</summary>
    public class Kapi : MonoBehaviour, IInteractable
    {
        const float AcikAci = 94f, Sure = .45f;

        [SerializeField] BoxCollider kutu;
        [SerializeField, Tooltip("Çift kanatlı kapıda öteki kanat.")] Kapi es;
        [SerializeField, Tooltip("Arkasındaki odanın bölüm numarası, yoksa -1.")] int bolum = -1;
        [SerializeField, Tooltip("Merdiven kapısının katı, değilse -1.")] int kat = -1;
        [SerializeField] bool tasinir;
        [SerializeField, Tooltip("Oyuncu bundan uzaktayken kapanır (m).")] float kapanma = 7f;
        [SerializeField] string isim = "Kapı";
        [SerializeField] AudioClip acSesi, kapatSesi;

        Quaternion kapali;
        float hedef, aci, yalniz;

        public int Bolum => bolum;
        public int Kat => kat;
        public bool Tasinir => tasinir;
        public bool Aralik => Mathf.Abs(aci) > .3f || hedef != 0f;
        public string Prompt => isim + (hedef == 0f ? " - aç" : " - kapat");

        void Awake() => kapali = transform.localRotation;

        public void Interact(KaosPlayer player)
        {
            if (hedef == 0f) Ac(player.transform.position);
            else Kapat();
        }

        public void Ac(Vector3 acan)
        {
            Dondur(acan);
            if (es) es.Dondur(acan);
            Cal(acSesi);
        }

        public void Kapat()
        {
            if (hedef == 0f) return;
            hedef = 0f;
            if (es) es.hedef = 0f;
            Cal(kapatSesi);
        }

        public void HemenKapat()
        {
            if (!Aralik) return;
            hedef = aci = 0f;
            transform.localRotation = kapali;
            kutu.isTrigger = false;
        }

        void Dondur(Vector3 acan)
        {
            var yon = transform.parent.rotation * kapali;   // kapalı kanat right yönünde uzanır
            hedef = Vector3.Dot(yon * Vector3.back, transform.position + yon * Vector3.right * .5f - acan) > 0f ? AcikAci : -AcikAci;
            yalniz = 0f;
        }

        void Cal(AudioClip ses)
        {
            if (ses) AudioSource.PlayClipAtPoint(ses, transform.position + Vector3.up, .6f);
        }

        void Update()
        {
            if (hedef != 0f && KaosPlayer.Local)
            {
                yalniz = Vector3.Distance(KaosPlayer.Local.transform.position, transform.position) > kapanma ? yalniz + Time.deltaTime : 0f;
                if (yalniz > 1.5f) Kapat();
            }
            if (Mathf.Approximately(aci, hedef)) return;
            aci = Mathf.MoveTowards(aci, hedef, AcikAci / Sure * Time.deltaTime);
            transform.localRotation = kapali * Quaternion.Euler(0f, Mathf.SmoothStep(0f, 1f, Mathf.Abs(aci) / AcikAci) * AcikAci * Mathf.Sign(aci), 0f);
            kutu.isTrigger = Mathf.Abs(aci) > 4f;   // açık kanat kimseyi sıkıştırmasın, E ile yine kapansın
        }
    }
}
