using System.Collections.Generic; using System.Linq; using System.Text; using UnityEngine;
public static class Havada
{
    // Havada duran ya da yere gömülen eşyayı bulur (Kampüs ve Salamis). Zemini kampüs kotundan ve aşağı ışından okur.
    public static string Bul(float pay)
    {
        var sb = new StringBuilder(); var say = 0; var g = new Dictionary<string, List<string>>();
        foreach (var r in Object.FindObjectsByType<MeshRenderer>(FindObjectsInactive.Include))
        {
            var kok = r.transform.root.name; if (kok != "Kampus" && kok != "SalamisYolu" && !kok.StartsWith("Kampus") && !kok.StartsWith("Salamis")) continue; var b = r.bounds; if (b.size.x > 7 || b.size.z > 7 || b.size.y > 6 || b.size.magnitude < .3f) continue; say++;
            var c = b.center; var y = Kaos.Kampus.KampusKotu.Yukseklik(c.x, c.z); var kot = y; foreach (var h in Physics.RaycastAll(new Vector3(c.x, b.min.y + .35f, c.z), Vector3.down, 30, ~0, QueryTriggerInteraction.Ignore)) if (!h.transform.IsChildOf(r.transform) && !r.transform.IsChildOf(h.transform) && h.point.y > kot && h.point.y < b.min.y + .3f) kot = h.point.y;
            var f = b.min.y - kot; if (f < pay && f > -1.2f) continue; var ad = r.name; if (!g.TryGetValue(ad, out var l)) g[ad] = l = new(); l.Add($"({c.x:F0},{c.z:F0}) {f:F1}");
        }
        return $"{say} esya bakildi\n" + string.Join("\n", g.OrderByDescending(x => x.Value.Count).Take(25).Select(x => $"{x.Key}: {x.Value.Count} -> {string.Join(" ", x.Value.Take(6))}"));
    }
}
