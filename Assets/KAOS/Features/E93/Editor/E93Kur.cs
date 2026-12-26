using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using Kaos.Araclar;
using Kaos.Araclar.Editor;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Kaos.E93.Editor
{
    /// <summary>
    /// BMW E93'ü baştan kurar (KAOS > E93 Kur). Sürüş ayarları AracKur.E93 içinde, model ve dokular ArtSource/e93 betiklerinde.
    /// Prefab'ı elle düzenleme, bir sonraki kurulumda silinir.
    /// </summary>
    public static class E93Kur
    {
        const string K = "Assets/KAOS/Features/E93/", Model = "Assets/KAOS/Features/Araclar/Models/E93", Ses = "Assets/KAOS/Features/Araclar/Audio/";
        static readonly Vector3 ParkYeri = new(297.57f, 0f, 321.85f);
        const float ParkYonu = 139.2f;

        [MenuItem("KAOS/E93 Kur")]
        public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            foreach (var kl in new[] { "Materials", "Prefabs", "Resources/KaosFeatures" }) Directory.CreateDirectory(K + kl);
            Dokular();
            Malzemeler();
            AssetDatabase.SaveAssets();
            AracKur.TekKur("E93", K + "Prefabs/");
            Ayrintilar();
            var kok = new GameObject("E93");
            var d = kok.AddComponent<E93Dunya>();
            Ata(d, ("prefab", AssetDatabase.LoadAssetAtPath<GameObject>(K + "Prefabs/E93.prefab").GetComponent<Arac>()), ("parkYeri", ParkYeri), ("parkYonu", ParkYonu));
            PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/E93.prefab");
            Object.DestroyImmediate(kok);
            AssetDatabase.SaveAssets();
            return "E93 kuruldu";
        }

        static void Dokular()
        {
            foreach (var y in Directory.GetFiles(K + "Textures", "*.png").Select(p => p.Replace('\\', '/')))
            {
                var t = (TextureImporter)AssetImporter.GetAtPath(y);
                var once = EditorJsonUtility.ToJson(t);
                bool palet = y.Contains("_Palet"), normal = y.EndsWith("_Normal.png"), yazi = y.EndsWith("_Yazi.png");
                t.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
                t.sRGBTexture = !normal && !y.EndsWith("_Metal.png");
                t.alphaSource = TextureImporterAlphaSource.FromInput;
                t.alphaIsTransparency = yazi;
                t.mipmapEnabled = !palet;
                t.filterMode = palet ? FilterMode.Point : FilterMode.Trilinear;
                t.anisoLevel = palet ? 1 : 8;
                t.wrapMode = palet || yazi ? TextureWrapMode.Clamp : TextureWrapMode.Repeat;
                t.maxTextureSize = 2048;
                t.textureCompression = palet ? TextureImporterCompression.Uncompressed : TextureImporterCompression.CompressedHQ;
                if (once != EditorJsonUtility.ToJson(t)) t.SaveAndReimport();
            }
        }

        static Texture2D Doku(string ad) => AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/E93_" + ad + ".png");

        static Material Yap(string ad, string golge, Color renk, float metal = 0f, float parlak = 0.5f)
        {
            var y = K + "Materials/E93_" + ad + ".mat";
            var s = Shader.Find("Universal Render Pipeline/" + golge);
            var m = AssetDatabase.LoadAssetAtPath<Material>(y);
            if (m == null) { m = new Material(s); AssetDatabase.CreateAsset(m, y); }
            m.shader = s;
            if (m.HasProperty("_BlendModePreserveSpecular")) m.SetFloat("_BlendModePreserveSpecular", ad is "Yazi" or "Kadran" ? 0f : 1f);   // yazının boş yerleri parlamasın
            m.SetColor("_BaseColor", renk);
            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", metal);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", parlak);
            EditorUtility.SetDirty(m);
            return m;
        }

        static void Isit(Material m, Color renk, Texture harita)
        {
            m.EnableKeyword("_EMISSION");
            m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeDirectEmission;
            m.SetColor("_EmissionColor", renk);
            m.SetTexture("_EmissionMap", harita);
        }

        static void Malzemeler()
        {
            // Gerçek boyadaki gibi rengin üstünde ayrı, pürüzsüz bir vernik katı
            var boya = Yap("Boya", "Complex Lit", new Color(0.012f, 0.012f, 0.014f), 0f, 0.72f);
            boya.SetFloat("_ClearCoat", 1f);
            boya.SetFloat("_ClearCoatMask", 1f);
            boya.SetFloat("_ClearCoatSmoothness", 0.97f);
            boya.EnableKeyword("_CLEARCOAT");
            var parca = Yap("Parca", "Lit", Color.white, 0f, 1f);
            parca.SetTexture("_BaseMap", Doku("Palet"));
            parca.SetTexture("_MetallicGlossMap", Doku("Palet_Metal"));
            parca.EnableKeyword("_METALLICSPECGLOSSMAP");
            foreach (var ad in new[] { "Deri", "DeriSiyah" })
            {
                var m = Yap(ad, "Lit", Color.white, 0f, 0.42f);
                m.SetTexture("_BaseMap", Doku(ad));
                m.SetTexture("_BumpMap", Doku("Deri_Normal"));
                m.SetFloat("_BumpScale", 0.55f);
                m.EnableKeyword("_NORMALMAP");
            }
            Yap("Petek", "Lit", Color.white, 0f, 0.4f).SetTexture("_BaseMap", Doku("Petek"));
            var yazi = Yap("Yazi", "Lit", Color.white, 0f, 0.6f);
            yazi.SetTexture("_BaseMap", Doku("Yazi"));
            AracKur.Saydam(yazi);
            var kadran = Yap("Kadran", "Lit", Color.white, 0f, 0.3f);
            kadran.SetTexture("_BaseMap", Doku("Yazi"));
            AracKur.Saydam(kadran);
            Isit(kadran, new Color(1.15f, 1.1f, 1.05f), Doku("Yazi"));
            Isit(Yap("Ibre", "Lit", new Color(1f, 0.22f, 0.06f), 0f, 0.3f), new Color(1.6f, 0.28f, 0.06f), null);
            Yap("Ayna", "Lit", new Color(0.55f, 0.70f, 0.82f), 1f, 0.97f);
            Yap("AynaGoruntu", "Unlit", new Color(0.80f, 0.88f, 0.95f)).SetFloat("_Cull", 0f);
            foreach (var (ad, renk) in new[] { ("Cam", new Color(0.03f, 0.05f, 0.055f, 0.20f)), ("CamKoyu", new Color(0.012f, 0.014f, 0.016f, 0.80f)), ("FarCam", new Color(0.75f, 0.82f, 0.88f, 0.08f)), ("StopCam", new Color(0.20f, 0.006f, 0.010f, 0.45f)) })
                AracKur.Saydam(Yap(ad, "Lit", renk, 0f, 0.97f));
        }

        // ------------------------------------------------------------ çalışan parçalar
        static void Ayrintilar()
        {
            var yol = K + "Prefabs/E93.prefab";
            var kok = PrefabUtility.LoadPrefabContents(yol);
            static float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
            var nokta = File.ReadAllLines(Model + ".txt").Select(s => s.Split(' ')).Where(s => s.Length >= 4).ToDictionary(s => s[0], s => new Vector3(F(s[1]), F(s[2]), F(s[3])));
            Material M(string ad) => AssetDatabase.LoadAssetAtPath<Material>(K + "Materials/E93_" + ad + ".mat");
            Transform Bul(string ad) => kok.transform.Find(ad);
            Renderer Ciz(string ad) => Bul(ad).GetComponent<Renderer>();
            Transform Bos(string ad, Vector3 yer, Transform ust = null) { var t = new GameObject(ad).transform; t.SetParent(ust != null ? ust : kok.transform, false); t.localPosition = yer; return t; }

            var ibre = AssetDatabase.LoadAssetAtPath<GameObject>(Model + ".fbx").GetComponentsInChildren<MeshFilter>(true).First(f => f.name == "E93_Ibre");
            var egim = Mathf.Atan2(0.020f, 0.156f) * Mathf.Rad2Deg;   // ArtSource/e93/ickabin.py, KAD_UST
            var ibreler = new List<Renderer>();
            Transform Ibre(string ad)
            {
                var t = Bos(ad + "Ibresi", nokta[ad]);
                t.localRotation = Quaternion.Euler(egim, 0f, 0f);
                t.gameObject.AddComponent<MeshFilter>().sharedMesh = ibre.sharedMesh;
                var r = t.gameObject.AddComponent<MeshRenderer>();
                r.sharedMaterials = ibre.GetComponent<MeshRenderer>().sharedMaterials.Select(m => M(m.name.Split('.')[0].Replace("E93_", ""))).ToArray();
                r.shadowCastingMode = ShadowCastingMode.Off;
                ibreler.Add(r);
                return t;
            }
            Transform hiz = Ibre("Hiz"), devir = Ibre("Devir");
            var lod = kok.GetComponent<LODGroup>();
            var l = lod.GetLODs();
            l[0].renderers = l[0].renderers.Concat(ibreler).ToArray();
            lod.SetLODs(l);

            E93Kapak Kapak(string ad, string parca, float aciklik, Vector3 orta, Vector3 boy)
            {
                var p = Bul(parca);
                var t = Bos(parca + "Tutamak", orta - p.localPosition, p);
                var c = t.gameObject.AddComponent<BoxCollider>();
                c.isTrigger = true;
                c.size = boy;
                var k = t.gameObject.AddComponent<E93Kapak>();
                Ata(k, ("isim", ad), ("kapak", p), ("aciklik", aciklik), ("ac", AssetDatabase.LoadAssetAtPath<AudioClip>(Ses + "KapiAc.wav")), ("kapa", AssetDatabase.LoadAssetAtPath<AudioClip>(Ses + "Kapi.wav")));
                return k;
            }
            var kaput = Kapak("Kaput", "Kaput", -52f, new Vector3(0f, 0.86f, 1.62f), new Vector3(1.30f, 0.30f, 1.10f));
            var bagaj = Kapak("Bagaj", "Bagaj", 58f, new Vector3(0f, 0.80f, -2.20f), new Vector3(1.20f, 0.52f, 0.52f));

            Camera Kamera(string ad, Vector3 yer, Vector3 yon, float aci, float oran)
            {
                var c = Bos("Kamera" + ad, yer).gameObject.AddComponent<Camera>();
                c.transform.localRotation = Quaternion.Euler(yon);
                c.fieldOfView = aci;
                c.aspect = oran;
                c.nearClipPlane = 0.1f;
                c.farClipPlane = 90f;
                c.depth = -5f;
                c.allowHDR = c.allowMSAA = false;
                c.enabled = false;
                var u = c.gameObject.AddComponent<UniversalAdditionalCameraData>();
                u.renderShadows = false;
                u.renderPostProcessing = false;
                u.requiresColorOption = u.requiresDepthOption = CameraOverrideOption.Off;
                return c;
            }
            // İç aynanın kamerası arka camın dışında: koyu cam ve koltuk başlıkları görüntüyü kapatmasın
            var ayna = new[] { ("Ic", Kamera("AynaIc", new Vector3(0f, 1.20f, -1.95f), new Vector3(3f, 180f, 0f), 17f, 4.1f)), ("AynaSol", Kamera("AynaSol", nokta["AynaDisSol"], new Vector3(4f, 188f, 0f), 26f, 1.65f)), ("AynaSag", Kamera("AynaSag", nokta["AynaDisSag"], new Vector3(4f, 172f, 0f), 26f, 1.65f)) };

            var lamba = Bos("TavanLambasi", new Vector3(0f, 0.86f, -0.20f)).gameObject.AddComponent<Light>();
            lamba.type = LightType.Point;
            lamba.range = 1.3f;
            lamba.intensity = 0.09f;
            lamba.color = new Color(1f, 0.72f, 0.45f);
            lamba.shadows = LightShadows.None;
            lamba.enabled = false;

            var rafMesh = AssetDatabase.LoadAssetAtPath<GameObject>(Model + ".fbx").GetComponentsInChildren<MeshFilter>(true).First(f => f.name == "E93_Raf");
            var raf = Bos("Raf", nokta["Parca_Raf"]);
            raf.gameObject.AddComponent<MeshFilter>().sharedMesh = rafMesh.sharedMesh;
            var rafCiz = raf.gameObject.AddComponent<MeshRenderer>();
            rafCiz.sharedMaterials = Ciz("Ic").sharedMaterials.Where(m => rafMesh.GetComponent<MeshRenderer>().sharedMaterials.Any(x => x.name.Split('.')[0] == m.name)).ToArray();
            rafCiz.shadowCastingMode = ShadowCastingMode.Off;
            l = lod.GetLODs();
            l[0].renderers = l[0].renderers.Append(rafCiz).ToArray();
            lod.SetLODs(l);

            var tavan = kok.AddComponent<E93Tavan>();
            Ata(tavan, ("parcalar", new[] { Bul("TavanOn"), Bul("TavanOrta"), Bul("TavanArka") }), ("arkaCam", Bul("CamArka")), ("bagaj", Bul("Bagaj")), ("raf", raf), ("kapiCamlari", new[] { Bul("CamKapiSag"), Bul("CamKapiSol") }),
                ("kapilar", new[] { Bul("KapiYolcu"), Bul("Kapi") }), ("yanCamlar", new[] { Bul("CamSag"), Bul("CamSol") }), ("kilit", AssetDatabase.LoadAssetAtPath<AudioClip>(Ses + "Kapi.wav")));

            var e = kok.AddComponent<E93Araba>();
            Ata(e, ("hizIbresi", hiz), ("devirIbresi", devir), ("kaput", kaput), ("bagaj", bagaj), ("aynaGoruntusu", M("AynaGoruntu")), ("kadran", M("Kadran")), ("kadranli", new[] { Ciz("Ic"), Ciz("Direksiyon") }), ("tavanLambasi", lamba), ("motor", Ciz("Motor")));
            var so = new SerializedObject(e);
            var dz = so.FindProperty("aynalar");
            dz.arraySize = ayna.Length;
            for (var i = 0; i < ayna.Length; i++)
            {
                dz.GetArrayElementAtIndex(i).FindPropertyRelative("cizen").objectReferenceValue = Ciz(ayna[i].Item1);
                dz.GetArrayElementAtIndex(i).FindPropertyRelative("kamera").objectReferenceValue = ayna[i].Item2;
            }
            so.ApplyModifiedPropertiesWithoutUndo();
            Ata(kok.GetComponent<Arac>(), ("gosterge", null));   // kendi kadranı var
            PrefabUtility.SaveAsPrefabAsset(kok, yol);
            PrefabUtility.UnloadPrefabContents(kok);
        }

        static void Ata(Object o, params (string, object)[] alanlar)
        {
            var so = new SerializedObject(o);
            foreach (var (ad, deger) in alanlar)
            {
                var p = so.FindProperty(ad) ?? throw new System.Exception(o.GetType().Name + "." + ad + " yok");
                switch (deger)
                {
                    case null: p.objectReferenceValue = null; break;
                    case float f: p.floatValue = f; break;
                    case string s: p.stringValue = s; break;
                    case Vector3 v: p.vector3Value = v; break;
                    case Transform[] d: p.arraySize = d.Length; for (var i = 0; i < d.Length; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = d[i]; break;
                    case Renderer[] r: p.arraySize = r.Length; for (var i = 0; i < r.Length; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = r[i]; break;
                    case Object u: p.objectReferenceValue = u; break;
                    default: throw new System.Exception("tür bilinmiyor: " + ad);
                }
            }
            so.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
