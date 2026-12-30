using System.Threading.Tasks; using System.Linq; using UnityEngine;
public static class Bak
{
    // Serbest bakış: "ad:x,yerden yükseklik,z,yön,eğim,saat;..." her biri için bir resim.
    public static async Task<string> Cek(string klasor, string liste)
    {
        System.IO.Directory.CreateDirectory(klasor); var g = new GameObject("BakKam"); var k = g.AddComponent<Camera>(); k.CopyFrom(Camera.main); k.depth = 90; k.fieldOfView = 60; g.tag = "MainCamera"; var eski = Camera.main; if (eski && eski != k) eski.enabled = false; var hud = Object.FindObjectsByType<Kaos.KaosHud>(FindObjectsInactive.Exclude); foreach (var h in hud) h.enabled = false;
        foreach (var s in liste.Split(';'))
        {
            var a = s.Split(':'); var y = a[1].Split(',').Select(v => float.Parse(v, System.Globalization.CultureInfo.InvariantCulture)).ToArray(); Kaos.GeceGunduz.Zaman.Ayarla(y.Length > 5 ? y[5] : 10.5f);
            g.transform.SetPositionAndRotation(new Vector3(y[0], Kaos.Kampus.KampusKotu.Yukseklik(y[0], y[2]) + y[1], y[2]), Quaternion.Euler(y[4], y[3], 0)); for (int i = 0; i < 50; i++) await Awaitable.NextFrameAsync(); ScreenCapture.CaptureScreenshot($"{klasor}/{a[0]}.png"); await Awaitable.NextFrameAsync(); await Awaitable.NextFrameAsync();
        }
        foreach (var h in hud) h.enabled = true; if (eski) eski.enabled = true; Object.Destroy(g); return "tamam";
    }
}
