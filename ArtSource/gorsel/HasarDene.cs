using System.IO; using System.Linq; using System.Text; using System.Threading.Tasks; using UnityEngine; using UnityEngine.Rendering.Universal;
public static class HasarDene
{
    public static async Task<string> Cek(string cikti)
    {
        Directory.CreateDirectory(cikti); var sb = new StringBuilder(); var p = Kaos.KaosPlayer.Local; p.SetMenu(false); Kaos.GeceGunduz.Zaman.Ayarla(15); await Awaitable.NextFrameAsync();
        var a = Object.FindObjectsByType<Kaos.Araclar.Arac>().Where(q => !q.Yandi && q.name.StartsWith("Sedan")).OrderBy(q => (q.transform.position - p.transform.position).sqrMagnitude).First(); var t = a.transform;
        p.Teleport(t.position + t.forward * 9f + t.right * 6f + Vector3.up * .2f, Quaternion.LookRotation(-t.forward)); for (int i = 0; i < 20; i++) await Awaitable.NextFrameAsync();
        var kam = p.View; p.ControlEnabled = false; var rt = new RenderTexture(1280, 720, 24, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB); var g = new GameObject("HK") { tag = "MainCamera" }; var k = g.AddComponent<Camera>(); k.CopyFrom(kam); k.GetUniversalAdditionalCameraData().renderPostProcessing = true; k.targetTexture = rt; k.fieldOfView = 40; kam.enabled = false;
        async Task Foto(string ad) { g.transform.position = t.position + t.forward * 4.6f + t.right * 2.6f + Vector3.up * 1.7f; g.transform.LookAt(t.position + Vector3.up * .7f); for (int i = 0; i < 5; i++) await Awaitable.NextFrameAsync(); var o = RenderTexture.active; RenderTexture.active = rt; var x = new Texture2D(1280, 720, TextureFormat.RGB24, false); x.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0); RenderTexture.active = o; File.WriteAllBytes(cikti + "/" + ad + ".jpg", x.EncodeToJPG(90)); Object.Destroy(x); }
        try
        {
            int iz = 0; async Task Ates(int n, float hasar) { for (int i = 0; i < n; i++) { var bas = t.position + t.forward * 5f + t.right * 2.5f + Vector3.up * 1.6f; var hedef = t.TransformPoint(new Vector3(Random.Range(-.6f, .8f), Random.Range(.5f, 1.25f), Random.Range(-.6f, 2f))); var d = (hedef - bas).normalized; if (Physics.Raycast(bas, d, out var h, 20f)) { p.Fx.Impact(h.point, h.normal, 8, h.collider, d); if (h.collider.GetComponentInParent<Kaos.Araclar.Arac>() == a) { iz++; a.Can.TakeDamage(hasar); } } if (i % 3 == 0) await Awaitable.NextFrameAsync(); } }
            await Foto("1-saglam"); await Ates(8, 20); await Foto("2-sekiz-mermi"); await Ates(14, 20); await Foto("3-yirmi-mermi"); sb.AppendLine($"can {a.Can.Current}/{a.Can.Max} cam kirik {a.GetComponent<Kaos.Araclar.AracHasar>().KirikCam}, isabet {iz}");
            await Ates(12, 20); for (int i = 0; i < 40; i++) await Awaitable.NextFrameAsync(); await Foto("4-duman");
            while (a.Can.Current > 0) a.Can.TakeDamage(20); float t0 = Time.time; sb.AppendLine($"yaniyor {a.Yaniyor} yandi {a.Yandi}"); while (Time.time < t0 + 1.2f) await Awaitable.NextFrameAsync(); await Foto("5-yaniyor"); while (Time.time < t0 + 3.8f) await Awaitable.NextFrameAsync(); await Foto("6-patlamadan-once"); while (!a.Yandi && Time.time < t0 + 8) await Awaitable.NextFrameAsync(); sb.AppendLine($"patladi {Time.time - t0:F1} sn sonra"); for (int i = 0; i < 8; i++) await Awaitable.NextFrameAsync(); await Foto("7-patlama"); for (int i = 0; i < 90; i++) await Awaitable.NextFrameAsync(); await Foto("8-enkaz");
            var y = Object.FindFirstObjectByType<Kaos.Yasam.Yayalar>(); sb.AppendLine(y ? $"yaya {y.Hepsi.Count}: {string.Join(", ", y.Hepsi.GroupBy(q => q.Durum).Select(q => q.Key + " " + q.Count()))}" : "yaya yok");
        }
        finally { k.targetTexture = null; Object.Destroy(g); kam.enabled = true; p.ControlEnabled = true; }
        return sb.ToString();
    }
}
