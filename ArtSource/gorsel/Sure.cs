// Kare süresinin nereye gittiği: işaretçi bazında ana iş parçacığı ms'si ve ekran kartı süresi.
using System.Collections.Generic; using System.Linq; using System.Text; using System.Threading.Tasks; using Unity.Profiling; using Unity.Profiling.LowLevel.Unsafe; using UnityEngine;
public static class Sure
{
    public static async Task<string> Olc(float x, float z, float yon, int kare)
    {
        var p = Kaos.KaosPlayer.Local; p.SetMenu(false); Kaos.GeceGunduz.Zaman.Ayarla(14); QualitySettings.vSyncCount = 0; Application.targetFrameRate = -1; p.Teleport(new Vector3(x, Kaos.Kampus.KampusKotu.Yukseklik(x, z) + .3f, z), Quaternion.Euler(0, yon, 0)); for (int i = 0; i < 240; i++) await Awaitable.NextFrameAsync();
        var h = new List<ProfilerRecorderHandle>(); ProfilerRecorderHandle.GetAvailable(h); var r = new List<(string ad, ProfilerRecorder k)>();
        foreach (var q in h) { var d = ProfilerRecorderHandle.GetDescription(q); if (d.UnitType != ProfilerMarkerDataUnit.TimeNanoseconds) continue; if (d.Category == ProfilerCategory.Scripts && (d.Name.Contains("Update()") || d.Name.Contains("Coroutine")) || d.Name is "Main Thread" or "Render Thread" or "GPU Frame Time" or "PlayerLoop" or "Physics.Processing" or "Physics.Simulate" or "RenderPipelineManager.DoRenderLoop_Internal()" or "Inl_UniversalRenderPipeline.RenderSingleCameraInternal: MenuKamerasi" or "EditorLoop" or "Gfx.WaitForPresentOnGfxThread" or "BehaviourUpdate" or "LateBehaviourUpdate" or "FixedBehaviourUpdate" or "UGUI.Rendering.RenderOverlays" or "GUI.Repaint" or "OnGUI" or "GUIUtility.EndGUI()" or "UIR.DrawChain" or "Animators.Update" or "MeshSkinning.Update" or "Shadows.RenderJob" or "ParticleSystem.Update" or "AudioManager.Update") r.Add((d.Name, ProfilerRecorder.StartNew(d.Category, d.Name, kare))); }
        float t0 = Time.realtimeSinceStartup; int f0 = Time.frameCount; for (int i = 0; i < kare; i++) await Awaitable.NextFrameAsync(); float ms = (Time.realtimeSinceStartup - t0) * 1000 / (Time.frameCount - f0);
        var sb = new StringBuilder(); sb.AppendLine($"kare {ms:F2} ms"); foreach (var (ad, k) in r.Select(q => (q.ad, k: q.k.Valid && q.k.Count > 0 ? Enumerable.Range(0, q.k.Count).Sum(i => (double)q.k.GetSample(i).Value) / q.k.Count / 1e6 : 0)).OrderByDescending(q => q.Item2).Take(45)) if (k > .03) sb.AppendLine($"  {k:F2} {ad}"); foreach (var q in r) q.k.Dispose(); return sb.ToString();
    }
}
