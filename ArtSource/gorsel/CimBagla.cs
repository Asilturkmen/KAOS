using UnityEditor; using UnityEngine;
public static class CimBagla
{
    public static string Yap()
    {
        const string P = "Assets/KAOS/Features/Kampus/Resources/KaosFeatures/Kampus.prefab", M = "Assets/KAOS/Features/Kampus/Materials/"; var k = PrefabUtility.LoadPrefabContents(P); int n = 0;
        foreach (var c in k.GetComponentsInChildren<Kaos.Kampus.CimCizer>(true))
        {
            var s = new SerializedObject(c); s.FindProperty("zemin").objectReferenceValue = AssetDatabase.LoadAssetAtPath<Material>(M + (s.FindProperty("harita").objectReferenceValue.name == "Ot" ? "Zemin" : "ZeminDis") + ".mat");
            s.FindProperty("uzaklik").floatValue = 42; s.FindProperty("uzaklikHafif").floatValue = 13; s.FindProperty("aralik").floatValue = .34f; s.ApplyModifiedPropertiesWithoutUndo(); n++;
        }
        PrefabUtility.SaveAsPrefabAsset(k, P); PrefabUtility.UnloadPrefabContents(k); return n + " cim cizer baglandi";
    }
}
