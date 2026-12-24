using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Kafe
{
    /// <summary>KAOS Kahve'nin merkezi: eşya prefab'ları, sesler, ekrandaki mesajlar ve bahşiş.</summary>
    public class Kafe : MonoBehaviour
    {
        [SerializeField] EldekiEsya[] eldekiler;
        [SerializeField] EsyaGorunumu[] gorunumler;
        [SerializeField] LatteArt latteArt;

        [Header("Sesler")]
        [SerializeField] AudioClip koy;
        [SerializeField] internal AudioClip yudum;
        [SerializeField] internal AudioClip isir;
        [SerializeField] internal AudioClip zil;
        [SerializeField] internal AudioClip tik;
        [SerializeField] internal AudioClip dokme;

        static readonly string[] Fallar =
        {
            "Fincanda bir araba görüyorum... Fren tutmuyor.",
            "Üç vakte kadar gökten bir şey düşecek. Üç gün mü, üç saniye mi, belli değil.",
            "Bir uzaylı seni düşünüyor. Niyeti belirsiz.",
            "Kısmetin açık. Emniyet kilidin de açık, dikkat et.",
            "Dağların arkasından bir haber geliyor. Haber yanlış.",
            "Uzun bir yol var, hep kayarak gideceksin.",
            "Arkadaşlarından biri yakında oyunu bozacak. Sen de çok güleceksin.",
            "Fincanın dibinde bir kuş var. Kuş da kahve istiyor.",
            "Büyük bir patlama görüyorum. Sen iyisin, araban değil.",
            "Kalbin kabarmış. Latte art'ın da kabarsın.",
            "Yakında zengin olacaksın. Bahşiş kavanozundan uzak dur.",
            "Dört kişi görüyorum. Hiçbiri plana uymuyor.",
        };

        struct Balon
        {
            public Vector3 Yer;
            public string Yazi;
            public float Alfa;
        }

        readonly List<Balon> balonlar = new();
        string mesaj;
        float mesajBiter;
        int sonFal = -1;
        GUIStyle orta;
        GUIStyle kutu;

        public static Kafe Instance { get; private set; }
        public LatteArt LatteArt => latteArt;
        public int Bahsis { get; private set; }

        /// <summary>Oyuncunun elindeki kafe eşyası, yoksa null.</summary>
        public static Esya Eldeki => (KaosPlayer.Local.Weapons.Carried as EldekiEsya)?.Esya;
        /// <summary>Elinde başka bir özelliğin eşyası varsa kafe karışmaz.</summary>
        public static bool ElBos => KaosPlayer.Local.Weapons.Carried == null;

        void Awake()
        {
            Instance = this;
            // İçerideki yüzlerce parça uzaktan seçilmiyor: 42 m'den sonra müşteri ve bardaklar, 70 m'den sonra mobilya çizilmez.
            // Küçük parçaların gölgesi görünmüyor ama kafeyi iki kat pahalı yapıyordu, yalnızca bina ve mobilya gölge düşürür.
            var hepsi = new List<Renderer>();
            var mobilya = new List<Renderer>();
            foreach (var r in GetComponentsInChildren<Renderer>())
            {
                if (r.name == "Bina" || r is ParticleSystemRenderer) continue;
                hepsi.Add(r);
                if (r.name == "Ic" || r.name == "Camlar") mobilya.Add(r);
                else r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            var l = gameObject.AddComponent<LODGroup>();
            l.SetLODs(new[] { new LOD(0.5f, hepsi.ToArray()), new LOD(0.3f, mobilya.ToArray()) });
            l.localReferencePoint = Vector3.up * 2f;
            l.size = 16f;
        }

        public void Ver(Esya esya)
        {
            KaosPlayer.Local.Weapons.Carry(System.Array.Find(eldekiler, e => e.Tur == esya.Tur)).Kur(esya);
        }

        /// <summary>Eldeki eşyayı alır, el boş kalır.</summary>
        public Esya Al()
        {
            var esya = Eldeki;
            KaosPlayer.Local.Weapons.Release();
            Cal(koy, 0.6f);
            return esya;
        }

        public EsyaGorunumu Goster(Esya esya, Transform yer, bool tabakli = false)
        {
            var gorunum = Instantiate(System.Array.Find(gorunumler, g => g.Tur == esya.Tur), yer);
            gorunum.Kur(esya, tabakli);
            return gorunum;
        }

        public void Cal(AudioClip clip, float volume = 0.8f) => KaosPlayer.Local.Sounds.Play(clip, volume, 0.06f);

        public void Mesaj(string yazi, float sure = 3.5f)
        {
            mesaj = yazi;
            mesajBiter = Time.time + sure;
        }

        public void BahsisVer(int miktar)
        {
            Bahsis += miktar;
            Cal(zil, 0.6f);
        }

        public void FalBak()
        {
            int fal;
            do fal = Random.Range(0, Fallar.Length);
            while (fal == sonFal);
            sonFal = fal;
            Cal(koy, 0.7f);
            Mesaj($"Falın: {Fallar[fal]}", 8f);
        }

        /// <summary>Bu karede dünyadaki bir noktanın üstünde yazı gösterir. Her kare çağrılmalı.</summary>
        public void BalonGoster(Vector3 yer, string yazi, float menzil = 9f)
        {
            var kamera = Camera.main;
            if (kamera == null) return;
            var uzaklik = Vector3.Distance(kamera.transform.position, yer);
            var alfa = Mathf.Clamp01((menzil - uzaklik) / 1.5f);
            if (alfa > 0f) balonlar.Add(new Balon { Yer = yer, Yazi = yazi, Alfa = alfa });
        }

        void OnGUI()
        {
            if (Event.current.type != EventType.Repaint) return;
            orta ??= new GUIStyle(GUI.skin.label) { fontSize = 20, alignment = TextAnchor.MiddleCenter, wordWrap = true };
            kutu ??= new GUIStyle(GUI.skin.label) { fontSize = 15, alignment = TextAnchor.MiddleCenter, wordWrap = true };

            var scale = Screen.height / 720f;
            GUI.matrix = Matrix4x4.Scale(new Vector3(scale, scale, 1f));
            var en = Screen.width / scale;
            var kamera = Camera.main;
            if (kamera != null && !latteArt.Acik)
                foreach (var b in balonlar)
                {
                    var p = kamera.WorldToScreenPoint(b.Yer);
                    if (p.z < 0.2f) continue;
                    var boy = kutu.CalcSize(new GUIContent(b.Yazi));
                    var genislik = Mathf.Min(boy.x, 230f);
                    var yukseklik = kutu.CalcHeight(new GUIContent(b.Yazi), genislik);
                    Yaz(new Rect(p.x / scale - genislik / 2f, 720f - p.y / scale - yukseklik, genislik, yukseklik), b.Yazi, kutu, b.Alfa);
                }
            balonlar.Clear();

            if (Time.time >= mesajBiter) return;
            var h = orta.CalcHeight(new GUIContent(mesaj), 620f);
            var w = Mathf.Min(620f, orta.CalcSize(new GUIContent(mesaj)).x);
            Yaz(new Rect(en / 2f - w / 2f, 96f, w, h), mesaj, orta, Mathf.Clamp01((mesajBiter - Time.time) * 2f));
        }

        static void Yaz(Rect r, string yazi, GUIStyle stil, float alfa)
        {
            var arka = new Rect(r.x - 14f, r.y - 7f, r.width + 28f, r.height + 14f);
            GUI.DrawTexture(arka, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, new Color(0.07f, 0.09f, 0.10f, 0.82f * alfa), 0f, 9f);
            var renk = GUI.color;
            GUI.color = new Color(1f, 0.95f, 0.86f, alfa);
            GUI.Label(r, yazi, stil);
            GUI.color = renk;
        }
    }
}
