using System.Linq; using System.Threading.Tasks; using UnityEngine; using Kaos; using Kaos.Soygun;
public static class SoygunDene
{
    // Soygun binasının bütün kapılarını açar, içinden oyuncu boyunda bir kapsülün geçip geçmediğine bakar; girişi, içerisini ve güvenlikleri çeker.
    public static async Task<string> Gez(string klasor)
    {
        System.IO.Directory.CreateDirectory(klasor); foreach (var f in System.IO.Directory.GetFiles(klasor, "*.png")) System.IO.File.Delete(f); var p = KaosPlayer.Local; p.SetMenu(false); p.Health.ResetHealth(); Kaos.GeceGunduz.Zaman.Ayarla(21.5f); var s = Soygun.Ornek; var r = $"kapi {s.Kapilar.Count}, mal {s.Mallar.Count}, guvenlik {s.Guvenlikler.Count}\n"; var ilk = s.Kapilar[0]; p.Teleport(ilk.Yeri - ilk.Iceri * 6 + Vector3.up * .3f, Quaternion.LookRotation(ilk.Iceri)); await Awaitable.WaitForSecondsAsync(2); int n = 0, sorun = 0;
        foreach (var k in s.Kapilar.Where(q => q.No is 0 or 1 or 3))
        {
            // kapı ortası kapalıyken ölçülür: kanat açılınca kutu da döner
            k.Ayarla(false, 0, true); await Awaitable.WaitForSecondsAsync(.6f); var o = new Vector3(k.Orta.x, k.Yeri.y, k.Orta.z); var y = k.Iceri; k.Ayarla(false, 1, true); if (k.Tur == KapiTuru.Es || k.No == 0) foreach (var q in s.Kapilar.Where(q => q.No < 2)) q.Ayarla(false, 1, true); await Awaitable.WaitForSecondsAsync(.9f);
            // iki yönden de oyuncuyu kendi hareket koduyla yürüt
            var gecti = ""; foreach (var yon in new[] { 1f, -1f }) { p.Health.ResetHealth(); var bas = o - y * (1.6f * yon); foreach (var q in s.Kapilar.Where(q => q == k || k.No < 2 && q.No < 2)) q.Ayarla(false, 0, true); await Awaitable.WaitForSecondsAsync(.6f); foreach (var q in s.Kapilar.Where(q => q == k || k.No < 2 && q.No < 2)) q.Ayarla(false, q.Yon(bas), true); p.Teleport(bas + Vector3.up * .12f, Quaternion.LookRotation(y * yon)); await Awaitable.WaitForSecondsAsync(.8f); var g = 0f; for (float t = 0; t < 1.4f; t += Time.deltaTime) { p.Motor.SetVelocity(y * (yon * 3.2f) + Vector3.down * 2); await Awaitable.NextFrameAsync(); g = Vector3.Dot(p.transform.position - o, y * yon); if (g > .9f) break; } gecti += g > .9f ? "+" : $"[{g:F1} m]"; } if (gecti != "++") sorun++;
            r += $"{k.No} {k.Ad} {k.Tur}: {(gecti == "++" ? "gecilir" : "TAKILDI " + gecti)}\n";
            if (n < 5) { p.Teleport(o - y * 3f + Vector3.up * .2f, Quaternion.LookRotation(y)); await Awaitable.WaitForSecondsAsync(.5f); ScreenCapture.CaptureScreenshot($"{klasor}/{n++}-{k.No}.png"); await Awaitable.NextFrameAsync(); await Awaitable.NextFrameAsync(); }
            k.Ayarla(false, 0, true);
        }
        return r + $"sorunlu kapi {sorun}";
    }
}
