using System.Linq; using UnityEditor; using UnityEditor.Build.Reporting; using UnityEngine;
public static class Paket
{
    public static string Yap(string yol)
    {
        if (EditorApplication.isPlaying) return "once Play'i durdur";
        var o = new BuildPlayerOptions { scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).DefaultIfEmpty("Assets/KAOS/Map/KaosMap.unity").ToArray(), locationPathName = yol, target = BuildTarget.StandaloneWindows64, options = BuildOptions.CompressWithLz4 | BuildOptions.Development };
        var r = BuildPipeline.BuildPlayer(o); return $"{r.summary.result} {r.summary.totalSize / 1048576} MB, {r.summary.totalTime.TotalSeconds:F0} sn, hata {r.summary.totalErrors}, uyari {r.summary.totalWarnings}\n" + string.Join("\n", r.steps.SelectMany(s => s.messages).Where(m => m.type == LogType.Error).Select(m => m.content).Take(8));
    }
}
