using Kaos.Araclar;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.F1
{
    /// <summary>
    /// Haritadaki tek F1 arabasını park yerine koyar, haritada gösterir, yanarsa bir süre sonra yenisini getirir.
    /// T: arabayı, yanmışsa yenisini, yaya oyuncunun yanındaki ilk boş yere çağırır.
    /// </summary>
    public class F1Dunya : MonoBehaviour
    {
        // Oyuncuya göre denenecek yerler: önce tam önü (burun baktığı yöne), sonra yanları ve arkası
        static readonly Vector3[] Boyuna = { new(0f, 0f, 4.8f), new(2.6f, 0f, 1.5f), new(-2.6f, 0f, 1.5f), new(2.6f, 0f, 5f), new(-2.6f, 0f, 5f), new(0f, 0f, 8f), new(2.6f, 0f, -2f), new(-2.6f, 0f, -2f), new(0f, 0f, -4.8f) };
        static readonly Vector3[] Enine = { new(0f, 0f, 3f), new(0f, 0f, 5.5f), new(0f, 0f, -3f) };

        [SerializeField] Arac prefab;
        [SerializeField] Vector3 parkYeri;
        [SerializeField, Tooltip("Burnun baktığı yön, derece.")] float parkYonu;

        readonly Collider[] temas = new Collider[16];
        Arac araba;
        GUIStyle yazi;
        float yanma = -1f;
        float uyariBitis;

        void Start()
        {
            araba = Instantiate(prefab, transform);
            araba.name = prefab.name;
            Koy();
            Minimap.Minimap.Ekle(araba.transform, Minimap.Simge.Yildiz, araba.Ad, new Color(1f, 0.78f, 0.1f));
        }

        void Koy()
        {
            var yer = parkYeri;
            if (Physics.Raycast(yer + Vector3.up * 3f, Vector3.down, out var h, 6f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) && h.rigidbody == null) yer.y = h.point.y;
            araba.Kur(null, yer, Quaternion.Euler(0f, parkYonu, 0f));
        }

        void Update()
        {
            Cagir();
            if (!araba.Yandi) { yanma = -1f; return; }
            if (yanma < 0f) yanma = Time.time;
            if (KaosPlayer.Local == null) return;
            // Oyuncu uzaktaysa 15, yanındaysa 60 saniye sonra: diğer araçlarla aynı kural
            var uzak = (KaosPlayer.Local.transform.position - araba.transform.position).sqrMagnitude > 900f;
            if (Time.time > yanma + (uzak ? 15f : 60f)) Koy();
        }

        // ------------------------------------------------------------ çağırma
        void Cagir()
        {
            var oyuncu = KaosPlayer.Local;
            var k = Keyboard.current;
            if (k == null || !k.tKey.wasPressedThisFrame || oyuncu == null || oyuncu.MenuOpen || !oyuncu.ControlEnabled || Arac.Surulen != null) return;
            if (YerBul(oyuncu.transform, out var yer, out var yon)) araba.Kur(null, yer, yon);
            else uyariBitis = Time.time + 2.5f;
        }

        bool YerBul(Transform oyuncu, out Vector3 yer, out Quaternion yon)
        {
            var bakis = Quaternion.Euler(0f, oyuncu.eulerAngles.y, 0f);
            yon = bakis;
            foreach (var a in Boyuna) if (Uygun(oyuncu.position, yer = oyuncu.position + bakis * a, yon, out yer.y)) return true;
            yon = bakis * Quaternion.Euler(0f, 90f, 0f);
            foreach (var a in Enine) if (Uygun(oyuncu.position, yer = oyuncu.position + bakis * a, yon, out yer.y)) return true;
            yer = default;
            return false;
        }

        /// <summary>Zemin düz mü, araba sığıyor mu, arada duvar var mı?</summary>
        bool Uygun(Vector3 oyuncu, Vector3 yer, Quaternion yon, out float y)
        {
            y = 0f;
            if (!Zemin(yer, out var orta) || Mathf.Abs(orta - oyuncu.y) > 1.2f) return false;
            y = orta;
            foreach (var z in new[] { -1.7f, 1.7f })   // iki dingil
            {
                if (!Zemin(yer + yon * new Vector3(0f, 0f, z), out var uc) || Mathf.Abs(uc - orta) > 0.25f) return false;
                y = Mathf.Max(y, uc);
            }
            yer.y = y;
            var n = Physics.OverlapBoxNonAlloc(yer + Vector3.up * 0.75f, new Vector3(1.02f, 0.42f, 2.75f), temas, yon, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++) if (temas[i].attachedRigidbody != araba.Fizik.Govde) return false;
            return !Physics.Linecast(oyuncu + Vector3.up * 1.2f, yer + Vector3.up * 0.9f, out var h, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) || h.rigidbody == araba.Fizik.Govde;
        }

        bool Zemin(Vector3 p, out float y)
        {
            y = 0f;
            var bas = p + Vector3.up * 1.6f;
            for (var i = 0; i < 3; i++)   // arabanın kendisi zaten oradaysa altına bakılır
            {
                if (!Physics.Raycast(bas, Vector3.down, out var h, 3.2f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) return false;
                if (h.rigidbody == araba.Fizik.Govde) { bas = h.point + Vector3.down * 0.02f; continue; }
                y = h.point.y;
                return h.rigidbody == null && h.normal.y > 0.85f;
            }
            return false;
        }

        void OnGUI()
        {
            if (Time.time > uyariBitis || Event.current.type != EventType.Repaint) return;
            yazi ??= new GUIStyle(GUI.skin.label) { fontSize = 16, alignment = TextAnchor.MiddleCenter };
            var olcek = Screen.height / 720f;
            GUI.matrix = Matrix4x4.Scale(new Vector3(olcek, olcek, 1f));
            var r = new Rect(Screen.width / olcek / 2f - 160f, 600f, 320f, 30f);
            GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, new Color(0.07f, 0.09f, 0.1f, 0.72f), 0f, 8f);
            GUI.Label(r, "Burada araba için yer yok, açığa çık", yazi);
        }
    }
}
