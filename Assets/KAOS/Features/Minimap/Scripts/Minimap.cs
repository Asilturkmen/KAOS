using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Minimap
{
    public enum Simge { Nokta, Otobus, Kahve, Bayrak, Yildiz, Araba }

    /// <summary>
    /// Sağ üstteki yuvarlak harita ve M ile açılan büyük harita. Kendi özelliğini haritada göstermek için:
    /// <c>Minimap.Ekle(transform, Simge.Nokta, "Uzaylı", Color.green)</c>. Obje yok olunca işaret de silinir.
    /// </summary>
    public class Minimap : MonoBehaviour
    {
        public class Isaret
        {
            public Vector3 Yer;
            public Transform Takip;
            public Simge Simge;
            public string Ad;
            public Color Renk;
            /// <summary>Harita dışında kalınca kenarda göster.</summary>
            public bool Kenarda;
            internal bool Takipli;
        }

        struct Bina { public string ad; public Vector2 yer; public float yaricap; }

        const float Dunya = KaosGame.WorldSize;
        static readonly List<Isaret> isaretler = new();
        readonly List<(Simge, Vector2)> cizilen = new();

        [SerializeField] Texture2D harita;
        [SerializeField] Material malzeme;
        [SerializeField] TextAsset yerler;
        [SerializeField] Texture2D ok;
        [SerializeField] Texture2D[] simgeler;
        [SerializeField, Tooltip("Ekran yüksekliğine oran.")] float boy = 0.25f;
        [SerializeField] float yayaYaricapi = 75f;
        [SerializeField] float aracYaricapi = 190f;

        static readonly int Merkez = Shader.PropertyToID("_Merkez"), Donus = Shader.PropertyToID("_Donus"), Yuvarlak = Shader.PropertyToID("_Yuvarlak"), Kalin = Shader.PropertyToID("_Kalin");
        readonly List<Bina> binalar = new();
        GUIStyle yazi, etiket;
        float yaricap;
        bool buyuk;
        string yerAdi = "";
        float yerSaati;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla() => isaretler.Clear();

        /// <summary>Hareket eden bir objeyi haritada gösterir.</summary>
        public static Isaret Ekle(Transform takip, Simge simge, string ad = null, Color? renk = null, bool kenarda = false)
        {
            var i = new Isaret { Takip = takip, Takipli = true, Simge = simge, Ad = ad, Renk = renk ?? Color.white, Kenarda = kenarda };
            isaretler.Add(i);
            return i;
        }

        /// <summary>Sabit bir noktayı haritada gösterir.</summary>
        public static Isaret Ekle(Vector3 yer, Simge simge, string ad = null, Color? renk = null, bool kenarda = false)
        {
            var i = new Isaret { Yer = yer, Simge = simge, Ad = ad, Renk = renk ?? Color.white, Kenarda = kenarda };
            isaretler.Add(i);
            return i;
        }

        public static void Sil(Isaret isaret) => isaretler.Remove(isaret);

        void Awake()
        {
            yaricap = yayaYaricapi;
            malzeme = new Material(malzeme);
            foreach (var satir in yerler.text.Split('\n'))
            {
                var a = satir.Trim().Split('|');
                if (a.Length < 4) continue;
                float F(int i) => float.Parse(a[i], CultureInfo.InvariantCulture);
                binalar.Add(new Bina { ad = a[0], yer = new Vector2(F(1), F(2)), yaricap = Mathf.Sqrt(F(3) / Mathf.PI) });
            }
            Ekle(Vector3.zero, Simge.Kahve, "Kafe", kenarda: true);
        }

        void Start() { if (KaosPlayer.Local != null) Ekle(KaosPlayer.Local.transform.position, Simge.Bayrak, "Başlangıç"); }

        void OnDestroy() => Destroy(malzeme);

        void Update()
        {
            var o = KaosPlayer.Local;
            if (o == null) return;
            if (Keyboard.current != null && Keyboard.current.mKey.wasPressedThisFrame && !o.MenuOpen) buyuk = !buyuk;
            // Araçta oyuncunun kontrolü kapalıdır, o zaman daha geniş alan görünür
            yaricap = PlayerView.Damp(yaricap, o.ControlEnabled ? yayaYaricapi : aracYaricapi, 2.5f, Time.deltaTime);
            if (Time.time < yerSaati) return;
            yerSaati = Time.time + 0.4f;
            isaretler.RemoveAll(i => i.Takipli && i.Takip == null);
            var p = new Vector2(o.transform.position.x, o.transform.position.z);
            yerAdi = p.magnitude < 30f ? "Kafe" : "";
            var en = 16f;
            foreach (var b in binalar)
            {
                var u = Vector2.Distance(p, b.yer) - b.yaricap;
                if (u < en) { en = u; yerAdi = b.ad; }
            }
        }

        void OnGUI()
        {
            var o = KaosPlayer.Local;
            if (o == null || o.MenuOpen || Event.current.type != EventType.Repaint) return;
            GUI.depth = buyuk ? -50 : 0;   // büyük harita nişangâhın ve can çubuğunun üstünde
            var olcek = Screen.height / 720f;
            yazi ??= new GUIStyle(GUI.skin.label) { alignment = TextAnchor.UpperCenter, wordWrap = true };
            yazi.fontSize = Mathf.RoundToInt(14f * olcek);
            etiket ??= new GUIStyle(GUI.skin.label) { alignment = TextAnchor.MiddleCenter, wordWrap = true };
            etiket.fontSize = Mathf.RoundToInt(10f * olcek);
            var kam = Camera.main;
            var yon = kam != null ? kam.transform.eulerAngles.y : o.transform.eulerAngles.y;
            if (buyuk) BuyukHarita(o.transform, yon, olcek);
            else KucukHarita(o.transform, yon, olcek);
        }

        void KucukHarita(Transform o, float yon, float olcek)
        {
            var b = Mathf.Round(Screen.height * boy);
            var r = new Rect(Screen.width - b - 18f * olcek, 18f * olcek, b, b);
            Ciz(r, o.position, yaricap, yon, true);
            cizilen.Clear();
            foreach (var i in isaretler)
            {
                if (i.Takipli && i.Takip == null) continue;
                var d = Dondur(Fark(i, o.position), yon) / yaricap;
                var u = d.magnitude;
                if (u > 0.9f) { if (!i.Kenarda) continue; d *= 0.9f / u; }
                var c = r.center + new Vector2(d.x, -d.y) * b * 0.5f;
                if (Bos(i, c, 20f * olcek)) Simgele(i, c, 19f * olcek);
            }
            var k = Dondur(Vector2.up, yon);
            Yaz(new Rect(r.center.x + k.x * b * 0.5f - 12f * olcek, r.center.y - k.y * b * 0.5f - 11f * olcek, 24f * olcek, 22f * olcek), "K", yazi, new Color(1f, 0.45f, 0.35f));
            OkCiz(r.center, Mathf.DeltaAngle(yon, o.eulerAngles.y), 24f * olcek);
            if (yerAdi.Length > 0) Yaz(new Rect(r.x - 40f * olcek, r.yMax + 6f * olcek, b + 58f * olcek, 60f * olcek), yerAdi, yazi, Color.white);
        }

        void BuyukHarita(Transform o, float yon, float olcek)
        {
            var b = Screen.height * 0.92f;
            var r = new Rect((Screen.width - b) / 2f, Screen.height * 0.04f, b, b);
            GUI.DrawTexture(new Rect(0f, 0f, Screen.width, Screen.height), Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, new Color(0f, 0f, 0f, 0.55f), 0f, 0f);
            var merkez = new Vector3(230f, 0f, 90f);   // kampüs ve kafe birlikte sığar
            const float alan = 880f;
            Ciz(r, merkez, alan, 0f, false);
            Vector2 E(Vector2 p) => r.center + new Vector2(p.x - merkez.x, -(p.y - merkez.z)) / alan * b * 0.5f;
            var dolu = new List<Rect>();
            foreach (var x in binalar)   // büyükten küçüğe sıralı; çakışan ad yazılmaz
            {
                var c = E(x.yer);
                var en = 96f * olcek;
                var h = etiket.CalcHeight(new GUIContent(x.ad), en);
                var k = new Rect(c.x - en / 2f, c.y - h / 2f, en, h);
                if (!r.Contains(k.min) || !r.Contains(k.max) || dolu.Exists(q => q.Overlaps(k))) continue;
                dolu.Add(k);
                Yaz(k, x.ad, etiket, Color.white);
            }
            cizilen.Clear();
            foreach (var i in isaretler)
            {
                if (i.Takipli && i.Takip == null) continue;
                var c = E(Fark(i, Vector3.zero));
                if (r.Contains(c) && Bos(i, c, 15f * olcek)) Simgele(i, c, 17f * olcek);
            }
            var ben = E(new Vector2(o.position.x, o.position.z));
            if (r.Contains(ben)) OkCiz(ben, o.eulerAngles.y, 26f * olcek);
            Yaz(new Rect(r.x, r.yMax - 26f * olcek, b, 24f * olcek), "M: kapat", yazi, new Color(1f, 1f, 1f, 0.8f));
        }

        void Ciz(Rect r, Vector3 merkez, float alan, float yon, bool yuvarlak)
        {
            var a = yon * Mathf.Deg2Rad;
            malzeme.SetVector(Merkez, new Vector4(merkez.x / Dunya + 0.5f, merkez.z / Dunya + 0.5f, alan / Dunya, 0f));
            malzeme.SetVector(Donus, new Vector4(Mathf.Cos(a), Mathf.Sin(a), 0f, 0f));
            malzeme.SetFloat(Yuvarlak, yuvarlak ? 1f : 0f);
            malzeme.SetFloat(Kalin, 2f / r.width);
            Graphics.DrawTexture(r, harita, malzeme);
        }

        static Vector2 Fark(Isaret i, Vector3 p) { var y = i.Takipli ? i.Takip.position : i.Yer; return new Vector2(y.x - p.x, y.z - p.z); }

        /// <summary>Dünya farkını, bakılan yön yukarı gelecek şekilde çevirir.</summary>
        static Vector2 Dondur(Vector2 d, float yon)
        {
            var a = yon * Mathf.Deg2Rad;
            return new Vector2(d.x * Mathf.Cos(a) - d.y * Mathf.Sin(a), d.x * Mathf.Sin(a) + d.y * Mathf.Cos(a));
        }

        /// <summary>Aynı simgeden biri hemen yanda çizildiyse yenisini çizme, park yerinde üst üste binmesinler.</summary>
        bool Bos(Isaret i, Vector2 c, float ara)
        {
            foreach (var (s, y) in cizilen) if (s == i.Simge && (y - c).sqrMagnitude < ara * ara) return false;
            cizilen.Add((i.Simge, c));
            return true;
        }

        void Simgele(Isaret i, Vector2 c, float b)
        {
            if (i.Simge == Simge.Nokta) b *= 0.7f;
            GUI.DrawTexture(new Rect(c.x - b / 2f, c.y - b / 2f, b, b), simgeler[(int)i.Simge], ScaleMode.ScaleToFit, true, 0f, i.Renk, 0f, 0f);
        }

        void OkCiz(Vector2 c, float aci, float b)
        {
            var eski = GUI.matrix;
            GUIUtility.RotateAroundPivot(aci, c);
            GUI.DrawTexture(new Rect(c.x - b / 2f, c.y - b / 2f, b, b), ok);
            GUI.matrix = eski;
        }

        static void Yaz(Rect r, string metin, GUIStyle s, Color renk)
        {
            var eski = GUI.color;
            GUI.color = new Color(0f, 0f, 0f, renk.a * 0.75f);
            foreach (var d in new[] { new Vector2(1.3f, 1.3f), new Vector2(-1.1f, 1.1f), new Vector2(0f, -1.2f) }) GUI.Label(new Rect(r.position + d, r.size), metin, s);
            GUI.color = renk;
            GUI.Label(r, metin, s);
            GUI.color = eski;
        }
    }
}
