using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Kaos.Araclar.Editor
{
    /// <summary>
    /// Modellerden araçların malzemelerini ve prefab'larını baştan kurar (KAOS > Araçları Kur). Sürüş ayarları Ozellikler
    /// tablosundadır. Modeller ArtSource/arac betikleriyle üretilir; prefab'ları elle düzenleme, bir sonraki kurulumda silinir.
    /// </summary>
    public static class AracKur
    {
        const string K = "Assets/KAOS/Features/Araclar/";

        class Ozellik
        {
            public string model, gorunenAd, ek, motor = "Motor", korna = "Korna";
            public float kutle, guc, ivme, azamiHiz, arkaPay, tutunma = 1.1f, yay = 0.095f, agirlik = 0.5f, direksiyon = 36f, fren = 9.5f, denge = 0.6f, elFreni = 0.4f, can = 300f, kameraU = 6f, kameraY = 1.45f, egim = 62f, surucuBoyu = 0.88f;
            public int vites = 5; public bool ozelSurus; public float gozEgim, dirZ; public Vector3 gozKay; public float motorC = 1f, tutunmaC = 1f;   // ozelSurus kapalıysa araç sumodaki ortak sürüşle gider
            public Vector2 perde = new(0.5f, 2.5f);
            public Vector3 minder;           // koltuk minderinin üst ortası
            public Bounds[] kutular;
            public string malzeme;   // kendi malzemeleri olan araç: klasör ve ad öneki
        }

        static Bounds Kutu(float en, float alt, float ust, float arka, float on) => new(new Vector3(0f, (alt + ust) / 2f, (arka + on) / 2f), new Vector3(en, ust - alt, on - arka));

        static Dictionary<string, Ozellik> Ozellikler()
        {
            var d = new Dictionary<string, Ozellik>
            {
                ["Sedan"] = new() { model = "Sedan", gorunenAd = "Sedan", kutle = 1350, guc = 105, ivme = 5.4f, azamiHiz = 53, minder = new(0.36f, 0.505f, -0.08f), kutular = new[] { Kutu(1.76f, 0.27f, 0.96f, -2.26f, 2.16f), Kutu(1.24f, 0.96f, 1.42f, -1.35f, 0.62f) } },
                ["Hatch"] = new() { tutunmaC = 1.04f, model = "Hatch", gorunenAd = "Hatchback", kutle = 1080, guc = 78, ivme = 5.2f, azamiHiz = 47, yay = 0.09f, perde = new(0.55f, 2.7f), kameraU = 5.5f, minder = new(0.35f, 0.535f, -0.10f), kutular = new[] { Kutu(1.70f, 0.27f, 0.97f, -1.85f, 1.90f), Kutu(1.26f, 0.97f, 1.49f, -1.60f, 0.58f) } },
                ["Suv"] = new() { motorC = .96f, tutunmaC = .96f, model = "Suv", gorunenAd = "SUV", kutle = 1750, guc = 135, ivme = 5.4f, azamiHiz = 51, arkaPay = 0.5f, vites = 6, yay = 0.12f, agirlik = 0.62f, surucuBoyu = 0.95f, tutunma = 1.05f, denge = 0.75f, kameraU = 6.4f, kameraY = 1.7f, perde = new(0.48f, 2.2f), minder = new(0.38f, 0.675f, -0.10f), kutular = new[] { Kutu(1.80f, 0.36f, 1.12f, -2.12f, 2.16f), Kutu(1.34f, 1.12f, 1.67f, -1.90f, 0.60f) } },
                ["Spor"] = new() { motorC = 1.08f, tutunmaC = 1.04f, model = "Spor", gorunenAd = "Spor Araba", motor = "MotorSpor", kutle = 1400, guc = 340, ivme = 8.8f, azamiHiz = 79, arkaPay = 0.65f, vites = 6, yay = 0.065f, agirlik = 0.38f, surucuBoyu = 0.8f, tutunma = 1.32f, fren = 12f, denge = 0.8f, kameraU = 5.8f, kameraY = 1.25f, perde = new(0.42f, 2.35f), minder = new(0.36f, 0.375f, -0.28f), kutular = new[] { Kutu(1.80f, 0.24f, 0.82f, -2.16f, 2.18f), Kutu(1.18f, 0.82f, 1.24f, -1.45f, 0.55f) } },
                ["Pikap"] = new() { motorC = .96f, tutunmaC = .96f, model = "Pikap", gorunenAd = "Pikap", kutle = 1950, guc = 145, ivme = 5.0f, azamiHiz = 47, arkaPay = 0.7f, yay = 0.13f, agirlik = 0.66f, tutunma = 1.02f, surucuBoyu = 0.92f, denge = 0.75f, can = 380, kameraU = 7f, kameraY = 1.8f, perde = new(0.42f, 2.0f), minder = new(0.40f, 0.765f, 0.02f), kutular = new[] { Kutu(1.82f, 0.42f, 1.10f, -2.68f, 2.38f), Kutu(1.40f, 1.10f, 1.72f, -0.86f, 0.70f) } },
                ["Panelvan"] = new() { dirZ = -.13f, gozKay = new(0f, .02f, -.09f), motorC = .92f, tutunmaC = .96f, model = "Panelvan", gorunenAd = "Panelvan", kutle = 1500, guc = 88, ivme = 4.4f, azamiHiz = 43, yay = 0.11f, agirlik = 0.62f, tutunma = 1.0f, surucuBoyu = 1f, denge = 0.75f, kameraU = 6.4f, kameraY = 1.9f, perde = new(0.5f, 2.4f), minder = new(0.40f, 0.625f, 0.20f), kutular = new[] { Kutu(1.76f, 0.28f, 1.05f, -2.14f, 2.02f), Kutu(1.50f, 1.05f, 1.80f, -2.10f, 0.72f) } },
                ["Otobus"] = new() { gozEgim = 13f, gozKay = new(0f, -.2f, -.16f), ozelSurus = true, model = "Otobus", gorunenAd = "DAÜ Otobüsü", motor = "Dizel", korna = "KornaOtobus", kutle = 9000, guc = 230, ivme = 2.7f, azamiHiz = 27, arkaPay = 1, yay = 0.10f, agirlik = 0.95f, direksiyon = 46f, tutunma = 0.98f, fren = 7.5f, denge = 1.1f, elFreni = 0.55f, surucuBoyu = 1f, can = 900, kameraU = 13.5f, kameraY = 3.0f, egim = 38f, perde = new(0.62f, 2.0f), minder = new(0.66f, 1.21f, 4.06f), kutular = new[] { Kutu(2.52f, 0.36f, 3.10f, -6.34f, 5.62f) } },
                ["DaVinci"] = new() { ozelSurus = true, elFreni = 0.42f, model = "DaVinci", gorunenAd = "DA VINCI", motor = "Elektrik", korna = "KornaKucuk", kutle = 420, guc = 24, ivme = 4.8f, azamiHiz = 25, arkaPay = 1, vites = 1, yay = 0.075f, agirlik = 0.36f, surucuBoyu = 0.84f, can = 180, kameraU = 4.4f, kameraY = 1.25f, egim = 60f, perde = new(0.35f, 2.3f), minder = new(0f, 0.41f, -0.12f), kutular = new[] { Kutu(1.36f, 0.24f, 0.78f, -1.30f, 1.36f), Kutu(0.92f, 0.78f, 1.31f, -0.85f, 0.45f) } },
            };
            Ozellik Kopya(string kaynak, string ad, string ek) { var o = d[kaynak]; return new Ozellik { model = o.model, gorunenAd = ad, ek = ek, kutle = o.kutle, guc = o.guc * 1.15f, ivme = o.ivme, azamiHiz = o.azamiHiz, arkaPay = o.arkaPay, vites = o.vites, yay = o.yay, agirlik = o.agirlik, tutunma = o.tutunma, denge = o.denge, kameraU = o.kameraU, kameraY = o.kameraY, surucuBoyu = o.surucuBoyu, motorC = o.motorC, tutunmaC = o.tutunmaC, perde = o.perde, minder = o.minder, kutular = o.kutular }; }
            d["Taksi"] = Kopya("Sedan", "Taksi", "Sedan_Taksi");
            d["Guvenlik"] = Kopya("Suv", "DAÜ Güvenlik", "Suv_Guvenlik");
            // kampüste piyasa yapan BMW (Features/Bmw); sona eklenir ki ötekilerin sırası değişmesin
            d["Bmw"] = new() { motorC = 1.08f, tutunmaC = 1.04f, model = "Bmw", gorunenAd = "BMW", motor = "MotorSpor", kutle = 1550, guc = 300, ivme = 8.2f, azamiHiz = 72, arkaPay = 1f, vites = 7, yay = 0.07f, agirlik = 0.42f, surucuBoyu = 0.82f, tutunma = 1.25f, fren = 12, denge = 0.8f, kameraY = 1.3f, perde = new(.45f, 2.4f), minder = new(0.36f, 0.45f, -0.1f), kutular = new[] { Kutu(1.8f, 0.24f, 0.95f, -2.3f, 2.22f), Kutu(1.26f, 0.95f, 1.39f, -1.35f, 0.62f) } };
            d["Ambulans"] = new() { motorC = .92f, tutunmaC = .94f, model = "Ambulans", korna = "KornaAmbulans", gorunenAd = "DAÜ Ambulansı", ek = "Ambulans_Tepe", kutle = 2600, guc = 110, ivme = 4.2f, azamiHiz = 42, arkaPay = 1f, yay = 0.12f, agirlik = 0.72f, tutunma = 0.98f,
                surucuBoyu = 1f, denge = 0.8f, can = 420, kameraU = 8f, kameraY = 2.5f, perde = new(0.48f, 2.3f), minder = new(0.42f, 0.99f, 0.56f), kutular = new[] { Kutu(1.92f, 0.42f, 1.30f, -2.80f, 2.78f), Kutu(1.72f, 1.30f, 2.38f, -2.68f, 0.95f) } };
            return d;
        }

        /// <summary>Yalnız verilen aracın prefab'ını kurar.</summary>
        /// <summary>Arkadaşın BMW E93 335i Cabrio'su (Features/E93). Park listesine girmez, haritada tektir; E93Kur kurar.</summary>
        static Ozellik E93() => new() { motorC = 1.12f, tutunmaC = 1.05f, model = "E93", gorunenAd = "BMW 335i Cabrio", motor = "MotorSpor", malzeme = "Assets/KAOS/Features/E93/Materials/E93_", kutle = 1710, guc = 306, ivme = 8.6f, azamiHiz = 72, arkaPay = 1f, vites = 6, yay = 0.07f, agirlik = 0.42f, surucuBoyu = 0.82f, tutunma = 1.28f, fren = 12f, denge = 0.8f, kameraY = 1.3f, egim = 65f, perde = new(.45f, 2.4f), minder = new(-0.37f, 0.47f, -0.36f), kutular = new[] { Kutu(1.76f, 0.24f, 0.93f, -2.40f, 2.12f), Kutu(1.22f, 0.93f, 1.36f, -1.55f, 0.35f) } };

        /// <summary>Tek araç kurar. klasor: prefab'ın yazılacağı yer, boşsa Araclar/Prefabs.</summary>
        public static Arac TekKur(string ad, string klasor = null)
        {
            IceAktar();
            var mal = Malzemeler();
            Directory.CreateDirectory(klasor ?? K + "Prefabs");
            var a = PrefabKur(ad, ad == "E93" ? E93() : Ozellikler()[ad], mal, klasor);
            AssetDatabase.SaveAssets();
            return a;
        }

        [MenuItem("KAOS/Araçları Kur")]
        public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            IceAktar();
            var mal = Malzemeler();
            var b = new StringBuilder();
            foreach (var kl in new[] { "Prefabs", "Resources/KaosFeatures" }) Directory.CreateDirectory(K + kl);
            var prefablar = new Dictionary<string, Arac>();
            var oz = Ozellikler();
            foreach (var (ad, o) in oz) prefablar[ad] = PrefabKur(ad, o, mal);
            DunyaKur(oz, prefablar, mal);
            AssetDatabase.SaveAssets();
            return b.Append("Araçlar kuruldu: " + string.Join(", ", prefablar.Keys)).ToString();
        }

        static void IceAktar()
        {
            foreach (var y in Directory.GetFiles(K + "Models", "*.fbx").Select(p => p.Replace('\\', '/')))
            {
                var i = (ModelImporter)AssetImporter.GetAtPath(y);
                var once = EditorJsonUtility.ToJson(i);
                i.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
                i.animationType = ModelImporterAnimationType.None;
                i.importAnimation = i.importCameras = i.importLights = i.importBlendShapes = i.importVisibility = i.generateSecondaryUV = i.addCollider = false;
                i.isReadable = true;   // çarpınca ezilen mesh kopyası bundan alınır
                i.importNormals = ModelImporterNormals.Import;
                i.importTangents = ModelImporterTangents.None;
                i.meshCompression = ModelImporterMeshCompression.Off;
                if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
            }
            foreach (var y in Directory.GetFiles(K + "Textures", "*.png").Select(p => p.Replace('\\', '/')))
            {
                var i = (TextureImporter)AssetImporter.GetAtPath(y);
                var once = EditorJsonUtility.ToJson(i);
                i.alphaSource = TextureImporterAlphaSource.FromInput;
                i.alphaIsTransparency = !y.EndsWith("Arac.png");
                i.mipmapEnabled = true;
                i.anisoLevel = 4;
                i.maxTextureSize = 2048;
                i.wrapMode = TextureWrapMode.Clamp;
                i.textureCompression = TextureImporterCompression.CompressedHQ;
                if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
            }
            foreach (var y in Directory.GetFiles(K + "Audio", "*.wav").Select(p => p.Replace('\\', '/')))
            {
                var i = (AudioImporter)AssetImporter.GetAtPath(y);
                var s = i.defaultSampleSettings;
                if (s.loadType == AudioClipLoadType.DecompressOnLoad && s.compressionFormat == AudioCompressionFormat.ADPCM) continue;
                s.loadType = AudioClipLoadType.DecompressOnLoad;
                s.compressionFormat = AudioCompressionFormat.ADPCM;
                i.defaultSampleSettings = s;
                i.SaveAndReimport();
            }
        }

        // ------------------------------------------------ malzemeler
        static Material Yap(string ad, string golgelendirici = "Universal Render Pipeline/Lit")
        {
            var y = K + "Materials/" + ad + ".mat";
            Directory.CreateDirectory(K + "Materials");
            var m = AssetDatabase.LoadAssetAtPath<Material>(y);
            if (m == null) { m = new Material(Shader.Find(golgelendirici)); AssetDatabase.CreateAsset(m, y); }
            m.shader = Shader.Find(golgelendirici);
            m.enableInstancing = true;
            EditorUtility.SetDirty(m);
            return m;
        }

        internal static void Saydam(Material m, bool eklemeli = false)
        {
            m.SetFloat("_Surface", 1f);
            m.SetFloat("_Blend", eklemeli ? 2f : 0f);
            // Unity'nin açılışta kendi yazacağı değerler: başka değer yazılırsa malzeme her açılışta değişmiş görünür
            var parlama = !eklemeli && m.HasProperty("_BlendModePreserveSpecular") && m.GetFloat("_BlendModePreserveSpecular") > 0f;
            if (parlama) m.EnableKeyword("_ALPHAPREMULTIPLY_ON");
            m.SetFloat("_SrcBlend", (float)(parlama ? BlendMode.One : BlendMode.SrcAlpha));
            m.SetFloat("_DstBlend", (float)(eklemeli ? BlendMode.One : BlendMode.OneMinusSrcAlpha));
            m.SetFloat("_SrcBlendAlpha", (float)BlendMode.One);
            m.SetFloat("_DstBlendAlpha", (float)(eklemeli ? BlendMode.One : BlendMode.OneMinusSrcAlpha));
            m.SetFloat("_ZWrite", 0f);
            m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            m.SetOverrideTag("RenderType", "Transparent");
            m.renderQueue = (int)RenderQueue.Transparent;
            m.SetShaderPassEnabled("ShadowCaster", false);
            m.SetShaderPassEnabled("DepthOnly", false);
        }

        static Dictionary<string, Material> Malzemeler()
        {
            var d = new Dictionary<string, Material>();
            var renkler = new (string, Color32, float)[] { ("Beyaz", new(236, 238, 240, 255), 0f), ("Gumus", new(168, 174, 180, 255), .45f), ("Fume", new(74, 79, 86, 255), .4f), ("Siyah", new(20, 21, 24, 255), .2f), ("Kirmizi", new(186, 26, 28, 255), .1f), ("Mavi", new(34, 96, 186, 255), .25f), ("Lacivert", new(24, 38, 82, 255), .25f), ("Bordo", new(98, 18, 32, 255), .25f), ("Turuncu", new(238, 104, 18, 255), .1f), ("Sari", new(250, 190, 20, 255), 0f) };
            for (var i = 0; i < renkler.Length; i++)
            {
                var m = Yap("Boya_" + renkler[i].Item1);
                m.SetColor("_BaseColor", renkler[i].Item2);
                m.SetFloat("_Metallic", renkler[i].Item3);
                m.SetFloat("_Smoothness", .82f);
                d["Boya" + i] = m;
            }
            var a = Yap("Arac");
            a.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/Arac.png"));
            a.SetFloat("_SmoothnessTextureChannel", 1f);
            a.EnableKeyword("_SMOOTHNESS_TEXTURE_ALBEDO_CHANNEL_A");
            a.SetFloat("_Smoothness", .92f);
            d["Arac"] = a;
            var c = Yap("Cam");
            c.SetColor("_BaseColor", new Color(.03f, .045f, .05f, .58f));
            c.SetFloat("_Smoothness", .95f);
            Saydam(c);
            d["Cam"] = c;
            foreach (var (ad, renk, guc) in new[] { ("FarIsik", new Color(1f, .95f, .82f), 5f), ("StopIsik", new Color(1f, .05f, .03f), 4f), ("MaviIsik", new Color(.12f, .32f, 1f), 6f) })
            {
                var m = Yap(ad);
                m.SetColor("_BaseColor", renk);
                m.EnableKeyword("_EMISSION");
                m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeDirectEmission;   // yoksa Unity proje açılırken _EMISSION anahtarını siler
                m.SetColor("_EmissionColor", renk * guc);
                d[ad] = m;
            }
            var y = Yap("Yanik");
            y.SetColor("_BaseColor", new Color(.05f, .045f, .042f));
            y.SetFloat("_Smoothness", .15f);
            d["Yanik"] = y;
            foreach (var (ad, renk, parlak) in new[] { ("CamKirigi", new Color(.62f, .74f, .74f), .95f), ("SacKiymigi", new Color(.33f, .34f, .36f), .5f) })
            {
                var m = Yap(ad);
                m.SetColor("_BaseColor", renk);
                m.SetFloat("_Smoothness", parlak);
                d[ad] = m;
            }
            foreach (var (ad, ekle) in new[] { ("Duman", false), ("Alev", true), ("Iz", false) })
            {
                var m = Yap(ad, "Universal Render Pipeline/Particles/Unlit");
                m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/" + ad + ".png"));
                m.SetColor("_BaseColor", ad == "Alev" ? new Color(2.2f, 1.5f, .8f, 1f) : Color.white);
                Saydam(m, ekle);
                m.SetFloat("_Cull", 0f);
                d[ad] = m;
            }
            return d;
        }

        // ------------------------------------------------ araç prefab'ı
        static void Ata(Object o, params (string, object)[] alanlar)
        {
            var so = new SerializedObject(o);
            foreach (var (ad, deger) in alanlar)
            {
                var p = so.FindProperty(ad);
                if (p == null) throw new System.Exception(o.GetType().Name + "." + ad + " yok");
                switch (deger)
                {
                    case float f: p.floatValue = f; break;
                    case int i: p.intValue = i; break;
                    case bool b: p.boolValue = b; break;
                    case string s: p.stringValue = s; break;
                    case Vector2 v: p.vector2Value = v; break;
                    case Vector3 v: p.vector3Value = v; break;
                    case Object u: p.objectReferenceValue = u; break;
                    case System.Collections.IEnumerable l:
                        var dizi = l.Cast<Object>().ToArray();
                        p.arraySize = dizi.Length;
                        for (var i = 0; i < dizi.Length; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = dizi[i];
                        break;
                    default: throw new System.Exception(ad + " türü bilinmiyor");
                }
            }
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        static AudioClip Ses(string ad) => AssetDatabase.LoadAssetAtPath<AudioClip>(K + "Audio/" + ad + ".wav");

        static Dictionary<string, MeshRenderer> Model(string ad) => AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/" + ad + ".fbx").GetComponentsInChildren<MeshRenderer>(true).ToDictionary(r => r.name);

        static Material[] Mal(MeshRenderer r, Dictionary<string, Material> mal) => r.sharedMaterials.Select(m => mal[m.name.Split('.')[0] == "Boya" ? "Boya0" : m.name.Split('.')[0]]).ToArray();

        static Arac PrefabKur(string ad, Ozellik o, Dictionary<string, Material> mal, string klasor = null)
        {
            var model = Model(o.model);
            var nokta = File.ReadAllLines(K + "Models/" + o.model + ".txt").Select(s => s.Split(' ')).Where(s => s.Length >= 4).ToDictionary(s => s[0], s => new Vector3(F(s[1]), F(s[2]), F(s[3])));
            static float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
            var kok = new GameObject(ad);
            Transform Bos(string isim, Vector3 yer, Transform ust = null) { var t = new GameObject(isim).transform; t.SetParent(ust != null ? ust : kok.transform, false); t.localPosition = yer; return t; }
            MeshRenderer Parca(string kaynak, Transform t, bool golge = true)
            {
                var r = model[kaynak];
                t.gameObject.AddComponent<MeshFilter>().sharedMesh = r.GetComponent<MeshFilter>().sharedMesh;
                var q = t.gameObject.AddComponent<MeshRenderer>();
                q.sharedMaterials = o.malzeme == null ? Mal(r, mal) : r.sharedMaterials.Select(m => Ozel(m.name.Split('.')[0])).ToArray();
                q.shadowCastingMode = golge ? ShadowCastingMode.On : ShadowCastingMode.Off;
                return q;
            }

            Material Ozel(string isim) => AssetDatabase.LoadAssetAtPath<Material>(o.malzeme + isim.Replace("E93_", "") + ".mat") ?? mal[isim];

            var rb = kok.AddComponent<Rigidbody>();
            rb.mass = o.kutle;
            rb.linearDamping = 0f;
            rb.angularDamping = 0.25f;
            var kaygan = AssetDatabase.LoadAssetAtPath<PhysicsMaterial>(K + "Materials/Kaporta.physicMaterial");
            if (kaygan == null) { kaygan = new PhysicsMaterial(); AssetDatabase.CreateAsset(kaygan, K + "Materials/Kaporta.physicMaterial"); }
            kaygan.dynamicFriction = kaygan.staticFriction = 0.28f;
            kaygan.bounciness = 0.08f;
            kaygan.frictionCombine = PhysicsMaterialCombine.Multiply;
            EditorUtility.SetDirty(kaygan);
            foreach (var k in o.kutular) { var c = kok.AddComponent<BoxCollider>(); c.center = k.center; c.size = k.size; c.sharedMaterial = kaygan; }

            // yakın model: gövde, kapılar, tekerlekler, direksiyon
            var yakin = new List<Renderer> { Parca(o.model, Bos("Govde", Vector3.zero)) };
            var ezilen = new List<(Renderer, ParcaTuru)> { (yakin[0], ParcaTuru.Sabit) };
            var kapilar = new List<(Transform, float)>();
            foreach (var (n, yer) in nokta.Where(n => n.Key.StartsWith("Kapi")))
            {
                var t = Bos(n, yer);
                yakin.Add(Parca(o.model + "_" + n, t));
                ezilen.Add((yakin[^1], ParcaTuru.Kapi));
                kapilar.Add((t, n == "Kapi" ? yer.x < 0f ? 62f : -62f : n.EndsWith("A") ? 86f : -86f));
            }
            // iç döşeme ve motor ayrı mesh olabilir
            foreach (var n in new[] { "Ic", "Motor" }) if (model.ContainsKey(o.model + "_" + n)) { yakin.Add(Parca(o.model + "_" + n, Bos(n, Vector3.zero), false)); ezilen.Add((yakin[^1], ParcaTuru.Sabit)); }
            // kopabilen parçalar: modelde hangisi ayrılmışsa
            foreach (var n in KopanParcalar)
            {
                if (!model.ContainsKey(o.model + "_" + n)) continue;
                if (!nokta.TryGetValue("Parca_" + n, out var yer)) throw new System.Exception(o.model + ".txt içinde Parca_" + n + " satırı yok");
                var cam = n.StartsWith("Cam");
                yakin.Add(Parca(o.model + "_" + n, Bos(n, yer), !cam));
                ezilen.Add((yakin[^1], cam ? ParcaTuru.Cam : n.StartsWith("Tavan") ? ParcaTuru.Sabit : System.Enum.GetValues(typeof(ParcaTuru)).Cast<ParcaTuru>().First(t => n.StartsWith(t.ToString()))));
            }
            var tekerler = new List<Transform>();
            for (var i = 0; i < 4; i++) { var t = Bos("Teker" + i, nokta["Teker" + i]); yakin.Add(Parca(o.model + "_Teker", t)); tekerler.Add(t); if (i % 2 == 0) t.localRotation = Quaternion.Euler(0f, 180f, 0f); }
            var dir = Bos("Direksiyon", nokta["Direksiyon"] + Vector3.forward * o.dirZ);
            dir.localRotation = Quaternion.Euler(-o.egim, 0f, 0f);
            yakin.Add(Parca(o.model + "_Direksiyon", dir, false));
            var orta = Parca(o.model + "_L1", Bos("Orta", Vector3.zero));
            var uzak = Parca(o.model + "_L2", Bos("Uzak", Vector3.zero), false);
            Renderer ek = o.ek != null ? Parca(o.ek, Bos("Ek", Vector3.zero), false) : null;
            if (ek != null) ezilen.Add((ek, ParcaTuru.Sabit));
            if (model.ContainsKey(o.model + "_Isik1"))
            {
                var cakar = new[] { "Isik1", "Isik2" }.Select(n => { var t = Bos(n, Vector3.zero); Parca(o.model + "_" + n, t, false); t.gameObject.SetActive(false); return t.gameObject; }).ToArray();
                Ata(kok.AddComponent<TepeLambasi>(), ("isiklar", cakar));
            }
            var far = Bos("FarIsigi", Vector3.zero);
            ezilen.Add((Parca(o.model + "_Far", far, false), ParcaTuru.Sabit));
            var isik = Bos("Isik", (nokta["FarSol"] + nokta["FarSag"]) / 2f + Vector3.forward * 0.1f, far).gameObject.AddComponent<Light>();
            isik.transform.localRotation = Quaternion.Euler(4f, 0f, 0f);
            isik.type = LightType.Spot;
            isik.spotAngle = 74f;
            isik.innerSpotAngle = 30f;
            isik.range = 42f;
            isik.intensity = 70f;
            isik.color = new Color(1f, .93f, .8f);
            isik.shadows = LightShadows.None;
            var stop = Bos("StopIsigi", Vector3.zero);
            ezilen.Add((Parca(o.model + "_Stop", stop, false), ParcaTuru.Sabit));

            var lod = kok.AddComponent<LODGroup>();
            Renderer[] Ekli(IEnumerable<Renderer> r) => (ek != null ? r.Append(ek) : r).ToArray();
            lod.SetLODs(new[] { new LOD(.5f, Ekli(yakin)), new LOD(.1f, Ekli(new[] { orta })), new LOD(.01f, Ekli(new[] { uzak })) });
            lod.RecalculateBounds();
            // eşikler 75 derece görüş ve lodBias 2 için istenen uzaklıktan hesaplanır
            float Esik(float uz) => Mathf.Clamp(lod.size / (1.535f * uz) * 2f, .002f, .98f);
            var buyuk = o.model == "Otobus";
            var l = lod.GetLODs();
            l[0].screenRelativeTransitionHeight = Esik(buyuk ? 26f : 15f);
            l[1].screenRelativeTransitionHeight = Esik(buyuk ? 95f : 60f);
            l[2].screenRelativeTransitionHeight = Esik(buyuk ? 600f : 400f);
            lod.SetLODs(l);

            var can = kok.AddComponent<Health>();
            Ata(can, ("max", o.can * 3f));
            var f = kok.AddComponent<AracFizik>();
            var solOn = nokta["Teker0"];
            Ata(f, ("yaricap", solOn.y), ("ortakSurus", !o.ozelSurus), ("motorCarpani", o.motorC), ("tutunmaCarpani", o.tutunmaC), ("guc", o.guc), ("azamiIvme", o.ivme), ("azamiHiz", o.azamiHiz), ("geriHiz", buyuk ? 5f : 10f), ("arkaPay", o.arkaPay), ("vitesSayisi", o.vites), ("tutunma", o.tutunma), ("elFreniTutunma", o.elFreni), ("frenIvmesi", o.fren), ("direksiyonAcisi", o.direksiyon), ("yaylanma", o.yay), ("denge", o.denge * 0.6f), ("yatmaz", buyuk ? 0.5f : 0.22f), ("agirlikMerkezi", new Vector3(0f, o.agirlik, buyuk ? -0.7f : 0.04f)));
            var so = new SerializedObject(f);
            var dz = so.FindProperty("tekerler");
            dz.arraySize = 4;
            for (var i = 0; i < 4; i++)
            {
                var t = dz.GetArrayElementAtIndex(i);
                t.FindPropertyRelative("gorsel").objectReferenceValue = tekerler[i];
                t.FindPropertyRelative("nokta").vector3Value = nokta["Teker" + i];
                t.FindPropertyRelative("on").boolValue = i < 2;
            }
            so.ApplyModifiedPropertiesWithoutUndo();

            var a = kok.AddComponent<Arac>();
            var surucu = Bos("Surucu", o.minder - Kalca() * o.surucuBoyu + Vector3.up * 0.09f);
            surucu.localScale = Vector3.one * o.surucuBoyu;   // kask alçak tavandan çıkmasın
            var goz = Bos("Goz", nokta["Goz"] + o.gozKay);
            goz.localRotation = Quaternion.Euler(o.gozEgim, 0f, 0f);
            var gosterge = Bos("Gosterge", GostergeYeri(model[o.model].GetComponent<MeshFilter>().sharedMesh, dir.localPosition, dir.localRotation, goz.localPosition));
            gosterge.localRotation = Quaternion.Euler(14f, 0f, 0f);
            // arka koltuğa ve otobüsün iki yanına da inilebilsin diye birkaç aday
            var inisler = new List<Transform> { Bos("Inis", nokta["Inis"]), Bos("InisSag", nokta["InisSag"]), Bos("InisArka", new Vector3(0f, .1f, -lod.size * .5f - .9f)) };
            Ata(a, ("ad", o.gorunenAd), ("surucu", surucu), ("goz", goz), ("inis", inisler), ("direksiyon", dir), ("direksiyonEgimi", o.egim), ("gosterge", gosterge), ("yolcuKapisi", buyuk), ("farIsigi", far.gameObject), ("stopIsigi", stop.gameObject), ("boyali", yakin.Append(orta).Append(uzak).ToArray()), ("kameraUzakligi", o.kameraU), ("kameraYuksekligi", o.kameraY), ("motorSesi", Ses(o.motor)), ("motorPerdesi", o.perde), ("korna", Ses(o.korna)), ("kapiAcSesi", Ses(buyuk ? "HavaliKapi" : "KapiAc")), ("kapiSesi", Ses(buyuk ? "HavaliKapi" : "Kapi")));
            var takim = SesKur.Takim(o.motor);
            if (takim != null) Ata(a, ("motorKatmanlari", takim));
            so = new SerializedObject(a);
            var kp = so.FindProperty("kapilar");
            kp.arraySize = kapilar.Count;
            for (var i = 0; i < kapilar.Count; i++) { var t = kp.GetArrayElementAtIndex(i); t.FindPropertyRelative("mentese").objectReferenceValue = kapilar[i].Item1; t.FindPropertyRelative("aciklik").floatValue = kapilar[i].Item2; if (kapilar[i].Item1.name == "Kapi") t.FindPropertyRelative("ayna").objectReferenceValue = kok.transform.Find(kapilar[i].Item1.localPosition.x < 0f ? "AynaSol" : "AynaSag"); }
            so.ApplyModifiedPropertiesWithoutUndo();
            HasarKur(kok, ezilen, orta);
            var p = PrefabUtility.SaveAsPrefabAsset(kok, (klasor ?? K + "Prefabs/") + ad + ".prefab");
            Object.DestroyImmediate(kok);
            return p.GetComponent<Arac>();
        }

        static readonly string[] KopanParcalar = { "Kaput", "Bagaj", "TamponOn", "TamponArka", "KapiYolcu", "KapiArkaSag", "KapiArkaSol", "AynaSag", "AynaSol", "CamOn", "CamArka", "CamSag", "CamSol", "CamKapiSag", "CamKapiSol", "TavanOn", "TavanOrta", "TavanArka" };

        static void HasarKur(GameObject kok, List<(Renderer, ParcaTuru)> ezilen, Renderer orta)
        {
            var h = kok.AddComponent<AracHasar>();
            h.enabled = false;   // ilk çarpmada kendini açar
            Ata(h, ("orta", orta));
            var so = new SerializedObject(h);
            var dz = so.FindProperty("parcalar");
            dz.arraySize = ezilen.Count;
            for (var i = 0; i < ezilen.Count; i++)
            {
                var (r, tur) = ezilen[i];
                var t = dz.GetArrayElementAtIndex(i);
                t.FindPropertyRelative("gorsel").objectReferenceValue = r.GetComponent<MeshFilter>();
                t.FindPropertyRelative("tur").enumValueIndex = (int)tur;
                t.FindPropertyRelative("cam").intValue = System.Array.FindIndex(r.sharedMaterials, m => m.name == "Cam" || m.name.StartsWith("E93_Cam"));
            }
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Göstergenin yeri: sürücünün gözünden, direksiyonun göbeği ile üst kenarı arasından bakınca görülen torpido yüzü.</summary>
        static Vector3 GostergeYeri(Mesh m, Vector3 dir, Quaternion egim, Vector3 goz)
        {
            var g = new GameObject("olcu");
            var c = g.AddComponent<MeshCollider>();
            c.sharedMesh = m;
            Physics.SyncTransforms();
            var orta = dir + egim * new Vector3(0f, 0f, 0.105f);
            var yon = (orta - goz).normalized;
            var z = float.MaxValue;
            foreach (var dx in new[] { -0.14f, 0f, 0.14f })
                foreach (var dy in new[] { -0.03f, 0f, 0.03f })
                    if (c.Raycast(new Ray(goz + new Vector3(dx, dy, 0f), yon), out var h, 1.4f) && h.point.z > dir.z) z = Mathf.Min(z, h.point.z);
            Object.DestroyImmediate(g);
            if (z > 100f) z = orta.z + 0.14f;
            return goz + yon * ((z - 0.018f - goz.z) / yon.z);
        }

        static Vector3? kalca;
        /// <summary>Sürüş klibinde kalçanın karakterin köküne göre yeri. Sürücü bununla koltuğa tam oturur.</summary>
        static Vector3 Kalca()
        {
            if (kalca.HasValue) return kalca.Value;
            var g = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/KAOS/Core/KaosKarakter.prefab"));
            Klip().SampleAnimation(g.GetComponentInChildren<Animator>().gameObject, 0f);
            var kemik = g.GetComponentsInChildren<Transform>().First(t => t.name.ToLowerInvariant() is "hips" or "pelvis" or "kalca");
            kalca = g.transform.InverseTransformPoint(kemik.position);
            Object.DestroyImmediate(g);
            return kalca.Value;
        }

        static AnimationClip Klip() => AssetDatabase.LoadAssetAtPath<AnimationClip>("Assets/KAOS/Core/Animations/Driving_Loop.anim");

        // ------------------------------------------------ dünya prefab'ı
        static void DunyaKur(Dictionary<string, Ozellik> oz, Dictionary<string, Arac> prefablar, Dictionary<string, Material> mal)
        {
            var kok = new GameObject("Araclar");
            var d = kok.AddComponent<AracDunya>();
            kok.AddComponent<AracHud>();
            Transform Bos(string ad, Transform ust = null) { var t = new GameObject(ad).transform; t.SetParent(ust != null ? ust : kok.transform, false); return t; }

            var kam = Bos("Kamera").gameObject;
            kam.tag = "MainCamera";
            kam.AddComponent<Camera>();
            kam.AddComponent<AudioListener>();
            kam.AddComponent<UniversalAdditionalCameraData>();
            var kamera = kam.AddComponent<AracKamera>();

            var ses = Bos("Ses").gameObject.AddComponent<AracSes>();
            AudioSource Kaynak(string ad, string klip) { var s = Bos(ad, ses.transform).gameObject.AddComponent<AudioSource>(); s.clip = klip != null ? Ses(klip) : null; s.loop = true; s.playOnAwake = false; s.volume = 0f; s.spatialBlend = .55f; s.minDistance = 9f; s.maxDistance = 160f; s.dopplerLevel = 0f; return s; }
            var motor = Kaynak("Motor", null);
            var suzgec = motor.gameObject.AddComponent<AudioLowPassFilter>();
            Ata(ses, ("motor", motor), ("motorSuzgeci", suzgec), ("yol", Kaynak("Yol", "Lastik")), ("kayma", Kaynak("Kayma", "Kayma")), ("korna", Kaynak("Korna", "Korna")), ("alarm", Kaynak("Alarm", "Alarm")), ("mars", Ses("Mars")), ("patlama", Ses("Patlama")), ("yangin", Ses("Yangin")), ("carpmalar", new[] { Ses("Carpma1"), Ses("Carpma2"), Ses("Carpma3") }));

            var efekt = Bos("Efekt").gameObject.AddComponent<AracEfekt>();
            ParticleSystem Parcacik(string ad, Material m, int enCok, float buyume, float yercekimi)
            {
                var p = Bos(ad, efekt.transform).gameObject.AddComponent<ParticleSystem>();
                p.Stop();
                var a = p.main;
                a.playOnAwake = false;
                a.loop = true;
                a.simulationSpace = ParticleSystemSimulationSpace.World;
                a.maxParticles = enCok;
                a.gravityModifier = yercekimi;
                var e = p.emission;
                e.enabled = false;
                var s = p.shape;
                s.enabled = false;
                var b = p.sizeOverLifetime;
                b.enabled = true;
                b.size = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.EaseInOut(0f, .45f, 1f, buyume));
                var c = p.colorOverLifetime;
                c.enabled = true;
                var g = new Gradient();
                g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(ad == "Alev" ? new Color(1f, .3f, .08f) : Color.white, 1f) }, new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, .12f), new GradientAlphaKey(0f, 1f) });
                c.color = g;
                var l = p.limitVelocityOverLifetime;
                l.enabled = true;
                l.dampen = .06f;
                l.limit = 1.5f;
                var r = p.GetComponent<ParticleSystemRenderer>();
                r.sharedMaterial = m;
                r.shadowCastingMode = ShadowCastingMode.Off;
                r.maxParticleSize = 1.2f;
                return p;
            }
            var iz = Bos("Iz", efekt.transform).gameObject.AddComponent<TrailRenderer>();
            iz.sharedMaterial = mal["Iz"];
            iz.time = 14f;
            iz.minVertexDistance = .25f;
            iz.widthMultiplier = .2f;
            iz.alignment = LineAlignment.TransformZ;
            iz.shadowCastingMode = ShadowCastingMode.Off;
            iz.startColor = new Color(.04f, .04f, .045f, .62f);
            iz.endColor = new Color(.04f, .04f, .045f, 0f);
            iz.emitting = false;
            var parlama = Bos("Parlama", efekt.transform).gameObject.AddComponent<Light>();
            parlama.type = LightType.Point;
            parlama.range = 28f;
            parlama.color = new Color(1f, .6f, .25f);
            parlama.enabled = false;
            Ata(efekt, ("duman", Parcacik("Duman", mal["Duman"], 260, 2.1f, -.03f)), ("alev", Parcacik("Alev", mal["Alev"], 160, 1.5f, -.08f)), ("iz", iz), ("parlama", parlama));

            Ata(Bos("Enkaz").gameObject.AddComponent<Enkaz>(), ("camMalzemesi", mal["CamKirigi"]), ("sacMalzemesi", mal["SacKiymigi"]), ("camSesi", Ses("Cam")));

            var karakter = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/KAOS/Core/KaosKarakter.prefab"), kok.transform);
            karakter.name = "Surucu";
            var surucu = karakter.GetComponent<KaosCharacter>();
            Ata(surucu, ("selfDriven", false));
            var gorunmez = Yap("Gorunmez", "Universal Render Pipeline/Particles/Unlit");
            gorunmez.SetColor("_BaseColor", Color.clear);
            Saydam(gorunmez);
            Ata(karakter.AddComponent<AracSurucu>(), ("gorunmez", gorunmez));
            var gosterge = Bos("Gosterge").gameObject.AddComponent<AracGosterge>().GetComponent<MeshRenderer>();
            gosterge.sharedMaterial = Yap("Gosterge", "Universal Render Pipeline/Particles/Unlit");
            gosterge.shadowCastingMode = ShadowCastingMode.Off;

            Ata(d, ("boyalar", Enumerable.Range(0, 10).Select(i => mal["Boya" + i]).ToArray()), ("aracMalzemesi", mal["Arac"]), ("yanikMalzeme", mal["Yanik"]), ("parkListesi", AssetDatabase.LoadAssetAtPath<TextAsset>(K + "Data/Park.txt")), ("kamera", kamera), ("ses", ses), ("efekt", efekt), ("surucu", surucu), ("surusKlibi", Klip()));
            var so = new SerializedObject(d);
            var tp = so.FindProperty("tipler");
            tp.arraySize = oz.Count;
            var n = 0;
            foreach (var (ad, o) in oz)
            {
                var t = tp.GetArrayElementAtIndex(n++);
                var model = Model(o.model);
                Mesh M(string x) => model[x].GetComponent<MeshFilter>().sharedMesh;
                int Boya(string x) => System.Array.FindIndex(model[x].sharedMaterials, m => m.name.StartsWith("Boya"));
                t.FindPropertyRelative("ad").stringValue = ad;
                t.FindPropertyRelative("prefab").objectReferenceValue = prefablar[ad];
                t.FindPropertyRelative("orta").objectReferenceValue = M(o.model + "_L1");
                t.FindPropertyRelative("uzak").objectReferenceValue = M(o.model + "_L2");
                t.FindPropertyRelative("ek").objectReferenceValue = o.ek != null ? M(o.ek) : null;
                t.FindPropertyRelative("ortaBoya").intValue = Boya(o.model + "_L1");
                t.FindPropertyRelative("uzakBoya").intValue = Boya(o.model + "_L2");
                t.FindPropertyRelative("boyut").vector3Value = new Vector3(o.kutular[0].size.x, o.kutular[^1].max.y, o.kutular[0].size.z);
            }
            so.ApplyModifiedPropertiesWithoutUndo();
            PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/Araclar.prefab");
            Object.DestroyImmediate(kok);
        }
    }
}
