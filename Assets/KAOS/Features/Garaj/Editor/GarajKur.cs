using System.IO;
using System.Linq;
using Kaos.Araclar;
using UnityEditor;
using UnityEngine;

namespace Kaos.Garaj
{
    /// <summary>Garaj listesini ve araç resimlerini üretir. Araç modeli değişince ya da yeni araç eklenince yeniden çalıştırılır.</summary>
    public static class GarajKur
    {
        const string K = "Assets/KAOS/Features/Garaj/";
        static readonly Color Zemin = new(0.17f, 0.20f, 0.27f);

        // tür, boya numarası
        static readonly (string tip, int boya)[] Sira =
        {
            ("F16", 0), ("E93", 0), ("F1", 0), ("Spor", 3), ("Sedan", 1), ("Hatch", 4), ("Suv", 2), ("Pikap", 5), ("Panelvan", 0), ("Taksi", 0), ("Guvenlik", 0), ("DaVinci", 0), ("Otobus", 0), ("Ambulans", 0),
        };

        [MenuItem("KAOS/Garaj Kur")]
        public static string Kur()
        {
            var dunya = new SerializedObject(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/KAOS/Features/Araclar/Resources/KaosFeatures/Araclar.prefab").GetComponentInChildren<AracDunya>(true));
            var tipler = dunya.FindProperty("tipler");
            var boyalar = dunya.FindProperty("boyalar");
            var g = new GameObject("Garaj");
            var so = new SerializedObject(g.AddComponent<Garaj>());
            var liste = so.FindProperty("secenekler");
            liste.arraySize = Sira.Length;
            var sis = RenderSettings.fog;
            var es = ShaderUtil.allowAsyncCompilation;
            RenderSettings.fog = false;
            ShaderUtil.allowAsyncCompilation = false;
            try
            {
                for (var i = 0; i < Sira.Length; i++)
                {
                    var (tip, boya) = Sira[i];
                    Arac prefab = null;
                    var boyut = Vector3.zero;
                    for (var j = 0; j < tipler.arraySize; j++)
                    {
                        var t = tipler.GetArrayElementAtIndex(j);
                        if (t.FindPropertyRelative("ad").stringValue != tip) continue;
                        prefab = (Arac)t.FindPropertyRelative("prefab").objectReferenceValue;
                        boyut = t.FindPropertyRelative("boyut").vector3Value;
                    }
                    if (prefab == null)
                    {
                        prefab = AssetDatabase.FindAssets("t:Prefab", new[] { $"Assets/KAOS/Features/{tip}" }).Select(AssetDatabase.GUIDToAssetPath)
                            .Select(AssetDatabase.LoadAssetAtPath<GameObject>).Select(x => x.GetComponent<Arac>()).First(x => x != null);
                        boyut = tip == "F16" ? new Vector3(10.2f, 5.1f, 15.2f) : tip == "F1" ? new Vector3(2.04f, 1.1f, 5.5f) : new Vector3(1.8f, 1.4f, 4.6f);
                    }
                    var s = liste.GetArrayElementAtIndex(i);
                    s.FindPropertyRelative("tip").stringValue = tip;
                    s.FindPropertyRelative("ad").stringValue = prefab.Ad;
                    s.FindPropertyRelative("boyut").vector3Value = boyut;
                    s.FindPropertyRelative("resim").objectReferenceValue = Resim(prefab, tip, (Material)boyalar.GetArrayElementAtIndex(boya).objectReferenceValue, boyut);
                }
            }
            finally
            {
                RenderSettings.fog = sis;
                ShaderUtil.allowAsyncCompilation = es;
            }
            so.ApplyModifiedPropertiesWithoutUndo();
            PrefabUtility.SaveAsPrefabAsset(g, K + "Resources/KaosFeatures/Garaj.prefab");
            Object.DestroyImmediate(g);
            AssetDatabase.SaveAssets();
            return "Garaj kuruldu: " + Sira.Length;
        }

        static Texture2D Resim(Arac prefab, string tip, Material boya, Vector3 boyut)
        {
            var yer = new Vector3(0f, 3000f, 0f);
            var a = Object.Instantiate(prefab.gameObject, yer, Quaternion.identity);
            a.hideFlags = HideFlags.DontSave;
            foreach (var l in a.GetComponentsInChildren<LODGroup>()) l.ForceLOD(0);
            foreach (var l in a.GetComponentsInChildren<Light>(true)) l.enabled = false;
            foreach (var r in a.GetComponentsInChildren<Renderer>())
            {
                var m = r.sharedMaterials;
                for (var i = 0; i < m.Length; i++) if (m[i] != null && m[i].name.StartsWith("Boya")) m[i] = boya;
                r.sharedMaterials = m;
            }
            var isik = new GameObject("Isik") { hideFlags = HideFlags.DontSave }.AddComponent<Light>();
            isik.type = LightType.Directional;
            isik.intensity = 1.1f;
            isik.transform.rotation = Quaternion.Euler(38f, 200f, 0f);
            var kam = new GameObject("Kamera") { hideFlags = HideFlags.DontSave }.AddComponent<Camera>();
            var rt = new RenderTexture(512, 288, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            try
            {
                kam.clearFlags = CameraClearFlags.SolidColor;
                kam.backgroundColor = Zemin;
                kam.fieldOfView = 24f;
                kam.farClipPlane = 80f;
                kam.targetTexture = rt;
                var orta = yer + Vector3.up * (boyut.y * 0.47f);
                var yon = Quaternion.Euler(0f, 38f, 0f) * new Vector3(0f, 0.26f, 1f);
                kam.transform.position = orta + yon.normalized * (boyut.z * 1.5f + 0.9f);
                kam.transform.LookAt(orta);
                kam.Render();
                RenderTexture.active = rt;
                var d = new Texture2D(512, 288, TextureFormat.RGB24, false);
                d.ReadPixels(new Rect(0, 0, 512, 288), 0, 0);
                d.Apply();
                var yol = $"{K}Resimler/{tip}.png";
                File.WriteAllBytes(yol, d.EncodeToPNG());
                Object.DestroyImmediate(d);
                AssetDatabase.ImportAsset(yol, ImportAssetOptions.ForceSynchronousImport);
                var ti = (TextureImporter)AssetImporter.GetAtPath(yol);
                ti.mipmapEnabled = false;
                ti.npotScale = TextureImporterNPOTScale.None;
                ti.wrapMode = TextureWrapMode.Clamp;
                ti.SaveAndReimport();
                return AssetDatabase.LoadAssetAtPath<Texture2D>(yol);
            }
            finally
            {
                RenderTexture.active = null;
                Object.DestroyImmediate(kam.gameObject);
                Object.DestroyImmediate(isik.gameObject);
                Object.DestroyImmediate(a);
                Object.DestroyImmediate(rt);
            }
        }
    }
}
