// Yakın plan: eşyalar, köpekler, insanlar. Tek sayfa.
using System.Collections.Generic; using System.IO; using System.Linq; using System.Text; using System.Threading.Tasks; using UnityEngine; using UnityEngine.Rendering.Universal;
public static class Yakin
{
    public static async Task<string> Cek(string cikti, string suzgec, float saat)
    {
        Directory.CreateDirectory(Path.GetDirectoryName(cikti)); var p = Kaos.KaosPlayer.Local; p.SetMenu(false); Kaos.GeceGunduz.Zaman.Ayarla(saat); await Awaitable.NextFrameAsync(); var kam = p.View; p.ControlEnabled = false; var sb = new StringBuilder();
        const int W = 640, H = 400, S = 5; var rt = new RenderTexture(W, H, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); var g = new GameObject("YK") { tag = "MainCamera" }; var k = g.AddComponent<Camera>(); k.CopyFrom(kam); k.GetUniversalAdditionalCameraData().renderPostProcessing = true; k.targetTexture = rt; k.fieldOfView = 45; kam.enabled = false; var kareler = new List<Color32[]>(); var t2 = new Texture2D(W, H, TextureFormat.RGB24, false);
        async Task Foto(string ad, Vector3 hedef, Vector3 yer, int bekle) { if (!string.IsNullOrEmpty(suzgec) && !suzgec.Split(',').Any(q => ad.Contains(q))) return; g.transform.position = yer; g.transform.LookAt(hedef); for (int i = 0; i < bekle; i++) { await Awaitable.NextFrameAsync(); } var o = RenderTexture.active; RenderTexture.active = rt; t2.ReadPixels(new Rect(0, 0, W, H), 0, 0); RenderTexture.active = o; kareler.Add(t2.GetPixels32()); sb.AppendLine($"{(kareler.Count - 1) / S + 1}.{(kareler.Count - 1) % S + 1} {ad} @{hedef:F0}"); }
        try
        {
            var m = new List<Matrix4x4>(); var tf = typeof(Kaos.Kampus.KampusCizer).GetField("turler", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance); var gor = new HashSet<string>();
            foreach (var c in Object.FindObjectsByType<Kaos.Kampus.KampusCizer>()) foreach (var t in (Kaos.Kampus.KampusCizer.Tur[])tf.GetValue(c))
            { var kok = t.ad.Split('_')[0]; if (kok is "ot" or "cayir" || !gor.Add(kok)) continue; m.Clear(); if (!c.Yerler(t.ad, m, out var b) || m.Count == 0) continue; var x = m[m.Count / 2]; var o = x.MultiplyPoint3x4(b.center); float u = b.extents.magnitude * 1.9f * x.lossyScale.y + .8f; await Foto("esya-" + kok, o, o + Quaternion.Euler(-12, x.rotation.eulerAngles.y + 35, 0) * Vector3.forward * u, 4); }
            foreach (var d in Object.FindObjectsByType<Kaos.Kopekler.Kopek>().Take(3)) await Foto("kopek", d.transform.position + Vector3.up * .4f, d.transform.position + d.transform.forward * 1.7f + d.transform.right * 1.2f + Vector3.up * .8f, 5);
            var y = Object.FindAnyObjectByType<Kaos.Yasam.Yayalar>(); if (y) { g.transform.position = p.transform.position + Vector3.up * 1.7f; for (int i = 0; i < 90; i++) await Awaitable.NextFrameAsync(); foreach (var h in y.Hepsi.Where(q => q.Durum != Kaos.Yasam.Yaya.Hal.Kapali).GroupBy(q => q.Durum).SelectMany(q => q.Take(3))) await Foto("yaya-" + h.Durum, h.transform.position + Vector3.up * 1f, h.transform.position + h.transform.forward * 2.6f + h.transform.right * 1.1f + Vector3.up * 1.4f, 5); }
        }
        finally { k.targetTexture = null; Object.Destroy(g); kam.enabled = true; p.ControlEnabled = true; }
        int sat = (kareler.Count + S - 1) / S; var s = new Texture2D(W * S, H * Mathf.Max(1, sat), TextureFormat.RGB24, false); for (int i = 0; i < kareler.Count; i++) s.SetPixels32(i % S * W, (sat - 1 - i / S) * H, W, H, kareler[i]); File.WriteAllBytes(cikti, s.EncodeToJPG(87)); Object.Destroy(s); return sb.ToString();
    }
}
