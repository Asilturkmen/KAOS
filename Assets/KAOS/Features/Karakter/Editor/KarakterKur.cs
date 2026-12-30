using System.IO;
using UnityEditor;
using UnityEngine;

namespace Kaos.Karakter.EditorTools
{
    /// <summary>Oynanabilir karakterlerin listesini, tanıtım resimlerini ve başlangıç prefab'ını kurar (KAOS > Karakterleri kur).</summary>
    public static class KarakterKur
    {
        const string K = "Assets/KAOS/Features/Karakter/", I = "Assets/KAOS/Features/Insanlar/Prefabs/";

        static readonly (string dosya, string ad, string unvan, string tanim, string kol, string ten, bool kisa)[] Liste =
        {
            (I + "Oyuncu_Riza.prefab", "Rıza Kaptan", "Eski tekne kaptanı", "Mağusa limanında herkesin bir borcu vardır, çoğu da ona.", "#7A1B2E", "#CA815C", true),
            (I + "Oyuncu_Deniz.prefab", "Deniz", "Kaykaycı", "Yokuş varsa iner, duvar varsa üstünden geçer.", "#E5A933", "#BD8064", false),
            (I + "Oyuncu_Baran.prefab", "Baran", "Mahalle basketçisi", "Potaya da adama da yukarıdan bakar.", "#A1A3AA", "#915634", false),
            (I + "Oyuncu_Halil.prefab", "Halil Usta", "Tamirci", "Sesinden motoru, bakışından adamı tanır.", "#304763", "#B47B5C", true),
            ("Assets/KAOS/Core/KaosKarakter.prefab", "Kaosçu", "İlk günden beri burada", "Kaskını hiç çıkarmaz, nedenini söylemez.", "#D4571E", "#CA8A66", false),
        };

        [MenuItem("KAOS/Karakterleri kur")] public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            if (EditorApplication.isPlaying) return "Önce oyunu durdur: açıkken kurulursa özellik kapalı kaydedilir.";
            Directory.CreateDirectory(K + "Resimler");
            var g = new GameObject("Karakterler");
            var rapor = "";
            try
            {
                var so = new SerializedObject(g.AddComponent<Karakterler>());
                var p = so.FindProperty("kisiler");
                foreach (var k in Liste)
                {
                    var o = AssetDatabase.LoadAssetAtPath<GameObject>(k.dosya);
                    if (!o) { rapor += k.ad + " henüz yok. "; continue; }
                    var e = p.GetArrayElementAtIndex(p.arraySize++);
                    e.FindPropertyRelative("ad").stringValue = k.ad;
                    e.FindPropertyRelative("unvan").stringValue = k.unvan;
                    e.FindPropertyRelative("tanim").stringValue = k.tanim;
                    e.FindPropertyRelative("prefab").objectReferenceValue = o.GetComponentInChildren<KaosCharacter>(true);
                    e.FindPropertyRelative("kisaKol").boolValue = k.kisa;
                    ColorUtility.TryParseHtmlString(k.kol, out var kol);
                    ColorUtility.TryParseHtmlString(k.ten, out var ten);
                    e.FindPropertyRelative("kol").colorValue = kol;
                    e.FindPropertyRelative("ten").colorValue = ten;
                    e.FindPropertyRelative("resim").objectReferenceValue = Resim(o, Path.GetFileNameWithoutExtension(k.dosya));
                    rapor += k.ad + ", ";
                }
                so.ApplyModifiedPropertiesWithoutUndo();
                PrefabUtility.SaveAsPrefabAsset(g, K + "Resources/KaosFeatures/Karakterler.prefab");
            }
            finally { Object.DestroyImmediate(g); }
            AssetDatabase.SaveAssets();
            return "Karakterler kuruldu: " + rapor;
        }

        static Texture2D Resim(GameObject prefab, string ad)
        {
            var yer = new Vector3(0f, 3000f, 0f);
            var o = Object.Instantiate(prefab, yer, Quaternion.identity);
            o.hideFlags = HideFlags.DontSave;
            foreach (var l in o.GetComponentsInChildren<LODGroup>()) l.ForceLOD(0);
            var k = o.GetComponentInChildren<KaosCharacter>();
            var a = k.GetComponent<Animator>();
            var klip = new SerializedObject(k).FindProperty("idle").objectReferenceValue as AnimationClip;
            if (klip) klip.SampleAnimation(a.gameObject, 0.4f);
            // klip gövdeyi yerinden oynatabilir: ortasını çizilen parçalardan bul


            foreach (var r in o.GetComponentsInChildren<Renderer>()) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            yer = new Vector3(a.GetBoneTransform(HumanBodyBones.Hips).position.x, a.transform.position.y, a.GetBoneTransform(HumanBodyBones.Hips).position.z);
            var isiklar = new GameObject("Isik") { hideFlags = HideFlags.DontSave };
            void Isik(float x, float y, float guc, Color renk) { var i = new GameObject("i") { hideFlags = HideFlags.DontSave }.AddComponent<Light>(); i.transform.SetParent(isiklar.transform); (i.type, i.intensity, i.color) = (LightType.Directional, guc, renk); i.transform.rotation = Quaternion.Euler(x, y, 0f); }
            Isik(32f, 205f, 1.5f, new Color(1f, 0.93f, 0.84f));
            Isik(10f, 40f, 1.1f, new Color(1f, 0.55f, 0.30f));   // arkadan turuncu kenar
            var kam = new GameObject("Kamera") { hideFlags = HideFlags.DontSave }.AddComponent<Camera>();
            var rt = new RenderTexture(384, 768, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB) { antiAliasing = 4 };
            var sis = RenderSettings.fog;
            var es = ShaderUtil.allowAsyncCompilation;
            try
            {
                (RenderSettings.fog, ShaderUtil.allowAsyncCompilation) = (false, false);
                (kam.clearFlags, kam.backgroundColor, kam.fieldOfView, kam.farClipPlane, kam.targetTexture) = (CameraClearFlags.SolidColor, new Color(0.10f, 0.115f, 0.15f), 20f, 60f, rt);
                kam.transform.position = yer + new Vector3(1.1f, 1.25f, 5.5f);
                kam.transform.LookAt(yer + Vector3.up * 0.92f);
                kam.Render();
                RenderTexture.active = rt;
                var d = new Texture2D(384, 768, TextureFormat.RGB24, false);
                d.ReadPixels(new Rect(0, 0, 384, 768), 0, 0);
                d.Apply();
                var yol = $"{K}Resimler/{ad}.png";
                File.WriteAllBytes(yol, d.EncodeToPNG());
                Object.DestroyImmediate(d);
                AssetDatabase.ImportAsset(yol);
                return AssetDatabase.LoadAssetAtPath<Texture2D>(yol);
            }
            finally
            {
                (RenderSettings.fog, ShaderUtil.allowAsyncCompilation) = (sis, es);
                RenderTexture.active = null;
                kam.targetTexture = null;
                Object.DestroyImmediate(rt);
                Object.DestroyImmediate(o);
                Object.DestroyImmediate(isiklar);
                Object.DestroyImmediate(kam.gameObject);
            }
        }
    }
}
