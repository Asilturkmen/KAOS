using System.Linq; using System.Text; using System.Threading.Tasks; using UnityEngine;
public static class SesDene
{
    public static async Task<string> Bak()
    {
        var sb = new StringBuilder(); var p = Kaos.KaosPlayer.Local; p.SetMenu(false);
        foreach (var (ad, x, z) in new[] { ("kafe onu", -20f, 0f), ("meydan parke", 540f, -191f), ("cim", 520f, -215f), ("cadde", 790f, -160f), ("stadyum", -73f, 113f), ("muhendislik", 228f, 176f) }) sb.AppendLine($"{ad}: {Kaos.Ses.SesZemini.Arazi(x, z)}");
        for (int i = 0; i < 60; i++) await Awaitable.NextFrameAsync();
        var k = Object.FindObjectsByType<AudioSource>(); sb.AppendLine($"kaynak {k.Length}, gruplu {k.Count(s => s.outputAudioMixerGroup)}, calan {k.Count(s => s.isPlaying)}");
        foreach (var g in k.GroupBy(s => s.outputAudioMixerGroup ? s.outputAudioMixerGroup.name : "-")) sb.AppendLine($"  {g.Key}: {g.Count()} [{string.Join(", ", g.Where(s => s.clip).Select(s => s.clip.name).Distinct().Take(9))}]");
        return sb.ToString();
    }
}
