using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Kaos.Kopekler.Editor
{
    /// <summary>
    /// KAOS > Köpekleri Kur: modeli tek malzemeye indirir, köpek ve özellik prefab'larını yazar. Yuvaların yerleri aşağıdadır.
    /// Prefab'ı elle düzenleme, bir sonraki kurulumda silinir. Model: ArtSource/kopek/kopek.py, sesler: sesler.py.
    /// </summary>
    public static class KopekKur
    {
        const string K = "Assets/KAOS/Features/Kopekler/";

        /// <summary>x, y, z, kaç köpek.</summary>
        static readonly Vector4[] Yuvalar =
        {
            // Ekor Vista'nın önü: kaldırım boyunca dört köpek
            new(282.1f, 0f, 332.7f, 1f), new(287f, 0f, 339f, 1f), new(291.9f, 0f, 345.3f, 1f), new(296.8f, 0f, 351.6f, 1f),
            new(-63f, 0f, 107f, 3f),   // stadyum
            new(-102f, 0f, 741f, 2f),   // Prime Living
            new(540f, 0f, -167f, 3f),   // CL meydanı
            new(588f, 0f, -296f, 2f),   // kütüphane
            new(293f, 0f, -223f, 2f),   // Rektörlük
            new(630f, 0f, 23f, 2f),   // Crown Hotel
            new(853f, 0f, -294f, 2f),   // villalar
            new(68f, 0f, 480f, 2f),   // yurtlar
            new(420f, 0f, 96f, 3f),   // ağaçlı yol
            new(87f, 0f, -252f, 3f),   // güneybatı otoparkı
            new(760f, 0f, -490f, 2f),   // güneydoğu düzlüğü
            new(-130f, 0f, -160f, 2f),   // batı yolu
            new(532f, 0f, -449f, 2f),   // güney otoparkı
            new(170f, 0f, 503f, 2f),   // kuzeydoğu patikası
        };

        /// <summary>Tek başına gezen kara köpek: arabayı tutup havaya savurur.</summary>
        static readonly Vector3 KaraYuva = new(232f, 0f, 262f);

        [MenuItem("KAOS/Köpekleri Kur")] public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            foreach (var d in new[] { "Materials", "Meshes", "Textures", "Prefabs", "Resources/KaosFeatures" }) Directory.CreateDirectory(K + d);
            var fbx = K + "Models/Kopek.fbx";
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            var im = (ModelImporter)AssetImporter.GetAtPath(fbx);
            if (im.materialImportMode != ModelImporterMaterialImportMode.ImportViaMaterialDescription || im.animationType != ModelImporterAnimationType.Generic || !im.isReadable || im.optimizeGameObjects)
            {
                im.animationType = ModelImporterAnimationType.Generic;   // None kemikleri atar
                im.avatarSetup = ModelImporterAvatarSetup.NoAvatar;
                im.importAnimation = false;
                im.isReadable = true;
                im.optimizeGameObjects = false;
                im.importBlendShapes = false;
                im.SaveAndReimport();
            }
            var malzeme = Malzeme();

            var kok = new GameObject("Kopek");
            var model = (GameObject)Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(fbx), kok.transform);
            foreach (var a in model.GetComponentsInChildren<Animator>(true)) Object.DestroyImmediate(a);
            model.name = "Model";
            model.transform.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
            var ciz = model.GetComponentsInChildren<SkinnedMeshRenderer>(true).ToDictionary(r => r.name);
            foreach (var r in ciz.Values)
            {
                r.sharedMesh = TekMalzeme(r.sharedMesh);
                r.sharedMaterials = new[] { malzeme };
                r.updateWhenOffscreen = false;
                r.quality = r.name == "KopekUzak" ? SkinQuality.Bone2 : SkinQuality.Bone4;
                r.localBounds = new Bounds(r.localBounds.center, r.localBounds.size + Vector3.one * 0.8f * (1f / r.rootBone.lossyScale.x));
            }
            ciz["KopekUzak"].shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            var lod = kok.AddComponent<LODGroup>();
            lod.SetLODs(new[] { new LOD(0.09f, new Renderer[] { ciz["KopekGovde"] }), new LOD(0.032f, new Renderer[] { ciz["KopekOrta"] }), new LOD(0.007f, new Renderer[] { ciz["KopekUzak"] }) });
            lod.RecalculateBounds();

            var can = kok.AddComponent<Health>();
            var govde = kok.AddComponent<KopekGovde>();
            var kemik = model.GetComponentsInChildren<Transform>(true).GroupBy(t => t.name).ToDictionary(g => g.Key, g => g.First());
            Ata(govde, "iskelet", kemik["Kalca"].parent);

            // mermiyi durduran gövde: gerçek ölçülerle
            var kutular = new List<Object>
            {
                Kapsul(kemik["Kalca"], kok.transform, new Vector3(0f, 0.70f, -0.18f), 0.17f, 0.74f),
                Kapsul(kemik["Gogus"], kok.transform, new Vector3(0f, 0.68f, 0.20f), 0.21f, 0.54f),
                Kapsul(kemik["Boyun"], kok.transform, new Vector3(0f, 0.90f, 0.48f), 0.15f, 0.36f),
                Kapsul(kemik["Kafa"], kok.transform, new Vector3(0f, 0.98f, 0.76f), 0.125f, 0.48f),
                Kapsul(kemik["Gogus"], kok.transform, new Vector3(0f, 0.30f, 0.27f), 0.15f, 0.60f, 1),
                Kapsul(kemik["Kalca"], kok.transform, new Vector3(0f, 0.32f, -0.42f), 0.15f, 0.62f, 1),
            };

            var agiz = Ses(kok, false, 3.5f, 90f);
            var hirilti = Ses(kok, true, 2f, 40f);
            AudioClip Klip(string ad) => AssetDatabase.LoadAssetAtPath<AudioClip>(K + "Audio/" + ad + ".wav");
            hirilti.clip = Klip("Hirla");
            hirilti.volume = 0.7f;
            var kopek = kok.AddComponent<Kopek>();
            Ata(kopek, "govde", govde);
            Ata(kopek, "can", can);
            Ata(kopek, "agiz", agiz);
            Ata(kopek, "hirilti", hirilti);
            Ata(kopek, "isirma", Klip("Isir"));
            Ata(kopek, "inleme", Klip("Inle"));
            Dizi(kopek, "havlama", new Object[] { Klip("Havla1"), Klip("Havla2"), Klip("Havla3") });
            Dizi(kopek, "carpisma", kutular.ToArray());
            var prefab = PrefabUtility.SaveAsPrefabAsset(kok, K + "Prefabs/Kopek.prefab");
            Object.DestroyImmediate(kok);

            var oz = new GameObject("Kopekler");
            var suru = oz.AddComponent<Kopekler>();
            Ata(suru, "prefab", prefab.GetComponent<Kopek>());
            Ata(suru, "karaPrefab", KaraKur(prefab));
            var so = new SerializedObject(suru);
            var liste = so.FindProperty("yuvalar");
            liste.arraySize = Yuvalar.Length;
            for (var i = 0; i < Yuvalar.Length; i++) liste.GetArrayElementAtIndex(i).vector4Value = Yuvalar[i];
            so.FindProperty("karaYuva").vector3Value = KaraYuva;
            so.ApplyModifiedPropertiesWithoutUndo();
            PrefabUtility.SaveAsPrefabAsset(oz, K + "Resources/KaosFeatures/Kopekler.prefab");
            Object.DestroyImmediate(oz);
            AssetDatabase.SaveAssets();
            return $"Köpekler kuruldu: {Yuvalar.Sum(y => y.w)} köpek";
        }

        [MenuItem("KAOS/Kara Köpeği Kur")] public static void KaraMenu() => Debug.Log(KaraEkle());

        /// <summary>Öteki köpeklere dokunmadan kara köpeği yazar ve özellik prefab'ına bağlar.</summary>
        public static string KaraEkle()
        {
            var kara = KaraKur(AssetDatabase.LoadAssetAtPath<GameObject>(K + "Prefabs/Kopek.prefab"));
            var yol = K + "Resources/KaosFeatures/Kopekler.prefab";
            var oz = PrefabUtility.LoadPrefabContents(yol);
            var so = new SerializedObject(oz.GetComponent<Kopekler>());
            so.FindProperty("karaPrefab").objectReferenceValue = kara;
            so.FindProperty("karaYuva").vector3Value = KaraYuva;
            so.ApplyModifiedPropertiesWithoutUndo();
            PrefabUtility.SaveAsPrefabAsset(oz, yol);
            PrefabUtility.UnloadPrefabContents(oz);
            AssetDatabase.SaveAssets();
            return "Kara köpek kuruldu";
        }

        static Kopek KaraKur(GameObject asil)
        {
            var yol = K + "Materials/KopekKara.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(yol);
            if (m == null) AssetDatabase.CreateAsset(m = new Material(AssetDatabase.LoadAssetAtPath<Material>(K + "Materials/Kopek.mat")), yol);
            m.CopyPropertiesFromMaterial(AssetDatabase.LoadAssetAtPath<Material>(K + "Materials/Kopek.mat"));
            m.EnableKeyword("_EMISSION");
            m.SetColor("_BaseColor", new Color(0.13f, 0.13f, 0.15f));
            m.SetColor("_EmissionColor", new Color(3.2f, 0.7f, 0.5f));   // gözler kor gibi
            EditorUtility.SetDirty(m);
            var g = (GameObject)PrefabUtility.InstantiatePrefab(asil);
            foreach (var r in g.GetComponentsInChildren<SkinnedMeshRenderer>(true)) r.sharedMaterials = new[] { m };
            var k = new SerializedObject(g.GetComponent<Kopek>());
            k.FindProperty("kara").boolValue = true;
            k.FindProperty("boy").floatValue = 1.5f;
            k.ApplyModifiedPropertiesWithoutUndo();
            var c = new SerializedObject(g.GetComponent<Health>());
            c.FindProperty("max").floatValue = 600f;
            c.ApplyModifiedPropertiesWithoutUndo();
            var p = PrefabUtility.SaveAsPrefabAsset(g, K + "Prefabs/KaraKopek.prefab");
            Object.DestroyImmediate(g);
            return p.GetComponent<Kopek>();
        }

        static Object Kapsul(Transform kemik, Transform kok, Vector3 yer, float yaricap, float boy, int eksen = 2)
        {
            var o = new GameObject("Govde");
            o.transform.SetPositionAndRotation(kok.TransformPoint(yer), kok.rotation);
            o.transform.SetParent(kemik, true);
            var c = o.AddComponent<CapsuleCollider>();
            c.direction = eksen;
            var olcek = o.transform.lossyScale.x;
            c.radius = yaricap / olcek;
            c.height = boy / olcek;
            return c;
        }

        static AudioSource Ses(GameObject o, bool dongu, float yakin, float uzak)
        {
            var s = o.AddComponent<AudioSource>();
            s.playOnAwake = false;
            s.loop = dongu;
            s.spatialBlend = 1f;
            s.minDistance = yakin;
            s.maxDistance = uzak;
            s.dopplerLevel = 0f;
            return s;
        }

        static void Ata(Object nesne, string alan, Object deger)
        {
            var so = new SerializedObject(nesne);
            so.FindProperty(alan).objectReferenceValue = deger;
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        static void Dizi(Object nesne, string alan, Object[] degerler)
        {
            var so = new SerializedObject(nesne);
            var p = so.FindProperty(alan);
            p.arraySize = degerler.Length;
            for (var i = 0; i < degerler.Length; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = degerler[i];
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        /// <summary>Üç seviye de aynı atlası kullanır. FBX üzerindeki UV'ler ve deri ağırlıkları korunur.</summary>
        static Mesh TekMalzeme(Mesh asil)
        {
            var yol = K + "Meshes/" + asil.name + ".asset";
            var m = AssetDatabase.LoadAssetAtPath<Mesh>(yol);
            var yeni = m == null;
            if (yeni) m = new Mesh();
            m.Clear();
            m.name = asil.name;
            m.vertices = asil.vertices;
            m.normals = asil.normals;
            m.uv = asil.uv;
            m.triangles = asil.triangles;
            m.boneWeights = asil.boneWeights;
            m.bindposes = asil.bindposes;
            m.RecalculateTangents();
            m.RecalculateBounds();
            if (yeni) AssetDatabase.CreateAsset(m, yol);
            else EditorUtility.SetDirty(m);
            return m;
        }

        // ArtSource/yasam/atlas.py dokuları FBX ile birlikte üretir.
        static Texture2D Doku(string ad, bool srgb, bool normal = false)
        {
            var yol = K + "Textures/" + ad + ".png";
            var im = (TextureImporter)AssetImporter.GetAtPath(yol);
            var tur = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
            if (im.textureType != tur || im.sRGBTexture != srgb || im.filterMode != FilterMode.Trilinear ||
                !im.mipmapEnabled || im.wrapMode != TextureWrapMode.Clamp || im.maxTextureSize != 2048 ||
                im.textureCompression != TextureImporterCompression.Compressed ||
                im.alphaSource != TextureImporterAlphaSource.FromInput)
            {
                im.textureType = tur;
                im.sRGBTexture = srgb;
                im.filterMode = FilterMode.Trilinear;
                im.mipmapEnabled = true;
                im.wrapMode = TextureWrapMode.Clamp;
                im.maxTextureSize = 2048;
                im.textureCompression = TextureImporterCompression.Compressed;
                im.alphaSource = TextureImporterAlphaSource.FromInput;
                im.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Texture2D>(yol);
        }

        static Material Malzeme()
        {
            var dosya = K + "Materials/Kopek.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(dosya);
            if (m == null) AssetDatabase.CreateAsset(m = new Material(Shader.Find("Universal Render Pipeline/Lit")), dosya);
            m.SetTexture("_BaseMap", Doku("KopekRenk", true));
            m.SetTexture("_MetallicGlossMap", Doku("KopekParlak", false));
            m.EnableKeyword("_METALLICSPECGLOSSMAP");
            m.SetFloat("_Smoothness", 1f);
            m.SetTexture("_BumpMap", Doku("KopekNormal", false, true));
            m.EnableKeyword("_NORMALMAP");
            m.SetTexture("_EmissionMap", Doku("KopekIsik", true));
            m.SetColor("_EmissionColor", Color.black);
            m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
            m.DisableKeyword("_EMISSION");
            EditorUtility.SetDirty(m);
            return m;
        }
    }
}
