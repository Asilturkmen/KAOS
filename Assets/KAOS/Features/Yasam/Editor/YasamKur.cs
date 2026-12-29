using System.Collections.Generic;
using System.IO;
using UnityEditor;
using UnityEditor.Animations;
using UnityEngine;

namespace Kaos.Yasam.EditorTools
{
    /// <summary>Yaşayan dünyanın prefab'ı (KAOS > Yaşamı Kur).</summary>
    public static class YasamKur
    {
        const string K = "Assets/KAOS/Features/Yasam/", A = "Assets/KAOS/Core/Animations/";

        [MenuItem("KAOS/Yaşamı Kur")] public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            Directory.CreateDirectory(K + "Resources/KaosFeatures");
            AnimationClip C(string ad) => AssetDatabase.LoadAssetAtPath<AnimationClip>(A + ad + ".anim");
            var kok = new GameObject("Yasam");
            try
            {
                var so = new SerializedObject(kok.AddComponent<Yayalar>());
                so.FindProperty("yedek").objectReferenceValue = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/KAOS/Core/KaosKarakter.prefab").GetComponent<KaosCharacter>();
                foreach (var (alan, klip) in new[] { ("oturma", "Sitting_Idle_Loop"), ("oturmaKonusma", "Sitting_Talking_Loop"), ("konusma", "Idle_Talking_Loop"), ("kolBagli", "Idle_FoldArms_Loop") }) so.FindProperty(alan).objectReferenceValue = C(klip);
                so.ApplyModifiedPropertiesWithoutUndo();
                Directory.CreateDirectory(K + "Materials");
                var m = AssetDatabase.LoadAssetAtPath<Material>(K + "Materials/Ucusan.mat");
                if (!m) AssetDatabase.CreateAsset(m = new Material(Shader.Find("Kaos/Ucusan")), K + "Materials/Ucusan.mat");
                so = new SerializedObject(kok.AddComponent<Ucusanlar>()); so.FindProperty("malzeme").objectReferenceValue = m; so.ApplyModifiedPropertiesWithoutUndo();
                KediEkle(kok);
                KusEkle(kok);
                PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/Yasam.prefab");
            }
            finally { Object.DestroyImmediate(kok); }
            AssetDatabase.SaveAssets();
            return "Yaşam kuruldu.";
        }

        static void Doku(string ad, bool srgb, bool normal)
        {
            var i = (TextureImporter)AssetImporter.GetAtPath(K + "Textures/" + ad + ".png");
            i.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
            i.sRGBTexture = srgb; i.wrapMode = TextureWrapMode.Clamp; i.maxTextureSize = 1024; i.mipmapEnabled = true; i.anisoLevel = 4;
            i.SaveAndReimport();
        }

        static Texture2D Resim(string ad) => AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/" + ad + ".png");

        static void KediEkle(GameObject kok)
        {
            const string yol = K + "Models/Kedi.fbx";
            var mi = (ModelImporter)AssetImporter.GetAtPath(yol);
            mi.materialImportMode = ModelImporterMaterialImportMode.None; mi.animationType = ModelImporterAnimationType.Generic; mi.importAnimation = true; mi.importCameras = mi.importLights = false;
            var ana = mi.defaultClipAnimations[0];
            var klipler = new List<ModelImporterClipAnimation>();
            foreach (var (ad, bas, son) in new[] { ("Yuru", 0, 24), ("Kos", 25, 39), ("Otur", 40, 130), ("Yalan", 131, 203), ("Uzan", 204, 294), ("Bakin", 295, 415) })
                klipler.Add(new ModelImporterClipAnimation { name = ad, takeName = ana.takeName, firstFrame = bas, lastFrame = son, loopTime = true });
            mi.clipAnimations = klipler.ToArray();
            mi.SaveAndReimport();
            foreach (var d in new[] { "KediSari", "KediGri", "KediSiyahBeyaz" }) Doku(d, true, false);
            Doku("KediNormal", false, true); Doku("KediParlak", false, false);

            var ac = AnimatorController.CreateAnimatorControllerAtPath(K + "Models/Kedi.controller");
            foreach (var o in AssetDatabase.LoadAllAssetsAtPath(yol))
                if (o is AnimationClip c && !c.name.StartsWith("__")) { var s = ac.layers[0].stateMachine.AddState(c.name); s.motion = c; if (c.name == "Otur") ac.layers[0].stateMachine.defaultState = s; }

            var m = new Material[3];
            for (var i = 0; i < 3; i++)
            {
                var ad = new[] { "KediSari", "KediGri", "KediSiyahBeyaz" }[i];
                var y = K + "Materials/" + ad + ".mat";
                m[i] = AssetDatabase.LoadAssetAtPath<Material>(y);
                if (!m[i]) AssetDatabase.CreateAsset(m[i] = new Material(Shader.Find("Universal Render Pipeline/Lit")), y);
                m[i].SetTexture("_BaseMap", Resim(ad)); m[i].SetTexture("_BumpMap", Resim("KediNormal")); m[i].SetTexture("_MetallicGlossMap", Resim("KediParlak"));
                m[i].SetFloat("_Smoothness", 1f); m[i].EnableKeyword("_NORMALMAP"); m[i].EnableKeyword("_METALLICSPECGLOSSMAP");
                EditorUtility.SetDirty(m[i]);
            }

            var k = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(yol));
            var a = k.GetComponent<Animator>() ? k.GetComponent<Animator>() : k.AddComponent<Animator>();
            a.runtimeAnimatorController = ac; a.applyRootMotion = false; a.cullingMode = AnimatorCullingMode.CullCompletely;
            var lod = k.AddComponent<LODGroup>();
            Renderer[] R(string ad) { var l = new List<Renderer>(); foreach (var r in k.GetComponentsInChildren<Renderer>(true)) if (r.name == ad) { r.sharedMaterial = m[0]; l.Add(r); } return l.ToArray(); }
            lod.SetLODs(new[] { new LOD(0.10f, R("KediGovde")), new LOD(0.035f, R("KediOrta")), new LOD(0.006f, R("KediUzak")) });
            lod.RecalculateBounds();
            Directory.CreateDirectory(K + "Prefabs");
            var p = PrefabUtility.SaveAsPrefabAsset(k, K + "Prefabs/Kedi.prefab");
            Object.DestroyImmediate(k);

            var so = new SerializedObject(kok.AddComponent<Kediler>());
            so.FindProperty("kedi").objectReferenceValue = p;
            var d2 = so.FindProperty("kurkler"); d2.arraySize = 3;
            for (var i = 0; i < 3; i++) d2.GetArrayElementAtIndex(i).objectReferenceValue = m[i];
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        static void KusEkle(GameObject kok)
        {
            const string yol = K + "Models/Kuslar.fbx";
            var mi = (ModelImporter)AssetImporter.GetAtPath(yol);
            mi.materialImportMode = ModelImporterMaterialImportMode.None; mi.animationType = ModelImporterAnimationType.None; mi.importAnimation = false; mi.importCameras = mi.importLights = false; mi.isReadable = false;
            mi.SaveAndReimport();
            Doku("Kuslar", true, false);
            var y = K + "Materials/Kus.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(y);
            if (!m) AssetDatabase.CreateAsset(m = new Material(Shader.Find("Kaos/Kus")), y);
            m.SetTexture("_BaseMap", Resim("Kuslar")); m.enableInstancing = true; EditorUtility.SetDirty(m);
            Mesh Ag(string ad) { foreach (var o in AssetDatabase.LoadAllAssetsAtPath(yol)) if (o is Mesh g && g.name == ad) return g; Debug.LogError("Kuş ağı yok: " + ad); return null; }
            var so = new SerializedObject(kok.AddComponent<Kuslar>());
            foreach (var (alan, ad) in new[] { ("guvercinUcan", "GuvercinUcan"), ("guvercinDuran", "GuvercinDuran"), ("kargaUcan", "KargaUcan") }) so.FindProperty(alan).objectReferenceValue = Ag(ad);
            so.FindProperty("malzeme").objectReferenceValue = m;
            so.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
