using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using Kaos.Araclar;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.F1.Editor
{
    /// <summary>
    /// F1 arabasının malzemelerini ve prefab'larını baştan kurar (KAOS > F1 Kur). Sürüş ayarları PrefabKur içindedir.
    /// Model ArtSource/f1 betikleriyle üretilir; prefab'ları elle düzenleme, bir sonraki kurulumda silinir.
    /// </summary>
    public static class F1Kur
    {
        const string K = "Assets/KAOS/Features/F1/", Ortak = "Assets/KAOS/Features/Araclar/";
        const float Egim = 73f;   // direksiyon milinin eğimi, ArtSource/f1/aktar.py ile aynı

        static readonly Vector3 ParkYeri = new(295.60f, 0f, 320.22f);
        const float ParkYonu = 139.2f;

        [MenuItem("KAOS/F1 Kur")]
        public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            IceAktar();
            foreach (var kl in new[] { "Materials", "Prefabs", "Resources/KaosFeatures" }) Directory.CreateDirectory(K + kl);
            var araba = PrefabKur(Malzemeler());
            var kok = new GameObject("F1");
            Ata(kok.AddComponent<F1Dunya>(), ("prefab", araba), ("parkYeri", ParkYeri), ("parkYonu", ParkYonu));
            PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/F1.prefab");
            Object.DestroyImmediate(kok);
            AssetDatabase.SaveAssets();
            return "F1 kuruldu";
        }

        static void IceAktar()
        {
            var i = (ModelImporter)AssetImporter.GetAtPath(K + "Models/F1.fbx");
            var once = EditorJsonUtility.ToJson(i);
            i.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
            i.animationType = ModelImporterAnimationType.None;
            i.importAnimation = i.importCameras = i.importLights = i.importBlendShapes = i.importVisibility = i.isReadable = i.generateSecondaryUV = i.addCollider = false;
            i.importNormals = ModelImporterNormals.Import;
            i.importTangents = ModelImporterTangents.CalculateMikk;   // karbon örgüsünün normal haritası için
            if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();

            foreach (var y in Directory.GetFiles(K + "Textures", "*.png").Select(p => p.Replace('\\', '/')))
            {
                var t = (TextureImporter)AssetImporter.GetAtPath(y);
                once = EditorJsonUtility.ToJson(t);
                bool palet = y.Contains("F1_Palet"), veri = y.EndsWith("_Metal.png") || y.EndsWith("_Vernik.png"), karbon = y.Contains("F1_Karbon");
                t.textureType = y.EndsWith("_Normal.png") ? TextureImporterType.NormalMap : TextureImporterType.Default;
                t.sRGBTexture = !veri && !y.EndsWith("_Normal.png");
                t.alphaSource = TextureImporterAlphaSource.FromInput;
                t.alphaIsTransparency = false;
                t.mipmapEnabled = !palet;
                t.filterMode = palet ? FilterMode.Point : FilterMode.Trilinear;
                t.anisoLevel = palet ? 1 : 8;
                t.wrapMode = karbon ? TextureWrapMode.Repeat : TextureWrapMode.Clamp;
                t.maxTextureSize = y.EndsWith("F1_Kaplama.png") ? 4096 : 2048;
                t.textureCompression = palet ? TextureImporterCompression.Uncompressed : TextureImporterCompression.CompressedHQ;
                if (once != EditorJsonUtility.ToJson(t)) t.SaveAndReimport();
            }
            foreach (var y in Directory.GetFiles(K + "Audio", "*.wav").Select(p => p.Replace('\\', '/')))
            {
                var a = (AudioImporter)AssetImporter.GetAtPath(y);
                var s = a.defaultSampleSettings;
                if (s.loadType == AudioClipLoadType.DecompressOnLoad && s.compressionFormat == AudioCompressionFormat.ADPCM) continue;
                s.loadType = AudioClipLoadType.DecompressOnLoad;
                s.compressionFormat = AudioCompressionFormat.ADPCM;
                a.defaultSampleSettings = s;
                a.SaveAndReimport();
            }
        }

        // ------------------------------------------------ malzemeler
        static Dictionary<string, Material> Malzemeler()
        {
            Texture2D Doku(string ad) => AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/F1_" + ad + ".png");
            Material Yap(string ad, string golgelendirici)
            {
                var y = K + "Materials/" + ad + ".mat";
                var s = Shader.Find("Universal Render Pipeline/" + golgelendirici);
                var m = AssetDatabase.LoadAssetAtPath<Material>(y);
                if (m == null) { m = new Material(s); AssetDatabase.CreateAsset(m, y); }
                m.shader = s;
                EditorUtility.SetDirty(m);
                return m;
            }
            // Vernik: gerçek boyadaki gibi rengin üstünde ayrı, pürüzsüz bir yansıma katı
            void Vernik(Material m, float guc, float puruzsuz, Texture2D harita = null)
            {
                m.SetFloat("_ClearCoat", 1f);
                m.SetFloat("_ClearCoatMask", guc);
                m.SetFloat("_ClearCoatSmoothness", puruzsuz);
                m.SetTexture("_ClearCoatMap", harita);
                m.EnableKeyword(harita != null ? "_CLEARCOATMAP" : "_CLEARCOAT");
            }
            void Metal(Material m, Texture2D harita)
            {
                m.SetTexture("_MetallicGlossMap", harita);
                m.EnableKeyword("_METALLICSPECGLOSSMAP");
                m.SetFloat("_Smoothness", 1f);
            }
            var d = new Dictionary<string, Material>();
            var k = d["F1Kaplama"] = Yap("F1Kaplama", "Complex Lit");
            k.SetTexture("_BaseMap", Doku("Kaplama"));
            Metal(k, Doku("Kaplama_Metal"));
            k.SetTexture("_OcclusionMap", Doku("Kaplama_Metal"));   // aynı dokunun G kanalı
            k.EnableKeyword("_OCCLUSIONMAP");
            k.SetFloat("_OcclusionStrength", 1f);
            Vernik(k, .7f, .93f);
            var c = d["F1Karbon"] = Yap("F1Karbon", "Complex Lit");
            c.SetTexture("_BaseMap", Doku("Karbon"));
            c.SetTexture("_BumpMap", Doku("Karbon_Normal"));
            c.EnableKeyword("_NORMALMAP");
            c.SetFloat("_Metallic", 0f);
            c.SetFloat("_Smoothness", .35f);
            Vernik(c, .12f, .7f);   // taban düz olduğu için fazlası gökyüzünü yansıtıp beyaz görünür
            var p = d["F1Parca"] = Yap("F1Parca", "Complex Lit");
            p.SetTexture("_BaseMap", Doku("Palet"));
            Metal(p, Doku("Palet_Metal"));
            Vernik(p, 1f, 1f, Doku("Palet_Vernik"));
            // Cam ve yanan stop lambası diğer araçlarla ortak
            d["F1Cam"] = AssetDatabase.LoadAssetAtPath<Material>(Ortak + "Materials/Cam.mat");
            d["F1Isik"] = AssetDatabase.LoadAssetAtPath<Material>(Ortak + "Materials/StopIsik.mat");
            return d;
        }

        // ------------------------------------------------ prefab
        static void Ata(Object o, params (string, object)[] alanlar)
        {
            var so = new SerializedObject(o);
            foreach (var (ad, deger) in alanlar)
            {
                var p = so.FindProperty(ad);
                if (p == null) throw new System.Exception(o.GetType().Name + "." + ad + " yok");
                switch (deger)
                {
                    case null: p.objectReferenceValue = null; break;
                    case float f: p.floatValue = f; break;
                    case int i: p.intValue = i; break;
                    case string s: p.stringValue = s; break;
                    case Vector2 v: p.vector2Value = v; break;
                    case Vector3 v: p.vector3Value = v; break;
                    case Object u: p.objectReferenceValue = u; break;
                    case Object[] l:
                        p.arraySize = l.Length;
                        for (var i = 0; i < l.Length; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = l[i];
                        break;
                    default: throw new System.Exception(ad + " türü bilinmiyor");
                }
            }
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        static Arac PrefabKur(Dictionary<string, Material> mal)
        {
            static float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/F1.fbx").GetComponentsInChildren<MeshRenderer>(true).ToDictionary(r => r.name);
            var nokta = File.ReadAllLines(K + "Models/F1.txt").Select(s => s.Split(' ')).Where(s => s.Length >= 4).ToDictionary(s => s[0], s => new Vector3(F(s[1]), F(s[2]), F(s[3])));
            var kok = new GameObject("F1Araba");
            Transform Bos(string isim, Vector3 yer, Transform ust = null) { var t = new GameObject(isim).transform; t.SetParent(ust != null ? ust : kok.transform, false); t.localPosition = yer; return t; }
            MeshRenderer Parca(string kaynak, Transform t, bool golge = true)
            {
                var r = model[kaynak];
                t.gameObject.AddComponent<MeshFilter>().sharedMesh = r.GetComponent<MeshFilter>().sharedMesh;
                var q = t.gameObject.AddComponent<MeshRenderer>();
                q.sharedMaterials = r.sharedMaterials.Select(m => mal[m.name.Split('.')[0]]).ToArray();
                q.shadowCastingMode = golge ? ShadowCastingMode.On : ShadowCastingMode.Off;
                return q;
            }

            var rb = kok.AddComponent<Rigidbody>();
            rb.mass = 770f;
            rb.linearDamping = 0f;
            rb.angularDamping = .25f;
            var kaygan = AssetDatabase.LoadAssetAtPath<PhysicsMaterial>(Ortak + "Materials/Kaporta.physicMaterial");
            // Çarpışma kutularının altı kaldırıma takılmayacak kadar yüksektir (en, alt, üst, arka, ön)
            void Kutu(float en, float alt, float ust, float arka, float on) { var c = kok.AddComponent<BoxCollider>(); c.center = new Vector3(0f, (alt + ust) / 2f, (arka + on) / 2f); c.size = new Vector3(en, ust - alt, on - arka); c.sharedMaterial = kaygan; }
            Kutu(1.40f, .24f, .62f, -1.30f, .80f);    // yan gövdeler
            Kutu(.62f, .24f, .62f, .80f, 2.75f);      // burun
            Kutu(1.78f, .24f, .38f, 2.35f, 2.90f);    // ön kanat
            Kutu(.62f, .62f, 1.02f, -1.40f, .85f);    // halo ve hava girişi
            Kutu(.60f, .24f, .72f, -2.05f, -1.30f);   // motor kapağı
            Kutu(1.10f, .30f, .94f, -2.44f, -2.05f);  // arka kanat
            Kutu(1.90f, .24f, .62f, 1.45f, 1.95f);    // ön tekerlekler
            Kutu(1.90f, .24f, .62f, -1.95f, -1.45f);  // arka tekerlekler

            var yakin = new List<Renderer> { Parca("F1", Bos("Govde", Vector3.zero)), Parca("F1_Detay", Bos("Detay", Vector3.zero), false) };
            var pilot = Parca("F1_Surucu", Bos("Pilot", Vector3.zero));
            var kask = Parca("F1_Kask", Bos("Kask", Vector3.zero));
            yakin.Add(pilot);
            yakin.Add(kask);
            var tekerler = new Transform[4];
            for (var i = 0; i < 4; i++)
            {
                var t = tekerler[i] = Bos("Teker" + i, nokta["Teker" + i]);
                yakin.Add(Parca(i < 2 ? "F1_TekerOn" : "F1_TekerArka", t));
                if (i % 2 == 0) t.localRotation = Quaternion.Euler(0f, 180f, 0f);
            }
            var dir = Bos("Direksiyon", nokta["Direksiyon"]);
            dir.localRotation = Quaternion.Euler(-Egim, 0f, 0f);
            yakin.Add(Parca("F1_Direksiyon", dir, false));
            var orta = Parca("F1_L1", Bos("Orta", Vector3.zero));
            var uzak = Parca("F1_L2", Bos("Uzak", Vector3.zero), false);

            // F1'de far yoktur; gece L ile burundan yine de ışık verir
            var far = Bos("FarIsigi", new Vector3(0f, .45f, 2.95f));
            var isik = far.gameObject.AddComponent<Light>();
            far.localRotation = Quaternion.Euler(3f, 0f, 0f);
            isik.type = LightType.Spot;
            isik.spotAngle = 74f;
            isik.innerSpotAngle = 30f;
            isik.range = 42f;
            isik.intensity = 70f;
            isik.color = new Color(1f, .93f, .8f);
            isik.shadows = LightShadows.None;
            var stop = Bos("StopIsigi", Vector3.zero);
            Parca("F1_Stop", stop, false);

            var lod = kok.AddComponent<LODGroup>();
            lod.SetLODs(new[] { new LOD(.5f, yakin.ToArray()), new LOD(.1f, new Renderer[] { orta }), new LOD(.01f, new Renderer[] { uzak }) });
            lod.RecalculateBounds();
            // eşikler AracKur ile aynı biçimde istenen uzaklıktan hesaplanır
            float Esik(float uz) => Mathf.Clamp(lod.size / (1.535f * uz) * 2f, .002f, .98f);
            var l = lod.GetLODs();
            l[0].screenRelativeTransitionHeight = Esik(18f);
            l[1].screenRelativeTransitionHeight = Esik(65f);
            l[2].screenRelativeTransitionHeight = Esik(450f);
            lod.SetLODs(l);

            Ata(kok.AddComponent<Health>(), ("max", 780f));
            var f = kok.AddComponent<AracFizik>();
            Ata(f, ("yaricap", nokta["Teker0"].y), ("guc", 735f), ("azamiIvme", 13.5f), ("azamiHiz", 97f), ("geriHiz", 8f), ("arkaPay", .65f), ("vitesSayisi", 8), ("tutunma", 2.1f), ("elFreniTutunma", .4f), ("frenIvmesi", 20f), ("direksiyonAcisi", 28f), ("yaylanma", .045f), ("denge", .6f), ("yatmaz", .5f), ("agirlikMerkezi", new Vector3(0f, .28f, -.08f)));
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
            var surucu = Bos("Surucu", new Vector3(0f, .3f, 0f));
            surucu.localScale = Vector3.one * .001f;   // ortak karakter kokpite sığmaz, yerine F1Pilot görünür
            var inis = new Object[] { Bos("Inis", nokta["Inis"]), Bos("InisSag", nokta["InisSag"]), Bos("InisArka", new Vector3(0f, .1f, -3.4f)) };
            AudioClip Ses(string yol) => AssetDatabase.LoadAssetAtPath<AudioClip>(yol);
            Ata(a, ("ad", "F1 Arabası"), ("surucu", surucu), ("goz", Bos("Goz", nokta["Goz"])), ("inis", inis), ("direksiyon", dir), ("direksiyonEgimi", Egim), ("farIsigi", far.gameObject), ("stopIsigi", stop.gameObject), ("boyali", yakin.Append(orta).Append(uzak).ToArray()), ("kameraUzakligi", 5.6f), ("kameraYuksekligi", 1.15f), ("motorKatmanlari", Kaos.Araclar.Editor.SesKur.Takim("MotorF1")), ("motorSesi", Ses(K + "Audio/MotorF1.wav")), ("motorPerdesi", new Vector2(.5f, 2.2f)), ("korna", Ses(Ortak + "Audio/KornaKucuk.wav")), ("kapiAcSesi", null), ("kapiSesi", null));
            Ata(kok.AddComponent<F1Pilot>(), ("govde", pilot), ("kask", kask));
            var p = PrefabUtility.SaveAsPrefabAsset(kok, K + "Prefabs/F1Araba.prefab");
            Object.DestroyImmediate(kok);
            return p.GetComponent<Arac>();
        }
    }
}
