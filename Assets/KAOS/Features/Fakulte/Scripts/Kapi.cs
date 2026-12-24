using UnityEngine;

namespace Kaos.Fakulte
{
    /// <summary>Menteşesi kendi noktasında olan kapı kanadı. Açan kişiden uzağa açılır, kimse kalmayınca kendi kapanır.</summary>
    public class Kapi : MonoBehaviour, IInteractable
    {
        const float AcikAci = 96f, Sure = 0.45f, KapanmaUzakligi = 9f;

        [SerializeField] BoxCollider kutu;
        [Tooltip("Çift kanatlı kapıda öteki kanat.")]
        [SerializeField] Kapi es;
        [SerializeField] Bolge bolge;
        [SerializeField] bool disKapi;
        [SerializeField] AudioClip acSesi;
        [SerializeField] AudioClip kapatSesi;

        Quaternion kapali;
        float hedef;
        float aci;
        float yalniz;

        public Bolge Bolge => bolge;
        public bool DisKapi => disKapi;
        public bool Aralik => Mathf.Abs(aci) > 0.5f || hedef != 0f;
        public string Prompt => hedef == 0f ? "Kapıyı aç" : "Kapıyı kapat";

        void Awake() => kapali = transform.localRotation;

        public void Interact(KaosPlayer player)
        {
            if (hedef == 0f) Ac(player.transform.position);
            else Kapat();
        }

        public void Ac(Vector3 acan)
        {
            Dondur(acan);
            if (es != null) es.Dondur(acan);
            Cal(acSesi);
        }

        public void Kapat()
        {
            hedef = 0f;
            if (es != null) es.hedef = 0f;
            Cal(kapatSesi);
        }

        void Dondur(Vector3 acan)
        {
            if (bolge != null) bolge.Hazirla();
            var yon = transform.parent.rotation * kapali;   // kanadın kapalıyken uzandığı yön: right
            var uzaga = transform.position + yon * Vector3.right * 0.5f - acan;
            hedef = Vector3.Dot(yon * Vector3.back, uzaga) > 0f ? AcikAci : -AcikAci;
            yalniz = 0f;
        }

        void Cal(AudioClip ses)
        {
            if (ses != null) AudioSource.PlayClipAtPoint(ses, transform.position + Vector3.up, 0.7f);
        }

        void Update()
        {
            if (hedef != 0f && KaosPlayer.Local != null)
            {
                yalniz = Vector3.Distance(KaosPlayer.Local.transform.position, transform.position) > KapanmaUzakligi ? yalniz + Time.deltaTime : 0f;
                if (yalniz > 3f) Kapat();
            }
            if (Mathf.Approximately(aci, hedef)) return;
            aci = Mathf.MoveTowards(aci, hedef, AcikAci / Sure * Time.deltaTime);
            var t = Mathf.SmoothStep(0f, 1f, Mathf.Abs(aci) / AcikAci) * AcikAci * Mathf.Sign(aci);
            transform.localRotation = kapali * Quaternion.Euler(0f, t, 0f);
            kutu.isTrigger = Mathf.Abs(aci) > 4f;   // açık kanat kimseyi sıkıştırmasın, E ile yine kapansın
        }
    }
}
