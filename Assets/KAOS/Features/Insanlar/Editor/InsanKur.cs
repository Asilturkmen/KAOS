using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Kaos.Insanlar
{
    /// <summary>ArtSource/insan çıktılarından (Models, Textures) malzeme, prefab ve listeyi kurar.</summary>
    public static class InsanKur
    {
        const string K = "Assets/KAOS/Features/Insanlar/";

        [MenuItem("KAOS/İnsanları kur")]
        public static string Kur()
        {
            Dokular();
            var kaynak = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/KAOS/Core/KaosKarakter.prefab").GetComponentInChildren<KaosCharacter>(true);
            var kisiler = new List<InsanListesi.Kisi>();
            var rapor = "";
            foreach (var yol in Directory.GetFiles(K + "Models", "*.fbx").Select(y => y.Replace('\\', '/')).OrderBy(y => y))
            {
                var ad = Path.GetFileNameWithoutExtension(yol);
                Model(yol);
                var g = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(yol));
                g.name = ad;
                var r = g.GetComponentInChildren<SkinnedMeshRenderer>();
                // FBX'teki malzeme adı K_m022_body biçiminde: son parça dokunun adıdır
                r.sharedMaterials = Adlar(yol).Select(m => Malzeme(ad, m.Split('_').Last())).ToArray();
                r.quality = SkinQuality.Bone4;
                r.updateWhenOffscreen = false;
                r.localBounds = new Bounds(r.localBounds.center, r.localBounds.size + Vector3.one * 0.6f);
                var an = g.GetComponent<Animator>();
                an.applyRootMotion = false;
                var kar = g.AddComponent<KaosCharacter>();
                EditorUtility.CopySerialized(kaynak, kar);
                var kemik = g.GetComponentsInChildren<Transform>(true);
                var so = new SerializedObject(kar);
                so.FindProperty("selfDriven").boolValue = true;
                so.FindProperty("relaxed").boolValue = true;
                so.FindProperty("legs").objectReferenceValue = r;
                so.FindProperty("eyes").objectReferenceValue = null;
                Dizi(so.FindProperty("upperBody"), r);
                Dizi(so.FindProperty("lids"), new[] { "lid_top_r", "lid_top_l", "lid_bot_r", "lid_bot_l" }.Select(n => kemik.First(t => t.name == n)).ToArray<Object>());
                so.ApplyModifiedPropertiesWithoutUndo();
                var p = PrefabUtility.SaveAsPrefabAsset(g, K + $"Prefabs/{ad}.prefab");
                rapor += $"{ad} {an.avatar && an.avatar.isHuman && an.avatar.isValid} {r.sharedMesh.triangles.Length / 3}; ";
                Object.DestroyImmediate(g);
                kisiler.Add(new InsanListesi.Kisi { prefab = p.GetComponent<KaosCharacter>(), grup = GrupBul(ad) });
            }
            var ly = K + "Resources/InsanListesi.asset";
            var liste = AssetDatabase.LoadAssetAtPath<InsanListesi>(ly);
            if (!liste) AssetDatabase.CreateAsset(liste = ScriptableObject.CreateInstance<InsanListesi>(), ly);
            liste.kisiler = kisiler.ToArray();
            EditorUtility.SetDirty(liste);
            AssetDatabase.SaveAssets();
            return rapor;
        }

        static Grup GrupBul(string ad) => ad switch
        {
            "Business_Male_01" or "Business_Male_04" => Grup.Koruma,
            "Business_Male_06" or "Business_Female_01" => Grup.Krupiye,
            _ => Grup.Sivil,
        };

        static void Dizi(SerializedProperty p, params Object[] o)
        {
            p.arraySize = o.Length;
            for (var i = 0; i < o.Length; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = o[i];
        }

        static string[] Adlar(string yol) => AssetDatabase.LoadAssetAtPath<GameObject>(yol).GetComponentInChildren<SkinnedMeshRenderer>().sharedMaterials.Select(m => m.name).ToArray();

        static void Model(string yol)
        {
            var im = (ModelImporter)AssetImporter.GetAtPath(yol);
            if (im.animationType == ModelImporterAnimationType.Human && im.userData == "kuruldu")
            {
                if (!im.isReadable) { im.isReadable = true; im.SaveAndReimport(); }   // katana ağı çalışırken keser (Silahlar/Kesme)
                return;
            }
            im.isReadable = true;
            im.animationType = ModelImporterAnimationType.Human;
            im.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
            im.importAnimation = false;
            im.importBlendShapes = false;
            im.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            im.materialLocation = ModelImporterMaterialLocation.InPrefab;
            im.optimizeGameObjects = false;
            im.meshCompression = ModelImporterMeshCompression.Low;
            im.SaveAndReimport();
            // Çene insan iskeletine bağlanırsa klipler ağzı açar; onu kod oynatır
            var hd = im.humanDescription;
            hd.human = AssetDatabase.LoadAllAssetsAtPath(yol).OfType<Avatar>().First().humanDescription.human.Where(h => h.humanName != "Jaw").ToArray();
            im.humanDescription = hd;
            im.userData = "kuruldu";
            im.SaveAndReimport();
        }

        static void Dokular()
        {
            foreach (var yol in Directory.GetFiles(K + "Textures").Where(y => y.EndsWith(".png") || y.EndsWith(".jpg")).Select(y => y.Replace('\\', '/')))
            {
                var im = (TextureImporter)AssetImporter.GetAtPath(yol);
                var normal = yol.Contains("_normal");
                if (im.userData == "kuruldu") continue;
                im.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
                im.maxTextureSize = normal ? 512 : 1024;
                im.textureCompression = TextureImporterCompression.Compressed;
                im.alphaIsTransparency = yol.EndsWith(".png");
                im.mipMapsPreserveCoverage = yol.EndsWith(".png");
                im.alphaTestReferenceValue = 0.4f;
                im.streamingMipmaps = true;
                im.userData = "kuruldu";
                im.SaveAndReimport();
            }
        }

        static Texture2D Doku(string ad)
        {
            foreach (var u in new[] { ".png", ".jpg" })
                if (File.Exists(K + "Textures/" + ad + u)) return AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/" + ad + u);
            return null;
        }

        static Material Malzeme(string kisi, string parca)
        {
            var yol = K + $"Materials/{kisi}_{parca}.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(yol);
            if (!m) AssetDatabase.CreateAsset(m = new Material(Shader.Find("Universal Render Pipeline/Lit")), yol);
            m.SetTexture("_BaseMap", Doku($"{kisi}_{parca}_color"));
            var n = Doku($"{kisi}_{parca}_normal");
            if (n)
            {
                m.SetTexture("_BumpMap", n);
                m.EnableKeyword("_NORMALMAP");
            }
            m.SetFloat("_Smoothness", parca == "head" ? 0.34f : 0.18f);
            m.enableInstancing = true;
            if (parca == "opacity")
            {
                m.SetFloat("_AlphaClip", 1f);
                m.SetFloat("_Cutoff", 0.4f);
                m.SetFloat("_Cull", 0f);
                m.EnableKeyword("_ALPHATEST_ON");
                m.renderQueue = 2450;
            }
            EditorUtility.SetDirty(m);
            return m;
        }
    }
}
