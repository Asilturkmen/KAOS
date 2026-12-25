using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.Kasnak.Editor
{
    /// <summary>Kasnak Takımı'nın malzeme ve prefab'larını baştan kurar (KAOS > Kasnak Kur). Model ve sesler ArtSource/kasnak betikleriyle üretilir.</summary>
    public static class KasnakKur
    {
        const string K = "Assets/KAOS/Features/Kasnak/", Silah = "Assets/KAOS/Features/Silahlar/";

        [MenuItem("KAOS/Kasnak Kur")]
        public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            foreach (var y in new[] { "Materials", "Prefabs", "Resources/KaosFeatures" }) Directory.CreateDirectory(K + y);
            var i = (ModelImporter)AssetImporter.GetAtPath(K + "Models/Kasnak.fbx");
            if (i.animationType != ModelImporterAnimationType.None || i.importCameras || i.isReadable)
            {
                i.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
                i.animationType = ModelImporterAnimationType.None;
                i.importAnimation = i.importCameras = i.importLights = i.importBlendShapes = i.importVisibility = i.isReadable = false;
                i.importNormals = ModelImporterNormals.Import;
                i.SaveAndReimport();
            }
            i.generateMeshLods = true;   // uzaktan kendiliğinden sadeleşir
            i.importTangents = ModelImporterTangents.CalculateMikk;
            i.SaveAndReimport();
            foreach (var y in Directory.GetFiles(K + "Textures", "*.png").Select(p => p.Replace('\\', '/')))
            {
                var doku = (TextureImporter)AssetImporter.GetAtPath(y);
                doku.textureType = y.EndsWith("_Normal.png") ? TextureImporterType.NormalMap : TextureImporterType.Default;
                doku.sRGBTexture = y.EndsWith("_Renk.png");
                doku.anisoLevel = 4;
                doku.maxTextureSize = 2048;
                doku.textureCompression = TextureImporterCompression.CompressedHQ;
                doku.SaveAndReimport();
            }
            var takim = Kaydet(Model("SirtTakimi"), "SirtTakimi");
            var kanca = Kaydet(Model("Kanca"), "Kanca");
            var dis = Dis();
            var pala = Pala(dis);
            var kok = new GameObject("Kasnak");
            var t = kok.AddComponent<KasnakTakimi>();
            kok.AddComponent<KasnakAg>();
            Ata(t, ("pala", pala), ("takimModeli", takim), ("kancaUcu", kanca), ("halat", Malzeme("KasnakHalat")), ("firlat", Ses("Firlat")), ("saplan", Ses("Saplan")), ("birak", Ses("Birak")), ("gaz", Ses("Gaz")), ("makara", Ses("Makara")), ("ruzgar", Ses("Ruzgar")), ("giy", Ses("Giy")));
            PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/Kasnak.prefab");
            Object.DestroyImmediate(kok);
            AssetDatabase.SaveAssets();
            return "Kasnak kuruldu";
        }

        static AudioClip Ses(string ad) => AssetDatabase.LoadAssetAtPath<AudioClip>(K + "Audio/" + ad + ".wav");

        static Material Malzeme(string ad)
        {
            var y = K + "Materials/" + ad + ".mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(y);
            if (m == null) { m = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(m, y); }
            if (ad == "Kasnak")
            {
                Texture2D Doku(string d) => AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/Kasnak_" + d + ".png");
                m.SetTexture("_BaseMap", Doku("Renk"));
                m.SetTexture("_BumpMap", Doku("Normal"));
                m.EnableKeyword("_NORMALMAP");
                m.SetTexture("_MetallicGlossMap", Doku("Metal"));
                m.EnableKeyword("_METALLICSPECGLOSSMAP");
                m.SetColor("_BaseColor", Color.white);
                m.SetFloat("_Smoothness", 1f);
            }
            else
            {
                m.SetColor("_BaseColor", new Color(.16f, .165f, .175f));
                m.SetFloat("_Metallic", .5f);
                m.SetFloat("_Smoothness", .5f);
            }
            EditorUtility.SetDirty(m);
            return m;
        }

        static GameObject Model(string ad, Transform ust = null)
        {
            var k = AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/Kasnak.fbx").GetComponentsInChildren<MeshRenderer>().First(r => r.name == ad);
            var g = new GameObject(ad);
            if (ust != null) g.transform.SetParent(ust, false);
            g.AddComponent<MeshFilter>().sharedMesh = k.GetComponent<MeshFilter>().sharedMesh;
            g.AddComponent<MeshRenderer>().sharedMaterials = new[] { Malzeme("Kasnak") };
            return g;
        }

        static GameObject Kaydet(GameObject g, string ad)
        {
            var p = PrefabUtility.SaveAsPrefabAsset(g, K + "Prefabs/" + ad + ".prefab");
            Object.DestroyImmediate(g);
            return p;
        }

        /// <summary>Gövdenin elindeki palalar. Kavrama katananınkiyle aynı, sol elinki kabzanın ortasına alınır.</summary>
        static HeldModel Dis()
        {
            var katana = AssetDatabase.LoadAssetAtPath<GameObject>(Silah + "Prefabs/Katana_Dis.prefab").GetComponent<HeldModel>();
            var g = new GameObject("CiftPala_Dis");
            var h = g.AddComponent<HeldModel>();
            (h.holdPosition, h.stance, h.stowOnBack) = (Vector3.zero, 0f, true);
            HandGrip El(string ad, HandGrip k, Vector3 kay)
            {
                var t = new GameObject(ad).transform;
                t.SetParent(g.transform, false);
                Model("Pala", t);
                var b = new GameObject("Tutus").transform;
                b.SetParent(t, false);
                b.SetLocalPositionAndRotation(k.wrist.localPosition + kay, k.wrist.localRotation);
                return new HandGrip { wrist = b, elbow = k.elbow, fingers = k.fingers };
            }
            h.rightHand = El("Sag", katana.rightHand, Vector3.zero);
            h.leftHand = El("Sol", katana.leftHand, new Vector3(0f, -.004f, .125f));
            return Kaydet(g, "CiftPala_Dis").GetComponent<HeldModel>();
        }

        static CiftPala Pala(HeldModel dis)
        {
            var katana = AssetDatabase.LoadAssetAtPath<GameObject>(Silah + "Prefabs/Katana.prefab");
            var g = new GameObject("CiftPala");
            Transform El(string ad, string kavrama)
            {
                var t = new GameObject(ad).transform;
                t.SetParent(g.transform, false);
                Model("Pala", t).GetComponent<Renderer>().shadowCastingMode = ShadowCastingMode.Off;
                var e = Object.Instantiate(katana.transform.Find(kavrama).GetChild(0).gameObject, t);
                e.name = kavrama;
                e.transform.localPosition = Vector3.zero;
                return t;
            }
            var p = g.AddComponent<CiftPala>();
            Ata(p, ("sag", El("Sag", "Kabza_SagEl")), ("sol", El("Sol", "Kabza_SolEl")), ("bodyModel", dis), ("savurma", AssetDatabase.LoadAssetAtPath<AudioClip>(Silah + "Audio/KatanaSavur.wav")), ("isabet", AssetDatabase.LoadAssetAtPath<AudioClip>(Silah + "Audio/KatanaVurus.wav")));
            var so = new SerializedObject(p);
            so.FindProperty("displayName").stringValue = "Çift Pala";
            so.FindProperty("hipPosition").vector3Value = Vector3.zero;
            so.ApplyModifiedPropertiesWithoutUndo();
            return Kaydet(g, "CiftPala").GetComponent<CiftPala>();
        }

        static void Ata(Object o, params (string ad, Object deger)[] alanlar)
        {
            var so = new SerializedObject(o);
            foreach (var (ad, deger) in alanlar)
            {
                if (deger == null) throw new System.Exception(ad + " bulunamadı");
                so.FindProperty(ad).objectReferenceValue = deger;
            }
            so.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
