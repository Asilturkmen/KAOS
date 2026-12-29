using System.Linq; using System.Text; using System.Threading.Tasks; using UnityEngine;
public static class TrafikDene
{
    public static async Task<string> Bak(float sure)
    {
        var p = Kaos.KaosPlayer.Local; p.SetMenu(false); var t = Object.FindAnyObjectByType<Kaos.Bmw.BmwTrafik>(); var sb = new StringBuilder(); var ilk = t.Arabalar.Select(b => b.arac.transform.position).ToArray(); var yol = new float[ilk.Length]; var son = ilk.ToArray(); float t0 = Time.time; int kare = 0; float r0 = Time.realtimeSinceStartup;
        while (Time.time < t0 + sure) { await Awaitable.NextFrameAsync(); kare++; for (int i = 0; i < yol.Length; i++) { var y = t.Arabalar[i].arac.transform.position; yol[i] += (y - son[i]).magnitude; son[i] = y; } }
        for (int i = 0; i < yol.Length; i++) { var b = t.Arabalar[i]; sb.AppendLine($"{b.arac.name} {b.arac.Tip} ort {yol[i] / sure:F1} m/s, uzak {b.uzak}, deneme {b.deneme}, yer {son[i]:F0}, kot farki {son[i].y - Kaos.Kampus.KampusKotu.Yukseklik(son[i]):F2}"); }
        sb.AppendLine($"kare {(Time.realtimeSinceStartup - r0) * 1000 / kare:F1} ms"); return sb.ToString();
    }
}
