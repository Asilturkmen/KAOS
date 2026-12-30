using System;
using System.Collections.Generic;
using Kaos.Online;
using UnityEngine;

namespace Kaos.Karakter
{
    /// <summary>
    /// Oynanabilir karakterler. Menüdeki "Karakter" sayfasından seçilir, seçim saklanır, online'da herkes seçtiğin karakteri görür.
    /// Yeni karakter: KarakterKur.Liste'ye satır ekle, menüden "KAOS/Karakterleri kur" çalıştır.
    /// </summary>
    public class Karakterler : MonoBehaviour
    {
        [Serializable]
        public class Kisi
        {
            public string ad, unvan;
            [TextArea] public string tanim;
            public KaosCharacter prefab;
            public Texture2D resim;
            public Color kol = Color.white, ten = Color.white;
            [Tooltip("Kısa kollu: birinci şahısta kol çıplak görünür.")] public bool kisaKol;
        }

        const string Anahtar = "kaos.karakter";
        const byte Paket = 155;

        [SerializeField] Kisi[] kisiler;

        public static Karakterler Ornek { get; private set; }
        public Kisi Secili => kisiler[secili];
        public event Action Degisti;

        readonly Dictionary<ulong, int> digerleri = new();
        readonly Dictionary<ulong, KaosCharacter> giydirilen = new();
        KaosPlayer oyuncu;
        OnlineSistemi ag;
        int secili, giyilen = -1;
        float bildirme;
        int sonSayi;
        GUIStyle isim, alt, metin;

        void Awake()
        {
            if (kisiler == null || kisiler.Length == 0) return;
            Ornek = this;
            secili = Mathf.Clamp(PlayerPrefs.GetInt(Anahtar, 0), 0, kisiler.Length - 1);
            KaosMenu.SayfaEkle("Karakter", Sayfa);
        }

        void OnDestroy() { if (ag) ag.OzelGeldi -= Geldi; }

        public void Sec(int no)
        {
            no = Mathf.Clamp(no, 0, kisiler.Length - 1);
            if (no == secili) return;
            secili = no;
            PlayerPrefs.SetInt(Anahtar, no);
            bildirme = 0f;
        }

        void Update()
        {
            if (!oyuncu) { oyuncu = KaosPlayer.Local; giyilen = -1; }
            // otururken, araçtayken ve ölüyken gövde değişmez, kalkınca değişir
            if (oyuncu && giyilen != secili && !oyuncu.IsSeated && oyuncu.ControlEnabled && !oyuncu.Health.IsDead && kisiler[secili].prefab)
            {
                giyilen = secili;
                oyuncu.SetCharacter(kisiler[secili].prefab);
                Bacak.Ekle(oyuncu.Character);
                Degisti?.Invoke();
            }
            AgIsle();
        }

        // ------------------------------------------------------------ online
        void AgIsle()
        {
            if (!ag)
            {
                if (!OnlineSistemi.Ornek) return;
                ag = OnlineSistemi.Ornek;
                ag.OzelGeldi += Geldi;
            }
            if (!ag.Bagli) { sonSayi = 0; digerleri.Clear(); giydirilen.Clear(); return; }
            // odaya biri girince ya da seçim değişince yeniden söylenir
            if (ag.Digerleri.Count != sonSayi) (sonSayi, bildirme) = (ag.Digerleri.Count, Mathf.Min(bildirme, Time.unscaledTime + 0.5f));
            if (Time.unscaledTime >= bildirme)
            {
                bildirme = Time.unscaledTime + 10f;
                ag.OzelGonder(OnlineSistemi.Hepsi, new[] { Paket, (byte)secili });
            }
            foreach (var (kim, u) in ag.Digerleri)
            {
                if (!u || !digerleri.TryGetValue(kim, out var no) || no >= kisiler.Length || !kisiler[no].prefab) continue;
                if (giydirilen.TryGetValue(kim, out var g) && g == u.Karakter && g) continue;
                giydirilen[kim] = u.KarakterDegistir(kisiler[no].prefab);
            }
        }

        void Geldi(ulong kim, byte[] b)
        {
            if (b.Length != 2 || b[0] != Paket) return;
            if (digerleri.TryGetValue(kim, out var eski) && eski == b[1]) return;
            digerleri[kim] = b[1];
            giydirilen.Remove(kim);
        }

        // ------------------------------------------------------------ menü
        void Sayfa()
        {
            isim ??= new GUIStyle(Arayuz.AltBaslik) { fontSize = 19, alignment = TextAnchor.MiddleLeft, wordWrap = false, clipping = TextClipping.Overflow };
            alt ??= new GUIStyle(Arayuz.Kucuk) { fontSize = 14 };
            metin ??= new GUIStyle(Arayuz.Kucuk) { fontSize = 14, wordWrap = true };
            for (var i = 0; i < kisiler.Length; i += 2)
            {
                GUILayout.BeginHorizontal();
                for (var j = i; j < Mathf.Min(i + 2, kisiler.Length); j++) Kart(j);
                GUILayout.EndHorizontal();
            }
        }

        void Kart(int i)
        {
            var k = kisiler[i];
            var r = GUILayoutUtility.GetRect(250f, 212f, GUILayout.Width(250f));
            var sec = i == secili;
            Arayuz.Doldur(r, sec ? new Color(0.98f, 0.45f, 0.12f, 0.22f) : new Color(1f, 1f, 1f, 0.05f), 8f);
            if (sec) Arayuz.Doldur(new Rect(r.x, r.y + 8f, 4f, r.height - 16f), Arayuz.Vurgu, 2f);
            if (k.resim) GUI.DrawTexture(new Rect(r.x + 10f, r.y + 8f, 98f, 196f), k.resim, ScaleMode.ScaleAndCrop, true);
            GUI.Label(new Rect(r.x + 118f, r.y + 12f, 128f, 30f), k.ad, isim);
            GUI.Label(new Rect(r.x + 118f, r.y + 41f, 128f, 38f), k.unvan, alt);
            GUI.Label(new Rect(r.x + 118f, r.y + 80f, 126f, 92f), k.tanim, metin);
            if (GUI.Button(new Rect(r.x + 118f, r.y + 176f, 122f, 28f), sec ? "Seçili" : "Seç") && !sec) Sec(i);
        }
    }

    /// <summary>
    /// Tek parça gövdeli karakterde aşağı bakınca kendi bacaklarımız görünsün: gövdenin bacak üçgenleri ayrı çizilir, üst gövde
    /// yalnızca gölge düşürür.
    /// </summary>
    public class Bacak : MonoBehaviour
    {
        static readonly Dictionary<Mesh, Mesh> hazir = new();
        SkinnedMeshRenderer cizim;
        KaosCharacter karakter;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla() => hazir.Clear();

        public static void Ekle(KaosCharacter k)
        {
            if (!k.TryGetComponent<Animator>(out var a) || !a.isHuman) return;
            SkinnedMeshRenderer en = null;
            foreach (var r in k.GetComponentsInChildren<SkinnedMeshRenderer>(true))
                if (r.sharedMesh && r.sharedMesh.isReadable && (!en || r.sharedMesh.vertexCount > en.sharedMesh.vertexCount)) en = r;
            if (!en) return;
            if (!hazir.TryGetValue(en.sharedMesh, out var m)) hazir[en.sharedMesh] = m = Ayikla(en, a);
            var g = new GameObject("Bacaklar");
            g.transform.SetParent(en.transform.parent, false);
            g.transform.SetLocalPositionAndRotation(en.transform.localPosition, en.transform.localRotation);
            var b = g.AddComponent<SkinnedMeshRenderer>();
            (b.sharedMesh, b.sharedMaterials, b.bones, b.rootBone, b.localBounds) = (m, en.sharedMaterials, en.bones, en.rootBone, en.localBounds);
            b.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            var c = k.gameObject.AddComponent<Bacak>();
            (c.cizim, c.karakter) = (b, k);
        }

        static Mesh Ayikla(SkinnedMeshRenderer r, Animator a)
        {
            var kemik = r.bones;
            Transform sag = a.GetBoneTransform(HumanBodyBones.RightUpperLeg), sol = a.GetBoneTransform(HumanBodyBones.LeftUpperLeg), kalca = a.GetBoneTransform(HumanBodyBones.Hips);
            var bacak = Array.ConvertAll(kemik, k => k && (k.IsChildOf(sag) || k.IsChildOf(sol) || k == kalca));
            var w = r.sharedMesh.boneWeights;
            var m = Instantiate(r.sharedMesh);
            m.name = r.sharedMesh.name + " (bacak)";
            float Pay(int i)
            {
                var t = 0f;
                if (bacak[w[i].boneIndex0]) t += w[i].weight0;
                if (bacak[w[i].boneIndex1]) t += w[i].weight1;
                if (bacak[w[i].boneIndex2]) t += w[i].weight2;
                if (bacak[w[i].boneIndex3]) t += w[i].weight3;
                return t;
            }
            for (var s = 0; s < m.subMeshCount; s++)
            {
                var t = m.GetTriangles(s);
                var l = new List<int>();
                for (var i = 0; i < t.Length; i += 3) if (Pay(t[i]) > 0.55f && Pay(t[i + 1]) > 0.55f && Pay(t[i + 2]) > 0.55f) { l.Add(t[i]); l.Add(t[i + 1]); l.Add(t[i + 2]); }
                m.SetTriangles(l, s);
            }
            return m;
        }

        void LateUpdate() { if (cizim && karakter) cizim.enabled = karakter.FirstPerson; }
    }
}
