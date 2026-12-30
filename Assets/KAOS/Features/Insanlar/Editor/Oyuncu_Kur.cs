using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Kaos.Insanlar
{
    // Oyuncular ayrı kurulur. NPC listesi ve InsanKur'un taradığı klasörler değişmez.
    public static class Oyuncu_Kur
    {
        const string K = "Assets/KAOS/Features/Insanlar/";
        static readonly string[] Adlar = { "Riza", "Deniz", "Baran", "Halil" };

        [MenuItem("KAOS/Oyuncuları Kur")]
        public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            var kaynak = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/KAOS/Core/KaosKarakter.prefab")
                .GetComponentInChildren<KaosCharacter>(true);
            var rapor = "";
            foreach (var kisi in Adlar)
            {
                var ad = "Oyuncu_" + kisi;
                var model = K + $"Models/Oyuncular/{ad}.fbx";
                var doku = K + $"Textures/Oyuncular/{ad}_body_color.png";
                if (!File.Exists(model) || !File.Exists(doku))
                {
                    rapor += $"{ad} kaynağı eksik. ";
                    continue;
                }
                Model(model);
                var malzeme = Malzeme(ad, doku);
                var g = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(model));
                try
                {
                    g.name = ad;
                    var an = g.GetComponent<Animator>();
                    if (!an || !an.avatar || !an.avatar.isHuman || !an.avatar.isValid)
                        throw new System.InvalidOperationException($"{ad} Humanoid avatarı geçersiz.");
                    an.applyRootMotion = false;
                    var govde = g.GetComponentsInChildren<SkinnedMeshRenderer>(true);
                    var lod = Enumerable.Range(0, 3).Select(i => govde.Single(r => r.name == $"Insan_LOD{i}")).ToArray();
                    foreach (var r in lod)
                    {
                        if (!r.sharedMesh.isReadable || r.sharedMesh.subMeshCount != 1)
                            throw new System.InvalidOperationException($"{ad} {r.name} okunamıyor veya alt ağ sayısı yanlış.");
                        r.sharedMaterials = new[] { malzeme };
                        r.quality = SkinQuality.Bone4;
                        r.updateWhenOffscreen = false;
                        r.localBounds = new Bounds(r.localBounds.center, r.localBounds.size + Vector3.one * 0.6f);
                    }
                    var grup = g.GetComponent<LODGroup>() ?? g.AddComponent<LODGroup>();
                    grup.SetLODs(new[] {
                        new LOD(0.26f, new Renderer[] { lod[0] }),
                        new LOD(0.10f, new Renderer[] { lod[1] }),
                        new LOD(0.008f, new Renderer[] { lod[2] })
                    });
                    grup.RecalculateBounds();
                    var kar = g.AddComponent<KaosCharacter>();
                    EditorUtility.CopySerialized(kaynak, kar);
                    var kemik = g.GetComponentsInChildren<Transform>(true);
                    var so = new SerializedObject(kar);
                    so.FindProperty("selfDriven").boolValue = false;
                    so.FindProperty("relaxed").boolValue = false;
                    so.FindProperty("legs").objectReferenceValue = lod[0];
                    so.FindProperty("eyes").objectReferenceValue = null;
                    Dizi(so.FindProperty("upperBody"), lod);
                    Dizi(so.FindProperty("lids"), new[] { "lid_top_r", "lid_top_l", "lid_bot_r", "lid_bot_l" }
                        .Select(n => kemik.Single(t => t.name == n)).ToArray());
                    so.ApplyModifiedPropertiesWithoutUndo();
                    var ucgen = lod.Select(r => r.sharedMesh.GetIndexCount(0) / 3).ToArray();
                    if (ucgen[0] > 22000 || !(ucgen[0] > ucgen[1] && ucgen[1] > ucgen[2]))
                        throw new System.InvalidOperationException($"{ad} LOD bütçesi aşıldı.");
                    PrefabUtility.SaveAsPrefabAsset(g, K + $"Prefabs/{ad}.prefab", out var kaydedildi);
                    if (!kaydedildi) throw new IOException($"{ad} prefab kaydedilemedi.");
                    rapor += $"{ad} Humanoid {string.Join("/", ucgen)} üçgen. ";
                }
                finally { Object.DestroyImmediate(g); }
            }
            AssetDatabase.SaveAssets();
            return rapor;
        }

        static void Dizi(SerializedProperty p, Object[] degerler)
        {
            p.arraySize = degerler.Length;
            for (var i = 0; i < degerler.Length; i++)
                p.GetArrayElementAtIndex(i).objectReferenceValue = degerler[i];
        }

        static void Model(string yol)
        {
            var im = (ModelImporter)AssetImporter.GetAtPath(yol);
            im.animationType = ModelImporterAnimationType.Human;
            im.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
            im.importAnimation = false;
            im.importBlendShapes = false;
            im.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            im.materialLocation = ModelImporterMaterialLocation.InPrefab;
            im.optimizeGameObjects = false;
            im.meshCompression = ModelImporterMeshCompression.Off;
            im.isReadable = true;
            im.SaveAndReimport();
            // KaosCharacter çeneyi kendi kontrol eder.
            var hd = im.humanDescription;
            hd.human = AssetDatabase.LoadAllAssetsAtPath(yol).OfType<Avatar>().First()
                .humanDescription.human.Where(h => h.humanName != "Jaw").ToArray();
            im.humanDescription = hd;
            im.SaveAndReimport();
        }

        static Material Malzeme(string ad, string doku)
        {
            var im = (TextureImporter)AssetImporter.GetAtPath(doku);
            im.textureType = TextureImporterType.Default;
            im.maxTextureSize = 2048;
            im.sRGBTexture = true;
            im.mipmapEnabled = true;
            im.streamingMipmaps = true;
            im.textureCompression = TextureImporterCompression.Compressed;
            im.SaveAndReimport();
            var yol = K + $"Materials/{ad}_body.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(yol);
            if (!m) AssetDatabase.CreateAsset(m = new Material(Shader.Find("Universal Render Pipeline/Lit")), yol);
            m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>(doku));
            m.SetFloat("_Smoothness", 0.19f);
            m.enableInstancing = true;
            EditorUtility.SetDirty(m);
            return m;
        }
    }
}
