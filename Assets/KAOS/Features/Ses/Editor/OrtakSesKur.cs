using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using UnityEditor;
using UnityEngine;
using UnityEngine.Audio;

namespace Kaos.Ses.EditorTools
{
    /// <summary>
    /// Ortak sesi kurar (KAOS > Ortak Sesi Kur): içe aktarma ayarları, mikser, zemin haritası, ses kütüphanesi ve prefab.
    /// Yeni kayıt eklemek için dosyayı Audio/[Kategori]/ içine aynı ad düzeniyle koy ve bunu yeniden çalıştır.
    /// </summary>
    public static class OrtakSesKur
    {
        const string K = "Assets/KAOS/Features/Ses/", R = K + "Resources/KaosSes/";

        [MenuItem("KAOS/Ortak Sesi Kur")] public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            IceAktar();
            var m = Mikser();
            var k = Kutuphane(m, out var n);
            var kok = new GameObject("Ses");
            try { kok.AddComponent<SesSistemi>(); PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/Ses.prefab"); }
            finally { UnityEngine.Object.DestroyImmediate(kok); }
            AssetDatabase.SaveAssets();
            return $"Ortak ses kuruldu: {n} kayıt, mikser {(m ? "hazır" : "YOK")}, zemin haritası {(File.Exists(R + "ZeminTuru.bytes") ? "var" : "yok (KAOS > Zemin haritasını çıkar)")}.";
        }

        static void IceAktar()
        {
            if (!Directory.Exists(K + "Audio")) return;
            foreach (var g in AssetDatabase.FindAssets("t:AudioClip", new[] { K + "Audio" }))
            {
                var y = AssetDatabase.GUIDToAssetPath(g); var i = (AudioImporter)AssetImporter.GetAtPath(y); var once = EditorJsonUtility.ToJson(i);
                var uzun = y.Contains("/Ortam/") || y.Contains("/Muzik/"); var a = i.defaultSampleSettings;
                // yataklar diskten akar, kısa sesler bellekte açık durur: ikisi de çalarken işlemciyi yormaz
                a.loadType = uzun ? AudioClipLoadType.Streaming : AudioClipLoadType.DecompressOnLoad; a.compressionFormat = uzun ? AudioCompressionFormat.Vorbis : AudioCompressionFormat.ADPCM; a.quality = .62f; a.preloadAudioData = !uzun;
                i.defaultSampleSettings = a; i.loadInBackground = uzun; i.forceToMono = false;
                if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
            }
        }

        // ------------------------------------------------------------ kütüphane
        static readonly string[] YuzeyAdlari = { "cim", "toprak", "parke", "asfalt", "kort", "kum", "ahsap", "karo", "metal", "hali" }, MaddeAdlari = { "beton", "metal", "toprak", "ahsap", "cam", "et" };

        static SesKutuphanesi Kutuphane(AudioMixer m, out int n)
        {
            var hep = Directory.Exists(K + "Audio") ? AssetDatabase.FindAssets("t:AudioClip", new[] { K + "Audio" }).Select(AssetDatabase.GUIDToAssetPath).OrderBy(y => y, StringComparer.Ordinal).Select(y => (yol: y.ToLowerInvariant(), klip: AssetDatabase.LoadAssetAtPath<AudioClip>(y))).ToArray() : Array.Empty<(string, AudioClip)>();
            n = hep.Length;
            AudioClip[] Bul(string klasor, params string[] p) => hep.Where(h => h.Item1.Contains("/" + klasor + "/") && p.All(q => Path.GetFileNameWithoutExtension(h.Item1).Contains(q))).Select(h => h.Item2).ToArray();
            AudioClip Tek(string klasor, params string[] adaylar) => adaylar.Select(a => Bul(klasor, a).FirstOrDefault()).FirstOrDefault(c => c);
            var k = AssetDatabase.LoadAssetAtPath<SesKutuphanesi>(R + "Sesler.asset");
            if (!k) { k = ScriptableObject.CreateInstance<SesKutuphanesi>(); AssetDatabase.CreateAsset(k, R + "Sesler.asset"); }
            k.mikser = m;
            AudioMixerGroup G(string ad) => m ? m.FindMatchingGroups("Master/" + ad).FirstOrDefault() : null;
            k.oyuncu = G("Oyuncu"); k.silah = G("Silah"); k.arac = G("Arac"); k.dunya = G("Dunya"); k.muzik = G("Muzik"); k.ortam = G("Ortam"); k.arayuz = G("Arayuz");
            k.adimlar = YuzeyAdlari.Select(a =>
            {
                var s = new SesKutuphanesi.AdimSeti { ad = a, yuru = Bul("adim", a + "_yuru"), kos = Bul("adim", a + "_kos"), inis = Bul("adim", a + "_inis") };
                return s;
            }).ToArray();
            // kaydı olmayan yüzey en yakın akrabasını kullanır
            foreach (var (bos, dolu) in new[] { ("kort", "asfalt"), ("kum", "toprak"), ("asfalt", "parke"), ("karo", "parke"), ("hali", "karo") })
            {
                var a = k.adimlar[Array.IndexOf(YuzeyAdlari, bos)]; var b = k.adimlar[Array.IndexOf(YuzeyAdlari, dolu)];
                if (a.yuru.Length == 0) { a.yuru = b.yuru; a.kos = b.kos; a.inis = b.inis; }
            }
            k.isabetler = MaddeAdlari.Select(a => new SesKutuphanesi.IsabetSeti { ad = a, klipler = Bul("isabet", a) }).ToArray();
            k.kayma = Bul("adim", "kay");
            k.gunduz = Tek("ortam", "gunduz", "kus"); k.agaclik = Tek("ortam", "agac", "yaprak"); k.ruzgar = Tek("ortam", "acik", "ruzgar"); k.yuksek = Tek("ortam", "yuksek"); k.gece = Tek("ortam", "gece", "circir"); k.sehir = Tek("ortam", "sehir"); k.icMekan = Tek("ortam", "koridor", "ic"); k.su = Tek("ortam", "su", "cesme");
            k.kuslar = Bul("tek", "kus"); k.geceleyin = Bul("tek", "gece"); k.bocekler = Bul("tek", "bocek"); k.yapraklar = Bul("tek", "yaprak"); k.kopekler = Bul("tek", "kopek");
            k.ustune = Tek("arayuz", "ustune"); k.tik = Tek("arayuz", "tik"); k.geri = Tek("arayuz", "geri"); k.ac = Tek("arayuz", "ac"); k.bildirim = Tek("arayuz", "bildirim"); k.menuMuzigi = Tek("muzik", "menu");
            EditorUtility.SetDirty(k);
            return k;
        }

        // ------------------------------------------------------------ mikser
        // Unity mikseri koddan kuran açık bir yol vermiyor; düzenleyicinin kendi sınıfları yansımayla çağrılır. Bir kez kurulur, sonra yalnız değerler yazılır.
        static AudioMixer Mikser()
        {
            const string yol = R + "KaosMikser.mixer";
            // elle yapılan ayar kaybolmasın: yeniden kurmak için önce mikser dosyasını sil
            if (AssetDatabase.LoadAssetAtPath<AudioMixer>(yol) is { } eldeki) return eldeki;
            var A = typeof(UnityEditor.Editor).Assembly; Type T(string a) => A.GetType("UnityEditor.Audio." + a);
            const BindingFlags F = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static;
            Type tm = T("AudioMixerController"), tg = T("AudioMixerGroupController"), te = T("AudioMixerEffectController");
            object Cagir(object o, Type t, string ad, params object[] p) => t.GetMethods(F).First(x => x.Name == ad && x.GetParameters().Length == p.Length).Invoke(o, p);
            if (File.Exists(yol)) AssetDatabase.DeleteAsset(yol);
            var m = Cagir(null, tm, "CreateMixerControllerAtPath", yol);
            var ana = tm.GetProperty("masterGroup", F).GetValue(m); var sahne = tm.GetProperty("TargetSnapshot", F).GetValue(m);
            object Grup(string ad, float db) { var g = Cagir(m, tm, "CreateNewGroup", ad, false); Cagir(m, tm, "AddChildToParent", g, ana); Cagir(g, tg, "SetValueForVolume", m, sahne, db); return g; }
            object Etki(object g, string ad, params (string, float)[] d)
            {
                var e = Activator.CreateInstance(te, ad); Cagir(e, te, "PreallocateGUIDs"); Cagir(m, tm, "AddNewSubAsset", e, false);
                var n = ((Array)tg.GetProperty("effects", F).GetValue(g)).Length; Cagir(g, tg, "InsertEffect", e, n);
                foreach (var (p, v) in d) Cagir(e, te, "SetValueForParameter", m, sahne, p, v);
                return e;
            }
            var silah = Grup("Silah", 0f); Grup("Oyuncu", -1f); var arac = Grup("Arac", -2.5f); Grup("Dunya", -1f); var muzik = Grup("Muzik", -7f); var ortam = Grup("Ortam", -4f); Grup("Arayuz", -5f);
            // silah ve patlama duyulunca müzik ve ortam geri çekilir, sonra yavaşça döner
            var kisM = Etki(muzik, "Duck Volume", ("Threshold", -26f), ("Ratio", 3.2f), ("Attack Time", .012f), ("Release Time", .55f), ("Make-up Gain", 0f), ("Knee", 8f));
            var kisO = Etki(ortam, "Duck Volume", ("Threshold", -28f), ("Ratio", 4f), ("Attack Time", .008f), ("Release Time", .9f), ("Make-up Gain", 0f), ("Knee", 8f));
            var kisA = Etki(arac, "Duck Volume", ("Threshold", -18f), ("Ratio", 2f), ("Attack Time", .008f), ("Release Time", .35f), ("Make-up Gain", 0f), ("Knee", 6f));
            foreach (var h in new[] { kisM, kisO, kisA }) { var g = Etki(silah, "Send"); te.GetProperty("sendTarget", F).SetValue(g, h); Cagir(g, te, "SetValueForMixLevel", m, sahne, 0f); }
            // ana çıkış: hepsini aynı ortamda çalınmış gibi toplayan yumuşak sıkıştırma, en sonda tepe sınırlayıcı
            Etki(ana, "Compressor", ("Threshold", -14f), ("Attack", 18f), ("Release", 160f), ("Make up gain", 1.5f));
            Etki(ana, "Compressor", ("Threshold", -2.5f), ("Attack", .1f), ("Release", 50f), ("Make up gain", 0f));
            EditorUtility.SetDirty((UnityEngine.Object)m); AssetDatabase.SaveAssets(); AssetDatabase.ImportAsset(yol);
            return AssetDatabase.LoadAssetAtPath<AudioMixer>(yol);
        }

        // ------------------------------------------------------------ zemin haritası
        static readonly Dictionary<string, Yuzey> Malzeme = new()
        {
            ["Asfalt"] = Yuzey.Asfalt, ["Parke"] = Yuzey.Parke, ["ParkeKirmizi"] = Yuzey.Parke, ["ParkeSari"] = Yuzey.Parke, ["ParkeBordo"] = Yuzey.Parke, ["ParkeKoyu"] = Yuzey.Parke, ["TasDoseme"] = Yuzey.Parke, ["Bordur"] = Yuzey.Parke, ["BordurBeton"] = Yuzey.Parke,
            ["Cizgi"] = Yuzey.Asfalt, ["CizgiSari"] = Yuzey.Asfalt, ["Kum"] = Yuzey.Kum, ["SahaCim"] = Yuzey.Cim, ["SentetikCim"] = Yuzey.Cim, ["Cimen"] = Yuzey.Cim, ["Toprak"] = Yuzey.Toprak, ["KirmiziToprak"] = Yuzey.Toprak,
            ["KortYesil"] = Yuzey.Kort, ["KortToprak"] = Yuzey.Toprak, ["Pist"] = Yuzey.Kort, ["KortKirmizi"] = Yuzey.Kort, ["KortMavi"] = Yuzey.Kort, ["KortGri"] = Yuzey.Kort,
        };

        [MenuItem("KAOS/Zemin haritasını çıkar")]
        public static string ZeminHaritasi()
        {
            const int N = SesZemini.N; const float o = N / 2000f; var tur = new byte[N * N]; var kot = new float[N * N]; Array.Fill(tur, (byte)Yuzey.Toprak); Array.Fill(kot, -99f); long say = 0;
            foreach (var yol in new[] { "Assets/KAOS/Features/Kampus/Resources/KaosFeatures/Kampus.prefab", "Assets/KAOS/Features/SalamisYolu/Resources/KaosFeatures/SalamisYolu.prefab" })
            {
                var kok = AssetDatabase.LoadAssetAtPath<GameObject>(yol); if (!kok) continue;
                foreach (var r in kok.GetComponentsInChildren<MeshRenderer>(true))
                {
                    var f = r.GetComponent<MeshFilter>(); if (!f || !f.sharedMesh || r.name == "Uzak") continue; var mm = r.sharedMaterials;
                    for (var s = 0; s < mm.Length && s < f.sharedMesh.subMeshCount; s++)
                    {
                        if (!mm[s]) continue; Texture2D kontrol = null; Vector4 alan = default; Yuzey y = 0;
                        if (mm[s].shader.name == "Kaos/KampusZemin") { alan = mm[s].GetVector("_Alan"); var p = AssetDatabase.GetAssetPath(mm[s].GetTexture("_Kontrol")); kontrol = new Texture2D(2, 2, TextureFormat.RGBA32, false, true); kontrol.LoadImage(File.ReadAllBytes(p)); }
                        else if (!Malzeme.TryGetValue(mm[s].name, out y)) continue;
                        using var d = MeshUtility.AcquireReadOnlyMeshData(f.sharedMesh); using var v = new Unity.Collections.NativeArray<Vector3>(f.sharedMesh.vertexCount, Unity.Collections.Allocator.TempJob); var sm = d[0].GetSubMesh(s); using var ix = new Unity.Collections.NativeArray<int>(sm.indexCount, Unity.Collections.Allocator.TempJob); d[0].GetVertices(v); d[0].GetIndices(ix, s);
                        var px = kontrol ? kontrol.GetPixels32() : null; int kw = kontrol ? kontrol.width : 0, kh = kontrol ? kontrol.height : 0; var M = r.transform.localToWorldMatrix;
                        for (var i = 0; i < ix.Length; i += 3)
                        {
                            Vector3 a = M.MultiplyPoint3x4(v[ix[i]]), b = M.MultiplyPoint3x4(v[ix[i + 1]]), c = M.MultiplyPoint3x4(v[ix[i + 2]]); var n = Vector3.Cross(b - a, c - a); if (n.sqrMagnitude < 1e-10f || Mathf.Abs(n.normalized.y) < .6f) continue;
                            float yk = (a.y + b.y + c.y) / 3f - Kampus.KampusKotu.Yukseklik((a.x + b.x + c.x) / 3f, (a.z + b.z + c.z) / 3f); if (Mathf.Abs(yk) > 1.2f) continue;   // çatı ve teras değil
                            float ax = (a.x + 1000) * o, az = (a.z + 1000) * o, bx = (b.x + 1000) * o, bz = (b.z + 1000) * o, cx = (c.x + 1000) * o, cz = (c.z + 1000) * o, alanT = (bx - ax) * (cz - az) - (bz - az) * (cx - ax); if (Mathf.Abs(alanT) < 1e-6f) continue;
                            int x0 = Mathf.Max(0, (int)Mathf.Min(ax, bx, cx)), x1 = Mathf.Min(N - 1, (int)Mathf.Max(ax, bx, cx)), z0 = Mathf.Max(0, (int)Mathf.Min(az, bz, cz)), z1 = Mathf.Min(N - 1, (int)Mathf.Max(az, bz, cz));
                            for (var zz = z0; zz <= z1; zz++) for (var xx = x0; xx <= x1; xx++)
                            {
                                float qx = xx + .5f, qz = zz + .5f, u = ((bx - qx) * (cz - qz) - (bz - qz) * (cx - qx)) / alanT, w = ((cx - qx) * (az - qz) - (cz - qz) * (ax - qx)) / alanT; if (u < 0 || w < 0 || u + w > 1) continue;
                                var k = zz * N + xx; var h = u * a.y + w * b.y + (1 - u - w) * c.y; if (kontrol) h -= 5f; if (h < kot[k]) continue; kot[k] = h; say++;
                                if (kontrol)
                                {
                                    int ki = (int)((qx / o - 1000 - alan.x) / alan.z * kw), kj = (int)((qz / o - 1000 - alan.y) / alan.w * kh); if (ki < 0 || kj < 0 || ki >= kw || kj >= kh) { kot[k] = -99f; continue; }
                                    var q = px[kj * kw + ki]; y = q.r > Mathf.Max(q.b, q.a) && q.r > 70 || q.g > 140 ? Yuzey.Cim : Yuzey.Toprak;
                                }
                                tur[k] = (byte)y;
                            }
                        }
                        if (kontrol) UnityEngine.Object.DestroyImmediate(kontrol);
                    }
                }
            }
            var pk = new byte[N * N / 2]; for (var i = 0; i < pk.Length; i++) pk[i] = (byte)(tur[2 * i] | tur[2 * i + 1] << 4);
            using (var fs = File.Create(R + "ZeminTuru.bytes")) using (var z = new GZipStream(fs, System.IO.Compression.CompressionLevel.Optimal)) z.Write(pk, 0, pk.Length);
            var on = new Texture2D(1024, 1024, TextureFormat.RGB24, false); var renk = new Color32[] { new(70, 140, 50, 255), new(150, 110, 70, 255), new(200, 190, 175, 255), new(70, 70, 78, 255), new(180, 70, 60, 255), new(225, 205, 140, 255), default, default, default, default };
            for (var j = 0; j < 1024; j++) for (var i = 0; i < 1024; i++) on.SetPixel(i, j, renk[tur[j * 4 * N + i * 4]]); Directory.CreateDirectory("Logs/Kareler"); File.WriteAllBytes("Logs/Kareler/zeminturu.jpg", on.EncodeToJPG(90)); UnityEngine.Object.DestroyImmediate(on);
            AssetDatabase.Refresh(); return $"Zemin haritası: {say} nokta, {new FileInfo(R + "ZeminTuru.bytes").Length / 1024} KB";
        }
    }
}
