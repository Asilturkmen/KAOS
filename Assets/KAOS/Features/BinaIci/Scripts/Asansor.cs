using UnityEngine;

namespace Kaos.BinaIci
{
    /// <summary>
    /// Asansör. Kapılar kapalıyken dışarısı görünmediği için kabin gerçekten yükselmez: süre dolunca kabin, içindeki oyuncu ve
    /// taşınan kat birlikte hedefe geçer. Dış kapılar taşınan katın parçasıdır, hep oyuncunun katındadır.
    /// </summary>
    public class Asansor : MonoBehaviour
    {
        enum Durum { Kapali, Aciliyor, Acik, Kapaniyor, Gidiyor }

        const float KapiSuresi = .9f, AcikKalma = 5f, KatSuresi = .75f, Acilma = .53f;

        [SerializeField] Bina bina;
        [SerializeField, Tooltip("Kabin; eşiğinin ortası bu nesnede.")] Transform kabin;
        [SerializeField] Transform[] icKanat, disKanat;
        [SerializeField] TextMesh[] gosterge;
        [SerializeField] AudioSource ses;
        [SerializeField] AudioClip zil, kapi, motor;

        Durum durum;
        int kabinKati, hedefKat;
        float aciklik, sure, yol;
        Vector3[] ic0, dis0;
        BoxCollider[] engel;

        void Awake()
        {
            ic0 = System.Array.ConvertAll(icKanat, t => t.localPosition);
            dis0 = System.Array.ConvertAll(disKanat, t => t.localPosition);
            engel = new[] { icKanat[0].GetComponent<BoxCollider>(), icKanat[1].GetComponent<BoxCollider>(), disKanat[0].GetComponent<BoxCollider>(), disKanat[1].GetComponent<BoxCollider>() };
            Yerles(0);
            Yaz(0, 0);
        }

        bool OyuncuKabinde
        {
            get
            {
                var o = KaosPlayer.Local;
                if (!o) return false;
                var p = kabin.InverseTransformPoint(o.transform.position);
                return Mathf.Abs(p.x) < .95f && p.z < .05f && p.z > -1.95f && p.y > -.5f && p.y < 2f;
            }
        }

        bool EsikDolu
        {
            get
            {
                var o = KaosPlayer.Local;
                if (!o) return false;
                var p = kabin.InverseTransformPoint(o.transform.position);
                return Mathf.Abs(p.x) < .85f && Mathf.Abs(p.z) < .55f && p.y > -.5f && p.y < 2f;
            }
        }

        public string Yazi(int dugme) => durum == Durum.Gidiyor ? null : dugme < 0 ? "Asansörü çağır" : dugme == 0 ? "Zemin kat" : dugme + ". kat";

        public void Bas(int dugme)
        {
            if (durum == Durum.Gidiyor) return;
            hedefKat = dugme < 0 ? bina.Kat : dugme;
            if (hedefKat == kabinKati && kabinKati == bina.Kat) { if (durum is Durum.Kapali or Durum.Kapaniyor) Ac(); else sure = 0f; return; }
            if (durum is Durum.Kapali) Git();
            else Kapa();
        }

        void Ac() { durum = Durum.Aciliyor; Cal(kapi, .5f); }
        void Kapa() { if (durum != Durum.Kapaniyor) Cal(kapi, .5f); durum = Durum.Kapaniyor; }
        void Git() { durum = Durum.Gidiyor; yol = 0f; sure = .8f + Mathf.Abs(hedefKat - kabinKati) * KatSuresi; Cal(motor, .35f); }

        void Update()
        {
            float dt = Time.deltaTime;
            switch (durum)
            {
                case Durum.Kapali:
                    if (hedefKat != kabinKati) Git();
                    else if (OyuncuKabinde && kabinKati == bina.Kat && (sure += dt) > 8f) Ac();   // hiçbir düğmeye basılmazsa kapı yeniden açılır
                    break;
                case Durum.Aciliyor:
                    Arala(aciklik + dt / KapiSuresi);
                    if (aciklik >= 1f) { durum = Durum.Acik; sure = 0f; }
                    break;
                case Durum.Acik:
                    if (kabinKati != bina.Kat) { Arala(0f); durum = Durum.Kapali; hedefKat = kabinKati; break; }
                    sure = EsikDolu ? 0f : sure + dt;
                    if (sure > AcikKalma) Kapa();
                    break;
                case Durum.Kapaniyor:
                    if (EsikDolu && kabinKati == bina.Kat) { Ac(); break; }
                    Arala(aciklik - dt / KapiSuresi);
                    if (aciklik <= 0f) { durum = Durum.Kapali; sure = 0f; }
                    break;
                case Durum.Gidiyor:
                    yol += dt;
                    float t = Mathf.Clamp01(yol / sure);
                    Yaz(Mathf.RoundToInt(Mathf.Lerp(kabinKati, hedefKat, t)), hedefKat > kabinKati ? 1 : -1);
                    if (yol < sure) break;
                    Var();
                    break;
            }
        }

        void Var()
        {
            bool binmis = OyuncuKabinde;
            var fark = Vector3.up * (bina.KatBoyu * (hedefKat - kabinKati));
            Yerles(hedefKat);
            if (binmis)
            {
                var o = KaosPlayer.Local;
                bina.KataGec(hedefKat);
                o.Teleport(o.transform.position + fark, o.transform.rotation);
            }
            if (ses) { ses.Stop(); ses.PlayOneShot(zil, .7f); }
            Yaz(hedefKat, 0);
            if (bina.Kat == kabinKati) Ac();
            else durum = Durum.Kapali;   // çağıran beklemeyip gitmiş
        }

        void Yerles(int k)
        {
            kabinKati = hedefKat = k;
            var p = kabin.localPosition;
            kabin.localPosition = new Vector3(p.x, bina.KatKotu(k), p.z);
            Physics.SyncTransforms();
        }

        void Arala(float a)
        {
            aciklik = Mathf.Clamp01(a);
            float s = Mathf.SmoothStep(0f, 1f, aciklik) * Acilma;
            for (int i = 0; i < 2; i++)
            {
                icKanat[i].localPosition = ic0[i] + Vector3.right * (i == 0 ? -s : s);
                disKanat[i].localPosition = dis0[i] + Vector3.right * (i == 0 ? -s : s);
            }
            foreach (var e in engel) e.enabled = aciklik < .6f;
        }

        void Yaz(int k, int yon)
        {
            foreach (var g in gosterge) g.text = (yon > 0 ? "▲ " : yon < 0 ? "▼ " : "") + (k == 0 ? "Z" : k.ToString());
        }

        void Cal(AudioClip c, float s) { if (ses && c) ses.PlayOneShot(c, s); }
    }
}
