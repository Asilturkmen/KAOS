using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.Kampus.Editor
{
    /// <summary>
    /// Models, Textures ve Data klasörlerinden kampüsün malzemelerini ve prefab'ını baştan kurar (KAOS > Kampüsü Kur).
    /// Modeller ArtSource/kampus içindeki betiklerle üretilir; prefab'ı elle düzenleme, bir sonraki kurulumda silinir.
    /// </summary>
    public static class KampusKur
    {
        const string K = "Assets/KAOS/Features/Kampus/", Prefab = K + "Resources/KaosFeatures/Kampus.prefab";
        // kampüs koordinatı (-303, -120) oyunun merkezine gelir: gerçekte boş olan arsada kafe duruyor
        static readonly Vector3 Kaydir = new(303f, 0f, 120f);
        static readonly Vector4 KontrolAlani = new(-720 + 303, -860 + 120, 1360, 1680), Dunya = new(-1000, -1000, 2000, 2000);   // kampüs / dağlara kadar bütün dünya (kampus_cevre.py)

        public static void Dokular() => DokuAyarla();
        [MenuItem("KAOS/Kampüsü Kur")] public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport); var b = new StringBuilder(); DokuAyarla(); ModelAyarla(); var m = Malzemeler(); b.Append(PrefabKur(m)); AssetDatabase.SaveAssets(); b.Append(" " + Gorunum.EditorTools.GorunumKur.Kur()); return b.ToString();
        }

        // ------------------------------------------------ içe aktarma
        static void DokuAyarla()
        {
            foreach (var g in AssetDatabase.FindAssets("t:Texture2D", new[] { K + "Textures" }))
            {
                var y = AssetDatabase.GUIDToAssetPath(g); var i = (TextureImporter)AssetImporter.GetAtPath(y); var ad = Path.GetFileNameWithoutExtension(y); bool yaprak = ad is "Yaprak" or "AgacUzak", n = ad.EndsWith("_N"), veri = ad is "Zemin_Kontrol" or "Cevre_Kontrol" or "Siva" || ad.EndsWith("_NR");
                var once = EditorJsonUtility.ToJson(i); i.textureType = n ? TextureImporterType.NormalMap : TextureImporterType.Default; i.sRGBTexture = !n && !veri; i.mipmapEnabled = true; i.streamingMipmaps = false; i.maxTextureSize = 2048; i.anisoLevel = yaprak || ad == "Zemin_Kontrol" ? 1 : 6; i.wrapMode = yaprak || ad is "Zemin_Kontrol" or "Duvar" or "Pencere" or "Harita" ? TextureWrapMode.Clamp : TextureWrapMode.Repeat; i.filterMode = FilterMode.Trilinear;
                i.alphaSource = yaprak || veri || ad == "Pencere" ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None; i.alphaIsTransparency = yaprak; i.mipMapsPreserveCoverage = yaprak; i.alphaTestReferenceValue = .4f; i.textureCompression = veri ? TextureImporterCompression.CompressedHQ : TextureImporterCompression.Compressed;
                if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
            }
        }
        static void ModelAyarla()
        {
            foreach (var y in Directory.GetFiles(K + "Models", "*.fbx").Select(p => p.Replace('\\', '/')))
            {
                var i = (ModelImporter)AssetImporter.GetAtPath(y); var ad = Path.GetFileNameWithoutExtension(y); var once = EditorJsonUtility.ToJson(i);
                i.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription; i.animationType = ModelImporterAnimationType.None; i.importAnimation = false; i.importCameras = i.importLights = i.importBlendShapes = i.importVisibility = false; i.importNormals = ModelImporterNormals.Import; i.importTangents = ad is "Zemin" or "Acik" ? ModelImporterTangents.CalculateMikk : ModelImporterTangents.None; i.isReadable = ad == "Esya"; i.generateSecondaryUV = false; i.addCollider = false; i.weldVertices = true; i.meshCompression = ModelImporterMeshCompression.Off;
                if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
            }
        }

        // ------------------------------------------------ malzemeler
        static Texture2D Doku(string ad) { var j = AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/" + ad + ".jpg"); return j ? j : AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/" + ad + ".png"); }   // taranmış yüzeyler jpg (ArtSource/gorsel/dokular.py)
        static Material Yap(string ad, string golgelendirici)
        {
            var y = K + "Materials/" + ad + ".mat"; var s = Shader.Find(golgelendirici); var m = AssetDatabase.LoadAssetAtPath<Material>(y);
            if (!m) { m = new Material(s); AssetDatabase.CreateAsset(m, y); } m.shader = s; m.enableInstancing = true; return m;
        }
        static Material Lit(string ad, string doku, float doseme, float parlak, Color? renk = null, string normal = null, float metal = 0f, float normalGucu = 1f)
        {
            var m = Yap(ad, "Universal Render Pipeline/Lit"); m.SetTexture("_BaseMap", doku == null ? null : Doku(doku)); m.SetTextureScale("_BaseMap", Vector2.one * doseme); m.SetColor("_BaseColor", renk ?? Color.white); m.SetFloat("_Smoothness", parlak); m.SetFloat("_Metallic", metal);
            m.SetTexture("_BumpMap", normal == null ? null : Doku(normal)); m.SetFloat("_BumpScale", normalGucu); CoreUtils.SetKeyword(m, "_NORMALMAP", normal != null); m.SetFloat("_EnvironmentReflections", parlak > .4f ? 1 : 0); CoreUtils.SetKeyword(m, "_ENVIRONMENTREFLECTIONS_OFF", parlak <= .4f); m.SetFloat("_SpecularHighlights", parlak > .15f ? 1 : 0); CoreUtils.SetKeyword(m, "_SPECULARHIGHLIGHTS_OFF", parlak <= .15f); EditorUtility.SetDirty(m); return m;
        }
        static Color R(int r, int g, int b) => new Color32((byte)r, (byte)g, (byte)b, 255);
        static Dictionary<string, Material> Malzemeler()
        {
            var d = new Dictionary<string, Material>(); void E(Material m) => d[m.name] = m;
            foreach (var (ad, guc) in new[] { ("Duvar", 1f), ("DuvarEsya", .3f) }) { var m = Yap(ad, "Kaos/KampusDuvar"); m.SetTexture("_BaseMap", Doku("Duvar")); m.SetTextureScale("_BaseMap", Vector2.one); m.SetTexture("_Siva", Doku("Siva")); m.SetFloat("_Ayrinti", guc); m.SetFloat("_Ortam", 1.5f); EditorUtility.SetDirty(m); E(m); }
            { var m = Yap("Pencere", "Kaos/KampusCam"); m.SetTexture("_BaseMap", Doku("Pencere")); m.SetFloat("_Ic", 1); m.SetFloat("_Yansima", 1); EditorUtility.SetDirty(m); E(m); }
            E(Lit("DuvarParlak", "Duvar", 1, .72f)); E(Lit("Kiremit_Cati", "KiremitCati", .5f, .1f)); E(Lit("KoyuKiremit_Cati", "KoyuKiremitCati", .5f, .1f)); E(Lit("DuzCati", "DuzCati", .125f, .05f)); E(Lit("TasKaplama", "TasKaplama", .3f, .1f)); E(Lit("Tugla", "Tugla", .5f, .1f)); E(Lit("Trapez", "Trapez", .5f, .45f)); E(Lit("Su", "Su", .25f, .93f)); E(Lit("Harita", "Harita", 1, .3f));
            E(Lit("Asfalt", "Asfalt", .25f, .12f, null, null, 0, .5f)); E(Lit("Parke", "Parke", .5f, .14f, null, null, 0, .8f)); E(Lit("ParkeKirmizi", "ParkeNotr", .5f, .14f, R(172, 112, 98), null, 0, .8f)); E(Lit("ParkeSari", "ParkeNotr", .5f, .14f, R(208, 182, 118), null, 0, .8f)); E(Lit("ParkeBordo", "ParkeNotr", .5f, .14f, R(152, 96, 86), null, 0, .8f)); E(Lit("TasDoseme", "TasDoseme", .4166f, .2f));
            E(Lit("Kum", "Kum", .25f, 0)); E(Lit("SahaCim", "SahaCim", .1f, 0)); E(Lit("SentetikCim", "SahaNotr", .25f, 0, R(58, 128, 66))); E(Lit("KortYesil", "SahaNotr", .25f, .1f, R(70, 170, 152))); E(Lit("KortToprak", "SahaNotr", .25f, 0, R(214, 118, 72))); E(Lit("Pist", "SahaNotr", .25f, .05f, R(196, 88, 74))); E(Lit("KortKirmizi", "SahaNotr", .25f, .1f, R(196, 98, 86))); E(Lit("KortMavi", "SahaNotr", .25f, .1f, R(74, 128, 188))); E(Lit("KortGri", "SahaNotr", .25f, .1f, R(158, 162, 166)));
            E(Lit("Cizgi", null, 1, .1f, R(240, 240, 234))); E(Lit("CizgiSari", null, 1, .1f, R(238, 190, 48))); E(Lit("Bordur", "Bordur", 1, .15f)); E(Lit("BordurBeton", "BordurBeton", 1, .08f));
            foreach (var (ad, kontrol, alan) in new[] { ("Zemin", "Zemin_Kontrol", KontrolAlani), ("ZeminDis", "Cevre_Kontrol", Dunya) }) { var z = Yap(ad, "Kaos/KampusZemin"); z.SetTexture("_Kontrol", Doku(kontrol)); z.SetVector("_Alan", alan); foreach (var (p, t) in new[] { ("_A", "Cim"), ("_B", "KuruOt"), ("_C", "KirmiziToprak"), ("_D", "AcikToprak") }) z.SetTexture(p, Doku(t)); z.SetFloat("_Olcek", .25f); EditorUtility.SetDirty(z); E(z); }
            foreach (var (ad, doku, ruzgar, isik, cesit, yuz) in new[] { ("Yaprak", "Yaprak", 1f, .6f, .6f, 0), ("Kabuk", "Kabuk", 1f, 0f, .3f, 2), ("PalmiyeGovde", "PalmiyeGovde", 1f, 0f, .3f, 2), ("AgacUzak", "AgacUzak", 0f, .3f, .6f, 0) })
            { var m = Yap(ad, "Kaos/KampusYaprak"); m.SetTexture("_BaseMap", Doku(doku)); m.SetFloat("_Ruzgar", ruzgar); m.SetFloat("_Isik", isik); m.SetFloat("_Cesit", cesit); m.SetFloat("_Yan", yuz == 0 ? 1 : 0); m.SetFloat("_Cull", yuz); m.SetFloat("_Cutoff", yuz == 2 ? 0 : .4f); EditorUtility.SetDirty(m); E(m); }
            return d;
        }

        // ------------------------------------------------ prefab
        static string PrefabKur(Dictionary<string, Material> mal)
        {
            var kok = new GameObject("Kampus"); kok.transform.position = Kaydir; var eksik = new SortedSet<string>(); int bina = 0; long yakin = 0, uzak = 0;
            Material[] Mal(MeshRenderer r) => r.sharedMaterials.Select(m => { var ad = m ? m.name.Split('.')[0] : "Duvar"; if (mal.TryGetValue(ad, out var x)) return x; eksik.Add(ad); return mal["Duvar"]; }).ToArray();
            Transform Alt(string ad) { var t = new GameObject(ad).transform; t.SetParent(kok.transform, false); return t; }
            var zem = Alt("Zemin");
            foreach (var r in Model("Zemin").Concat(Model("Zemin_Ek")).Concat(Model("Zemin_Cevre")))
            {
                var mf = r.GetComponent<MeshFilter>(); var ad = r.name.Replace("Zemin_", ""); var g = new GameObject(ad); g.transform.SetParent(zem, false);
                if (ad == "CARPISMA") { g.AddComponent<MeshCollider>().sharedMesh = mf.sharedMesh; continue; }
                g.AddComponent<MeshFilter>().sharedMesh = mf.sharedMesh; var q = g.AddComponent<MeshRenderer>(); q.sharedMaterials = Mal(r); q.shadowCastingMode = ShadowCastingMode.Off;
                // bordür ve yol çizgisi 280 m'den sonra bir pikselden ince, çizilmez
                if (ad.StartsWith("Bordur") || ad.StartsWith("Cizgi")) { var l = g.AddComponent<LODGroup>(); var bs = mf.sharedMesh.bounds.size; float boy = Mathf.Max(bs.x, bs.z); l.SetLODs(new[] { new LOD(Mathf.Clamp(boy / (1.535f * (280f + bs.magnitude * .5f)) * 2f, .0005f, .98f), new Renderer[] { q }) }); l.RecalculateBounds(); }
            }
            foreach (var y in Directory.GetFiles(K + "Models", "*.fbx").Select(Path.GetFileNameWithoutExtension).Where(a => a is not ("Zemin" or "Zemin_Ek" or "Zemin_Cevre" or "Esya" or "Agaclar")).OrderBy(a => a))
            {
                BolgeEkle(y, Alt(y.Replace("Bina_", "")), Mal, ref bina, ref yakin, ref uzak);
            }
            CizerKur(Alt("Bitki ve Esya").gameObject, mal, Mal);
            foreach (var t in kok.GetComponentsInChildren<Transform>(true)) GameObjectUtility.SetStaticEditorFlags(t.gameObject, 0);
            Directory.CreateDirectory(K + "Resources/KaosFeatures"); PrefabUtility.SaveAsPrefabAsset(kok, Prefab); Object.DestroyImmediate(kok);
            return $"Kampüs kuruldu: {bina} yapı, yakın {yakin / 1000}k, uzak {uzak / 1000}k üçgen. Eksik malzeme: {(eksik.Count == 0 ? "yok" : string.Join(", ", eksik))}";
        }
        // Köprü ve merdivenler iki farklı kotu birleştirir. Bina gibi tek
        // yüksekliğe ötelenmemeleri için aynı LOD yordamıyla ayrı kökte üret.
        [MenuItem("KAOS/Dış geçitleri kur")]
        public static void GecitKur()
        {
            const string ad = "Yaya/Gecitler";
            var mal = AssetDatabase.FindAssets("t:Material", new[] { K + "Materials" })
                .Select(g => AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(g)))
                .ToDictionary(m => m.name);
            Material[] Mal(MeshRenderer r) => r.sharedMaterials.Select(m => mal[m.name.Split('.')[0]]).ToArray();
            var kok = new GameObject("YayaGecitleri");
            try
            {
                kok.transform.position = Kaydir;
                int adet = 0;
                long yakin = 0, uzak = 0;
                BolgeEkle(ad, kok.transform, Mal, ref adet, ref yakin, ref uzak);
                if (adet == 0 || kok.GetComponentsInChildren<MeshCollider>().Length != adet)
                    throw new System.InvalidOperationException("Dış geçit modelinde çarpışma eksik.");
                PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/YayaGecitleri.prefab");
                Debug.Log($"Dış geçitler kuruldu. {adet} grup, {yakin} yakın ve {uzak} uzak üçgen.");
            }
            finally { Object.DestroyImmediate(kok); }
        }

        static void BolgeEkle(string y, Transform bol, System.Func<MeshRenderer, Material[]> Mal,
            ref int bina, ref long yakin, ref long uzak)
        {
            var hep = Model(y).ToDictionary(r => r.name);
            foreach (var (ad, r) in hep)
            {
                if (ad.EndsWith("_L1") || ad.EndsWith("_C")) continue; bina++; var g = new GameObject(ad); g.transform.SetParent(bol, false); var me = r.GetComponent<MeshFilter>().sharedMesh;
                MeshRenderer Ekle(string isim, MeshRenderer kay, bool golge) { var o = new GameObject(isim); o.transform.SetParent(g.transform, false); o.AddComponent<MeshFilter>().sharedMesh = kay.GetComponent<MeshFilter>().sharedMesh; var q = o.AddComponent<MeshRenderer>(); q.sharedMaterials = Mal(kay); q.shadowCastingMode = golge ? ShadowCastingMode.On : ShadowCastingMode.Off; return q; }
                var a = Ekle("Yakin", r, true); yakin += me.triangles.LongLength / 3; hep.TryGetValue(ad + "_L1", out var u); var b = u ? Ekle("Uzak", u, true) : null; if (u) uzak += u.GetComponent<MeshFilter>().sharedMesh.triangles.LongLength / 3;
                // eşikler: 75 derece görüş ve lodBias 2 için istenen uzaklıktan hesaplanır
                var l = g.AddComponent<LODGroup>(); float boy = Mathf.Max(me.bounds.size.x, me.bounds.size.y, me.bounds.size.z); float Esik(float uz) => Mathf.Clamp(boy / (1.535f * uz) * 2f, .0005f, .98f); float d0 = Mathf.Clamp(boy * 1.7f, 26f, 120f), d1 = boy < 6f ? 150f : boy < 25f ? 900f : 4000f;
                l.SetLODs(b ? new[] { new LOD(Mathf.Max(Esik(d0), Esik(d1) * 1.5f), new Renderer[] { a }), new LOD(Esik(d1), new Renderer[] { b }) } : new[] { new LOD(Esik(d1), new Renderer[] { a }) }); l.RecalculateBounds();
                if (hep.TryGetValue(ad + "_C", out var k)) g.AddComponent<MeshCollider>().sharedMesh = k.GetComponent<MeshFilter>().sharedMesh;
            }
        }

        static MeshRenderer[] Model(string ad) => AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/" + ad + ".fbx").GetComponentsInChildren<MeshRenderer>(true);

        // tür: (yakın, orta, uzak görüş uzaklığı), gölge uzaklığı 0 ise gölge düşürmez
        static (float, float, float, float) Uzaklik(string ad) => ad.Split('_')[0] switch
        {
            "biber" or "cam" or "ficus" or "palmiye" or "hurma" or "servi" or "zeytin" or "okaliptus" or "kazuarina" or "topficus" or "dut" => (32, 85, 1500, 54), "cali" or "begonvil" or "topiari" => (20, 48, 170, 40), "cit" => (16, 90, 0, 40), "ot" or "cicek" or "cayir" => (12, 34, 0, 0),
            "bayrak" => (45, 420, 0, 54), "projektor" => (45, 700, 0, 54), "lamba" => (22, 230, 0, 54), "direk" => (20, 130, 0, 45), "bank" or "bankmavi" or "cop" or "piknik" => (14, 75, 0, 40), "durak" => (22, 220, 0, 54), "bisiklet" => (18, 110, 0, 45), "konteyner" => (20, 120, 0, 45),
            "otobus0" or "otobus1" => (34, 280, 0, 54), "parmaklik3" => (16, 130, 0, 40), "cit3" => (18, 170, 0, 40), "kale" or "kalekucuk" or "pota" or "tenis" or "voleybol" => (22, 130, 0, 45), _ => (26, 190, 0, 54)
        };
        static Vector3 Govde(string ad) => ad.Split('_')[0] switch { "biber" => new(.34f, 2.4f, 0), "cam" => new(.26f, 5f, 0), "ficus" => new(.22f, 2.6f, 0), "zeytin" => new(.17f, 1.4f, 0), "servi" => new(.55f, 5f, 0), "palmiye" => new(.31f, 5f, 0), "hurma" => new(.4f, 4f, 0), "topiari" => new(.1f, 1.4f, 0), "okaliptus" => new(.4f, 6f, 0), "kazuarina" => new(.24f, 5f, 0), "topficus" => new(.12f, 2f, 0), "dut" => new(.2f, 2f, 0), _ => default };
        static void CizerKur(GameObject g, Dictionary<string, Material> mal, System.Func<MeshRenderer, Material[]> Mal)
        {
            var model = Model("Agaclar").Concat(Model("Esya")).ToDictionary(r => r.name); var c = g.AddComponent<KampusCizer>(); var so = new SerializedObject(c); var ad = File.ReadAllLines(K + "Data/Yerlesim_turler.txt").Where(a => a.Length > 0).ToArray(); so.FindProperty("yerlesim").objectReferenceValue = AssetDatabase.LoadAssetAtPath<TextAsset>(K + "Data/Yerlesim.bytes"); var p = so.FindProperty("turler"); p.arraySize = ad.Length;
            for (int i = 0; i < ad.Length; i++)
            {
                var t = p.GetArrayElementAtIndex(i); t.FindPropertyRelative("ad").stringValue = ad[i]; bool agac = model.ContainsKey(ad[i] + "_L0"); var (y0, y1, y2, go) = Uzaklik(ad[i]); var L = new List<(MeshRenderer, float)> { (model[agac ? ad[i] + "_L0" : ad[i]], y0) }; if (model.TryGetValue(ad[i] + "_L1", out var o)) L.Add((o, y1)); if (y2 > 0 && model.TryGetValue(ad[i] + "_L2", out var u)) L.Add((u, y2));
                Material[] M(MeshRenderer r) => Mal(r).Select(m => m.name != "Duvar" ? m : mal[ad[i].StartsWith("araba") || ad[i].StartsWith("otobus") ? "DuvarParlak" : "DuvarEsya"]).ToArray();
                void Yaz(SerializedProperty q, MeshRenderer r, float uz) { q.FindPropertyRelative("mesh").objectReferenceValue = r.GetComponent<MeshFilter>().sharedMesh; q.FindPropertyRelative("uzaklik").floatValue = uz; var mm = M(r); var z = q.FindPropertyRelative("malzeme"); z.arraySize = mm.Length; for (int k = 0; k < mm.Length; k++) z.GetArrayElementAtIndex(k).objectReferenceValue = mm[k]; }
                var dz = t.FindPropertyRelative("duzey"); dz.arraySize = L.Count; for (int k = 0; k < L.Count; k++) Yaz(dz.GetArrayElementAtIndex(k), L[k].Item1, L[k].Item2);
                Yaz(t.FindPropertyRelative("golge"), L[Mathf.Min(1, L.Count - 1)].Item1, go); t.FindPropertyRelative("carpisma").objectReferenceValue = model.TryGetValue(ad[i] + "_C", out var cc) ? cc.GetComponent<MeshFilter>().sharedMesh : null; t.FindPropertyRelative("govde").vector3Value = Govde(ad[i]);
            }
            so.ApplyModifiedPropertiesWithoutUndo();
            foreach (var (harita, alan) in new[] { ("Ot", KontrolAlani), ("OtCevre", Dunya) })
            {
                var ot = new SerializedObject(g.AddComponent<CimCizer>()); ot.FindProperty("harita").objectReferenceValue = AssetDatabase.LoadAssetAtPath<TextAsset>(K + "Data/" + harita + ".bytes");
                ot.FindProperty("malzeme").objectReferenceValue = mal["Yaprak"]; ot.FindProperty("zemin").objectReferenceValue = mal[harita == "Ot" ? "Zemin" : "ZeminDis"]; ot.FindProperty("alan").vector4Value = alan; ot.ApplyModifiedPropertiesWithoutUndo();
            }
        }
    }
}
