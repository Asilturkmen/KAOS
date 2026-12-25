using System.IO;
using UnityEditor;
using UnityEngine;

namespace Kaos.GeceGunduz.EditorTools
{
    /// <summary>Gece gündüz malzemelerini ve prefab'ını kurar. Var olan malzemenin ayarlarına dokunmaz.</summary>
    public static class GeceGunduzKur
    {
        const string K = "Assets/KAOS/Features/GeceGunduz/";

        [MenuItem("KAOS/Gece Gündüzü Kur")]
        public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            Directory.CreateDirectory(K + "Materials");
            Directory.CreateDirectory(K + "Resources/KaosFeatures");
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            Material gok = Malzeme("GokKubbe", "Kaos/Gok"), parilti = Malzeme("LambaParilti", "Kaos/GeceLamba"), havuz = Malzeme("LambaHavuz", "Kaos/GeceHavuz");
            if (gok == null || parilti == null || havuz == null) return "Gece gündüz kurulamadı: gölgelendirici bulunamadı ya da derlenmedi.";

            var kok = new GameObject("GeceGunduz");
            try
            {
                Bagla(kok.AddComponent<Gokyuzu>(), ("gok", gok));
                Bagla(kok.AddComponent<GeceIsiklari>(), ("parilti", parilti), ("havuz", havuz));
                kok.AddComponent<OnlineSaat>();
                kok.AddComponent<SaatYazisi>();
                PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/GeceGunduz.prefab");
            }
            finally { Object.DestroyImmediate(kok); }
            AssetDatabase.SaveAssets();
            return "Gece gündüz kuruldu.";
        }

        static Material Malzeme(string ad, string golgelendirici)
        {
            var s = Shader.Find(golgelendirici);
            if (s == null) return null;
            var yol = K + "Materials/" + ad + ".mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(yol);
            if (m == null) AssetDatabase.CreateAsset(m = new Material(s), yol);
            else if (m.shader != s) m.shader = s;
            return m;
        }

        static void Bagla(Object nesne, params (string alan, Object deger)[] alanlar)
        {
            var so = new SerializedObject(nesne);
            foreach (var (alan, deger) in alanlar) so.FindProperty(alan).objectReferenceValue = deger;
            so.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
