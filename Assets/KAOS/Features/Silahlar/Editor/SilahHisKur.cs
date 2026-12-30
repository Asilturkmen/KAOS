using UnityEditor;
using UnityEngine;

namespace Kaos.Silahlar.Editor
{
    /// <summary>Alev, duman ve kovan malzemelerini kurar, ateşli silahların his ayarlarını yazar. Ayarı burada değiştir, sonra menüden çalıştır.</summary>
    public static class SilahHisKur
    {
        const string K = "Assets/KAOS/Features/Silahlar/Resources/KaosSilah/", Cekirdek = "Assets/KAOS/Core/Weapons/", Silah = "Assets/KAOS/Features/Silahlar/";

        [MenuItem("KAOS/Silah hissini kur")]
        public static void Kur()
        {
            if (EditorApplication.isPlaying) { Debug.LogWarning("Oyun açıkken kurulmaz."); return; }
            Malzeme("NamluAlevi", "Kaos/NamluAlevi");
            Malzeme("Duman", "Kaos/NamluDumani");
            var k = Malzeme("Kovan", "Universal Render Pipeline/Lit");
            k.SetColor("_BaseColor", new Color(0.80f, 0.56f, 0.25f));
            k.SetFloat("_Metallic", 1f);
            k.SetFloat("_Smoothness", 0.74f);
            k.enableInstancing = true;

            foreach (var yol in new[] { Cekirdek + "Tufek.prefab", "Assets/KAOS/Features/Kumarhane/Prefabs/AltinTufek.prefab" })
                Ayar(yol, ("reloadTime", 2.05f), ("recoilUp", 0.62f), ("recoilSide", 0.30f), ("kickBack", 1.7f), ("kickUp", 78f), ("aimTime", 0.26f), ("sprintToFire", 0.21f), ("drawTime", 0.55f), ("emptyReloadScale", 1.3f));
            foreach (var yol in new[] { Cekirdek + "Tabanca.prefab", "Assets/KAOS/Features/Kumarhane/Prefabs/AltinTabanca.prefab" })
                Ayar(yol, ("reloadTime", 1.55f), ("recoilUp", 1.35f), ("recoilSide", 0.42f), ("kickBack", 1.9f), ("kickUp", 190f), ("aimTime", 0.18f), ("sprintToFire", 0.14f), ("drawTime", 0.36f), ("emptyReloadScale", 1.28f));
            Ayar(Bul("Cifte"), ("aimTime", 0.24f), ("sprintToFire", 0.20f), ("drawTime", 0.52f));
            Ayar(Bul("Nisanci"), ("aimTime", 0.34f), ("sprintToFire", 0.26f), ("drawTime", 0.66f));
            AssetDatabase.SaveAssets();
        }

        static string Bul(string ad)
        {
            foreach (var g in AssetDatabase.FindAssets(ad + " t:Prefab", new[] { Silah.TrimEnd('/') }))
                if (System.IO.Path.GetFileNameWithoutExtension(AssetDatabase.GUIDToAssetPath(g)) == ad) return AssetDatabase.GUIDToAssetPath(g);
            return null;
        }

        static Material Malzeme(string ad, string golge)
        {
            var m = AssetDatabase.LoadAssetAtPath<Material>(K + ad + ".mat");
            if (!m) AssetDatabase.CreateAsset(m = new Material(Shader.Find(golge)), K + ad + ".mat");
            m.shader = Shader.Find(golge);
            EditorUtility.SetDirty(m);
            return m;
        }

        static void Ayar(string yol, params (string ad, float deger)[] ayarlar)
        {
            var g = string.IsNullOrEmpty(yol) ? null : AssetDatabase.LoadAssetAtPath<GameObject>(yol);
            if (!g) { Debug.LogWarning("Silah bulunamadı: " + yol); return; }
            var so = new SerializedObject(g.GetComponent<Weapon>());
            foreach (var (ad, deger) in ayarlar) so.FindProperty(ad).floatValue = deger;
            so.ApplyModifiedPropertiesWithoutUndo();
            PrefabUtility.SavePrefabAsset(g);
        }
    }
}
