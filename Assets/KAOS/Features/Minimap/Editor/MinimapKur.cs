using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Kaos.Minimap.Editor
{
    /// <summary>Minimap'in malzemesini ve prefab'ını kurar (KAOS > Minimap Kur). Harita dokusu ArtSource/minimap ile üretilir.</summary>
    public static class MinimapKur
    {
        const string K = "Assets/KAOS/Features/Minimap/";

        [MenuItem("KAOS/Minimap Kur")]
        public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            foreach (var y in Directory.GetFiles(K + "Textures", "*.png").Select(p => p.Replace('\\', '/')))
            {
                var i = (TextureImporter)AssetImporter.GetAtPath(y);
                var once = EditorJsonUtility.ToJson(i);
                var harita = y.EndsWith("Harita.png");
                i.maxTextureSize = 4096;
                i.mipmapEnabled = true;
                i.wrapMode = TextureWrapMode.Clamp;
                i.anisoLevel = 1;
                i.alphaIsTransparency = !harita;
                i.alphaSource = harita ? TextureImporterAlphaSource.None : TextureImporterAlphaSource.FromInput;
                i.textureCompression = harita ? TextureImporterCompression.Compressed : TextureImporterCompression.Uncompressed;
                if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
            }
            Texture2D D(string ad) => AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/" + ad + ".png");
            Directory.CreateDirectory(K + "Resources/KaosFeatures");
            var m = AssetDatabase.LoadAssetAtPath<Material>(K + "Minimap.mat");
            if (m == null) { m = new Material(Shader.Find("Kaos/Minimap")); AssetDatabase.CreateAsset(m, K + "Minimap.mat"); }
            m.shader = Shader.Find("Kaos/Minimap");
            var g = new GameObject("Minimap");
            var c = g.AddComponent<Minimap>();
            var so = new SerializedObject(c);
            so.FindProperty("harita").objectReferenceValue = D("Harita");
            so.FindProperty("malzeme").objectReferenceValue = m;
            so.FindProperty("yerler").objectReferenceValue = AssetDatabase.LoadAssetAtPath<TextAsset>(K + "Data/Yerler.txt");
            so.FindProperty("ok").objectReferenceValue = D("Ok");
            var s = so.FindProperty("simgeler");
            var adlar = System.Enum.GetNames(typeof(Simge));
            s.arraySize = adlar.Length;
            for (var i = 0; i < adlar.Length; i++) s.GetArrayElementAtIndex(i).objectReferenceValue = D("S_" + adlar[i]);
            so.ApplyModifiedPropertiesWithoutUndo();
            PrefabUtility.SaveAsPrefabAsset(g, K + "Resources/KaosFeatures/Minimap.prefab");
            Object.DestroyImmediate(g);
            AssetDatabase.SaveAssets();
            return "Minimap kuruldu";
        }
    }
}
