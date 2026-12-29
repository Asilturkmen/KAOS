// Dünyaya kuş bakışı milyonlarca ışın: her noktada en üst yapının yüksekliği. Play'deyken çalışır, sonucu dunya_ao.py işler.
using System.IO; using System.Threading.Tasks; using Unity.Collections; using Unity.Jobs; using UnityEngine;
public static class Dunya
{
    public static async Task<string> Tara(string cikti, int n)
    {
        float adim = 2000f / n; var y = new float[n * n]; const int satir = 128; var p = new QueryParameters(~0, false, QueryTriggerInteraction.Ignore, false);
        for (int j = 0; j < n; j += satir)
        {
            int k = Mathf.Min(satir, n - j) * n; var c = new NativeArray<RaycastCommand>(k, Allocator.TempJob); var h = new NativeArray<RaycastHit>(k, Allocator.TempJob);
            for (int i = 0; i < k; i++) c[i] = new RaycastCommand(new Vector3(-1000 + (i % n + .5f) * adim, 260, -1000 + (j + i / n + .5f) * adim), Vector3.down, p, 330);
            RaycastCommand.ScheduleBatch(c, h, 512).Complete();
            for (int i = 0; i < k; i++) { float x = c[i].from.x, z = c[i].from.z, yer = Kaos.Kampus.KampusKotu.Yukseklik(x, z); y[j * n + i] = h[i].distance > 0 ? h[i].point.y - yer : 0; }
            c.Dispose(); h.Dispose(); if (j % 1024 == 0) await Awaitable.NextFrameAsync();
        }
        var b = new byte[y.Length * 4]; System.Buffer.BlockCopy(y, 0, b, 0, b.Length); File.WriteAllBytes(cikti, b); return "tamam " + n;
    }
}
