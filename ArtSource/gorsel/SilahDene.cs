using System; using System.Collections.Generic; using System.Linq; using System.Threading.Tasks; using UnityEngine; using UnityEngine.InputSystem; using UnityEngine.InputSystem.LowLevel; using Kaos;
// Silah hissi denemesi: sahte fare ve klavyeyle ateş, nişan, koşu, şarjör. Ölçümleri yazar, istenirse kare çeker.
public static class SilahDene
{
    static Mouse fare; static Keyboard tus; static string kl; static int no; static readonly System.Reflection.BindingFlags B = (System.Reflection.BindingFlags)36;
    static void Hazir()
    {
        var s = InputSystem.settings; s.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus; s.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
        fare = InputSystem.AddDevice<Mouse>("DeneFare"); tus = InputSystem.AddDevice<Keyboard>("DeneTus"); fare.MakeCurrent(); tus.MakeCurrent();
    }
    static void Bitir() { if (fare != null) InputSystem.RemoveDevice(fare); if (tus != null) InputSystem.RemoveDevice(tus); }
    static void Fare(bool sol, bool sag = false, Vector2 d = default) => InputSystem.QueueStateEvent(fare, new MouseState { delta = d }.WithButton(UnityEngine.InputSystem.LowLevel.MouseButton.Left, sol).WithButton(UnityEngine.InputSystem.LowLevel.MouseButton.Right, sag));
    static void Tus(params Key[] k) => InputSystem.QueueStateEvent(tus, new KeyboardState(k));
    static async Task Bekle(float s) => await Awaitable.WaitForSecondsAsync(s);
    static async Task Resim(string ad) { if (kl == "") return; ScreenCapture.CaptureScreenshot($"{kl}/{no++:00}-{ad}.png"); await Awaitable.NextFrameAsync(); }
    static float Egim() { var a = KaosPlayer.Local.View.transform.eulerAngles.x; return a > 180 ? 360 - a : -a; }
    static float Yan() => Mathf.DeltaAngle(KaosPlayer.Local.transform.eulerAngles.y, KaosPlayer.Local.View.transform.eulerAngles.y);
    static void Klasor(string k) { kl = k; no = 0; if (k == "") return; System.IO.Directory.CreateDirectory(k); foreach (var f in System.IO.Directory.GetFiles(k, "*.png")) System.IO.File.Delete(f); }
    static Weapon Al(string ad) { var w = KaosPlayer.Local.Weapons; var i = w.All.ToList().FindIndex(s => s.name.StartsWith(ad)); w.Equip(i); return i < 0 ? null : w.All[i]; }
    static void Yer(float yon = 335) { var x = 784f; var z = -160f; var p = KaosPlayer.Local; p.Teleport(new Vector3(x, Kaos.Kampus.KampusKotu.Yukseklik(x, z) + .1f, z), Quaternion.Euler(0, yon, 0)); typeof(PlayerView).GetField("pitch", B).SetValue(p.CameraRig, 0f); }

    /// <summary>Sayılar: atış hızı, geri tepme yolu ve dönüşü, nişan ve koşudan ateş süresi, iki tür şarjör.</summary>
    public static async Task<string> Olc(string ad)
    {
        Klasor(""); var r = ""; var p = KaosPlayer.Local; p.SetMenu(false); Yer(); Hazir();
        try
        {
            var w = Al(ad); if (w == null) return ad + " yok"; w.Refill(); p.SetMenu(false); await Bekle(1f); var tek = ad.StartsWith("Tabanca");
            // seri atış
            int m0 = w.Ammo; float t0 = Time.time, son = 0, tepe = 0, yan = 0, yanEn = 0; var ilk = Egim(); var anlar = new List<float>(); var once = w.Ammo;
            while (Time.time < t0 + 1.2f) { Fare(!tek || Time.frameCount % 2 == 0); await Awaitable.NextFrameAsync(); if (w.Ammo < once) { anlar.Add(Time.time); once = w.Ammo; } son = Egim() - ilk; tepe = Mathf.Max(tepe, son); yan = Yan(); yanEn = Mathf.Max(yanEn, Mathf.Abs(yan)); }
            Fare(false); var ara = anlar.Zip(anlar.Skip(1), (a, b) => b - a).ToArray(); r += $"{ad}: {m0 - w.Ammo} atis, ara {(ara.Length == 0 ? "yok" : $"ort {ara.Average() * 1000:F0} ms (en az {ara.Min() * 1000:F0}, en cok {ara.Max() * 1000:F0})")}, tepme yukari {tepe:F1} der, yan en cok {yanEn:F1}, dagilma {w.SpreadDegrees:F2}";
            await Bekle(1f); r += $", 1 sn sonra kalan {Egim() - ilk:F2} der\n";
            // nişan süresi
            t0 = Time.time; Fare(false, true); while (w.Aim01 < 1 && Time.time < t0 + 2) await Awaitable.NextFrameAsync(); r += $"nisan {(Time.time - t0) * 1000:F0} ms, dagilma {w.SpreadDegrees:F2}"; Fare(false); await Bekle(.5f);
            // koşudan ateş
            Tus(Key.W, Key.LeftShift); await Bekle(1.7f); var kos = w.Sprint01; once = w.Ammo; t0 = Time.time; Fare(true); while (w.Ammo == once && Time.time < t0 + 1) await Awaitable.NextFrameAsync(); r += $", kosu durusu {kos:F2} (hiz {p.Motor.Speed:F1}/{p.Motor.RunSpeed:F1}), kosudan atese {(Time.time - t0) * 1000:F0} ms\n"; Fare(false); Tus(); await Bekle(.5f); Yer(); await Bekle(.3f);
            // şarjör: dolu ve boş
            foreach (var bos in new[] { false, true })
            {
                if (bos) typeof(Weapon).GetProperty("Ammo").SetValue(w, 0); once = w.Ammo; t0 = Time.time; float girdi = 0; Tus(Key.R); await Bekle(.05f); Tus(); while (w.IsReloading && Time.time < t0 + 5) { if (girdi == 0 && w.Ammo > once) girdi = Time.time - t0; await Awaitable.NextFrameAsync(); }
                r += $"{(bos ? "bos" : "dolu")} sarjor {(Time.time - t0):F2} sn, mermi {girdi:F2} sn'de girdi, {once} -> {w.Ammo}; "; await Bekle(.3f);
            }
        }
        catch (Exception e) { r += e; } finally { Tus(); Fare(false); await Awaitable.NextFrameAsync(); Bitir(); } return r + "\n";
    }

    /// <summary>Koşu duruşunun kare kare dökümü.</summary>
    public static async Task<string> Kosu(string ad)
    {
        Klasor(""); var r = ""; var p = KaosPlayer.Local; p.SetMenu(false); Yer(); Hazir();
        try { var w = Al(ad); p.SetMenu(false); await Bekle(.8f); Tus(Key.W, Key.LeftShift); var t0 = Time.time; int yerde = 0, hepsi = 0; float sonra = 0; while (Time.time < t0 + 1.8f) { await Awaitable.NextFrameAsync(); hepsi++; if (p.Motor.IsGrounded) yerde++; if (Time.time > sonra) { sonra = Time.time + .12f; r += $"{Time.time - t0:F2}: hiz {p.Motor.Speed:F1} yerde {p.Motor.IsGrounded} kayma {p.Motor.IsSliding} durus {w.Sprint01:F2}\n"; } } r += $"yerde {yerde}/{hepsi}\n"; }
        catch (Exception e) { r += e; } finally { Tus(); await Awaitable.NextFrameAsync(); Bitir(); } return r;
    }

    /// <summary>Kareler: duruş, atış, nişan, nişanda atış, koşu, dolu ve boş şarjörün aşamaları.</summary>
    public static async Task<string> Kareler(string klasor, string ad)
    {
        Klasor(klasor); var r = ""; var p = KaosPlayer.Local; p.SetMenu(false); Yer(); Hazir();
        try
        {
            Time.captureDeltaTime = 1 / 60f; var w = Al(ad); if (w == null) return ad + " yok"; w.Refill(); p.SetMenu(false); await Bekle(1.2f); await Resim("durus");
            Fare(true); for (int k = 0; k < 3; k++) { await Awaitable.NextFrameAsync(); await Awaitable.NextFrameAsync(); await Resim("atis"); } Fare(false); await Bekle(.5f); await Resim("sonra");
            Fare(false, true); await Bekle(.1f); await Resim("nisana"); await Bekle(.6f); await Resim("nisan"); Fare(true, true); await Bekle(.05f); await Resim("nisanda-atis"); await Bekle(.15f); await Resim("nisanda-atis"); Fare(false); await Bekle(.6f);
            Tus(Key.W, Key.LeftShift); await Bekle(1.6f); await Resim("kosu"); await Bekle(.16f); await Resim("kosu"); Tus(); await Bekle(.6f); Yer(); await Bekle(.4f);
            foreach (var bos in new[] { false, true })
            {
                if (bos) typeof(Weapon).GetProperty("Ammo").SetValue(w, 0); else typeof(Weapon).GetProperty("Ammo").SetValue(w, 5); Tus(Key.R); await Bekle(.04f); Tus(); var sira = bos ? new[] { .06f, .14f, .25f, .36f, .44f, .5f, .6f, .69f, .74f, .85f } : new[] { .1f, .18f, .24f, .35f, .48f, .57f, .62f, .72f, .85f }; 
                foreach (var a in sira) { var s0 = Time.time; while (w.IsReloading && w.ReloadProgress < a && Time.time < s0 + 3) await Awaitable.NextFrameAsync(); await Resim((bos ? "bos" : "dolu") + $"{a * 100:00}"); } await Bekle(.9f);
            }
            w.Refill(); Tus(Key.R); await Bekle(.04f); Tus(); foreach (var a in new[] { .3f, .6f, .6f, .6f, .6f }) { await Bekle(a); await Resim("incele"); }
            r += no + " kare\n";
        }
        catch (Exception e) { r += e; } finally { Time.captureDeltaTime = 0; Tus(); Fare(false); await Awaitable.NextFrameAsync(); Bitir(); } return r;
    }

    /// <summary>Kafa ve gövde isabeti: 12 m'deki kuklaya nişan alıp birer mermi, sonra ölüm.</summary>
    public static async Task<string> Isabet(string ad)
    {
        Klasor(""); var r = ""; var p = KaosPlayer.Local; p.SetMenu(false); Yer(); Hazir(); GameObject g = null;
        try
        {
            var w = Al(ad); w.Refill(); p.SetMenu(false); await Bekle(.9f); var y = p.transform.position + p.transform.forward * 12; y.y = Kaos.Kampus.KampusKotu.Yukseklik(y.x, y.z);
            g = new GameObject("Kukla"); g.transform.SetPositionAndRotation(y, Quaternion.Euler(0, 155, 0)); var c = g.AddComponent<CapsuleCollider>(); (c.center, c.radius, c.height) = (Vector3.up * .9f, .28f, 1.78f); var h = g.AddComponent<Health>(); var k = Kaos.Insanlar.Insanlar.Yarat(null, g.transform, 3); await Bekle(.3f);
            bool? kafa = null, oldu = null; Action<bool> dinle = o => { oldu = o; kafa = p.Weapons.LastHitHead; }; p.Weapons.HitConfirmed += dinle;
            foreach (var (isim, nokta) in new (string, Func<Vector3>)[] { ("govde", () => y + Vector3.up * 1.1f), ("kafa", () => k.Head.position + Vector3.up * .07f), ("govde", () => y + Vector3.up * 1.1f), ("kafa", () => k.Head.position + Vector3.up * .07f), ("kafa", () => k.Head.position + Vector3.up * .07f) })
            {
                Fare(false, true); await Bekle(.45f); var d = nokta() - p.View.transform.position; var e = Quaternion.LookRotation(d).eulerAngles; p.transform.rotation = Quaternion.Euler(0, e.y, 0); typeof(PlayerView).GetField("pitch", B).SetValue(p.CameraRig, Mathf.DeltaAngle(0, e.x)); await Awaitable.NextFrameAsync(); await Awaitable.NextFrameAsync();
                var once = h.Current; kafa = oldu = null; Fare(true, true); await Bekle(.03f); Fare(false, true); await Bekle(.35f); r += $"{isim}: hasar {once - h.Current:F0}, kafa sayildi {kafa}, oldu {oldu}; ";
            }
            p.Weapons.HitConfirmed -= dinle;
        }
        catch (Exception e) { r += e; } finally { Fare(false); await Awaitable.NextFrameAsync(); Bitir(); if (g) UnityEngine.Object.Destroy(g); } return r + "\n";
    }

    /// <summary>Vurulanın irkilmesi ve hasar yönü: sağdan, arkadan, soldan gelen vuruş.</summary>
    public static async Task<string> Irkil(string klasor)
    {
        Klasor(klasor); var r = ""; var p = KaosPlayer.Local; p.SetMenu(false); Yer(); Hazir(); GameObject g = null, d = null;
        try
        {
            Time.captureDeltaTime = 1 / 60f; Al("Tufek"); p.SetMenu(false); await Bekle(.8f); var y = p.transform.position + p.transform.forward * 3.2f; y.y = Kaos.Kampus.KampusKotu.Yukseklik(y.x, y.z);
            g = new GameObject("Kukla"); g.transform.SetPositionAndRotation(y, Quaternion.Euler(0, 155, 0)); var k = Kaos.Insanlar.Insanlar.Yarat(null, g.transform, 3); await Bekle(.4f); await Resim("duruyor");
            foreach (var kafa in new[] { false, true }) { k.Flinch(p.transform.forward, 1f, kafa); for (int i = 0; i < 4; i++) { await Bekle(.05f); await Resim(kafa ? "kafa" : "govde"); } await Bekle(1f); }
            d = new GameObject("Düşman"); foreach (var a in new[] { 90f, 180f, -45f }) { d.transform.position = p.transform.position + Quaternion.Euler(0, a, 0) * p.transform.forward * 10; p.Health.TakeDamage(5, d); await Bekle(.12f); await Resim($"yon{a:0}"); await Bekle(1.7f); } p.Health.ResetHealth(); r = no + " kare";
        }
        catch (Exception e) { r += e; } finally { Time.captureDeltaTime = 0; Bitir(); if (g) UnityEngine.Object.Destroy(g); if (d) UnityEngine.Object.Destroy(d); } return r;
    }

    /// <summary>Altın sürüm elde, normal ve altın silah gövdede (üçüncü şahıstan) nasıl duruyor.</summary>
    public static async Task<string> Altin(string klasor, string ad)
    {
        Klasor(klasor); var r = ""; var p = KaosPlayer.Local; p.SetMenu(false); Yer(155); Hazir(); GameObject g = null;
        try
        {
            p.Weapons.Add(UnityEditor.AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/KAOS/Features/Kumarhane/Prefabs/Altin{ad}.prefab").GetComponent<Weapon>()); await Bekle(1.2f); await Resim("altin"); Fare(false, true); await Bekle(.6f); await Resim("altin-nisan"); Fare(false); r += $"{p.Weapons.Current.DisplayName} {p.Weapons.Current.Ammo}/{p.Weapons.Current.MagazineSize}, ";
            foreach (var altin in new[] { false, true })
            {
                var y = p.transform.position + p.transform.forward * 2.3f + p.transform.right * (altin ? .8f : -.6f); y.y = Kaos.Kampus.KampusKotu.Yukseklik(y.x, y.z); g = new GameObject("Kukla"); g.transform.SetPositionAndRotation(y, p.transform.rotation * Quaternion.Euler(0, 125, 0)); var k = Kaos.Insanlar.Insanlar.Yarat(null, g.transform, altin ? 5 : 2);
                k.Hold(UnityEditor.AssetDatabase.LoadAssetAtPath<GameObject>(altin ? $"Assets/KAOS/Features/Kumarhane/Prefabs/Altin{ad}_Dis.prefab" : $"Assets/KAOS/Core/Weapons/{ad}_Dis.prefab").GetComponent<HeldModel>()); UnityEngine.Object.Destroy(g, 4);
            }
            p.Weapons.Holster(); await Bekle(1f); await Resim("govde");
        }
        catch (Exception e) { r += e; } finally { Fare(false); await Awaitable.NextFrameAsync(); Bitir(); } return r;
    }
}
