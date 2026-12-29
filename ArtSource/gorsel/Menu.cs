using System.Threading.Tasks; using UnityEngine;
public static class Menu
{
    public static async Task<string> Cek(string klasor, int adet)
    {
        System.IO.Directory.CreateDirectory(klasor); var f = typeof(Kaos.KaosMenu).GetField("cekim", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static); var s = typeof(Kaos.KaosMenu).GetField("cekimSaati", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Static);
        for (int i = 0; i < adet; i++) { f.SetValue(null, i); s.SetValue(null, 5f); for (int k = 0; k < 60; k++) await Awaitable.NextFrameAsync(); s.SetValue(null, 7f); ScreenCapture.CaptureScreenshot($"{klasor}/menu{i}.png"); for (int k = 0; k < 4; k++) await Awaitable.NextFrameAsync(); }
        return $"menu {Kaos.KaosMenu.AnaMenu} {Screen.width}x{Screen.height}";
    }
}
