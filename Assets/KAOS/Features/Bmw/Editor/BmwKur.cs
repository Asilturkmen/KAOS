using System.IO;
using Kaos.Araclar;
using Kaos.Araclar.Editor;
using UnityEditor;
using UnityEngine;

namespace Kaos.Bmw.Editor
{
    /// <summary>BMW prefab'ını, müzik içe aktarma ayarlarını ve trafik prefab'ını kurar. Öteki araçlara dokunmaz.</summary>
    public static class BmwKur
    {
        const string K = "Assets/KAOS/Features/Bmw/";
        const string A = "Assets/KAOS/Features/Araclar/";

        [MenuItem("KAOS/BMW Trafiğini Kur")]
        public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            var araba = AracKur.TekKur("Bmw");
            var muzikler = new AudioClip[3];
            for (var i = 0; i < 3; i++)
            {
                var yol = K + "Audio/Muzik" + (i + 1) + ".wav";
                var ice = (AudioImporter)AssetImporter.GetAtPath(yol);
                var s = ice.defaultSampleSettings;
                s.loadType = AudioClipLoadType.CompressedInMemory;
                s.compressionFormat = AudioCompressionFormat.Vorbis;
                s.quality = 0.6f;
                ice.defaultSampleSettings = s;
                ice.SaveAndReimport();
                muzikler[i] = AssetDatabase.LoadAssetAtPath<AudioClip>(yol);
            }

            var kok = new GameObject("Bmw");
            var trafik = kok.AddComponent<BmwTrafik>();
            var govde = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/KAOS/Core/KaosKarakter.prefab"), kok.transform);
            govde.name = "Surucu";
            var surucu = govde.GetComponent<KaosCharacter>();
            var so = new SerializedObject(surucu);
            so.FindProperty("selfDriven").boolValue = false;
            so.ApplyModifiedPropertiesWithoutUndo();
            govde.SetActive(false);

            so = new SerializedObject(trafik);
            void Ata(string ad, Object o) => so.FindProperty(ad).objectReferenceValue = o;
            void Dizi(string ad, Object[] o)
            {
                var p = so.FindProperty(ad);
                p.arraySize = o.Length;
                for (var i = 0; i < o.Length; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = o[i];
            }
            Material Boya(string ad) => AssetDatabase.LoadAssetAtPath<Material>(A + "Materials/Boya_" + ad + ".mat");
            Ata("prefab", araba);
            Dizi("boyalar", new Object[] { Boya("Siyah"), Boya("Beyaz"), Boya("Mavi"), Boya("Kirmizi") });
            Dizi("muzikler", muzikler);
            Ata("yollar", AssetDatabase.LoadAssetAtPath<TextAsset>(K + "Data/Yollar.txt"));
            Ata("surucu", surucu);
            Ata("surusKlibi", AssetDatabase.LoadAssetAtPath<AnimationClip>("Assets/KAOS/Core/Animations/Driving_Loop.anim"));
            Ata("motor", AssetDatabase.LoadAssetAtPath<MotorKatmanlari>(A + "Audio/Katman_Spor.asset"));
            Arac P(string ad) => AssetDatabase.LoadAssetAtPath<GameObject>(A + "Prefabs/" + ad + ".prefab").GetComponent<Arac>();
            Dizi("sivil", new Object[] { P("Sedan"), P("Hatch"), P("Suv"), P("Taksi"), P("Panelvan"), P("Hatch"), P("Pikap"), P("Sedan") });
            Dizi("sivilBoya", new Object[] { Boya("Beyaz"), Boya("Gumus"), Boya("Fume"), Boya("Siyah"), Boya("Bordo"), Boya("Lacivert"), Boya("Beyaz"), Boya("Kirmizi") });
            Ata("sivilMotor", AssetDatabase.LoadAssetAtPath<MotorKatmanlari>(A + "Audio/Katman_Motor.asset"));
            so.ApplyModifiedPropertiesWithoutUndo();

            Directory.CreateDirectory(K + "Resources/KaosFeatures");
            PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/Bmw.prefab");
            Object.DestroyImmediate(kok);
            AssetDatabase.SaveAssets();
            return "BMW kuruldu: " + AssetDatabase.GetAssetPath(araba);
        }
    }
}
