using System.Threading.Tasks; using UnityEngine;
public static class Oyuncu
{
    public static async Task<string> Cek(string klasor)
    {
        System.IO.Directory.CreateDirectory(klasor); var p = Kaos.KaosPlayer.Local; p.SetMenu(false);
        async Task Yer(string ad, float x, float z, float yon, float saat, int bekle) { Kaos.GeceGunduz.Zaman.Ayarla(saat); p.Teleport(new Vector3(x, Kaos.Kampus.KampusKotu.Yukseklik(x, z) + .3f, z), Quaternion.Euler(0, yon, 0)); for (int i = 0; i < bekle; i++) await Awaitable.NextFrameAsync(); ScreenCapture.CaptureScreenshot($"{klasor}/{ad}.png"); for (int i = 0; i < 3; i++) await Awaitable.NextFrameAsync(); }
        await Yer("1-cadde", 784, -160, 335, 16.5f, 200); await Yer("2-meydan", 556, -160, 240, 18.6f, 200); await Yer("3-gece", 784, -160, 335, 21.5f, 200); await Yer("4-muhendislik", 230, 160, 20, 11, 200); return "tamam " + (p.Weapons.Current ? p.Weapons.Current.name : "silahsiz");
    }
}
