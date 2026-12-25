using Kaos.Araclar;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Kasnak
{
    /// <summary>F2: donanım menüsü. Kasnak Takımı buradan giyilir ve çıkarılır; giyilmezse oyun takımsız oynanır.</summary>
    [DefaultExecutionOrder(-50)]   // tıklamayı KaosPlayer fareyi kilitlemeden önce okur
    [RequireComponent(typeof(KasnakTakimi))]
    public class Donanim : MonoBehaviour
    {
        const float En = 760f, Boy = 372f, Kenar = 24f;

        [SerializeField] Texture2D resim;

        static readonly (string tus, string is_)[] Tuslar =
        {
            ("Sağ tık", "İki kanca"), ("Q  E", "Tek kanca"), ("Shift", "Gaz"), ("Space", "Fırla, duvardan sıçra"), ("Sol tık", "Pala"), ("G", "Menüsüz giy, çıkar"),
        };

        KasnakTakimi takim;
        GUIStyle dugmeYazisi, tusYazisi;
        bool acik, escKapatti, kilitle, serbestTut;

        public bool Acik => acik;

        void Awake() => takim = GetComponent<KasnakTakimi>();

        void Update()
        {
            var p = KaosPlayer.Local;
            var k = Keyboard.current;
            var m = Mouse.current;
            if (p == null || k == null || m == null) return;
            var olur = !p.MenuOpen && !p.Health.IsDead && p.ControlEnabled && Arac.Surulen == null;
            if (!acik)
            {
                // Fare serbestse başka bir liste (garaj) açıktır
                if (olur && k.f2Key.wasPressedThisFrame && Cursor.lockState == CursorLockMode.Locked) { acik = true; Fare(true); }
                return;
            }
            if (!olur || k.f1Key.wasPressedThisFrame) { acik = false; return; }   // öldü, menü ya da garaj açıldı; fareyi onlar yönetir
            if (k.escapeKey.wasPressedThisFrame) { Kapat(); escKapatti = true; return; }
            if (k.f2Key.wasPressedThisFrame) { Kapat(); return; }

            var sec = k.enterKey.wasPressedThisFrame || k.numpadEnterKey.wasPressedThisFrame;
            if (m.leftButton.wasPressedThisFrame)
            {
                var olcek = Screen.height / 720f;
                var fare = FareYeri(olcek);
                if (Dugme(Screen.width / olcek).Contains(fare)) sec = true;
                else if (PalaVar && PalaDugmesi(Screen.width / olcek).Contains(fare)) { takim.PalalariAl(); Kapat(); return; }
                else if (!Kutu(Screen.width / olcek).Contains(fare)) { Kapat(); return; }
                else serbestTut = true;
            }
            if (!sec) return;
            if (KasnakTakimi.Giyili) takim.Cikar(); else takim.Giy();
            Kapat();
        }

        void LateUpdate()
        {
            // Esc yalnızca listeyi kapatsın, oyun menüsü açılmasın
            if (escKapatti && KaosPlayer.Local != null) KaosPlayer.Local.SetMenu(false);
            if (kilitle) Fare(false);
            else if (serbestTut && acik) Fare(true);   // boş yere tıklayınca KaosPlayer fareyi kilitlemiştir
            escKapatti = kilitle = serbestTut = false;
        }

        // Fare kare sonunda kilitlenir: düğmeye basan tık silahı ateşlemesin
        void Kapat()
        {
            acik = false;
            kilitle = true;
        }

        static void Fare(bool serbest)
        {
            Cursor.lockState = serbest ? CursorLockMode.None : CursorLockMode.Locked;
            Cursor.visible = serbest;
        }

        static Vector2 FareYeri(float olcek)
        {
            var ham = Mouse.current.position.ReadValue();
            return new Vector2(ham.x, Screen.height - ham.y) / olcek;
        }

        bool PalaVar => KasnakTakimi.Giyili && !takim.PalaElde;
        static Rect Kutu(float en) => new((en - En) * 0.5f, (720f - Boy) * 0.5f, En, Boy);
        static Rect Dugme(float en) { var k = Kutu(en); return new Rect(k.xMax - Kenar - 300f, k.yMax - 92f, 300f, 42f); }
        static Rect PalaDugmesi(float en) { var k = Kutu(en); return new Rect(k.x + Kenar, k.yMax - 92f, 388f, 42f); }

        void OnGUI()
        {
            if (!acik || Event.current.type != EventType.Repaint) return;
            Arayuz.Kur();
            GUI.depth = -50;
            var olcek = Screen.height / 720f;
            var en = Screen.width / olcek;
            GUI.matrix = Matrix4x4.Scale(new Vector3(olcek, olcek, 1f));
            dugmeYazisi ??= new GUIStyle(GUI.skin.label) { fontSize = 17, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, wordWrap = false };
            tusYazisi ??= new GUIStyle(GUI.skin.label) { fontSize = 15, alignment = TextAnchor.MiddleLeft, wordWrap = false };
            var fare = FareYeri(olcek);

            Arayuz.Doldur(new Rect(0f, 0f, en, 720f), new Color(0.02f, 0.03f, 0.05f, 0.5f));
            var k = Kutu(en);
            Arayuz.Doldur(k, Arayuz.Zemin, 14f);
            Arayuz.Golgeli(new Rect(k.x + Kenar, k.y + 16f, 500f, 38f), "Kasnak Takımı", Arayuz.AltBaslik, Color.white);
            Arayuz.Doldur(new Rect(k.x + Kenar, k.y + 56f, 52f, 4f), Arayuz.Vurgu, 2f);
            var r = new Rect(k.x + Kenar, k.y + 72f, 388f, 194f);
            Arayuz.Doldur(r, new Color(0.13f, 0.15f, 0.2f), 9f);
            if (resim != null) GUI.DrawTexture(r, resim, ScaleMode.ScaleAndCrop, false, 0f, Color.white, Vector4.zero, Vector4.one * 9f);
            for (var i = 0; i < Tuslar.Length; i++)
            {
                var y = k.y + 72f + i * 32.5f;
                GUI.color = Arayuz.Vurgu;
                GUI.Label(new Rect(k.xMax - Kenar - 300f, y, 84f, 30f), Tuslar[i].tus, tusYazisi);
                GUI.color = Color.white;
                GUI.Label(new Rect(k.xMax - Kenar - 212f, y, 212f, 30f), Tuslar[i].is_, tusYazisi);
            }
            Ciz(Dugme(en), KasnakTakimi.Giyili ? "Komple çıkar" : "Giy", !KasnakTakimi.Giyili, fare);
            if (PalaVar) Ciz(PalaDugmesi(en), "Palaları ele al", false, fare);
            GUI.Label(new Rect(k.x + Kenar, k.yMax - 36f, k.width - Kenar * 2f, 24f), "Tıkla ya da Enter'a bas  ·  F2 / Esc kapatır", Arayuz.Kucuk);
        }

        void Ciz(Rect r, string yazi, bool vurgulu, Vector2 fare)
        {
            var renk = vurgulu ? Arayuz.Vurgu : new Color(0.24f, 0.27f, 0.35f);
            Arayuz.Doldur(r, r.Contains(fare) ? Color.Lerp(renk, Color.white, 0.18f) : renk, 9f);
            GUI.Label(r, yazi, dugmeYazisi);
        }
    }
}
