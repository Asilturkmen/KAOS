using System.Collections.Generic; using System.Linq; using UnityEngine;
public static class Altgecit
{
    // Üstü kapalı, içinde yürünebilen ama zemini çim ya da toprak kalan yerleri bulur (saçak altı, kolonlu geçit).
    public static string Bul()
    {
        var l = new List<Vector3>(); int M = ~0;
        for (float x = -420; x < 960; x += 4) for (float z = -740; z < 940; z += 4)
        {
            var t = Kaos.Ses.SesZemini.Arazi(x, z); if (t != Kaos.Ses.Yuzey.Cim && t != Kaos.Ses.Yuzey.Toprak) continue; var y = Kaos.Kampus.KampusKotu.Yukseklik(x, z); var p = new Vector3(x, y + 1f, z);
            if (!Physics.Raycast(p, Vector3.up, out var h, 9, M, QueryTriggerInteraction.Ignore) || h.collider.transform.root.name.Contains("Agac")) continue; if (h.collider is CapsuleCollider or SphereCollider) continue; if (Physics.CheckSphere(p, .45f, M, QueryTriggerInteraction.Ignore)) continue; if (!Physics.Raycast(p, Vector3.down, out var a, 2, M, QueryTriggerInteraction.Ignore) || Mathf.Abs(a.point.y - y) > .06f) continue;
            // dışarı açık mı: bir yönde 25 m içinde üstü açık bir yere engelsiz varılıyor mu
            bool acik = false; for (int i = 0; i < 12 && !acik; i++) { var d = Quaternion.Euler(0, i * 30, 0) * Vector3.forward; var u = Physics.SphereCast(p, .35f, d, out var e, 25, M, QueryTriggerInteraction.Ignore) ? e.distance : 25; for (float s = 3; s < u; s += 3) if (!Physics.Raycast(p + d * s, Vector3.up, 9, M, QueryTriggerInteraction.Ignore)) { acik = true; break; } }
            if (acik) l.Add(new Vector3(x, h.distance + 1, z));
        }
        var ob = new List<List<Vector3>>(); foreach (var v in l) { var o = ob.FirstOrDefault(q => q.Any(w => (w - v).sqrMagnitude < 90)); if (o == null) ob.Add(o = new()); o.Add(v); }
        return $"{l.Count} nokta, {ob.Count} yer\n" + string.Join("\n", ob.OrderByDescending(o => o.Count).Take(30).Select(o => $"({o.Average(v => v.x):F0},{o.Average(v => v.z):F0}) {o.Count * 16} m2, tavan {o.Average(v => v.y):F1}"));
    }
}
