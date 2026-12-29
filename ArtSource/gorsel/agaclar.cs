using System.Collections.Generic; using System.Globalization; using System.IO; using System.Text; using UnityEngine;
public static class Agaclar
{
    public static string Dok(string cikti)
    {
        var sb = new StringBuilder(); int n = 0; var tf = typeof(Kaos.Kampus.KampusCizer).GetField("turler", System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance); var l = new List<Matrix4x4>();
        foreach (var k in Object.FindObjectsByType<Kaos.Kampus.KampusCizer>())
            foreach (var t in (Kaos.Kampus.KampusCizer.Tur[])tf.GetValue(k))
            {
                l.Clear(); if (!k.Yerler(t.ad, l, out var b)) continue; float r = Mathf.Max(b.extents.x, b.extents.z);
                foreach (var m in l) { float s = m.lossyScale.y; sb.Append(t.ad).Append(';').Append(m.m03.ToString("F1", CultureInfo.InvariantCulture)).Append(';').Append(m.m23.ToString("F1", CultureInfo.InvariantCulture)).Append(';').Append((r * s).ToString("F2", CultureInfo.InvariantCulture)).Append(';').Append((b.max.y * s).ToString("F2", CultureInfo.InvariantCulture)).Append('\n'); n++; }
            }
        File.WriteAllText(cikti, sb.ToString()); return n + " bitki ve esya";
    }
}
