using System; using System.Collections.Generic; using System.Linq; using System.Text; using System.Threading.Tasks; using UnityEngine; using Kaos; using Kaos.Araclar; using Object = UnityEngine.Object;
public static class Regresyon
{
    const System.Reflection.BindingFlags B = (System.Reflection.BindingFlags)52;
    // Adı verilen araçlara ("Sedan,Otobus") biner, 2,5 sn gaz verir, sağa kırar, iner.
    public static async Task<string> Araclar(string adlar)
    {
        var p = KaosPlayer.Local; p.SetMenu(false); p.Health.ResetHealth(); p.Teleport(new Vector3(262, Kaos.Kampus.KampusKotu.Yukseklik(262, 150) + .3f, 150), Quaternion.identity); await Awaitable.WaitForSecondsAsync(1.5f); var sb = new StringBuilder(); var yer = Pist(out var yon); sb.AppendLine($"pist {yer:F0} yon {yon}");
        var l = Object.FindObjectsByType<Arac>(FindObjectsInactive.Exclude).Where(a => !a.Yandi && adlar.Split(',').Contains(Ad(a))).GroupBy(Ad).Select(g => g.First()).OrderBy(Ad).ToArray();
        foreach (var a in l)
        {
            var ad = Ad(a) + ": ";
            try
            {
                var q = Quaternion.Euler(0, yon, 0); var park = new Vector3(262, Kaos.Kampus.KampusKotu.Yukseklik(262, 150) + .3f, 150); p.Teleport(park, q); await Awaitable.WaitForSecondsAsync(1.2f); p.Teleport(a.transform.position + a.transform.right * -2.6f + Vector3.up * .3f, q); await Awaitable.WaitForSecondsAsync(.4f);
                a.Interact(p); if (Arac.Surulen != a) { sb.AppendLine(ad + "BINILEMEDI " + a.Prompt); continue; }
                var rb = a.Fizik.Govde; a.transform.SetPositionAndRotation(yer + Vector3.up * .6f, q); rb.position = yer + Vector3.up * .6f; rb.rotation = q; rb.linearVelocity = rb.angularVelocity = Vector3.zero; Physics.SyncTransforms();
                await Awaitable.WaitForSecondsAsync(1.75f); var b = a.transform.position; float t = Time.time, enHiz = 0; while (Time.time < t + 2.5f) { await Awaitable.EndOfFrameAsync(); a.Sur(1, Time.time > t + 1.8f ? .5f : 0, false); enHiz = Mathf.Max(enHiz, a.Fizik.Hiz); }
                var yol = (a.transform.position - b).magnitude; var don = Quaternion.Angle(q, a.transform.rotation); var yuk = a.transform.position.y - Kaos.Kampus.KampusKotu.Yukseklik(a.transform.position); a.In(); await Awaitable.WaitForSecondsAsync(.2f);
                sb.AppendLine($"{ad}{(yol > 5 && Mathf.Abs(yuk) < 1.5f && p.ControlEnabled ? "tamam" : "SORUN")} yol {yol:F1} m, hiz {enHiz * 3.6f:F0} km/s, donus {don:F0}, yuk {yuk:F2}"); a.transform.position = rb.position = yer + q * new Vector3(40 + 6 * Array.IndexOf(l, a), .6f, 0); Physics.SyncTransforms();
            }
            catch (Exception e) { sb.AppendLine(ad + "HATA " + e.Message); if (Arac.Surulen) Arac.Surulen.In(); }
        }
        return sb.ToString();
    }
    static string Ad(Arac a) => System.Text.RegularExpressions.Regex.Replace(a.name, "\\(Clone\\)|[ 0-9_-]+$", "");
    static Vector3 Pist(out float yon)
    {
        for (int x = -850; x <= 850; x += 50) for (int z = -850; z <= 850; z += 50) for (int y = 0; y < 180; y += 90)
        {
            var o = new Vector3(x, Kaos.Kampus.KampusKotu.Yukseklik(x, z), z); var d = Quaternion.Euler(0, y, 0) * Vector3.forward; if (Mathf.Abs(Kaos.Kampus.KampusKotu.Yukseklik(o + d * 70) - o.y) > .8f) continue;
            if (!Physics.CheckBox(o + d * 35 + Vector3.up * 2.2f, new Vector3(9, 1.6f, 42), Quaternion.Euler(0, y, 0), ~0, QueryTriggerInteraction.Ignore)) { yon = y; return o; }
        }
        yon = 0; return new Vector3(560, 0, -150);
    }
    // Bütün silahları eline alır, ateş eder, doldurur.
    public static async Task<string> Silahlar()
    {
        var p = KaosPlayer.Local; p.SetMenu(false); p.Health.ResetHealth(); var sb = new StringBuilder(); var yer = Pist(out var yon); p.Teleport(yer + Vector3.up * .3f, Quaternion.Euler(0, yon, 0));
        foreach (var y in new[] { "Kumarhane/Prefabs/AltinTabanca", "Kumarhane/Prefabs/AltinTufek", "Silahlar/Prefabs/Balyoz", "Silahlar/Prefabs/Cifte", "Silahlar/Prefabs/Katana", "Silahlar/Prefabs/Nisanci", "Silahlar/Prefabs/ElBombasi" })
        {
            var pr = UnityEditor.AssetDatabase.LoadAssetAtPath<GameObject>("Assets/KAOS/Features/" + y + ".prefab").GetComponent<Weapon>();
            try { var w = p.Weapons.Add(pr); await Awaitable.WaitForSecondsAsync(.9f); int once = w.Ammo; w.Tick(new HandInput { FirePressed = true, FireHeld = true }); await Awaitable.WaitForSecondsAsync(.7f); int son = w.Ammo; w.Tick(new HandInput { ReloadPressed = true }); await Awaitable.WaitForSecondsAsync(.2f); sb.AppendLine($"{w.name}: {(p.Weapons.Current == w && (!w.ShowsAmmo || son < once) ? "tamam" : "SORUN")} mermi {once}>{son}, dolduruyor {w.IsReloading}"); }
            catch (Exception e) { sb.AppendLine(y + " HATA " + e.Message); }
        }
        p.Weapons.Equip(0); return sb.ToString();
    }
    // Binaların bütün kapılarını açıp kapatır, asansörle 3. kata çıkar.
    public static async Task<string> Kapilar()
    {
        var p = KaosPlayer.Local; p.SetMenu(false); p.Health.ResetHealth(); var sb = new StringBuilder();
        foreach (var bina in Object.FindObjectsByType<Kaos.BinaIci.Bina>(FindObjectsInactive.Exclude))
        {
            var k = bina.GetComponentsInChildren<Kaos.BinaIci.Kapi>(); foreach (var x in k) if (!x.Aralik) x.Ac(p.transform.position); await Awaitable.WaitForSecondsAsync(.7f); int acik = k.Count(x => x.Aralik); foreach (var x in k) x.Kapat(); await Awaitable.WaitForSecondsAsync(.8f); int kapali = k.Count(x => !x.Aralik); sb.AppendLine($"{bina.name}: {k.Length} kapi, acildi {acik}, kapandi {kapali} {(acik == k.Length && kapali == k.Length ? "tamam" : "SORUN")}");
            foreach (var a in bina.GetComponentsInChildren<Kaos.BinaIci.Asansor>().Take(1))
            {
                var kabin = (Transform)a.GetType().GetFields(B).First(f => f.Name == "kabin").GetValue(a); p.Teleport(kabin.TransformPoint(0, .15f, -1f), kabin.rotation); await Awaitable.WaitForSecondsAsync(.4f); float y0 = p.transform.position.y; a.Bas(3); float t = Time.time; while (Time.time < t + 16 && !(bina.Kat == 3 && Time.time > t + 2)) await Awaitable.NextFrameAsync(); await Awaitable.WaitForSecondsAsync(1.2f);
                sb.AppendLine($"  asansor: kat {bina.Kat}, yukselme {p.transform.position.y - y0:F1} m, sure {Time.time - t:F1} sn {(bina.Kat == 3 && Mathf.Abs(p.transform.position.y - y0 - (bina.KatKotu(3) - bina.KatKotu(0))) < .5f ? "tamam" : "SORUN")}"); await Awaitable.EndOfFrameAsync(); System.IO.Directory.CreateDirectory("Logs/Kareler/reg"); ScreenCapture.CaptureScreenshot("Logs/Kareler/reg/asansor.png");
            }
        }
        return sb.ToString();
    }
}
