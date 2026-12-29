// Aynı açılardan önce/sonra karesi çeker. Unity Play'deyken:
// unity command script run --project-path <repo> --file ArtSource/gorsel/Kare.cs --entry Kare.Cek --args '["Logs/Kareler/deneme", ""]'
// İkinci değer ad süzgecidir ("gece" yalnız adında gece geçenleri çeker), boşsa hepsi.
using System; using System.IO; using System.Linq; using System.Text; using System.Threading.Tasks;
using UnityEngine; using UnityEngine.Rendering.Universal; using Unity.Profiling;
public static class Kare
{
    // ad, x, z, yükseklik (araziden), yön, eğim (aşağı +), saat, görüş açısı
    static readonly (string ad, float x, float z, float yuk, float yon, float egim, float saat, float fov)[] Yerler =
    {
        ("01-kafe",          26, -30, 1.7f, 320, 0, 10, 65),
        ("02-meydan",        520, -215, 1.7f, 35, 0, 10, 65),
        ("03-muhendislik",   228, 176, 1.7f, 25, -4, 14, 65),
        ("04-kutuphane",     552, -345, 1.7f, 0, -2, 16, 65),
        ("05-cadde",         790, -150, 2.2f, 339, 0, 15, 65),
        ("06-cimen",         -300, -500, 1.7f, 45, 2, 11, 65),
        ("07-yukaridan",     420, -330, 70, 10, 20, 13, 65),
        ("08-ucus",          100, -300, 160, 40, 8, 17, 70),
        ("09-stadyum",       -120, 60, 3f, 40, 0, 12, 65),
        ("10-dag",           820, 560, 2f, 30, -8, 9, 60),
        ("11-yurtlar",       120, 420, 2f, 90, 0, 15, 65),
        ("12-meydan-aksam",  520, -215, 1.7f, 35, 0, 18.7f, 65),
        ("13-cadde-aksam",   790, -150, 2.2f, 339, 0, 18.9f, 65),
        ("14-ucus-aksam",    100, -300, 160, 320, 8, 18.6f, 70),
        ("15-cadde-gece",    790, -150, 2.2f, 339, 0, 21.5f, 65),
        ("16-meydan-gece",   520, -215, 1.7f, 35, 0, 22, 65),
        ("17-yukari-gece",   420, -330, 70, 10, 20, 21, 65),
        ("18-kafe-sabah",    26, -30, 1.7f, 320, 0, 7.2f, 65),
        ("19-gunbatimi",     560, -150, 1.7f, 236, -6, 18.9f, 70),
        ("20-kafe-ici",      0, 0, 1.9f, 50, 6, 11, 70),
        ("21-cadde-boyu",    775, -165, 1.7f, 158, 0, 10.5f, 65),
        ("24-havuz",         533, -168, 1.7f, 138, 5, 13, 60),
        ("25-bayrak",        838, -312, 3f, 350, -18, 14, 55),
        ("26-agac-alti",     560, -345, 1.6f, 20, 2, 16.5f, 60),
        ("27-huzme",         560, -345, 1.6f, 235, -8, 17.6f, 60),
        ("28-huzme-sabah",   300, 170, 1.7f, 75, -4, 7.4f, 65),
        ("23-gunese",        -300, -500, 1.7f, 143, -38, 12, 70),
        ("22-kafe-onu",      -14, 16, 1.7f, 135, 0, 9.5f, 65),
    };
    public static async Task<string> Cek(string cikti, string suzgec)
    {
        Application.runInBackground = true; QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; Directory.CreateDirectory(cikti);
        var p = Kaos.KaosPlayer.Local; if (!p) return "oyuncu yok"; p.SetMenu(false); await Awaitable.NextFrameAsync();
        var kam = p.View; p.ControlEnabled = false; var rt = new RenderTexture(1920, 1080, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
        var g = new GameObject("KareKam") { tag = "MainCamera" }; var k = g.AddComponent<Camera>(); k.CopyFrom(kam); var e = k.GetUniversalAdditionalCameraData(); var o = kam.GetUniversalAdditionalCameraData();
        e.renderPostProcessing = true; e.antialiasing = o.antialiasing; e.antialiasingQuality = o.antialiasingQuality; e.volumeLayerMask = o.volumeLayerMask; k.targetTexture = rt; kam.enabled = false; k.cullingMask = kam.cullingMask;
        var sb = new StringBuilder(); var tuval = new Texture2D(1920, 1080, TextureFormat.RGB24, false);
        try
        {
            foreach (var y in Yerler)
            {
                if (!string.IsNullOrEmpty(suzgec) && !suzgec.Split(',').Any(q => y.ad.Contains(q))) continue;
                Kaos.GeceGunduz.Zaman.Ayarla(y.saat); k.fieldOfView = y.fov;
                g.transform.SetPositionAndRotation(new Vector3(y.x, Kaos.Kampus.KampusKotu.Yukseklik(y.x, y.z) + y.yuk, y.z), Quaternion.Euler(y.egim, y.yon, 0));
                for (int i = 0; i < 12; i++) await Awaitable.NextFrameAsync();
                using var dc = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Draw Calls Count", 4); using var tr = ProfilerRecorder.StartNew(ProfilerCategory.Render, "Triangles Count", 4);
                float t0 = Time.realtimeSinceStartup; for (int i = 0; i < 12; i++) await Awaitable.NextFrameAsync(); float ms = (Time.realtimeSinceStartup - t0) * 1000 / 12;
                sb.AppendLine($"{y.ad}: {ms:F1} ms, cizim {dc.LastValue}, ucgen {tr.LastValue / 1000}k");
                var eski = RenderTexture.active; RenderTexture.active = rt; tuval.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0); RenderTexture.active = eski; File.WriteAllBytes(Path.Combine(cikti, y.ad + ".jpg"), tuval.EncodeToJPG(90));
            }
            if (string.IsNullOrEmpty(suzgec) || suzgec.Contains("arac"))
                foreach (var ad in new[] { "Sedan", "Spor", "E93", "Taksi", "Otobus" })
                {
                    var a = UnityEngine.Object.FindObjectsByType<Kaos.Araclar.Arac>().FirstOrDefault(q => q.name.StartsWith(ad)); if (!a) { sb.AppendLine("yok: " + ad); continue; }
                    Kaos.GeceGunduz.Zaman.Ayarla(15); k.fieldOfView = 45; var t = a.transform; var s = ad == "Otobus" ? 2.2f : 1f; var g0 = t.position + (t.forward * 5f + t.right * 3.4f) * s + Vector3.up * 1.6f; g.transform.SetPositionAndRotation(g0, Quaternion.LookRotation(t.position + Vector3.up * .6f - g0));
                    for (int i = 0; i < 14; i++) await Awaitable.NextFrameAsync(); var eski = RenderTexture.active; RenderTexture.active = rt; tuval.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0); RenderTexture.active = eski; File.WriteAllBytes(Path.Combine(cikti, "30-arac-" + ad + ".jpg"), tuval.EncodeToJPG(90));
                }
        }
        finally { k.targetTexture = null; UnityEngine.Object.Destroy(g); UnityEngine.Object.Destroy(tuval); rt.Release(); kam.enabled = true; p.ControlEnabled = true; }
        File.WriteAllText(Path.Combine(cikti, "sureler.txt"), sb.ToString()); return sb.ToString();
    }
}
