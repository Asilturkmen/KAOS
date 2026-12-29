using System.Linq; using System.Threading.Tasks; using UnityEngine;
public static class Hayvan
{
    // Kedi, köpek ve kuşlara yakından bakar.
    public static async Task<string> Cek(string klasor)
    {
        System.IO.Directory.CreateDirectory(klasor); var p = Kaos.KaosPlayer.Local; p.SetMenu(false); Kaos.GeceGunduz.Zaman.Ayarla(10.5f);
        float x = 560, z = -150; p.Teleport(new Vector3(x, Kaos.Kampus.KampusKotu.Yukseklik(x, z) + .3f, z), Quaternion.Euler(0, 240, 0)); await Awaitable.WaitForSecondsAsync(7);
        var g = new GameObject("HayvanKam"); var k = g.AddComponent<Camera>(); k.CopyFrom(Camera.main); k.fieldOfView = 32; k.depth = 90; k.nearClipPlane = .05f; string r = "";
        async Task Bak(string ad, Transform t, float uzak, float boy, float yan) { var y = t.position + Vector3.up * boy; g.transform.position = y + Quaternion.Euler(0, t.eulerAngles.y + yan, 0) * Vector3.forward * uzak + Vector3.up * uzak * .22f; g.transform.LookAt(y); for (int i = 0; i < 12; i++) await Awaitable.NextFrameAsync(); ScreenCapture.CaptureScreenshot($"{klasor}/{ad}.png"); await Awaitable.NextFrameAsync(); await Awaitable.NextFrameAsync(); }
        var kd = Object.FindObjectsByType<Animator>(FindObjectsSortMode.None).Where(a => a.name.StartsWith("Kedi ")).ToArray(); r += $"kedi {kd.Length}, "; for (int i = 0; i < Mathf.Min(3, kd.Length); i++) await Bak("kedi" + i, kd[i].transform, 1.5f, .17f, 40);
        var kp = Object.FindObjectsByType<Kaos.Kopekler.Kopek>(FindObjectsSortMode.None).OrderBy(q => (q.transform.position - p.transform.position).sqrMagnitude).ToArray(); r += $"kopek {kp.Length}, "; for (int i = 0; i < Mathf.Min(2, kp.Length); i++) await Bak("kopek" + i, kp[i].transform, 2.9f, .45f, 45);
        g.SetActive(false); var ks = Object.FindFirstObjectByType<Kaos.Yasam.Kuslar>(); var f = typeof(Kaos.Yasam.Kuslar).GetField("obekler", (System.Reflection.BindingFlags)36); var ob = ((Vector3[])f.GetValue(ks)).Where(o => o.x < 9e4f).OrderBy(o => (o - p.transform.position).sqrMagnitude).ToArray(); r += $"guvercin obegi {ob.Length}";
        if (ob.Length > 0) { g.SetActive(true); k.fieldOfView = 40; g.transform.position = ob[0] + new Vector3(4.5f, 1.3f, 3); g.transform.LookAt(ob[0]); for (int i = 0; i < 12; i++) await Awaitable.NextFrameAsync(); ScreenCapture.CaptureScreenshot($"{klasor}/guvercin.png"); await Awaitable.NextFrameAsync(); await Awaitable.NextFrameAsync(); typeof(Kaos.Yasam.Kuslar).GetMethod("Ates", (System.Reflection.BindingFlags)36).Invoke(ks, new object[] { ob[0] + Vector3.right, Vector3.up, Vector3.down, null }); await Awaitable.WaitForSecondsAsync(.9f); g.transform.LookAt(ob[0] + Vector3.up * 3); ScreenCapture.CaptureScreenshot($"{klasor}/guvercin-ucan.png"); await Awaitable.NextFrameAsync(); await Awaitable.NextFrameAsync(); }
        k.fieldOfView = 45; g.SetActive(true); g.transform.position = p.transform.position + Vector3.up * 2; g.transform.rotation = Quaternion.Euler(-28, 200, 0); for (int i = 0; i < 8; i++) await Awaitable.NextFrameAsync(); ScreenCapture.CaptureScreenshot($"{klasor}/karga.png"); await Awaitable.NextFrameAsync(); await Awaitable.NextFrameAsync(); Object.Destroy(g); return r;
    }
}
