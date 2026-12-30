using System; using System.Collections.Generic; using System.Linq; using System.Threading.Tasks; using UnityEngine; using UnityEngine.InputSystem; using UnityEngine.InputSystem.LowLevel; using Kaos;
// Silahın hangi anda hangi kaydı çaldığını döker (hoparlör kapalı kalır).
public static class SilahSesDene
{
    public static async Task<string> Dok(string ad)
    {
        var p = KaosPlayer.Local; p.SetMenu(false); var r = ""; var s = InputSystem.settings; s.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus; s.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
        var fare = InputSystem.AddDevice<Mouse>("SesFare"); var tus = InputSystem.AddDevice<Keyboard>("SesTus"); fare.MakeCurrent(); tus.MakeCurrent(); var t0 = 0f; var gorulen = new List<string>();
        var eski = PlayerSounds.GrupSec; PlayerSounds.GrupSec = c => { var g = eski?.Invoke(c); gorulen.Add($"{Time.time - t0:F2} {c.name}{(g ? "" : " (GRUPSUZ)")}"); return g; };
        void Tus(params Key[] k) => InputSystem.QueueStateEvent(tus, new KeyboardState(k)); void Fare(bool a, bool b = false) => InputSystem.QueueStateEvent(fare, new MouseState().WithButton(UnityEngine.InputSystem.LowLevel.MouseButton.Left, a).WithButton(UnityEngine.InputSystem.LowLevel.MouseButton.Right, b));
        async Task Bolum(string isim, Func<Task> is_) { gorulen.Clear(); t0 = Time.time; await is_(); r += isim + ": " + string.Join(", ", gorulen) + "\n"; }
        try
        {
            var w = p.Weapons; w.Holster(); await Awaitable.WaitForSecondsAsync(.3f); var i = w.All.ToList().FindIndex(x => x.name.StartsWith(ad)); await Bolum("cekme", async () => { w.Equip(i); await Awaitable.WaitForSecondsAsync(.8f); }); var g = w.All[i]; g.Refill();
            await Bolum("4 atis", async () => { for (int k = 0; k < 4; k++) { Fare(true); await Awaitable.WaitForSecondsAsync(.05f); Fare(false); await Awaitable.WaitForSecondsAsync(.13f); } });
            await Bolum("nisan", async () => { Fare(false, true); await Awaitable.WaitForSecondsAsync(.4f); Fare(false); await Awaitable.WaitForSecondsAsync(.3f); });
            await Bolum("dolu sarjor", async () => { Tus(Key.R); await Awaitable.WaitForSecondsAsync(.12f); Tus(); r += $"[mermi {g.Ammo}, doluyor {g.IsReloading}] "; await Awaitable.WaitForSecondsAsync(2.3f); });
            typeof(Weapon).GetProperty("Ammo").SetValue(g, 0); await Bolum("bos sarjor", async () => { Tus(Key.R); await Awaitable.WaitForSecondsAsync(.12f); Tus(); r += $"[mermi {g.Ammo}, doluyor {g.IsReloading}] "; await Awaitable.WaitForSecondsAsync(2.8f); });
        }
        catch (Exception e) { r += e; } finally { PlayerSounds.GrupSec = eski; Tus(); Fare(false); await Awaitable.NextFrameAsync(); InputSystem.RemoveDevice(fare); InputSystem.RemoveDevice(tus); } return r;
    }

    /// <summary>R tuşu kayboluyor mu: art arda basar, tuşun görüldüğü kareyi ve şarjörün başlayıp başlamadığını yazar.</summary>
    public static async Task<string> RTusu(string ad, int kez)
    {
        var p = KaosPlayer.Local; p.SetMenu(false); var r = ""; var s = InputSystem.settings; s.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus; s.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView;
        var tus = InputSystem.AddDevice<Keyboard>("RTus"); tus.MakeCurrent();
        try
        {
            var w = p.Weapons; var i = w.All.ToList().FindIndex(x => x.name.StartsWith(ad)); w.Equip(i); await Awaitable.WaitForSecondsAsync(1f); var g = w.All[i];
            for (int k = 0; k < kez; k++)
            {
                g.Refill(); typeof(Weapon).GetProperty("Ammo").SetValue(g, 6); await Awaitable.NextFrameAsync(); InputSystem.QueueStateEvent(tus, new KeyboardState(Key.R)); int basti = 0, kare = 0; bool basladi = false; var enUzun = 0f; var t0 = Time.realtimeSinceStartup; var birakti = false;
                while (Time.realtimeSinceStartup < t0 + .3f) { await Awaitable.NextFrameAsync(); kare++; enUzun = Mathf.Max(enUzun, Time.unscaledDeltaTime); if (tus.rKey.wasPressedThisFrame) basti++; if (g.IsReloading) basladi = true; if (!birakti && Time.realtimeSinceStartup > t0 + .05f) { birakti = true; InputSystem.QueueStateEvent(tus, new KeyboardState()); } }
                r += $"{k}: current {(Keyboard.current == tus ? "deneme" : Keyboard.current?.name)}, goruldu {basti}, basladi {basladi}, kare {kare}, en uzun {enUzun * 1000:F0} ms, menu {p.MenuOpen}, kontrol {p.ControlEnabled}\n"; await Awaitable.WaitForSecondsAsync(.1f);
            }
        }
        catch (Exception e) { r += e; } finally { InputSystem.QueueStateEvent(tus, new KeyboardState()); await Awaitable.NextFrameAsync(); InputSystem.RemoveDevice(tus); } return r;
    }
}
