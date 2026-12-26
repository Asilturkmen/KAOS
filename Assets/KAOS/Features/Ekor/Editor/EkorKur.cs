using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Kaos.BinaIci;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace Kaos.Ekor.Editor
{
    /// <summary>
    /// Models ve Data'dan (ArtSource/ekor) Ekor'u baştan kurar: KAOS > Ekor'u Kur. Prefab'ı elle düzenleme, bir sonraki kurulumda silinir.
    /// Kampüsün zemini yenilenirse bir kez daha çalıştırılmalı: merdiven boşluğu o zeminin kopyasına açılır.
    /// </summary>
    public static class EkorKur
    {
        const string K = "Assets/KAOS/Features/Ekor/", Kampus = "Assets/KAOS/Features/Kampus/";
        static readonly Vector3 Kaydir = new(303f, 0f, 120f);   // kampüs metresi -> oyun

#pragma warning disable 0649
        [Serializable] class Plan { public float[] yer, delik; public float kot; public OturV[] otur; }
        [Serializable] class OturV { public string parca; public float[] n; }
#pragma warning restore 0649

        [MenuItem("KAOS/Ekor'u Kur")] public static void Menu() => Debug.Log(Kur());

        /// <summary>Arazi kotu değişirken yalnız zemindeki merdiven ağzını yenile.</summary>
        public static void ZeminiYenile()
        {
            const string yol = K + "Resources/KaosFeatures/Ekor.prefab";
            var kok = PrefabUtility.LoadPrefabContents(yol);
            try
            {
                var so = new SerializedObject(kok.GetComponent<Ekor>());
                Vector4 a = so.FindProperty("agiz").vector4Value;
                int n = ZeminDel(so.FindProperty("delikler"), kok.transform, new[] { a.x, a.y, a.z, a.w });
                if (n == 0) throw new InvalidOperationException("Ekor merdiveni kampüs zeminiyle kesişmiyor.");
                if (so.ApplyModifiedPropertiesWithoutUndo()) PrefabUtility.SaveAsPrefabAsset(kok, yol);
                AssetDatabase.SaveAssets();
            }
            finally { PrefabUtility.UnloadPrefabContents(kok); }
        }

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            ModelAyarla("EkorIc", false);
            ModelAyarla("EkorDis", true);
            var plan = JsonUtility.FromJson<Plan>(File.ReadAllText(K + "Data/EkorIc.json"));
            var ic = Malzeme("EkorIc", "Kaos/EkorIc");
            var cam = AssetDatabase.LoadAssetAtPath<Material>("Assets/KAOS/Features/SalamisYolu/Materials/IcCam.mat");
            var klip = AssetDatabase.LoadAssetAtPath<AnimationClip>("Assets/KAOS/Core/Animations/Sitting_Idle_Loop.anim");
            var model = Model("EkorIc").ToDictionary(r => r.name, r => r.GetComponent<MeshFilter>().sharedMesh);

            var kok = new GameObject("Ekor");
            kok.transform.SetPositionAndRotation(Kaydir + new Vector3(plan.yer[0], 0f, plan.yer[1]), Quaternion.Euler(0f, -plan.yer[2], 0f));
            var e = kok.AddComponent<Ekor>();
            var so = new SerializedObject(e);

            // dış kabuk kampüs koordinatında üretilir
            var dis = Alt(kok, "Dis");
            dis.transform.SetPositionAndRotation(Kaydir, Quaternion.identity);
            var eksik = new SortedSet<string>();
            var disModel = Model("EkorDis").ToDictionary(r => r.name);
            Renderer Dis(string ad, string isim)
            {
                var r = disModel[ad];
                var g = Alt(dis, isim);
                g.AddComponent<MeshFilter>().sharedMesh = r.GetComponent<MeshFilter>().sharedMesh;
                var q = g.AddComponent<MeshRenderer>();
                q.sharedMaterials = r.sharedMaterials.Select(m => KampusMalzemesi(m, eksik)).ToArray();
                return q;
            }
            Diz(so.FindProperty("disYakin"), new[] { Dis("EKOR", "Yakin") });
            Diz(so.FindProperty("disUzak"), new[] { Dis("EKOR_L1", "Uzak") });
            dis.AddComponent<MeshCollider>().sharedMesh = disModel["EKOR_C"].GetComponent<MeshFilter>().sharedMesh;

            var grup = new Dictionary<string, List<Renderer>>();
            long ucgen = 0;
            foreach (var (parca, alan) in new[] { ("TERAS", "teras"), ("SALON", "salon"), ("MUTFAK", "mutfak"), ("TUNEL", "tunel"), ("FUAYE", "kumarhane"), ("KUMAR", "kumarhane"), ("VIP", "kumarhane") })
            {
                var g = Alt(kok, parca[0] + parca[1..].ToLowerInvariant());
                if (!grup.TryGetValue(alan, out var l)) grup[alan] = l = new List<Renderer>();
                l.Add(Ciz(g, model["IC_" + parca], ic));
                ucgen += Enumerable.Range(0, model["IC_" + parca].subMeshCount).Sum(i => (long)model["IC_" + parca].GetIndexCount(i)) / 3;
                g.AddComponent<MeshCollider>().sharedMesh = model["IC_" + parca + "_C"];
                if (model.TryGetValue("IC_" + parca + "_G", out var s)) l.Add(Ciz(Alt(g, "Cam"), s, cam));
                if (parca is "KUMAR" or "VIP") continue;   // oyun masalarının yerleri Features/Kumarhane'de
                var n = plan.otur.First(o => o.parca == parca).n;
                for (int j = 0; j + 3 < n.Length; j += 4)
                {
                    var o = Alt(g, "Otur");
                    o.transform.SetLocalPositionAndRotation(new Vector3(n[j], n[j + 2] - .46f, n[j + 1]), Quaternion.Euler(0f, 90f - n[j + 3], 0f));
                    var k = o.AddComponent<BoxCollider>();
                    k.isTrigger = true;
                    k.size = new Vector3(.5f, .5f, .5f);
                    k.center = new Vector3(0f, .55f, 0f);
                    var os = new SerializedObject(o.AddComponent<Otur>());
                    os.FindProperty("klip").objectReferenceValue = klip;
                    os.ApplyModifiedPropertiesWithoutUndo();
                }
            }
            foreach (var (alan, l) in grup) Diz(so.FindProperty(alan), l);

            // güneş yer altındaki oyuncuyu aydınlatmasın
            var ort = Alt(kok, "Golgelik");
            ort.transform.SetLocalPositionAndRotation(new Vector3(21.7f, -.7f, 40f), Quaternion.Euler(90f, 0f, 0f));
            ort.transform.localScale = new Vector3(140f, 190f, 1f);
            ort.AddComponent<MeshFilter>().sharedMesh = Resources.GetBuiltinResource<Mesh>("Quad.fbx");
            var or = ort.AddComponent<MeshRenderer>();
            or.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(Kampus + "Materials/Duvar.mat");
            or.shadowCastingMode = ShadowCastingMode.ShadowsOnly;
            or.enabled = false;
            so.FindProperty("golgelik").objectReferenceValue = or;

            so.FindProperty("agiz").vector4Value = new Vector4(plan.delik[0], plan.delik[1], plan.delik[2], plan.delik[3]);
            int delik = ZeminDel(so.FindProperty("delikler"), kok.transform, plan.delik);
            so.ApplyModifiedPropertiesWithoutUndo();
            foreach (var t in kok.GetComponentsInChildren<Transform>(true)) GameObjectUtility.SetStaticEditorFlags(t.gameObject, 0);
            Directory.CreateDirectory(K + "Resources/KaosFeatures");
            PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/Ekor.prefab");
            Object.DestroyImmediate(kok);
            AssetDatabase.SaveAssets();
            return $"Ekor kuruldu: içerisi {ucgen / 1000}k üçgen, {plan.otur.Sum(o => o.n.Length / 4)} oturak, {delik} zemin parçası delindi. Eksik malzeme: {(eksik.Count == 0 ? "yok" : string.Join(", ", eksik))}";
        }

        /// <summary>Kampüs zemininin merdiven boşluğuna denk gelen parçalarını kopyalayıp deler.</summary>
        static int ZeminDel(SerializedProperty dizi, Transform kok, float[] d)
        {
            var yeni = new List<(Mesh asil, Mesh delikli)>();
            foreach (var ad in new[] { "Zemin", "Zemin_Ek" })
                foreach (var r in AssetDatabase.LoadAssetAtPath<GameObject>(Kampus + "Models/" + ad + ".fbx").GetComponentsInChildren<MeshFilter>(true))
                {
                    var m = r.sharedMesh;
                    // kampüs zemini kökü Kaydir'dedir, modelin kendi yeri kullanılmaz (KampusKur da öyle kurar)
                    var kopya = Del(m, Matrix4x4.TRS(kok.position, kok.rotation, Vector3.one).inverse * Matrix4x4.Translate(Kaydir), d);
                    if (!kopya) continue;
                    var yol = K + "Data/" + r.name.Replace("Zemin_", "Zemin ") + ".asset";
                    kopya.name = Path.GetFileNameWithoutExtension(yol);
                    var eski = AssetDatabase.LoadAssetAtPath<Mesh>(yol);
                    if (eski) { EditorUtility.CopySerialized(kopya, eski); Object.DestroyImmediate(kopya); kopya = eski; }
                    else AssetDatabase.CreateAsset(kopya, yol);
                    yeni.Add((m, kopya));
                }
            dizi.arraySize = yeni.Count;
            for (int i = 0; i < yeni.Count; i++)
            {
                var p = dizi.GetArrayElementAtIndex(i);
                p.FindPropertyRelative("asil").objectReferenceValue = yeni[i].asil;
                p.FindPropertyRelative("delikli").objectReferenceValue = yeni[i].delikli;
                p.FindPropertyRelative("nokta").intValue = yeni[i].asil.vertexCount;
            }
            return yeni.Count;
        }

        struct Nokta
        {
            public Vector3 p, n; public Vector4 t, u0, u1; public Color c;
            public static Nokta Ara(in Nokta a, in Nokta b, float s) => new() { p = Vector3.Lerp(a.p, b.p, s), n = Vector3.Lerp(a.n, b.n, s), t = Vector4.Lerp(a.t, b.t, s), u0 = Vector4.Lerp(a.u0, b.u0, s), u1 = Vector4.Lerp(a.u1, b.u1, s), c = Color.Lerp(a.c, b.c, s) };
        }

        /// <summary>Dikdörtgene (Ekor ekseninde x0, z0, x1, z1) giren üçgenleri keser. Hiçbiri girmiyorsa null döner.</summary>
        static Mesh Del(Mesh m, Matrix4x4 yerel, float[] d)
        {
            var P = m.vertices;
            var Q = P.Select(v => { var q = yerel.MultiplyPoint3x4(v); return new Vector2(q.x, q.z); }).ToArray();
            bool Girer(int a, int b, int c) =>
                Mathf.Min(Q[a].x, Q[b].x, Q[c].x) < d[2] && Mathf.Max(Q[a].x, Q[b].x, Q[c].x) > d[0] && Mathf.Min(Q[a].y, Q[b].y, Q[c].y) < d[3] && Mathf.Max(Q[a].y, Q[b].y, Q[c].y) > d[1];

            var N = m.normals; var T = m.tangents; var C = m.colors;
            var U0 = new List<Vector4>(); var U1 = new List<Vector4>();
            m.GetUVs(0, U0); m.GetUVs(1, U1);
            Nokta Al(int i) => new() { p = P[i], n = N.Length > 0 ? N[i] : Vector3.up, t = T.Length > 0 ? T[i] : default, u0 = U0.Count > 0 ? U0[i] : default, u1 = U1.Count > 0 ? U1[i] : default, c = C.Length > 0 ? C[i] : Color.white };
            float Kenar(in Nokta v, int k) { var q = yerel.MultiplyPoint3x4(v.p); return k switch { 0 => q.x - d[0], 1 => d[2] - q.x, 2 => q.z - d[1], _ => d[3] - q.z }; }   // > 0 içeride

            var ek = new List<Nokta>();
            var alt = new List<int[]>();
            bool degisti = false;
            for (int s = 0; s < m.subMeshCount; s++)
            {
                var f = m.GetTriangles(s); var y = new List<int>(f.Length);
                for (int i = 0; i < f.Length; i += 3)
                {
                    if (!Girer(f[i], f[i + 1], f[i + 2])) { y.Add(f[i]); y.Add(f[i + 1]); y.Add(f[i + 2]); continue; }
                    var kalan = new List<Nokta> { Al(f[i]), Al(f[i + 1]), Al(f[i + 2]) };
                    var parcalar = new List<List<Nokta>>();
                    for (int k = 0; k < 4 && kalan.Count > 2; k++)
                    {
                        var ic = new List<Nokta>(); var dis = new List<Nokta>();
                        for (int j = 0; j < kalan.Count; j++)
                        {
                            var a = kalan[j]; var b = kalan[(j + 1) % kalan.Count]; float ka = Kenar(a, k), kb = Kenar(b, k);
                            (ka >= 0 ? ic : dis).Add(a);
                            if (ka >= 0 != kb >= 0) { var o = Nokta.Ara(a, b, ka / (ka - kb)); ic.Add(o); dis.Add(o); }
                        }
                        if (dis.Count > 2) parcalar.Add(dis);
                        kalan = ic;
                    }
                    if (kalan.Count < 3) { y.Add(f[i]); y.Add(f[i + 1]); y.Add(f[i + 2]); continue; }   // dikdörtgenin yalnızca kutusuna girmiş
                    degisti = true;
                    foreach (var q in parcalar)
                        for (int j = 1; j + 1 < q.Count; j++) { int b = P.Length + ek.Count; ek.Add(q[0]); ek.Add(q[j]); ek.Add(q[j + 1]); y.Add(b); y.Add(b + 1); y.Add(b + 2); }
                }
                alt.Add(y.ToArray());
            }
            if (!degisti) return null;

            var c2 = new Mesh { name = m.name + " (Ekor)", indexFormat = P.Length + ek.Count > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
            c2.vertices = P.Concat(ek.Select(v => v.p)).ToArray();
            if (N.Length > 0) c2.normals = N.Concat(ek.Select(v => v.n.normalized)).ToArray();
            if (T.Length > 0) c2.tangents = T.Concat(ek.Select(v => v.t)).ToArray();
            if (C.Length > 0) c2.colors = C.Concat(ek.Select(v => v.c)).ToArray();
            if (U0.Count > 0) c2.SetUVs(0, U0.Concat(ek.Select(v => v.u0)).ToList());
            if (U1.Count > 0) c2.SetUVs(1, U1.Concat(ek.Select(v => v.u1)).ToList());
            c2.subMeshCount = alt.Count;
            for (int s = 0; s < alt.Count; s++) c2.SetTriangles(alt[s], s);
            c2.RecalculateBounds();
            return c2;
        }

        static Material KampusMalzemesi(Material m, SortedSet<string> eksik)
        {
            var ad = m ? m.name.Split('.')[0] : "Duvar";
            var x = AssetDatabase.LoadAssetAtPath<Material>(Kampus + "Materials/" + ad + ".mat");
            if (x) return x;
            eksik.Add(ad);
            return AssetDatabase.LoadAssetAtPath<Material>(Kampus + "Materials/Duvar.mat");
        }

        static Material Malzeme(string ad, string golgelendirici)
        {
            var yol = K + "Materials/" + ad + ".mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(yol);
            if (!m) { m = new Material(Shader.Find(golgelendirici)); Directory.CreateDirectory(K + "Materials"); AssetDatabase.CreateAsset(m, yol); }
            return m;
        }

        static MeshRenderer[] Model(string ad) => AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/" + ad + ".fbx").GetComponentsInChildren<MeshRenderer>(true);

        static void ModelAyarla(string ad, bool malzemeli)
        {
            var i = (ModelImporter)AssetImporter.GetAtPath(K + "Models/" + ad + ".fbx");
            var once = EditorJsonUtility.ToJson(i);
            i.materialImportMode = malzemeli ? ModelImporterMaterialImportMode.ImportViaMaterialDescription : ModelImporterMaterialImportMode.None;
            i.animationType = ModelImporterAnimationType.None;
            i.importAnimation = false;
            i.importCameras = i.importLights = i.importBlendShapes = i.importVisibility = false;
            i.importNormals = ModelImporterNormals.Import;
            i.importTangents = malzemeli ? ModelImporterTangents.CalculateMikk : ModelImporterTangents.None;
            i.meshCompression = ModelImporterMeshCompression.Off;
            i.isReadable = false;
            i.generateSecondaryUV = false;
            i.indexFormat = ModelImporterIndexFormat.Auto;
            i.preserveHierarchy = true;
            if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
        }

        static GameObject Alt(GameObject ust, string ad)
        {
            var g = new GameObject(ad);
            g.transform.SetParent(ust.transform, false);
            return g;
        }

        static MeshRenderer Ciz(GameObject g, Mesh m, Material mal)
        {
            g.AddComponent<MeshFilter>().sharedMesh = m;
            var r = g.AddComponent<MeshRenderer>();
            r.sharedMaterial = mal;
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            r.lightProbeUsage = LightProbeUsage.Off;
            r.reflectionProbeUsage = ReflectionProbeUsage.Off;
            r.motionVectorGenerationMode = MotionVectorGenerationMode.Camera;
            return r;
        }

        static void Diz<T>(SerializedProperty p, IReadOnlyList<T> l) where T : Object
        {
            p.arraySize = l.Count;
            for (int i = 0; i < l.Count; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = l[i];
        }
    }
}
