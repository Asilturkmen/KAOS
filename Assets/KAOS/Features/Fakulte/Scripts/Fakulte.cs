using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Fakulte
{
    /// <summary>
    /// Bilgisayar / Yazılım Mühendisliği binasının içi: üç kat, 60 oda. Uzaktayken hiçbir şey çizilmez;
    /// yakındayken koridorlar, bir oda ise yalnızca içindeyken veya kapısı aralıkken görünür.
    /// </summary>
    public class Fakulte : MonoBehaviour
    {
        const float YakinMesafe = 38f, KapiMesafesi = 150f;
        const int OgrenciSayisi = 9;

        static readonly Color[] Montlar =
        {
            new(0.85f, 0.45f, 0.2f), new(0.2f, 0.45f, 0.75f), new(0.35f, 0.6f, 0.35f), new(0.75f, 0.25f, 0.3f), new(0.55f, 0.4f, 0.7f), new(0.9f, 0.75f, 0.3f), new(0.25f, 0.6f, 0.62f), new(0.8f, 0.8f, 0.82f), new(0.35f, 0.36f, 0.42f),
        };
        // koridorların ortası, bina ekseninde; öğrenciler burada gidip gelir
        static readonly Vector2[] Yol = { new(13.4f, 59f), new(13.4f, 32f), new(24f, 31.8f), new(29f, 29f), new(31.5f, 26f), new(31.5f, 14f), new(58.5f, 14f) };

        [SerializeField] TextAsset veri;
        [SerializeField] GameObject mobilya;
        [SerializeField] Bolge[] bolgeler;
        [SerializeField] Kapi[] kapilar;
        [SerializeField] Bilgisayar bilgisayar;
        [SerializeField] Ogrenci ogrenci;
        [SerializeField] AnimationClip oturma;

        readonly Dictionary<string, Mesh> modeller = new();
        readonly Dictionary<string, Veri.Esya> esyalar = new();
        readonly List<Ogrenci> ogrenciler = new();
        readonly List<(Vector3 Yer, string Yazi)> balonlar = new();
        Renderer[] disKapilar;
        Transform oturus;
        Koltuk oyuncuKoltugu;
        bool kapiGorunur = true;
        bool silahCek;
        GUIStyle yazi;

        public Veri Veri { get; private set; }
        public Bilgisayar Bilgisayar => bilgisayar;
        public IReadOnlyList<Bolge> Bolgeler => bolgeler;
        public Mesh Model(string ad) => modeller[ad];
        public Veri.Esya Esya(string ad) => esyalar[ad];

        void Awake()
        {
            Veri = JsonUtility.FromJson<Veri>(veri.text);
            foreach (var f in mobilya.GetComponentsInChildren<MeshFilter>(true)) modeller[f.sharedMesh.name] = f.sharedMesh;
            foreach (var e in Veri.esya) esyalar[e.ad] = e;
            for (var i = 0; i < bolgeler.Length; i++)
            {
                bolgeler[i].Kur(this, Veri.bolge[i]);
                bolgeler[i].Goster(false);
            }
            var dis = new List<Renderer>();
            foreach (var k in kapilar)
            {
                if (k.Bolge != null) k.Bolge.KapiEkle(k);
                if (k.DisKapi) dis.Add(k.GetComponent<Renderer>());
            }
            disKapilar = dis.ToArray();
            oturus = new GameObject("Oturus").transform;
            oturus.SetParent(transform, false);
        }

        void Update()
        {
            balonlar.Clear();
            var kamera = Camera.main;
            if (kamera == null) return;
            var p = transform.InverseTransformPoint(kamera.transform.position);
            var uzaklik = new Vector2(Mathf.Max(0f, -p.x, p.x - 61f), Mathf.Max(0f, -p.z, p.z - 61f)).magnitude;

            if (kapiGorunur != uzaklik < KapiMesafesi)
            {
                kapiGorunur = !kapiGorunur;
                foreach (var r in disKapilar) r.enabled = kapiGorunur;
            }
            var yakin = uzaklik < YakinMesafe && p.y < 14f;
            var kat = p.y < Veri.kat[1].alt - 0.1f ? 0 : p.y < Veri.kat[2].alt - 0.1f ? 1 : 2;
            var iceride = false;
            var q = new Vector2(p.x, p.z);
            foreach (var b in bolgeler) iceride |= yakin && b.Kat == kat && b.Icinde(q);
            foreach (var b in bolgeler)
            {
                var gor = yakin && (b.Koridor ? b.Kat == 0 || iceride && Mathf.Abs(b.Kat - kat) <= 1 : b.KapisiAralik || iceride && b.Kat == kat && b.Icinde(q));
                if (gor == b.Gorunur) continue;
                b.Goster(gor);
                if (gor) Doldur(b);
                else Bosalt(b);
            }
            if (yakin && ogrenciler.Count < OgrenciSayisi && KaosPlayer.Local != null) OgrenciEkle();

            if (oyuncuKoltugu != null && !KaosPlayer.Local.IsSeated)
            {
                oyuncuKoltugu.Dolu = false;
                oyuncuKoltugu = null;
                bilgisayar.Kalk();
                if (silahCek) KaosPlayer.Local.Weapons.Draw();
                silahCek = false;
            }
        }

        public void Otur(KaosPlayer oyuncu, Bolge bolge, Koltuk k)
        {
            oturus.SetLocalPositionAndRotation(k.Yer, Quaternion.Euler(0f, k.Aci, 0f));
            oyuncuKoltugu = k;
            k.Dolu = true;
            oyuncu.Sit(oturus, oturma);
            silahCek = k.Bilgisayar && oyuncu.Weapons.Current != null;   // silah ekranı kapatmasın, kalkınca geri gelir
            if (silahCek) oyuncu.Weapons.Holster();
            bilgisayar.Otur(k);
        }

        // ------------------------------------------------ öğrenciler
        void OgrenciEkle()
        {
            var o = Instantiate(ogrenci, transform);
            o.Boya(Montlar[ogrenciler.Count % Montlar.Length]);
            o.Birak();
            ogrenciler.Add(o);
            foreach (var b in bolgeler)
                if (b.Gorunur && !ogrenciler.Exists(x => x.Bolge == b)) Doldur(b);
        }

        Ogrenci BosOgrenci() => ogrenciler.Find(o => o.Bolge == null);

        void Doldur(Bolge b)
        {
            if (b.Tip is "wc" or "depo" or "sunucu" or "fotokopi") return;
            var alt = Veri.kat[b.Kat].alt;
            if (b.Koridor)
            {
                var yol = System.Array.ConvertAll(Yol, n => new Vector3(n.x, alt, n.y));
                BosOgrenci()?.Yurut(b, yol, b.Kat == 0 ? 2 : Random.Range(0, yol.Length));
                if (b.Kat != 0) return;
                BosOgrenci()?.Durdur(b, new Vector3(35.0f, alt, 35.4f), 70f, false);
                BosOgrenci()?.Durdur(b, new Vector3(36.1f, alt, 35.8f), 250f, false);
                return;
            }
            var kisi = b.Tip is "derslik" or "amfi" or "seminer" or "pclab" ? 4 : b.Tip is "ofis" or "baskan" ? 1 : 2;
            if (b.Tip is "derslik" or "amfi" or "seminer" && TahtaOnu(b, out var yer, out var aci)) BosOgrenci()?.Durdur(b, yer, aci, true);
            var bas = b.Koltuklar.Count > 0 ? Random.Range(0, b.Koltuklar.Count) : 0;
            for (var i = 0; i < kisi && b.Koltuklar.Count > kisi; i++)
            {
                var k = b.Koltuklar[(bas + i * Mathf.Max(1, b.Koltuklar.Count / kisi)) % b.Koltuklar.Count];
                var o = k.Dolu ? null : BosOgrenci();
                if (o != null) o.Oturt(b, k, !k.Bilgisayar && Random.value < 0.35f);
            }
        }

        /// <summary>Hocanın yeri: ilk perdenin veya tahtanın önü, yüzü sınıfa.</summary>
        bool TahtaOnu(Bolge b, out Vector3 yer, out float aci)
        {
            foreach (var y in Veri.yer)
                if (y.b == b.Kod && (y.e.StartsWith("Tahta") || y.e.StartsWith("Perde")))
                {
                    aci = y.a;
                    yer = new Vector3(y.p[0], y.p[2], y.p[1]) + Quaternion.Euler(0f, y.a, 0f) * new Vector3(0.9f, 0f, 0.75f);
                    return true;
                }
            (yer, aci) = (default, 0f);
            return false;
        }

        void Bosalt(Bolge b)
        {
            foreach (var o in ogrenciler) if (o.Bolge == b) o.Birak();
        }

        // ------------------------------------------------ konuşma balonu
        public void Balon(Vector3 yer, string soz) => balonlar.Add((yer, soz));

        void OnGUI()
        {
            if (balonlar.Count == 0 || Event.current.type != EventType.Repaint) return;
            yazi ??= new GUIStyle(GUI.skin.label) { fontSize = 15, alignment = TextAnchor.MiddleCenter, wordWrap = true };
            var olcek = Screen.height / 720f;
            GUI.matrix = Matrix4x4.Scale(new Vector3(olcek, olcek, 1f));
            var kamera = Camera.main;
            if (kamera == null) return;
            foreach (var (yer, soz) in balonlar)
            {
                var p = kamera.WorldToScreenPoint(yer);
                if (p.z < 0.2f || p.z > 12f) continue;
                var icerik = new GUIContent(soz);
                var en = Mathf.Min(250f, yazi.CalcSize(icerik).x + 24f);
                var boy = yazi.CalcHeight(icerik, en - 16f) + 12f;
                var r = new Rect(p.x / olcek - en / 2f, (Screen.height - p.y) / olcek - boy, en, boy);
                GUI.color = new Color(0.08f, 0.09f, 0.12f, 0.82f);
                GUI.DrawTexture(r, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, GUI.color, 0f, 8f);
                GUI.color = Color.white;
                GUI.Label(new Rect(r.x + 8f, r.y, r.width - 16f, r.height), icerik, yazi);
            }
        }
    }
}
