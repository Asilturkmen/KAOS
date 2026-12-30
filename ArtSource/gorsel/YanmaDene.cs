using System.Linq; using System.Threading.Tasks; using UnityEngine; using Kaos; using Kaos.Araclar;
public static class YanmaDene
{
    // Yanan aracın sınır durumları: onarılınca patlamaz, oyuncu uzaklaşınca toplanmaz, onarımda mermi izi kalmaz.
    public static async Task<string> Dene()
    {
        var p = KaosPlayer.Local; p.SetMenu(false); p.Health.ResetHealth(); var r = ""; float K(float x, float z) => Kaos.Kampus.KampusKotu.Yukseklik(x, z); p.Teleport(new Vector3(262, K(262, 150) + .3f, 150), Quaternion.identity); await Awaitable.WaitForSecondsAsync(1.6f);
        void Yak(Arac a) { for (int i = 0; i < 6; i++) a.Can.TakeDamage(a.Can.Max * .2f, p.gameObject); }
        var l = AracDunya.Instance.Gercekler.Where(a => !a.Yandi && a != Arac.Surulen).OrderBy(a => (a.transform.position - p.transform.position).sqrMagnitude).Take(3).ToArray(); if (l.Length < 3) return "yeterli arac yok " + l.Length;
        var h = l[0].GetComponent<AracHasar>(); int Iz() => l[0].GetComponentsInChildren<Transform>().Count(t => t.name == "İz"); for (int i = 0; i < 8; i++) { var d = Quaternion.Euler(0, i * 45, 0) * Vector3.forward; var o = l[0].transform.position + Vector3.up * .9f - d * 5; if (Physics.Raycast(o, d, out var v, 9) && v.collider.GetComponentInParent<AracHasar>() == h) Object.FindAnyObjectByType<CombatFx>().Impact(v.point, v.normal, 8, v.collider, d); } await Awaitable.WaitForSecondsAsync(.2f);
        int iz = Iz(); Yak(l[0]); r += $"1) iz {iz}, yaniyor {l[0].Yaniyor}"; await Awaitable.WaitForSecondsAsync(1); l[0].Kur(null, l[0].transform.position, l[0].transform.rotation); r += $" > onarim: iz {Iz()}, can %{l[0].Can.Current / l[0].Can.Max * 100:F0}"; await Awaitable.WaitForSecondsAsync(5); r += $" > 5 sn sonra patladi mi: {l[0].Yandi} {(l[0].Yandi || Iz() > 0 ? "SORUN" : "tamam")}\n";
        Yak(l[1]); await Awaitable.WaitForSecondsAsync(.3f); p.Teleport(new Vector3(262, K(262, 60) + .3f, 60), Quaternion.identity); await Awaitable.WaitForSecondsAsync(2); r += $"2) 90 m uzakta yanarken: gorunur {l[1].gameObject.activeSelf}, yaniyor {l[1].Yaniyor}"; await Awaitable.WaitForSecondsAsync(3); r += $" > patladi {l[1].Yandi} {(l[1].Yandi ? "tamam" : "SORUN")}\n"; return r;
    }
}
