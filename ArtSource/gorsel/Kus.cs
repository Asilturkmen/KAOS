using System.Linq; using System.Threading.Tasks; using UnityEngine;
public static class Kus
{
    // Güvercin öbeklerine ve karga sürülerine yakından bakar.
    public static async Task<string> Cek(string klasor)
    {
        System.IO.Directory.CreateDirectory(klasor); Kaos.GeceGunduz.Zaman.Ayarla(10.5f); var b = (System.Reflection.BindingFlags)36; var T = typeof(Kaos.Yasam.Kuslar); var ks = Object.FindFirstObjectByType<Kaos.Yasam.Kuslar>();
        var g = new GameObject("KusKam"); var k = g.AddComponent<Camera>(); k.CopyFrom(Camera.main); k.depth = 90; k.nearClipPlane = .05f; g.tag = "MainCamera"; var eski = Camera.main; if (eski && eski != k) eski.enabled = false; g.transform.position = new Vector3(560, 6, -150); await Awaitable.WaitForSecondsAsync(6);
        async Task Al(string ad) { for (int i = 0; i < 5; i++) await Awaitable.NextFrameAsync(); ScreenCapture.CaptureScreenshot($"{klasor}/{ad}.png"); await Awaitable.NextFrameAsync(); await Awaitable.NextFrameAsync(); }
        var liste = ((System.Collections.IEnumerable)T.GetField("guvercin", b).GetValue(ks)).Cast<object>().ToArray(); var Y = liste[0].GetType().GetField("yer"); var H = liste[0].GetType().GetField("hal"); Vector3 P(object o) => (Vector3)Y.GetValue(o);
        var yakin = liste.Where(o => P(o).x < 9e4f && (int)H.GetValue(o) == 0).ToArray(); var r = $"yerde {yakin.Length}/{liste.Length}"; if (yakin.Length == 0) { if (eski) eski.enabled = true; Object.Destroy(g); return r; }
        var m = P(yakin[0]); var es = yakin.Where(o => (P(o) - m).sqrMagnitude < 40).ToArray(); var ort = es.Aggregate(Vector3.zero, (a, o) => a + P(o)) / es.Length; Vector3 yon = Vector3.right; float en = 0; for (int i = 0; i < 16; i++) { var d = Quaternion.Euler(0, i * 22.5f, 0) * Vector3.forward; var u = Physics.Raycast(ort + Vector3.up, d, out var h, 8) ? h.distance : 8; if (u > en) { en = u; yon = d; } }
        k.fieldOfView = 30; g.transform.position = m + yon * 1.6f + Vector3.up * .55f; g.transform.LookAt(m + Vector3.up * .1f); await Al("1-yakin"); k.fieldOfView = 50; g.transform.position = ort + yon * 5f + Vector3.up * 1.6f; g.transform.LookAt(ort); await Al("2-obek");
        T.GetMethod("Ates", b).Invoke(ks, new object[] { ort - yon, Vector3.up, Vector3.down, null }); await Awaitable.WaitForSecondsAsync(.55f); g.transform.LookAt(es.Aggregate(Vector3.zero, (a, o) => a + P(o)) / es.Length); await Al("3-ucus"); await Awaitable.WaitForSecondsAsync(2.5f); g.transform.position = ort + yon * 5f + Vector3.up * 1.6f; g.transform.LookAt(es.Aggregate(Vector3.zero, (a, o) => a + P(o)) / es.Length); await Al("4-tur");
        var s = ((System.Array)T.GetField("suruler", b).GetValue(ks)).Cast<object>().Select(o => (Vector3)o.GetType().GetField("merkez").GetValue(o)).OrderBy(v => (v - g.transform.position).sqrMagnitude).First(); k.fieldOfView = 60; g.transform.LookAt(s); await Al("5-karga"); if (eski) eski.enabled = true; Object.Destroy(g); return r + $", obekte {es.Length}, karga {(s - ort).magnitude:F0} m";
    }
}
