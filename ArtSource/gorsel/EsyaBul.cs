using System.Linq; using System.Text; using UnityEngine;
// Adı verilen sokak eşyalarının oyuncuya en yakın birkaç örneğinin yerini yazar.
public static class EsyaBul
{
    public static string Yap(string adlar)
    {
        var sb = new StringBuilder(); var hepsi = Object.FindObjectsByType<MeshRenderer>().Where(r => r.enabled).ToArray();
        foreach (var a in adlar.Split('|')) { var l = hepsi.Where(r => r.name.ToLowerInvariant().StartsWith(a) || r.transform.parent && r.transform.parent.name.ToLowerInvariant().StartsWith(a)).Take(2).ToArray(); sb.AppendLine($"{a}: " + (l.Length == 0 ? "yok" : string.Join(" ; ", l.Select(r => $"{r.name} ({r.bounds.center.x:F1},{r.bounds.min.y:F1},{r.bounds.center.z:F1}) boy {r.bounds.size:F1}")))); }
        return sb.ToString();
    }
}
