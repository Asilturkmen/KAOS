using UnityEngine;

namespace Kaos.Soygun
{
    /// <summary>Rektörlüğün bir kapısı. Kilidini ve açıklığını patron belirler; menteşesi kendi noktasındadır.</summary>
    public class SoygunKapi : MonoBehaviour, IInteractable
    {
        const float AcikAci = 96f;

        [SerializeField] KapiTuru tur;
        [SerializeField] string ad;
        [SerializeField] BoxCollider kutu;
        [SerializeField, Tooltip("Çift kanatlı kapının öteki kanadı.")] SoygunKapi es;
        [SerializeField, Tooltip("İçerisinin yönü, binanın ekseninde.")] Vector3 iceri;

        Quaternion kapali;
        float aci;

        public byte No { get; private set; }
        public KapiTuru Tur => tur;
        public string Ad => ad;
        public BoxCollider Kutu => kutu;
        public Vector3 Iceri => transform.parent.TransformDirection(iceri);
        public Vector3 Orta => transform.TransformPoint(kutu.center);
        /// <summary>Kanadın kapalıyken durduğu yerin ortası; açılınca değişmez.</summary>
        public Vector3 Yeri { get; private set; }

        public bool Kilitli { get; private set; }
        /// <summary>-1 / 1: o yana açık, 0: kapalı.</summary>
        public int Aciklik { get; private set; }
        public bool Acik => Aciklik != 0;
        // patronda
        public float AcilmaSaati;

        public string Prompt => tur == KapiTuru.Es ? es.Prompt : Soygun.Ornek != null ? Soygun.Ornek.KapiYazisi(this) : null;

        public void Kur(byte no)
        {
            No = no;
            kapali = transform.localRotation;
            Yeri = Orta;
        }

        public void Interact(KaosPlayer player)
        {
            if (tur == KapiTuru.Es) es.Interact(player);
            else Soygun.Ornek.KapiKullan(this);
        }

        /// <summary>Bu noktadan bakınca kapının içeri tarafında mı?</summary>
        public bool IcTarafta(Vector3 p) => Vector3.Dot(p - Yeri, Iceri) > 0f;

        /// <summary>Açanın tersine doğru hangi yana dönmeli?</summary>
        public int Yon(Vector3 acan)
        {
            var duz = transform.parent.rotation * kapali;
            return Vector3.Dot(duz * Vector3.back, Yeri - acan) > 0f ? 1 : -1;
        }

        public void Ayarla(bool kilitli, int aciklik, bool sessiz)
        {
            var s = Soygun.Ornek;
            if (!sessiz && aciklik != Aciklik) s.Cal(aciklik != 0 ? s.Sesler.kapiAc : s.Sesler.kapiKapat, Yeri, 0.6f);
            else if (!sessiz && kilitli != Kilitli) s.Cal(kilitli ? s.Sesler.kilitle : s.Sesler.kilitAc, Yeri, 0.8f);
            Kilitli = kilitli;
            Aciklik = aciklik;
            if (es != null && tur != KapiTuru.Es) es.Ayarla(kilitli, -aciklik, true);
        }

        void Update()
        {
            var hedef = Aciklik * AcikAci;
            if (Mathf.Approximately(aci, hedef)) return;
            aci = Mathf.MoveTowards(aci, hedef, AcikAci / (tur == KapiTuru.Kasa ? 1.6f : 0.4f) * Time.deltaTime);
            transform.localRotation = kapali * Quaternion.Euler(0f, Mathf.SmoothStep(0f, 1f, Mathf.Abs(aci) / AcikAci) * AcikAci * Mathf.Sign(aci), 0f);
            kutu.isTrigger = Mathf.Abs(aci) > 4f;   // açık kanat kimseyi sıkıştırmaz, E ile yine kapanır
        }
    }
}
