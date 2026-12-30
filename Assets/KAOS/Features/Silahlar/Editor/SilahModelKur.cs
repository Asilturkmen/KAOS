using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace Kaos.Silahlar.Editor
{
    /// <summary>
    /// V2 tüfek ve tabancayı (Core/Weapons/V2) prefab'lara takar: birinci şahıs parçaları, gövdede görünen sade model ve altın sürümler.
    /// El noktaları, nişan noktası ve namlu yerinde kalır. Model yenilenince yeniden çalıştır, sonra "KAOS/Kolları kur".
    /// </summary>
    public static class SilahModelKur
    {
        const string W = "Assets/KAOS/Core/Weapons/", V = W + "V2/", A = "Assets/KAOS/Features/Kumarhane/Prefabs/Altin";

        [MenuItem("KAOS/Silah modellerini kur")]
        public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            if (EditorApplication.isPlaying) return "Oyun açıkken kurulmaz.";
            var rapor = new StringBuilder();
            foreach (var ad in new[] { "Tufek", "Tabanca" })
                if (AssetDatabase.LoadAssetAtPath<GameObject>(V + ad + ".fbx")) Silah(ad, rapor);
                else rapor.AppendLine(ad + " V2 yok, eskisi kaldı.");
            AssetDatabase.SaveAssets();
            return rapor.ToString();
        }

        static void Silah(string ad, StringBuilder rapor)
        {
            foreach (var y in new[] { ad, ad + "_Uzak" })
            {
                var m = (ModelImporter)AssetImporter.GetAtPath(V + y + ".fbx");
                (m.importAnimation, m.importCameras, m.importLights, m.importBlendShapes) = (false, false, false, false);
                (m.importNormals, m.importTangents, m.isReadable) = (ModelImporterNormals.Import, ModelImporterTangents.CalculateMikk, true);
                m.animationType = ModelImporterAnimationType.None;
                m.SaveAndReimport();
            }
            var yakin = Malzeme(ad + "V2", ad);
            var uzak = Malzeme(ad + "UzakV2", ad + "_Uzak");
            var altin = Altin(ad + "AltinV2", ad);
            var altinUzak = Altin(ad + "UzakAltinV2", ad + "_Uzak");
            var cam = AssetDatabase.LoadAssetAtPath<Material>("Assets/KAOS/Core/Models/Materials/SilahCam.mat");

            Duzenle(W + ad + ".prefab", g =>
            {
                foreach (var t in g.transform.Cast<Transform>().Where(t => t.name.StartsWith(ad + "_") && !t.name.EndsWith("El")).ToArray()) Object.DestroyImmediate(t.gameObject);
                var model = AssetDatabase.LoadAssetAtPath<GameObject>(V + ad + ".fbx").transform;
                foreach (Transform k in model)
                {
                    if (k.name.StartsWith("Kovan")) continue;
                    Parca(k, g.transform, k.name.EndsWith("_Cam") ? cam : yakin);
                }
                Transform P(string p) => g.transform.Find(ad + "_" + p);
                // Üstteki fişek şarjörle birlikte iner
                if (P("Mermi") && P("Sarjor")) P("Mermi").SetParent(P("Sarjor"), true);
                var so = new SerializedObject(g.GetComponent<Weapon>());
                void Ver(string alan, Object o) => so.FindProperty(alan).objectReferenceValue = o;
                Ver("magazine", P("Sarjor"));
                Ver("slide", P("Surgu"));
                Ver("chargingHandle", P("KurmaKolu"));
                Ver("trigger", P("Tetik"));
                Ver("portCover", P("PortKapagi"));
                Ver("hammer", P("Horoz"));
                Ver("topRound", g.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == ad + "_Mermi"));
                so.FindProperty("slideTravel").floatValue = ad == "Tufek" ? 0.07f : 0.045f;
                // Nişanda silah göze yakın durur ki kırmızı nokta penceresi ve gez arpacık rahat okunsun
                so.FindProperty("aimPosition").vector3Value = ad == "Tufek" ? new Vector3(0f, -0.101f, 0.155f) : new Vector3(0f, -0.038f, 0.340f);
                so.ApplyModifiedPropertiesWithoutUndo();
                rapor.AppendLine($"{ad}: {g.GetComponentsInChildren<MeshFilter>(true).Where(f => f.name.StartsWith(ad + "_") && !f.name.EndsWith("El")).Sum(f => f.sharedMesh.triangles.Length / 3)} üçgen");
            });
            Duzenle(W + ad + "_Dis.prefab", g =>
            {
                var model = g.transform.Find("Model");
                foreach (var t in model.Cast<Transform>().Where(t => t.name.StartsWith(ad + "_")).ToArray()) Object.DestroyImmediate(t.gameObject);
                var k = AssetDatabase.LoadAssetAtPath<GameObject>(V + ad + "_Uzak.fbx").GetComponentInChildren<MeshFilter>(true).transform;
                var p = Parca(k, model, uzak);
                p.name = ad + "_Govde";
                p.GetComponent<MeshRenderer>().shadowCastingMode = ShadowCastingMode.On;
            });
            // Altın sürümler bu prefab'ların türevidir: yalnız malzemeleri değişir
            foreach (var (ek, asil, kaplama) in new[] { ("", yakin, altin), ("_Dis", uzak, altinUzak) })
                Duzenle(A + ad + ek + ".prefab", g =>
                {
                    foreach (var r in g.GetComponentsInChildren<MeshRenderer>(true)) if (r.sharedMaterial == asil) r.sharedMaterial = kaplama;
                });
        }

        static void Duzenle(string yol, System.Action<GameObject> is_)
        {
            var g = PrefabUtility.LoadPrefabContents(yol);
            try { is_(g); PrefabUtility.SaveAsPrefabAsset(g, yol); }
            finally { PrefabUtility.UnloadPrefabContents(g); }
        }

        static Transform Parca(Transform kaynak, Transform ust, Material mal)
        {
            var o = new GameObject(kaynak.name, typeof(MeshFilter), typeof(MeshRenderer));
            o.transform.SetParent(ust, false);
            o.transform.SetLocalPositionAndRotation(kaynak.localPosition, kaynak.localRotation);
            o.GetComponent<MeshFilter>().sharedMesh = kaynak.GetComponent<MeshFilter>().sharedMesh;
            var r = o.GetComponent<MeshRenderer>();
            r.sharedMaterials = Enumerable.Repeat(mal, o.GetComponent<MeshFilter>().sharedMesh.subMeshCount).ToArray();
            r.shadowCastingMode = ShadowCastingMode.Off;
            return o.transform;
        }

        static Texture2D Doku(string ad, bool normal, bool renk)
        {
            var yol = V + ad + ".png";
            if (AssetImporter.GetAtPath(yol) is not TextureImporter t) return null;
            t.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
            t.sRGBTexture = renk;
            (t.maxTextureSize, t.anisoLevel, t.mipmapEnabled, t.streamingMipmaps) = (4096, 8, true, true);
            t.textureCompression = TextureImporterCompression.CompressedHQ;
            t.SaveAndReimport();
            return AssetDatabase.LoadAssetAtPath<Texture2D>(yol);
        }

        static Material Bos(string ad)
        {
            var yol = V + ad + ".mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(yol);
            if (!m) AssetDatabase.CreateAsset(m = new Material(Shader.Find("Universal Render Pipeline/Lit")), yol);
            return m;
        }

        /// <summary>Metal haritası: R metal, G kapanma, A pürüzsüzlük. Unity'nin beklediği düzen budur.</summary>
        static Material Malzeme(string ad, string doku)
        {
            var m = Bos(ad);
            var metal = Doku(doku + "_MetalPuruzsuz", false, false);
            m.SetTexture("_BaseMap", Doku(doku + "_Renk", false, true));
            m.SetTexture("_BumpMap", Doku(doku + "_Normal", true, false));
            m.SetTexture("_MetallicGlossMap", metal);
            m.SetTexture("_OcclusionMap", metal);
            foreach (var k in new[] { "_NORMALMAP", "_METALLICSPECGLOSSMAP", "_OCCLUSIONMAP" }) m.EnableKeyword(k);
            m.SetFloat("_Smoothness", 1f);
            m.SetFloat("_OcclusionStrength", 1f);
            m.SetColor("_BaseColor", Color.white);
            EditorUtility.SetDirty(m);
            return m;
        }

        /// <summary>Altın kaplama: aynı girinti çıkıntı, aynalı sarı metal.</summary>
        static Material Altin(string ad, string doku)
        {
            var m = Bos(ad);
            m.SetTexture("_BumpMap", AssetDatabase.LoadAssetAtPath<Texture2D>(V + doku + "_Normal.png"));
            m.SetTexture("_OcclusionMap", AssetDatabase.LoadAssetAtPath<Texture2D>(V + doku + "_MetalPuruzsuz.png"));
            foreach (var k in new[] { "_NORMALMAP", "_OCCLUSIONMAP" }) m.EnableKeyword(k);
            m.SetColor("_BaseColor", new Color(1f, 0.74f, 0.29f));
            m.SetFloat("_Metallic", 1f);
            m.SetFloat("_Smoothness", 0.8f);
            EditorUtility.SetDirty(m);
            return m;
        }
    }
}
