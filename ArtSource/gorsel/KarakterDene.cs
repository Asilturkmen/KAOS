using System.Linq; using System.Threading.Tasks; using UnityEngine; using Kaos;
public static class KarakterDene
{
    // Seçili karakteri birinci şahısta (kol, bacak), dışarıdan silah ve katanayla, koşarken çeker; menü sayfasını da alır.
    public static async Task<string> Cek(string klasor, int no)
    {
        System.IO.Directory.CreateDirectory(klasor); var p = KaosPlayer.Local; p.SetMenu(false); p.Health.ResetHealth(); Kaos.GeceGunduz.Zaman.Ayarla(10.5f); var K = Kaos.Karakter.Karakterler.Ornek; var eski = PlayerPrefs.GetInt("kaos.karakter", 0); K.Sec(no); float x = 784, z = -160; p.Teleport(new Vector3(x, Kaos.Kampus.KampusKotu.Yukseklik(x, z) + .2f, z), Quaternion.Euler(0, 335, 0)); p.Weapons.Equip(0); await Awaitable.WaitForSecondsAsync(1.5f);
        async Task R(string ad) { ScreenCapture.CaptureScreenshot($"{klasor}/{no}-{ad}.png"); await Awaitable.NextFrameAsync(); await Awaitable.NextFrameAsync(); }
        void Egim(float e) => typeof(PlayerView).GetField("pitch", (System.Reflection.BindingFlags)36).SetValue(p.CameraRig, e);
        var r = $"govde {p.Character.name} secili {K.Secili.ad}\n"; await R("1-kol"); Egim(62); await Awaitable.WaitForSecondsAsync(.3f); await R("2-bacak"); Egim(0);
        p.Weapons.Equip(p.Weapons.All.ToList().FindIndex(w => w.DisplayName == "Katana")); await Awaitable.WaitForSecondsAsync(.9f); await R("3-katana");
        p.Character.SetFirstPerson(false); var g = new GameObject("KKam").AddComponent<Camera>(); g.CopyFrom(p.View); g.depth = 90; g.fieldOfView = 34; var t = p.transform; async Task Dis(string ad, float aci, float uzak, float boy, float bak) { g.transform.position = t.position + Quaternion.Euler(0, t.eulerAngles.y + aci, 0) * Vector3.forward * uzak + Vector3.up * boy; g.transform.LookAt(t.position + Vector3.up * bak); await Awaitable.WaitForSecondsAsync(.15f); await R(ad); }
        await Dis("4-on", 25, 3.4f, 1.3f, 1f); await Dis("5-arka", 200, 3.4f, 1.5f, 1f); await Dis("6-yuz", 15, 1.1f, 1.68f, 1.62f); p.Weapons.Equip(0); await Awaitable.WaitForSecondsAsync(.8f); await Dis("7-tufek", 60, 3.2f, 1.4f, 1f); Object.Destroy(g.gameObject); p.Character.SetFirstPerson(true);
        p.SetMenu(true); var f = typeof(KaosMenu).GetField("sayfa", (System.Reflection.BindingFlags)40); if (f != null) f.SetValue(null, "Karakter"); await Awaitable.WaitForSecondsAsync(.5f); await R("8-menu"); if (f != null) f.SetValue(null, null); p.SetMenu(false); PlayerPrefs.SetInt("kaos.karakter", eski); return r;
    }
}
