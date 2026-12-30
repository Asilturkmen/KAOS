// Bütün büyük yapıları tek tek çeker: kaba kalanı bulmak için. Sonuç 6 sütunlu sayfalar.
using System.Collections.Generic; using System.IO; using System.Linq; using System.Text; using System.Threading.Tasks; using UnityEngine; using UnityEngine.Rendering.Universal;
public static class Binalar
{
    public static async Task<string> Cek(string cikti, string suzgec, float enAz)
    {
        Directory.CreateDirectory(cikti); var p = Kaos.KaosPlayer.Local; p.SetMenu(false); Kaos.GeceGunduz.Zaman.Ayarla(14.5f); await Awaitable.NextFrameAsync(); var kam = p.View; p.ControlEnabled = false;
        const int W = 640, H = 360, S = 5, R = 5; var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); var g = new GameObject("BK") { tag = "MainCamera" }; var k = g.AddComponent<Camera>(); k.CopyFrom(kam); k.GetUniversalAdditionalCameraData().renderPostProcessing = true; k.targetTexture = rt; k.fieldOfView = 50; kam.enabled = false; var sb = new StringBuilder();
        try
        {
            var l = Object.FindObjectsByType<LODGroup>().Where(q => { var c = q.GetComponentInChildren<MeshRenderer>(true); return c && (c.bounds.size.x > enAz || c.bounds.size.z > enAz) && c.bounds.size.y > 2.6f && q.transform.root.name is "Kampus" or "SalamisYolu"; }).Where(q => string.IsNullOrEmpty(suzgec) || suzgec.Split('|').Any(a => q.name.ToLowerInvariant().Contains(a))).OrderBy(q => q.transform.root.name).ThenBy(q => q.transform.parent.name).ThenBy(q => q.name).ToList();
            var sayfa = new Texture2D(W * S, H * R, TextureFormat.RGB24, false); int n = 0, s = 0;
            foreach (var q in l)
            {
                var b = q.GetComponentInChildren<MeshRenderer>(true).bounds; float u = Mathf.Max(b.size.x, b.size.z, b.size.y * 1.6f) * .92f + 7; var yon = Quaternion.Euler(0, 205, 0) * Vector3.forward; var y = b.center - yon * u + Vector3.up * (b.extents.y * .55f + u * .20f); g.transform.position = y; g.transform.LookAt(b.center - Vector3.up * b.extents.y * .15f);
                for (int i = 0; i < 3; i++) await Awaitable.NextFrameAsync(); var o = RenderTexture.active; RenderTexture.active = rt; int c = n % (S * R); sayfa.ReadPixels(new Rect(0, 0, W, H), c % S * W, (R - 1 - c / S) * H); RenderTexture.active = o; sb.AppendLine($"{s}:{c / S + 1}.{c % S + 1} {q.transform.parent.name}/{q.name} {b.size:F0} @{b.center.x:F0},{b.center.z:F0}"); n++;
                if (n % (S * R) == 0 || n == l.Count) { File.WriteAllBytes($"{cikti}/sayfa{s:00}.jpg", sayfa.EncodeToJPG(86)); s++; sayfa.SetPixels32(new Color32[W * S * H * R]); }
            }
            Object.Destroy(sayfa);
        }
        finally { k.targetTexture = null; Object.Destroy(g); kam.enabled = true; p.ControlEnabled = true; }
        File.WriteAllText(cikti + "/liste.txt", sb.ToString()); return sb.ToString();
    }
}
