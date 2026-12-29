using System.IO;
using UnityEditor;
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
                PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/Yasam.prefab");
            }
            finally { Object.DestroyImmediate(kok); }
            AssetDatabase.SaveAssets();
            return "Yaşam kuruldu.";
        }
    }
}
