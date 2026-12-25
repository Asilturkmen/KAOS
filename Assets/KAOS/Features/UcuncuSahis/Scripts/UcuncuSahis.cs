using System.Collections.Generic;
using Kaos.Kumarhane;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.UcuncuSahis
{
    /// <summary>
    /// Üçüncü şahıs kamera: B ile açılır kapanır, seçim saklanır. Kamera yalnızca çizimden hemen önce omuz arkasına taşınır, kare başında
    /// göze geri döner. Böylece nişan, silah ve "E" bakışı hep gözden hesaplanır, ortak oyuncu koduna dokunulmaz.
    /// </summary>
    [DefaultExecutionOrder(-500)]
    public class UcuncuSahis : MonoBehaviour
    {
        const string Anahtar = "kaos.kamera.ucuncu";
        const float Uzaklik = 2.9f, NisanUzakligi = 1.45f, Yan = 0.52f, Yukari = 0.14f, Yaricap = 0.2f;
        /// <summary>Kamera bundan yakınsa gövde görüşü kapatır, birinci şahıstaki gibi gizlenir.</summary>
        const float GizlemeUzakligi = 0.75f;

        readonly RaycastHit[] vurus = new RaycastHit[12];
        readonly List<Renderer> eldekiler = new();
        KaosPlayer oyuncu;
        Transform koltuk;
        Vector3 gozYeri;
        Quaternion gozYonu;
        float uzak, yan, tersMesafe = 0.05f;
        bool istenen, tasindi, gizli, masada;
        GUIStyle dugme;

        /// <summary>Şu an omuz arkasından mı çiziliyor?</summary>
        public static bool Acik { get; private set; }

        void Awake() => istenen = PlayerPrefs.GetInt(Anahtar, 0) == 1;

        void OnDisable()
        {
            GeriKoy();
            if (oyuncu != null) Birak();
        }

        void Update()
        {
            GeriKoy();
            var k = Keyboard.current;
            if (oyuncu != null && !oyuncu.MenuOpen && oyuncu.ControlEnabled && k != null && k.bKey.wasPressedThisFrame) Degistir();
        }

        void Degistir()
        {
            istenen = !istenen;
            PlayerPrefs.SetInt(Anahtar, istenen ? 1 : 0);
        }

        void GeriKoy()
        {
            if (!tasindi) return;
            tasindi = false;
            if (oyuncu != null) oyuncu.View.transform.SetLocalPositionAndRotation(gozYeri, gozYonu);
        }

        void LateUpdate()
        {
            if (oyuncu != KaosPlayer.Local) { oyuncu = KaosPlayer.Local; Acik = false; }
            if (oyuncu == null || !oyuncu.ControlEnabled) return;
            if (oyuncu.transform.parent != koltuk)
            {
                // kumar masasında kartlar gözden okunur
                koltuk = oyuncu.transform.parent;
                masada = koltuk != null && koltuk.GetComponentInParent<MasaKoltugu>() != null;
            }
            var ac = istenen && !masada;
            if (ac != Acik)
            {
                if (ac) { Acik = true; uzak = 0.3f; yan = 0f; gizli = true; }
                else Birak();
            }
            if (Acik) Tasi(Time.deltaTime);
        }

        void Birak()
        {
            Acik = false;
            gizli = false;
            oyuncu.Character.SetFirstPerson(true);
            EldekiniGizle(false);
        }

        void Tasi(float dt)
        {
            var kam = oyuncu.View.transform;
            gozYeri = kam.localPosition;
            gozYonu = kam.localRotation;
            tasindi = true;

            var goz = kam.position;
            var bakis = kam.forward;
            var yon = Quaternion.LookRotation(bakis, Mathf.Abs(bakis.y) > 0.999f ? oyuncu.transform.forward : Vector3.up);
            var nisan = oyuncu.Weapons.Current != null && oyuncu.Weapons.Current.IsAiming;

            var omuz = goz + Vector3.up * Yukari;
            var sag = yon * Vector3.right;
            yan = PlayerView.Damp(yan, Yan, 10f, dt);
            var yanBos = Mathf.Min(yan, Engel(omuz, sag, Yan));
            omuz += sag * yanBos;
            uzak = PlayerView.Damp(uzak, nisan ? NisanUzakligi : Uzaklik, 9f, dt);
            uzak = Mathf.Min(uzak, Engel(omuz, -bakis, uzak));
            var yer = omuz - bakis * uzak;

            // Nişangâh gözün baktığı noktanın üstünde kalsın: mermi oradan çıkar
            var mesafe = Physics.Raycast(goz, bakis, out var h, 300f, ~0, QueryTriggerInteraction.Ignore) ? h.distance : 300f;
            tersMesafe = PlayerView.Damp(tersMesafe, 1f / Mathf.Max(mesafe, 2.5f), 16f, dt);
            kam.SetPositionAndRotation(yer, Quaternion.LookRotation(goz + bakis / tersMesafe - yer, yon * Vector3.up));

            var yakin = (yer - goz).magnitude < GizlemeUzakligi;
            if (yakin != gizli || dt == 0f)
            {
                gizli = yakin;
                oyuncu.Character.SetFirstPerson(yakin);
            }
            EldekiniGizle(true);
        }

        /// <summary>Kameranın önündeki kollar ve silah: gövdenin elinde zaten aynısı var.</summary>
        void EldekiniGizle(bool gizle)
        {
            oyuncu.View.GetComponentsInChildren(true, eldekiler);
            foreach (var r in eldekiler) r.forceRenderingOff = gizle;
        }

        float Engel(Vector3 bas, Vector3 dogrultu, float istenenYol)
        {
            var n = Physics.SphereCastNonAlloc(bas, Yaricap, dogrultu, vurus, istenenYol, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            var yol = istenenYol;
            for (var i = 0; i < n; i++)
            {
                var c = vurus[i].collider;
                if (vurus[i].distance <= 0f || c.attachedRigidbody != null || c is CharacterController) continue;
                yol = Mathf.Min(yol, vurus[i].distance);
            }
            return yol;
        }

        void OnGUI()
        {
            if (oyuncu == null) return;
            var eski = GUI.matrix;
            var olcek = Screen.height / 720f;
            GUI.matrix = Matrix4x4.Scale(new Vector3(olcek, olcek, 1f));
            var orta = new Vector2(Screen.width / olcek / 2f, 360f);
            if (oyuncu.MenuOpen)
            {
                dugme ??= new GUIStyle(GUI.skin.button) { fontSize = 14 };
                if (GUI.Button(new Rect(orta.x - 170f, 530f, 340f, 32f), istenen ? "Kamera: Üçüncü şahıs  (B)" : "Kamera: Birinci şahıs  (B)", dugme)) Degistir();
            }
            else if (Acik && oyuncu.ControlEnabled && Event.current.type == EventType.Repaint && oyuncu.Weapons.Current != null && oyuncu.Weapons.Current.IsAiming)
            {
                // Ortak ekran nişandayken işareti gizler, burada gez arpacık olmadığı için gerekir
                Cizgi(new Rect(orta.x - 1.5f, orta.y - 1.5f, 3f, 3f));
                Cizgi(new Rect(orta.x - 11f, orta.y - 1f, 6f, 2f));
                Cizgi(new Rect(orta.x + 5f, orta.y - 1f, 6f, 2f));
            }
            GUI.matrix = eski;
        }

        static void Cizgi(Rect r) => GUI.DrawTexture(r, Texture2D.whiteTexture);
    }
}
