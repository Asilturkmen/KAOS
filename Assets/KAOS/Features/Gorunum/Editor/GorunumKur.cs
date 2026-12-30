using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

namespace Kaos.Gorunum.EditorTools
{
    /// <summary>
    /// Ortak görünümü kurar: çizim ayarları, uzaklık havası, renk düzeni ve dış dünya malzemeleri. Koddan kurulur, hep aynı çıkar.
    /// Kampüs ya da Salamis malzemeleri yeniden kurulunca bunu da çalıştır (KAOS > Görünümü Kur).
    /// </summary>
    public static class GorunumKur
    {
        const string K = "Assets/KAOS/Features/Gorunum/", A = "Assets/Settings/", Profil = "Assets/KAOS/Map/Gorunum.asset";

        [MenuItem("KAOS/Görünümü Kur")] public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            Kampus.Editor.KampusKur.Dokular();
            Dokular();
            Bulut3B();
            // oyun çalışırken yüklenenler Resources altında durur, yoksa paketlenen oyunda gölgelendiricileri olmaz
            foreach (var (ad, g) in new[] { ("Iz", "Kaos/Iz"), ("Cimen", "Kaos/Cimen"), ("Kivilcim", "Kaos/Kivilcim") }) { var m = Malzeme(ad, g, K + "Resources/KaosGorunum/"); if (m) m.enableInstancing = ad != "Kivilcim"; }
            var hava = Malzeme("Hava", "Hidden/Kaos/Hava");
            if (!hava) return "Görünüm kurulamadı: Hava gölgelendiricisi derlenmedi.";
            Cizim("PC_RPAsset", 4, 4, 130f, 4096, 3);
            Cizim("Mobile_RPAsset", 1, 2, 45f, 1024, 0);
            foreach (var r in new[] { "PC_Renderer", "Mobile_Renderer" }) HavaEkle(r, hava);
            Kapanma();
            Renkler();
            Daglar();
            var n = Yuzeyler();
            AssetDatabase.SaveAssets();
            return $"Görünüm kuruldu, {n} yüzey malzemesi.";
        }

        static void Dokular()
        {
            foreach (var ad in new[] { "Bulut", "Gurultu", "Dunya" })
            {
                if (AssetImporter.GetAtPath(K + "Resources/KaosGorunum/" + ad + ".png") is not TextureImporter i) continue;
                var once = EditorJsonUtility.ToJson(i);
                i.sRGBTexture = false; i.mipmapEnabled = true; i.wrapMode = ad == "Dunya" ? TextureWrapMode.Clamp : TextureWrapMode.Repeat; i.filterMode = FilterMode.Trilinear;
                i.alphaSource = TextureImporterAlphaSource.FromInput; i.alphaIsTransparency = false; i.anisoLevel = ad == "Gurultu" ? 4 : 1; i.maxTextureSize = 4096; i.textureCompression = TextureImporterCompression.CompressedHQ;
                if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
            }
        }

        static void Bulut3B()
        {
            if (AssetImporter.GetAtPath(K + "Resources/KaosGorunum/Bulut3B.png") is not TextureImporter i || i.textureShape == TextureImporterShape.Texture3D) return;
            var a = new TextureImporterSettings(); i.ReadTextureSettings(a); a.textureShape = TextureImporterShape.Texture3D; a.flipbookColumns = 8; a.flipbookRows = 8; a.sRGBTexture = false; a.mipmapEnabled = true; a.wrapMode = TextureWrapMode.Repeat; a.filterMode = FilterMode.Trilinear;
            i.SetTextureSettings(a); i.maxTextureSize = 512; i.textureCompression = TextureImporterCompression.Uncompressed; i.SaveAndReimport();
        }

        static Material Malzeme(string ad, string golgelendirici, string klasor = K + "Materials/")
        {
            var s = Shader.Find(golgelendirici); if (!s) return null;
            System.IO.Directory.CreateDirectory(klasor);
            var m = AssetDatabase.LoadAssetAtPath<Material>(klasor + ad + ".mat");
            if (!m) AssetDatabase.CreateAsset(m = new Material(s), klasor + ad + ".mat");
            m.shader = s; return m;
        }

        static void Cizim(string ad, int ornek, int kaskad, float golge, int cozunurluk, int yumusak)
        {
            var so = new SerializedObject(AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(A + ad + ".asset"));
            so.FindProperty("m_RequireDepthTexture").boolValue = true;
            so.FindProperty("m_RequireOpaqueTexture").boolValue = false;   // hiçbir gölgelendirici okumuyor, kopyası boşa gidiyordu
            so.FindProperty("m_MSAA").intValue = ornek;   // yaprak ve ot kenarları AlphaToMask ile bundan yumuşar
            so.FindProperty("m_ShadowDistance").floatValue = golge;
            so.FindProperty("m_ShadowCascadeCount").intValue = kaskad;
            so.FindProperty("m_Cascade4Split").vector3Value = new Vector3(.07f, .20f, .47f);
            so.FindProperty("m_Cascade2Split").floatValue = .28f;
            so.FindProperty("m_CascadeBorder").floatValue = .18f;
            so.FindProperty("m_MainLightShadowmapResolution").intValue = cozunurluk;
            if (yumusak > 0) so.FindProperty("m_SoftShadowQuality").intValue = yumusak;
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        static void HavaEkle(string ad, Material hava)
        {
            var r = AssetDatabase.LoadAssetAtPath<ScriptableRendererData>(A + ad + ".asset");
            var f = r.rendererFeatures.FirstOrDefault(q => q && q.name == "Hava") as FullScreenPassRendererFeature;
            if (!f)
            {
                f = ScriptableObject.CreateInstance<FullScreenPassRendererFeature>(); f.name = "Hava";
                AssetDatabase.AddObjectToAsset(f, r); AssetDatabase.TryGetGUIDAndLocalFileIdentifier(f, out _, out long no);
                var so = new SerializedObject(r); var l = so.FindProperty("m_RendererFeatures"); l.arraySize++; l.GetArrayElementAtIndex(l.arraySize - 1).objectReferenceValue = f;
                var h = so.FindProperty("m_RendererFeatureMap"); h.arraySize++; h.GetArrayElementAtIndex(h.arraySize - 1).longValue = no; so.ApplyModifiedPropertiesWithoutUndo();
            }
            f.injectionPoint = FullScreenPassRendererFeature.InjectionPoint.BeforeRenderingTransparents; f.fetchColorBuffer = false; f.requirements = ScriptableRenderPassInput.Depth; f.passMaterial = hava; f.passIndex = 0;
            EditorUtility.SetDirty(f); EditorUtility.SetDirty(r);
        }

        /// <summary>Köşelerin koyulaşması. Asıl değerleri DefaultVolumeProfile tutar, burada sahnenin profili üstüne yazar.</summary>
        static void Kapanma()
        {
            var p = AssetDatabase.LoadAssetAtPath<VolumeProfile>(Profil);
            var tur = TypeCache.GetTypesDerivedFrom<VolumeComponent>().FirstOrDefault(t => t.Name.Contains("AmbientOcclusion") && !t.IsAbstract);
            if (tur == null) return;
            var c = Bilesen(p, tur);
            void Ver(string alan, float deger) { if (tur.GetField(alan)?.GetValue(c) is VolumeParameter<float> v) v.Override(deger); }
            foreach (var a in new[] { "intensity", "Intensity" }) Ver(a, 1.5f);
            foreach (var a in new[] { "radius", "Radius" }) Ver(a, .55f);
            foreach (var a in new[] { "directLightingStrength", "DirectLightingStrength" }) Ver(a, .25f);
            EditorUtility.SetDirty(p);
        }

        static VolumeComponent Bilesen(VolumeProfile p, System.Type t)
        {
            var c = p.components.FirstOrDefault(q => q && q.GetType() == t); if (c) return c;
            c = p.Add(t, false); c.name = t.Name; AssetDatabase.AddObjectToAsset(c, p); return c;
        }
        static T Bilesen<T>(VolumeProfile p) where T : VolumeComponent => (T)Bilesen(p, typeof(T));

        /// <summary>Kıbrıs güneşi: sıcak parlaklar, mavi gölgeler. AgX beyaz duvarı ve göğü patlatmaz, doygunluğu sonradan geri verilir.</summary>
        static void Renkler()
        {
            var p = AssetDatabase.LoadAssetAtPath<VolumeProfile>(Profil);
            var t = Bilesen<Tonemapping>(p); t.mode.Override(TonemappingMode.AgX); t.agxContrast.Override(1.24f);
            var c = Bilesen<ColorAdjustments>(p); c.postExposure.Override(.16f); c.contrast.Override(9f); c.saturation.Override(16f); c.colorFilter.Override(Color.white); c.hueShift.Override(0);
            var s = Bilesen<SplitToning>(p); s.shadows.Override(new Color(.44f, .49f, .57f)); s.highlights.Override(new Color(.56f, .51f, .45f)); s.balance.Override(-8f);
            var b = Bilesen<Bloom>(p); b.threshold.Override(1.35f); b.intensity.Override(.17f); b.scatter.Override(.60f); b.clamp.Override(12f); b.highQualityFiltering.Override(true);
            var v = Bilesen<Vignette>(p); v.intensity.Override(.20f); v.smoothness.Override(.45f);
            EditorUtility.SetDirty(p);
        }

        /// <summary>Dağ dokuları ve malzemesi. Model ve dokular ArtSource/kaos_daglar.py ile üretilir.</summary>
        static void Daglar()
        {
            const string M = "Assets/KAOS/Map/";
            foreach (var (ad, normal, renk, halka) in new[] { ("Daglar", false, true, true), ("DagMaske", false, false, true), ("DagNormal", true, false, true), ("DagKaya", false, true, false), ("DagKayaNormal", true, false, false), ("DagDetay", false, false, false) })
            {
                if (AssetImporter.GetAtPath(M + ad + ".png") is not TextureImporter i) continue;
                var once = EditorJsonUtility.ToJson(i);
                i.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default; i.sRGBTexture = renk; i.mipmapEnabled = true; i.maxTextureSize = 4096; i.anisoLevel = halka ? 8 : 4; i.filterMode = FilterMode.Trilinear;
                i.wrapModeU = TextureWrapMode.Repeat; i.wrapModeV = halka ? TextureWrapMode.Clamp : TextureWrapMode.Repeat; i.alphaSource = ad == "DagMaske" ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None; i.textureCompression = TextureImporterCompression.CompressedHQ;
                if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
            }
            var m = AssetDatabase.LoadAssetAtPath<Material>(M + "Daglar.mat"); var s = Shader.Find("Kaos/Dag"); if (!m || !s) return;
            Texture2D D(string ad) => AssetDatabase.LoadAssetAtPath<Texture2D>(M + ad + ".png");
            m.shader = s; m.shaderKeywords = System.Array.Empty<string>();
            m.SetTexture("_BaseMap", D("Daglar")); m.SetTexture("_Maske", D("DagMaske")); m.SetTexture("_BumpMap", D("DagNormal")); m.SetTexture("_Kaya", D("DagKaya")); m.SetTexture("_KayaN", D("DagKayaNormal")); m.SetTexture("_Detay", D("DagDetay")); m.SetTexture("_Ot", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/KAOS/Features/Kampus/Textures/Cim.jpg")); m.SetTexture("_Toprak", AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/KAOS/Features/Kampus/Textures/AcikToprak.jpg"));
            m.SetFloat("_KayaBoy", 24); m.SetFloat("_DetayBoy", 9); m.SetFloat("_Guc", 1); EditorUtility.SetDirty(m);
        }

        /// <summary>Zemin kattaki aydınlık dükkân camlarının yerleri: x;z;nx;nz. Pencere köşe renginin alfası 0,5 ise camekândır (KampusCam).</summary>
        [MenuItem("KAOS/Vitrin yerlerini çıkar")]
        public static string Vitrinler()
        {
            var l = new List<(Vector2 p, Vector2 n)>();
            foreach (var yol in new[] { "Assets/KAOS/Features/Kampus/Resources/KaosFeatures/Kampus.prefab", "Assets/KAOS/Features/SalamisYolu/Resources/KaosFeatures/SalamisYolu.prefab" })
            {
                var g = AssetDatabase.LoadAssetAtPath<GameObject>(yol); if (!g) { Debug.LogWarning("Yok: " + yol); continue; }
                foreach (var r in g.GetComponentsInChildren<MeshRenderer>(true))
                {
                    if (r.name != "Yakin") continue; var me = r.GetComponent<MeshFilter>().sharedMesh; var mm = r.sharedMaterials;
                    for (var s = 0; s < mm.Length && s < me.subMeshCount; s++)
                    {
                        if (!mm[s] || mm[s].name != "Pencere") continue;
                        using var d = MeshUtility.AcquireReadOnlyMeshData(me); var v = new Unity.Collections.NativeArray<Vector3>(me.vertexCount, Unity.Collections.Allocator.Temp); var n = new Unity.Collections.NativeArray<Vector3>(me.vertexCount, Unity.Collections.Allocator.Temp); var c = new Unity.Collections.NativeArray<Color32>(me.vertexCount, Unity.Collections.Allocator.Temp); var sm = d[0].GetSubMesh(s); var f = new Unity.Collections.NativeArray<int>(sm.indexCount, Unity.Collections.Allocator.Temp);
                        d[0].GetVertices(v); d[0].GetNormals(n); d[0].GetColors(c); d[0].GetIndices(f, s);
                        for (var i = 0; i < f.Length; i += 3)
                        {
                            if (Mathf.Abs(c[f[i]].a - 127) > 20) continue; var o = (v[f[i]] + v[f[i + 1]] + v[f[i + 2]]) / 3f; if (o.y > 2.6f) continue;
                            var w = r.transform.TransformPoint(o); var y = r.transform.TransformDirection(n[f[i]]); var q = new Vector2(w.x, w.z); var yn = new Vector2(y.x, y.z).normalized;
                            if (!l.Any(k => (k.p - q).sqrMagnitude < 4.4f * 4.4f && Vector2.Dot(k.n, yn) > .8f)) l.Add((q, yn));
                        }
                    }
                }
            }
            var ic = System.Globalization.CultureInfo.InvariantCulture;
            System.IO.File.WriteAllText(K + "Resources/KaosGorunum/Vitrinler.txt", string.Join("\n", l.Select(k => string.Format(ic, "{0:F1};{1:F1};{2:F2};{3:F2}", k.p.x, k.p.y, k.n.x, k.n.y))) + "\n");
            AssetDatabase.Refresh(); return l.Count + " vitrin";
        }

        // Dış dünyanın yüzeyleri. ad: tür (Yuzey.shader), eskime, parlaklık (negatifse dokunma)
        static readonly Dictionary<string, (int tur, float eskime, float parlak)> Tablo = new()
        {
            ["Asfalt"] = (1, 1f, .16f), ["Parke"] = (2, 1f, .20f), ["ParkeKirmizi"] = (2, 1f, .20f), ["ParkeSari"] = (2, 1f, .20f), ["ParkeBordo"] = (2, 1f, .20f), ["ParkeKoyu"] = (2, 1f, .22f), ["TasDoseme"] = (2, 1f, .26f),
            ["Kiremit_Cati"] = (3, 1f, .16f), ["KoyuKiremit_Cati"] = (3, 1f, .18f), ["DuzCati"] = (3, 1.1f, .10f), ["Trapez"] = (3, .7f, .48f), ["TasKaplama"] = (0, 1f, .14f), ["Tugla"] = (0, 1f, .12f),
            ["Kum"] = (0, 1f, .06f), ["SahaCim"] = (4, 1f, .08f), ["SentetikCim"] = (4, .8f, .10f), ["KortYesil"] = (4, .8f, .18f), ["KortToprak"] = (4, 1f, .06f), ["Pist"] = (4, .9f, .14f), ["KortKirmizi"] = (4, .8f, .18f), ["KortMavi"] = (4, .8f, .18f), ["KortGri"] = (4, 1f, .18f),
            ["Cizgi"] = (5, 1f, .22f), ["CizgiSari"] = (5, 1f, .22f), ["Bordur"] = (5, .9f, .18f), ["BordurBeton"] = (0, 1.1f, .12f), ["Toprak"] = (0, 1f, .06f), ["KirmiziToprak"] = (0, 1f, .06f), ["Cimen"] = (4, 1f, .06f),
        };

        /// <summary>Bayraklar eşyayla aynı malzemedeydi; dalgalanması için kendi kopyasını alır, iki kampüs çizicisinde de.</summary>
        static void Bayraklar()
        {
            const string M = "Assets/KAOS/Features/Kampus/Materials/"; var asil = AssetDatabase.LoadAssetAtPath<Material>(M + "DuvarEsya.mat"); var b = AssetDatabase.LoadAssetAtPath<Material>(M + "Bayrak.mat");
            if (!b) AssetDatabase.CreateAsset(b = new Material(asil), M + "Bayrak.mat"); b.shader = asil.shader; b.CopyPropertiesFromMaterial(asil); b.SetFloat("_Bayrak", 1); b.enableInstancing = true; EditorUtility.SetDirty(b);
            foreach (var yol in new[] { "Kampus/Resources/KaosFeatures/Kampus", "SalamisYolu/Resources/KaosFeatures/SalamisYolu" })
            {
                var g = PrefabUtility.LoadPrefabContents("Assets/KAOS/Features/" + yol + ".prefab"); var degisti = false;
                foreach (var c in g.GetComponentsInChildren<Kampus.KampusCizer>(true))
                {
                    var so = new SerializedObject(c); var l = so.FindProperty("turler");
                    for (var i = 0; i < l.arraySize; i++)
                    {
                        var t = l.GetArrayElementAtIndex(i); if (!t.FindPropertyRelative("ad").stringValue.StartsWith("bayrak")) continue;
                        void Ver(SerializedProperty d) { var m = d.FindPropertyRelative("malzeme"); for (var j = 0; j < m.arraySize; j++) if (m.GetArrayElementAtIndex(j).objectReferenceValue != b) { m.GetArrayElementAtIndex(j).objectReferenceValue = b; degisti = true; } }
                        var dz = t.FindPropertyRelative("duzey"); for (var j = 0; j < dz.arraySize; j++) Ver(dz.GetArrayElementAtIndex(j)); Ver(t.FindPropertyRelative("golge"));
                    }
                    so.ApplyModifiedPropertiesWithoutUndo();
                }
                if (degisti) PrefabUtility.SaveAsPrefabAsset(g, "Assets/KAOS/Features/" + yol + ".prefab"); PrefabUtility.UnloadPrefabContents(g);
            }
        }

        static Color R(byte r, byte g, byte b) => new Color32(r, g, b, 255);

        static int Yuzeyler()
        {
            var s = Shader.Find("Kaos/Yuzey"); var n = 0;
            if (!s) { Debug.LogError("Kaos/Yuzey derlenmedi."); return 0; }
            var boya = new Dictionary<string, Color> { ["Pist"] = R(158, 74, 60), ["KortMavi"] = R(66, 104, 142), ["KortYesil"] = R(74, 140, 122), ["KortToprak"] = R(178, 104, 70), ["KortKirmizi"] = R(160, 84, 72), ["SentetikCim"] = R(56, 104, 58), ["SahaCim"] = R(150, 160, 128), ["Kum"] = R(214, 208, 196), ["Kiremit_Cati"] = R(226, 206, 196) };   // güneşte solmuş saha ve boya
            foreach (var g in AssetDatabase.FindAssets("t:Material", new[] { "Assets/KAOS/Features/Kampus/Materials", "Assets/KAOS/Features/SalamisYolu/Materials" }))
            {
                var m = AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(g));
                if (!Tablo.TryGetValue(m.name, out var d)) continue;
                m.shader = s; m.shaderKeywords = System.Array.Empty<string>(); m.SetFloat("_Tur", d.tur);
                var nr = m.GetTexture("_BaseMap") is { } b ? AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/KAOS/Features/Kampus/Textures/" + b.name + "_NR.jpg") : null; m.SetTexture("_BumpMap", nr); m.SetFloat("_BumpScale", nr ? 1f : 0f); m.SetFloat("_Eskime", d.eskime); if (d.parlak >= 0) m.SetFloat("_Smoothness", d.parlak); if (boya.TryGetValue(m.name, out var r)) m.SetColor("_BaseColor", r); m.enableInstancing = true;
                EditorUtility.SetDirty(m); n++;
            }
            var su = AssetDatabase.LoadAssetAtPath<Material>("Assets/KAOS/Features/Kampus/Materials/Su.mat");
            if (su && Shader.Find("Kaos/Su") is { } ss) { su.shader = ss; su.shaderKeywords = System.Array.Empty<string>(); su.SetColor("_BaseColor", new Color(.10f, .42f, .52f)); su.SetFloat("_Derin", .8f); su.SetFloat("_Dalga", 1f); EditorUtility.SetDirty(su); }
            Bayraklar();
            // toprağın ve ağaç kabuğunun kabartması
            Texture2D T(string ad) => AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/KAOS/Features/Kampus/Textures/" + ad + ".jpg");
            foreach (var y in new[] { "Kampus/Materials/Zemin", "Kampus/Materials/ZeminDis", "SalamisYolu/Materials/KuruOt" })
            {
                var m = AssetDatabase.LoadAssetAtPath<Material>("Assets/KAOS/Features/" + y + ".mat"); if (!m) continue;
                foreach (var (p, t) in new[] { ("_AN", "Cim"), ("_BN", "KuruOt"), ("_CN", "KirmiziToprak"), ("_DN", "AcikToprak") }) m.SetTexture(p, T(t + "_NR")); EditorUtility.SetDirty(m);
            }
            foreach (var ad in new[] { "Kabuk", "PalmiyeGovde" }) { var m = AssetDatabase.LoadAssetAtPath<Material>("Assets/KAOS/Features/Kampus/Materials/" + ad + ".mat"); if (!m) continue; m.SetTexture("_NR", T(ad + "_NR")); m.SetFloat("_Kabartma", 1.1f); EditorUtility.SetDirty(m); }
            return n;
        }
    }
}
