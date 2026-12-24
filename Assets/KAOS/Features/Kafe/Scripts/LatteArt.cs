using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Kafe
{
    /// <summary>
    /// Süt dökme ekranı: kamera fincanın üstüne gelir. Sol tık süt döker, fare sürahiyi gezdirir,
    /// sağ tık kürdanla çizer. Desenin fiziği LatteYuzeyi'nde.
    /// </summary>
    public class LatteArt : MonoBehaviour
    {
        const float Gecis = 0.55f;
        const float KarisimSuresi = 1.5f;
        const float SutMiktari = 1.9f;
        const float DokmeHizi = 0.42f;

        [SerializeField] Camera kamera;
        [SerializeField] Transform surahi;
        [SerializeField] EsyaGorunumu surahiGorunum;
        [Tooltip("Sürahinin ağzı, kendi uzayında.")]
        [SerializeField] Vector3 agiz = new(-0.055f, 0.112f, 0f);
        [SerializeField] Transform akis;
        [SerializeField] Transform kurdan;
        [SerializeField] AudioSource ses;

        enum Asama { Kapali, Giris, Karisim, Cizim, Cikis }

        Asama asama;
        float sure;
        Yer yer;
        Esya fincan;
        Esya sutlu;
        Vector2 imlec;
        Vector2 hiz;
        float kalanSut;
        float egim;
        float seviyeBasi;
        Vector3 kameraBasi;
        Quaternion donusBasi;
        float fovBasi;
        Vector3 ileri;
        GUIStyle stil;

        public bool Acik => asama != Asama.Kapali;

        void Awake() => Goster(false);

        void Goster(bool acik)
        {
            kamera.gameObject.SetActive(acik);
            surahi.gameObject.SetActive(acik);
            akis.gameObject.SetActive(false);
            kurdan.gameObject.SetActive(false);
        }

        public void Basla(Yer fincanYeri, Esya surahiEsya)
        {
            var player = KaosPlayer.Local;
            yer = fincanYeri;
            fincan = yer.Esya;
            sutlu = surahiEsya;
            imlec = new Vector2(0f, 0.25f);
            hiz = Vector2.zero;
            kalanSut = SutMiktari;
            egim = 0f;
            seviyeBasi = fincan.Seviye;
            fincan.Yuzey ??= new LatteYuzeyi();

            var view = player.View;
            kameraBasi = view.transform.position;
            donusBasi = view.transform.rotation;
            fovBasi = view.fieldOfView;
            ileri = Vector3.ProjectOnPlane(yer.transform.position - kameraBasi, Vector3.up);
            // Fincan dik açıyla dursun diye en yakın 90 derece
            var aci = Mathf.Round(Mathf.Atan2(ileri.x, ileri.z) / (Mathf.PI / 2f)) * (Mathf.PI / 2f);
            ileri = new Vector3(Mathf.Sin(aci), 0f, Mathf.Cos(aci));

            player.ControlEnabled = false;
            Goster(true);
            surahiGorunum.Kur(sutlu);
            asama = Asama.Giris;
            sure = 0f;
            Yerlestir(0f);
        }

        Vector3 Sag => Vector3.Cross(Vector3.up, ileri);

        /// <summary>Fincan yüzeyindeki noktanın dünyadaki yeri.</summary>
        Vector3 Nokta(Vector2 p)
        {
            var sivi = yer.Gorunum.Sivi;
            var r = sivi.lossyScale.x;
            return sivi.position + (Sag * p.x + ileri * p.y) * r;
        }

        /// <summary>Ekrandaki yönü dokunun yönüne çevirir (fincan masada dönük durabilir).</summary>
        Vector2 DokuyaCevir(Vector2 p)
        {
            var v = yer.Gorunum.Sivi.InverseTransformDirection(Sag * p.x + ileri * p.y);
            return new Vector2(v.x, v.z);
        }

        void Update()
        {
            if (!Acik) return;
            sure += Time.deltaTime;
            var dokuyor = false;
            var ciziyor = false;
            switch (asama)
            {
                case Asama.Giris:
                    if (sure >= Gecis) Gec(Asama.Karisim);
                    break;
                case Asama.Karisim:
                    // Önce süt kahvenin altına iner, renk açılır ve fincan dolar
                    dokuyor = true;
                    var t = Mathf.Clamp01(sure / KarisimSuresi);
                    imlec = new Vector2(Mathf.Sin(sure * 5f), Mathf.Cos(sure * 5f)) * 0.3f;
                    fincan.Yuzey.Acilma = fincan.Shot > 0 ? t : 1.6f * t;
                    fincan.Seviye = Mathf.Lerp(seviyeBasi, 0.8f, t);
                    if (t >= 1f)
                    {
                        imlec = Vector2.zero;
                        Gec(Asama.Cizim);
                    }
                    break;
                case Asama.Cizim:
                    (dokuyor, ciziyor) = Cizim();
                    break;
                case Asama.Cikis:
                    if (sure >= Gecis) Kapat();
                    break;
            }
            if (!Acik) return;

            egim = Mathf.MoveTowards(egim, dokuyor ? 1f : 0f, Time.deltaTime * 5f);
            var gecis = asama == Asama.Giris ? sure / Gecis : asama == Asama.Cikis ? 1f - sure / Gecis : 1f;
            Yerlestir(Mathf.SmoothStep(0f, 1f, gecis));
            Akit(dokuyor && egim > 0.6f);
            kurdan.gameObject.SetActive(ciziyor);
            if (ciziyor) kurdan.position = Nokta(imlec);
        }

        (bool, bool) Cizim()
        {
            var mouse = Mouse.current;
            var keyboard = Keyboard.current;
            if (mouse == null || keyboard == null || KaosPlayer.Local.MenuOpen) return (false, false);

            var dt = Time.deltaTime;
            var eski = imlec;
            imlec = Vector2.ClampMagnitude(imlec + mouse.delta.ReadValue() * (0.0032f * KaosSettings.Sensitivity), 0.93f);
            hiz = imlec - eski;

            var dok = mouse.leftButton.isPressed && kalanSut > 0f;
            var ciz = !dok && mouse.rightButton.isPressed;
            if (dok && egim > 0.6f)
            {
                // Büyük karelerde de aynı desen çıksın diye küçük adımlara böl
                var adim = Mathf.Clamp(Mathf.CeilToInt(Mathf.Max(hiz.magnitude / 0.05f, dt / 0.017f)), 1, 5);
                for (var i = 1; i <= adim; i++)
                    fincan.Yuzey.Dok(DokuyaCevir(Vector2.Lerp(eski, imlec, (float)i / adim)), DokmeHizi * dt / adim, DokuyaCevir(hiz / adim));
                kalanSut -= DokmeHizi * dt;
                fincan.Seviye = Mathf.Lerp(0.97f, 0.8f, kalanSut / SutMiktari);
            }
            else if (ciz)
            {
                fincan.Yuzey.Ciz(DokuyaCevir(eski), DokuyaCevir(imlec));
            }
            if (keyboard.eKey.wasPressedThisFrame || keyboard.spaceKey.wasPressedThisFrame || (kalanSut <= 0f && !mouse.leftButton.isPressed && !ciz && sure > 60f)) Bitir();
            return (dok, ciz);
        }

        void Bitir()
        {
            fincan.Sut = 1f;
            fincan.Kopuk = sutlu.Kopuk;
            fincan.Puan = fincan.Yuzey.Puanla();
            (sutlu.Sut, sutlu.Kopuk, sutlu.Derece) = (0f, 0f, 5f);
            Kafe.Instance.Mesaj(fincan.Puan switch
            {
                0 => $"{fincan.Ad} hazır. Desensiz de içilir.",
                >= 75 => $"{fincan.Ad} hazır. Latte art puanı: {fincan.Puan}. Muhteşem!",
                >= 45 => $"{fincan.Ad} hazır. Latte art puanı: {fincan.Puan}. Güzel!",
                _ => $"{fincan.Ad} hazır. Latte art puanı: {fincan.Puan}. Modern sanat.",
            }, 5f);
            Gec(Asama.Cikis);
        }

        void Gec(Asama yeni)
        {
            asama = yeni;
            sure = 0f;
        }

        void Kapat()
        {
            asama = Asama.Kapali;
            ses.Stop();
            Goster(false);
            KaosPlayer.Local.ControlEnabled = true;
        }

        void Yerlestir(float t)
        {
            var merkez = yer.Gorunum.Sivi.position;
            var ust = merkez + Vector3.up * 0.235f - ileri * 0.105f;
            var bakis = Quaternion.LookRotation(merkez + ileri * 0.004f - ust, Vector3.up);
            kamera.transform.SetPositionAndRotation(Vector3.Lerp(kameraBasi, ust, t), Quaternion.Slerp(donusBasi, bakis, t));
            kamera.fieldOfView = Mathf.Lerp(fovBasi, 40f, t);

            // Sürahi sağda durur, ağzı imlecin üstündedir
            var yukseklik = Mathf.Lerp(0.085f, 0.03f, egim) + (1f - t) * 0.12f;
            var hedef = Nokta(imlec) + Vector3.up * yukseklik + Sag * Mathf.Lerp(0.05f, 0.012f, egim);
            surahi.rotation = Quaternion.LookRotation(ileri, Vector3.up) * Quaternion.Euler(0f, -18f, Mathf.Lerp(12f, 64f, egim));
            surahi.position = hedef - surahi.TransformVector(agiz);
        }

        void Akit(bool akiyor)
        {
            akis.gameObject.SetActive(akiyor);
            if (akiyor != ses.isPlaying)
            {
                if (akiyor) ses.Play();
                else ses.Stop();
            }
            if (!akiyor) return;
            var ust = surahi.TransformPoint(agiz);
            var alt = Nokta(imlec);
            akis.position = alt;
            akis.rotation = Quaternion.FromToRotation(Vector3.up, ust - alt);
            var kalinlik = 1f + Mathf.Sin(Time.time * 27f) * 0.06f;
            akis.localScale = new Vector3(kalinlik, Vector3.Distance(ust, alt), kalinlik);
        }

        void OnGUI()
        {
            if (asama != Asama.Cizim || Event.current.type != EventType.Repaint) return;
            stil ??= new GUIStyle(GUI.skin.label) { fontSize = 17, alignment = TextAnchor.MiddleCenter };
            var scale = Screen.height / 720f;
            GUI.matrix = Matrix4x4.Scale(new Vector3(scale, scale, 1f));
            var en = Screen.width / scale;
            GUI.DrawTexture(new Rect(en / 2f - 330f, 646f, 660f, 54f), Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, new Color(0.07f, 0.09f, 0.10f, 0.8f), 0f, 10f);
            GUI.Label(new Rect(en / 2f - 330f, 648f, 660f, 30f), "Sol tık: süt dök   ·   Fare: gezdir   ·   Sağ tık: kürdanla çiz   ·   E: bitir", stil);
            var cubuk = new Rect(en / 2f - 200f, 682f, 400f, 8f);
            GUI.DrawTexture(cubuk, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, new Color(1f, 1f, 1f, 0.18f), 0f, 4f);
            GUI.DrawTexture(new Rect(cubuk.x, cubuk.y, cubuk.width * Mathf.Clamp01(kalanSut / SutMiktari), cubuk.height), Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, new Color(1f, 0.96f, 0.88f), 0f, 4f);
        }
    }
}
