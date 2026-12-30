using System; using System.Collections.Generic; using System.Linq; using System.Threading.Tasks; using UnityEngine; using UnityEngine.InputSystem; using UnityEngine.InputSystem.LowLevel; using Kaos; using Kaos.Silahlar; using Object = UnityEngine.Object;
public static class KatanaDene
{
    static Mouse fare; static Keyboard tus; static string kl; static int no;
    static void Hazir()
    {
        var s = InputSystem.settings; s.backgroundBehavior = InputSettings.BackgroundBehavior.IgnoreFocus; s.editorInputBehaviorInPlayMode = InputSettings.EditorInputBehaviorInPlayMode.AllDeviceInputAlwaysGoesToGameView; fare = InputSystem.AddDevice<Mouse>(); tus = InputSystem.AddDevice<Keyboard>(); fare.MakeCurrent(); tus.MakeCurrent();
    }
    static void Bitir() { InputSystem.RemoveDevice(fare); InputSystem.RemoveDevice(tus); }
    static void Fare(bool sol, bool sag = false, Vector2 d = default) => InputSystem.QueueStateEvent(fare, new MouseState { delta = d }.WithButton(UnityEngine.InputSystem.LowLevel.MouseButton.Left, sol).WithButton(UnityEngine.InputSystem.LowLevel.MouseButton.Right, sag));
    static void Tus(params Key[] k) => InputSystem.QueueStateEvent(tus, new KeyboardState(k));
    static async Task Bekle(float s) => await Awaitable.WaitForSecondsAsync(s);
    static async Task Resim(string ad = "") { ScreenCapture.CaptureScreenshot($"{kl}/{no++:00}{ad}.png"); await Awaitable.NextFrameAsync(); }
    static GameObject Kukla(Vector3 yer, float yon, int tohum)
    {
        yer.y = Kaos.Kampus.KampusKotu.Yukseklik(yer.x, yer.z); var g = new GameObject("Kukla " + tohum); g.transform.SetPositionAndRotation(yer, Quaternion.Euler(0, yon, 0)); var c = g.AddComponent<CapsuleCollider>(); (c.center, c.radius, c.height) = (Vector3.up * .9f, .28f, 1.78f); var h = g.AddComponent<Health>();
        var k = Kaos.Insanlar.Insanlar.Yarat(null, g.transform, tohum); h.Died += () => { c.enabled = false; Yigilma.Baslat(k, Vector3.up * .3f, yer + Vector3.up * 1.2f, Vector3.zero); }; return g;
    }
    static string Durum(IEnumerable<GameObject> l) => string.Join(" | ", l.Select(g => { var h = g.GetComponent<Health>(); var k = g.GetComponentInChildren<Kesme>(); var f = k ? string.Join(",", (HashSet<Uzuv>)typeof(Kesme).GetField("kopan", (System.Reflection.BindingFlags)36).GetValue(k)) : ""; return $"{g.name} can {h.Current:F0} kopan [{f}]"; }));
    public static async Task<string> Kombo(string klasor)
    {
        kl = klasor; no = 0; System.IO.Directory.CreateDirectory(kl); foreach (var f in System.IO.Directory.GetFiles(kl, "*.png")) System.IO.File.Delete(f); var p = KaosPlayer.Local; p.SetMenu(false); p.Health.ResetHealth(); Kaos.GeceGunduz.Zaman.Ayarla(10.5f); var r = "";
        float x = 784, z = -160; p.Teleport(new Vector3(x, Kaos.Kampus.KampusKotu.Yukseklik(x, z) + .2f, z), Quaternion.Euler(0, 335, 0)); Hazir();
        try
        {
            var i = p.Weapons.All.ToList().FindIndex(w => w is Katana); p.Weapons.Equip(i); await Bekle(1.2f); p.SetMenu(false); r += $"silah {p.Weapons.Current}, kilit {Cursor.lockState}\n"; var on = p.transform.forward; var sag = p.transform.right; var y = p.transform.position;
            var l = new[] { Kukla(y + on * 3.2f, 210, 1), Kukla(y + on * 5.2f + sag * 1.2f, 210, 4), Kukla(y + on * 6.4f - sag * .9f, 210, 7), Kukla(y + on * 9f + sag * .3f, 210, 9), Kukla(y + on * 10f - sag * .8f, 210, 10) }; await Bekle(.5f); await Resim("-basla");
            for (int v = 0; v < 6; v++) { Fare(true); await Awaitable.NextFrameAsync(); await Awaitable.NextFrameAsync(); Fare(false); for (int k = 0; k < 4; k++) { await Bekle(.055f); await Resim("-v" + v); } }
            r += Durum(l) + $"\nkombo {((Katana)p.Weapons.Current).Kombo}, zaman {Time.timeScale:F2}\n"; await Bekle(.6f); await Resim("-son");
            Fare(true); await Bekle(.75f); await Resim("-gerilim"); Fare(false); for (int k = 0; k < 7; k++) { await Bekle(.05f); await Resim("-iaido"); } await Bekle(1.2f); await Resim("-iaidoson"); r += Durum(l) + "\n"; var kk = new GameObject("Kam").AddComponent<Camera>(); kk.CopyFrom(Camera.main); kk.depth = 90; kk.fieldOfView = 50; foreach (var g in l.Take(5)) { var h = g.GetComponentInChildren<Animator>().GetBoneTransform(HumanBodyBones.Hips).position; kk.transform.position = h + new Vector3(1.6f, 1.5f, 1.6f); kk.transform.LookAt(h); await Bekle(.12f); await Resim("-ceset"); await Awaitable.NextFrameAsync(); } var kp = GameObject.FindObjectsByType<KopanParca>(FindObjectsInactive.Exclude); r += $"parca {kp.Length}\n"; foreach (var q in kp.Take(5)) { kk.transform.position = q.transform.position + new Vector3(.7f, .6f, .5f); kk.transform.LookAt(q.transform.position); await Bekle(.1f); await Resim("-" + q.name.Replace(" ", "")); await Awaitable.NextFrameAsync(); } Object.Destroy(kk.gameObject); foreach (var g in l) Object.Destroy(g, 8);
        }
        catch (Exception e) { r += e; } finally { Bitir(); } return r;
    }

    // Uzun, yüksek ve önü boş bir duvar bulur.
    static bool DuvarBul(out Vector3 yer, out Vector3 n, out Vector3 boyunca)
    {
        for (int x = 150; x < 600; x += 12) for (int z = -350; z < 350; z += 12) for (int a = 0; a < 360; a += 45)
        {
            var o = new Vector3(x, Kaos.Kampus.KampusKotu.Yukseklik(x, z) + 1, z); var d = Quaternion.Euler(0, a, 0) * Vector3.forward; if (Physics.CheckSphere(o, .5f, ~0, QueryTriggerInteraction.Ignore) || Physics.Raycast(o, Vector3.up, 12)) continue;
            if (!Physics.Raycast(o, d, out var h, 9, ~0, QueryTriggerInteraction.Ignore) || Mathf.Abs(h.normal.y) > .02f || h.rigidbody) continue; n = h.normal; boyunca = Vector3.Cross(Vector3.up, n); var tamam = true;
            for (int k = -1; k < 15 && tamam; k++) for (float y = 0; y < 6 && tamam; y += 1.5f) tamam = Physics.Raycast(h.point + n * 1.5f + boyunca * k + Vector3.up * y, -n, out var q, 1.8f, ~0, QueryTriggerInteraction.Ignore) && Mathf.Abs(q.distance - 1.5f) < .3f && !Physics.Raycast(h.point + n * .8f + boyunca * k + Vector3.up * y, boyunca, 1.2f, ~0, QueryTriggerInteraction.Ignore);
            for (int k = -1; k < 17 && tamam; k++) tamam = Physics.SphereCast(h.point + n * .8f + boyunca * k + Vector3.up * 5, .3f, Vector3.down, out var z1, 9, ~0, QueryTriggerInteraction.Ignore) && Mathf.Abs(z1.point.y - Kaos.Kampus.KampusKotu.Yukseklik(z1.point.x, z1.point.z)) < .25f;
            if (tamam) { yer = h.point + n * .75f; yer.y = Kaos.Kampus.KampusKotu.Yukseklik(yer.x, yer.z) + .2f; return true; }
        }
        yer = n = boyunca = default; return false;
    }
    public static async Task<string> Duvar(string klasor)
    {
        kl = klasor; no = 0; System.IO.Directory.CreateDirectory(kl); foreach (var f in System.IO.Directory.GetFiles(kl, "*.png")) System.IO.File.Delete(f); var p = KaosPlayer.Local; p.SetMenu(false); p.Health.ResetHealth(); Kaos.GeceGunduz.Zaman.Ayarla(10.5f); var r = "";
        if (!DuvarBul(out var y, out var n, out var b)) return "duvar yok"; r += $"duvar {y:F0} normal {n:F1}\n"; p.Teleport(y + n * .2f, Quaternion.LookRotation(b - n * .2f)); Hazir();
        try
        {
            p.Weapons.Equip(p.Weapons.All.ToList().FindIndex(w => w is Katana)); await Bekle(.8f); p.SetMenu(false);
            // duvarda koşma: koşarak zıpla, W basılı
            Tus(Key.W); await Bekle(.45f); Tus(Key.W, Key.Space); await Bekle(.08f); Tus(Key.W); float en = 0, s0 = Time.time, havada = 0; var bas = p.transform.position; for (int k = 0; k < 10; k++) { await Bekle(.11f); en = Mathf.Max(en, p.transform.position.y - bas.y); if (k % 3 == 1) await Resim("-kosu"); if (!p.Motor.IsGrounded) havada = Time.time - s0; }
            r += $"kosu: havada {havada:F2} sn, yol {Vector3.ProjectOnPlane(p.transform.position - bas, Vector3.up).magnitude:F1} m, yatma {p.CameraRig.ExtraTilt:F0}, hiz {p.Motor.Speed:F1}\n";
            // sekme
            Tus(Key.W, Key.Space); await Bekle(.06f); Tus(Key.W); await Bekle(.12f); r += $"sekme: hiz {p.Motor.Velocity:F1}, duvardan uzaga {Vector3.Dot(p.Motor.Velocity, n):F1}\n"; await Resim("-sekme"); await Bekle(.3f); await Resim("-sekme"); Tus(); await Bekle(1.2f);
            // yerinde duvara zıpla, art arda sek: ne kadar yükselir
            p.Teleport(y + n * .1f, Quaternion.LookRotation(-n)); await Bekle(.4f); var y0 = p.transform.position.y; en = 0; Tus(Key.Space); await Bekle(.05f); Tus(); for (int k = 0; k < 5; k++) { await Bekle(.30f); Tus(Key.W, Key.Space); await Bekle(.04f); Tus(Key.W); en = Mathf.Max(en, p.transform.position.y - y0); } r += $"art arda sekme en yuksek {en:F1} m\n"; Tus(); await Bekle(1.5f);
            // atılma
            p.Teleport(y + n * 3, Quaternion.LookRotation(b)); await Bekle(.4f); bas = p.transform.position; Tus(Key.F); await Bekle(.04f); Tus(); await Bekle(.35f); r += $"atilma {(p.transform.position - bas).magnitude:F1} m\n"; await Bekle(.8f);
            // saplama: 9 m yukarıdan aşağıdaki iki kuklaya
            typeof(PlayerMotor).GetProperty("GravityScale").SetValue(p.Motor, 1f); var yer = new Vector3(784, Kaos.Kampus.KampusKotu.Yukseklik(784, -160), -160); b = Quaternion.Euler(0, 335, 0) * Vector3.forward; var l = new[] { Kukla(yer + b * 1.3f, 0, 2), Kukla(yer + b * 1.6f + n * 1.2f, 0, 5) }; p.Teleport(yer + Vector3.up * 9 - b * .3f, Quaternion.LookRotation(b)); typeof(PlayerView).GetField("pitch", (System.Reflection.BindingFlags)36).SetValue(p.CameraRig, 65f); await Bekle(.05f); Fare(true); await Bekle(.04f); Fare(false); for (int k = 0; k < 7; k++) { await Bekle(.09f); await Resim("-saplama"); } await Bekle(.8f); await Resim("-saplamason"); r += Durum(l) + "\n"; foreach (var g in l) Object.Destroy(g, 5);
            // savuşturma: sağ tık, tam anında ve geç gelen hasar
            typeof(PlayerView).GetField("pitch", (System.Reflection.BindingFlags)36).SetValue(p.CameraRig, 0f); p.Teleport(yer + b * 2 + Vector3.up * .3f, Quaternion.LookRotation(b)); await Bekle(1); var d = Kukla(p.transform.position + b * 7, 0, 8); await Bekle(.2f); p.Health.ResetHealth(); Fare(false, true); await Bekle(.1f); p.Health.TakeDamage(30, d); var c1 = p.Health.Current; await Resim("-savusturma"); await Bekle(.7f); p.Health.TakeDamage(30, d); r += $"savusturma: tam {c1}, blok {p.Health.Current}, atan {d.GetComponent<Health>().Current}\n"; await Resim("-blok"); Fare(false); await Bekle(.3f); p.Health.TakeDamage(30, d); r += $"korumasiz {p.Health.Current}, zaman {Time.timeScale}"; p.Health.ResetHealth(); Object.Destroy(d, 3);
        }
        catch (Exception e) { r += e; } finally { Tus(); Fare(false); await Awaitable.NextFrameAsync(); Bitir(); } return r;
    }
    // Duvarda koşmanın kare kare dökümü.
    public static async Task<string> Kosu()
    {
        var p = KaosPlayer.Local; p.SetMenu(false); if (!DuvarBul(out var y, out var n, out var b)) return "duvar yok"; p.Teleport(y + n * .3f, Quaternion.LookRotation(b - n * .15f)); Hazir(); var r = "";
        try { p.Weapons.Equip(p.Weapons.All.ToList().FindIndex(w => w is Katana)); await Bekle(.6f); p.SetMenu(false); var f = typeof(Katana).GetField("duvarda", (System.Reflection.BindingFlags)36); var s = typeof(Katana).GetField("duvarSuresi", (System.Reflection.BindingFlags)36); Tus(Key.W); await Bekle(.4f); Tus(Key.W, Key.Space); await Bekle(.05f); Tus(Key.W); var t0 = Time.time; var son = -1f; while (Time.time < t0 + 2.2f) { await Awaitable.NextFrameAsync(); if (Time.time > son + .09f) { son = Time.time; r += $"{Time.time - t0:F2} y {p.transform.position.y - y.y:F2} vy {p.Motor.Velocity.y:F1} hiz {p.Motor.Speed:F1} yer {p.Motor.IsGrounded} duvar {f.GetValue(p.Weapons.Current)} sure {s.GetValue(p.Weapons.Current):F2} uzaklik {Vector3.Dot(p.transform.position - y, n) + .75f:F2} yatma {p.CameraRig.ExtraTilt:F0}\n"; } } }
        finally { Tus(); await Awaitable.NextFrameAsync(); Bitir(); } return r;
    }
}
