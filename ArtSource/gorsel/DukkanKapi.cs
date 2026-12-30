using System.Linq; using System.Text; using System.Threading.Tasks; using UnityEngine;
// Gezilen dükkânların hepsine kapıdan girilebiliyor mu: odanın içinden dışarı oyuncu boyunda kapsül geçirir.
public static class DukkanKapi
{
    public static async Task<string> Yap()
    {
        var p = Kaos.KaosPlayer.Local; p.SetMenu(false); var d = Object.FindObjectsByType<Kaos.SalamisYolu.DukkanIci>().First(); var odalar = (Renderer[])d.GetType().GetField("odalar", (System.Reflection.BindingFlags)36).GetValue(d);
        var sb = new StringBuilder(); int iyi = 0; const float r = .28f;
        foreach (var o in odalar)
        {
            var b = o.bounds; if (b.size.y < 1.8f) continue; p.Teleport(new Vector3(b.center.x, b.min.y + .3f, b.center.z), Quaternion.identity); await Awaitable.FixedUpdateAsync(); p.Motor.enabled = false; var kendi = p.GetComponentsInChildren<Collider>().Where(c => c.enabled).ToArray(); foreach (var c in kendi) c.enabled = false; Physics.SyncTransforms();
            int cikan = 0; var enIyi = 0f; var yon = Vector3.zero;
            for (float x = b.min.x + .4f; x < b.max.x; x += .45f) for (float z = b.min.z + .4f; z < b.max.z; z += .45f)
            {
                if (!Physics.Raycast(new Vector3(x, b.min.y + 1.6f, z), Vector3.down, out var yer, 1.9f, ~0, QueryTriggerInteraction.Ignore) || yer.normal.y < .9f) continue; Vector3 a = yer.point + Vector3.up * (r + .16f), u = yer.point + Vector3.up * 1.6f; if (Physics.CheckCapsule(a, u, r, ~0, QueryTriggerInteraction.Ignore)) continue;
                for (int k = 0; k < 24; k++) { var q = Quaternion.Euler(0, k * 15, 0) * Vector3.forward; float cik = 0; while (cik < 14 && b.Contains(new Vector3(x, b.center.y, z) + q * cik)) cik += .5f; if (cik > 6) continue; if (!Physics.CapsuleCast(a, u, r, q, cik + 1.6f, ~0, QueryTriggerInteraction.Ignore)) { cikan++; yon = q; } }
            }
            foreach (var c in kendi) c.enabled = true; p.Motor.enabled = true; if (cikan > 0) iyi++; else sb.AppendLine($"KAPALI: {o.name} {b.center:F0} boy {b.size:F1}");
        }
        return $"{odalar.Length} odadan {iyi} tanesine kapidan geciliyor\n" + sb;
    }
}
