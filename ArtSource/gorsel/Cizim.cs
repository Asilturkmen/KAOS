using System.Collections.Generic; using System.Linq; using System.Threading.Tasks; using UnityEngine; using UnityEngine.Rendering;
public static class Cizim
{
    // Verilen yerde hangi özelliğin kaç parça (alt ağ) çizdiğini sayar: "x,z,yon"
    public static async Task<string> Say(string yer)
    {
        var y = yer.Split(',').Select(s => float.Parse(s, System.Globalization.CultureInfo.InvariantCulture)).ToArray(); var p = Kaos.KaosPlayer.Local; p.SetMenu(false); p.Teleport(new Vector3(y[0], Kaos.Kampus.KampusKotu.Yukseklik(y[0], y[1]) + .3f, y[1]), Quaternion.Euler(0, y[2], 0)); for (int i = 0; i < 60; i++) await Awaitable.NextFrameAsync();
        var c = Camera.main; var pl = GeometryUtility.CalculateFrustumPlanes(c); var d = new Dictionary<string, (int n, int s, int g, long u)>();
        foreach (var r in Object.FindObjectsByType<Renderer>(FindObjectsInactive.Exclude))
        {
            if (!r.enabled || r.forceRenderingOff || !r.isVisible) continue; var m = r is SkinnedMeshRenderer k ? k.sharedMesh : r.TryGetComponent<MeshFilter>(out var f) ? f.sharedMesh : null; if (!m) continue;
            var on = GeometryUtility.TestPlanesAABB(pl, r.bounds); var t = r.transform; var ad = t.name; while (t.parent) { ad = t.parent.name + (t.parent.parent ? "" : "/" + ad); t = t.parent; }
            var e = d.TryGetValue(ad, out var v) ? v : default; long u = 0; for (int i = 0; i < m.subMeshCount; i++) u += m.GetIndexCount(i) / 3; d[ad] = (e.n + 1, e.s + (on ? m.subMeshCount : 0), e.g + (r.shadowCastingMode != ShadowCastingMode.Off ? m.subMeshCount : 0), e.u + u);
        }
        return $"toplam {d.Values.Sum(v => v.n)} parca, onde {d.Values.Sum(v => v.s)}, golge {d.Values.Sum(v => v.g)}\n" + string.Join("\n", d.OrderByDescending(v => v.Value.s + v.Value.g).Take(16).Select(v => $"{v.Key}: parca {v.Value.n}, onde {v.Value.s}, golge {v.Value.g}, {v.Value.u / 1000}k ucgen"));
    }
}
