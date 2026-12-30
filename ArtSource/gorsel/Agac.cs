using System.Linq; using System.Text; using UnityEditor; using UnityEngine;
// Prefab ya da modelin ağacı: yer, dönüş, ölçek, üçgen, malzeme.
public static class Agac
{
    public static string Yaz(string yollar)
    {
        var sb = new StringBuilder();
        foreach (var y in yollar.Split('|'))
        {
            var g = AssetDatabase.LoadAssetAtPath<GameObject>(y); sb.AppendLine("== " + y + (g ? "" : " YOK")); if (!g) continue;
            foreach (var t in g.GetComponentsInChildren<Transform>(true)) { var f = t.GetComponent<MeshFilter>(); var r = t.GetComponent<MeshRenderer>(); var d = 0; for (var u = t; u != g.transform; u = u.parent) d++; sb.AppendLine($"{new string(' ', d * 2)}{t.name} y{t.localPosition.ToString("F3")} d{t.localEulerAngles.ToString("F0")} o{t.localScale.x:F2}" + (f && f.sharedMesh ? $" {f.sharedMesh.name} {f.sharedMesh.triangles.Length / 3}u kutu{f.sharedMesh.bounds.center.ToString("F3")}{f.sharedMesh.bounds.size.ToString("F3")}" : "") + (r ? " [" + string.Join(",", r.sharedMaterials.Select(m => m ? m.name : "-")) + "]" + (r.enabled ? "" : " kapali") : "")); }
        }
        return sb.ToString();
    }
}
