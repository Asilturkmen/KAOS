using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using Kaos.Araclar;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.F16.Editor
{
    /// <summary>
    /// F-16'nın malzemelerini ve prefab'larını baştan kurar (KAOS > F16 Kur), sonra "KAOS > Garaj Kur" çalıştırılır.
    /// Model, doku ve sesler ArtSource/f16 betikleriyle üretilir; prefab'ları elle düzenleme, bir sonraki kurulumda silinir.
    /// </summary>
    public static class F16Kur
    {
        const string K = "Assets/KAOS/Features/F16/", Ortak = "Assets/KAOS/Features/Araclar/";
        static readonly Vector3 ParkYeri = new(38f, 0f, 38f);
        const float ParkYonu = 0f;

        [MenuItem("KAOS/F16 Kur")]
        public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            IceAktar();
            foreach (var kl in new[] { "Materials", "Prefabs", "Resources/KaosFeatures" }) Directory.CreateDirectory(K + kl);
            var mal = Malzemeler();
            var fuze = Muhimmat("F16Fuze", "F16_Aim120", true, 11f, 1100f, mal);
            var bomba = Muhimmat("F16Bomba", "F16_Mk82", false, 22f, 2000f, mal);
            var ucak = PrefabKur(mal, fuze, bomba);
            var kok = new GameObject("F16");
            Ata(kok.AddComponent<F16Dunya>(), ("prefab", ucak), ("fuze", fuze), ("bomba", bomba), ("topSesi", Ses("Top")), ("fuzeSesi", Ses("Fuze")), ("parasut", mal["F16Parasut"]), ("izMermisi", mal["F16IzMermisi"]), ("parkYeri", ParkYeri), ("parkYonu", ParkYonu));
            PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/F16.prefab");
            Object.DestroyImmediate(kok);
            AssetDatabase.SaveAssets();
            return "F16 kuruldu";
        }

        static AudioClip Ses(string ad) => AssetDatabase.LoadAssetAtPath<AudioClip>(K + "Audio/" + ad + ".wav");

        static void IceAktar()
        {
            var i = (ModelImporter)AssetImporter.GetAtPath(K + "Models/F16.fbx");
            var once = EditorJsonUtility.ToJson(i);
            i.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
            i.animationType = ModelImporterAnimationType.None;
            i.importAnimation = i.importCameras = i.importLights = i.importBlendShapes = i.importVisibility = i.isReadable = i.generateSecondaryUV = i.addCollider = false;
            i.importNormals = ModelImporterNormals.Import;
            i.importTangents = ModelImporterTangents.CalculateMikk;
            if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
            foreach (var y in Directory.GetFiles(K + "Textures", "*.png").Select(p => p.Replace('\\', '/')))
            {
                var t = (TextureImporter)AssetImporter.GetAtPath(y);
                once = EditorJsonUtility.ToJson(t);
                bool palet = y.Contains("_Palet"), normal = y.EndsWith("_Normal.png");
                t.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
                t.sRGBTexture = !normal && !y.EndsWith("_Metal.png");
                t.alphaIsTransparency = y.EndsWith("_Alev.png") || y.EndsWith("_Iz.png");
                t.mipmapEnabled = !palet;
                t.filterMode = palet ? FilterMode.Point : FilterMode.Trilinear;
                t.anisoLevel = palet ? 1 : 8;
                t.wrapMode = TextureWrapMode.Clamp;
                t.maxTextureSize = y.EndsWith("_Kaplama.png") ? 4096 : 2048;
                t.textureCompression = palet ? TextureImporterCompression.Uncompressed : TextureImporterCompression.CompressedHQ;
                if (once != EditorJsonUtility.ToJson(t)) t.SaveAndReimport();
            }
            foreach (var y in Directory.GetFiles(K + "Audio", "*.wav").Select(p => p.Replace('\\', '/')))
            {
                var a = (AudioImporter)AssetImporter.GetAtPath(y);
                var s = a.defaultSampleSettings;
                if (s.loadType == AudioClipLoadType.DecompressOnLoad && s.compressionFormat == AudioCompressionFormat.ADPCM) continue;
                s.loadType = AudioClipLoadType.DecompressOnLoad;
                s.compressionFormat = AudioCompressionFormat.ADPCM;
                a.defaultSampleSettings = s;
                a.SaveAndReimport();
            }
        }

        // ------------------------------------------------ malzemeler
        static Dictionary<string, Material> Malzemeler()
        {
            Texture2D Doku(string ad) => AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/F16_" + ad + ".png");
            Material Yap(string ad, string golgelendirici, Material ornek = null)
            {
                var y = K + "Materials/" + ad + ".mat";
                var s = ornek != null ? ornek.shader : Shader.Find("Universal Render Pipeline/" + golgelendirici);
                var m = AssetDatabase.LoadAssetAtPath<Material>(y);
                if (m == null) { m = new Material(s); AssetDatabase.CreateAsset(m, y); }
                m.shader = s;
                if (ornek != null) m.CopyPropertiesFromMaterial(ornek);
                EditorUtility.SetDirty(m);
                return m;
            }
            void Saydam(Material m, bool toplam)
            {
                m.SetFloat("_Surface", 1f);
                m.SetFloat("_Blend", toplam ? 2f : 0f);
                m.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                m.SetFloat("_DstBlend", (float)(toplam ? BlendMode.One : BlendMode.OneMinusSrcAlpha));
                m.SetFloat("_SrcBlendAlpha", (float)BlendMode.One);
                m.SetFloat("_DstBlendAlpha", (float)(toplam ? BlendMode.One : BlendMode.OneMinusSrcAlpha));
                m.SetFloat("_ZWrite", 0f);
                m.SetFloat("_Cull", 0f);
                m.SetOverrideTag("RenderType", "Transparent");
                m.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
                m.renderQueue = (int)RenderQueue.Transparent;
            }
            var d = new Dictionary<string, Material>();
            var k = d["F16Kaplama"] = Yap("F16Kaplama", "Lit");
            k.SetTexture("_BaseMap", Doku("Kaplama"));
            k.SetTexture("_BumpMap", Doku("Kaplama_Normal"));
            k.EnableKeyword("_NORMALMAP");
            k.SetFloat("_Metallic", 0f);
            k.SetFloat("_Smoothness", .38f);
            var p = d["F16Parca"] = Yap("F16Parca", "Lit");
            p.SetTexture("_BaseMap", Doku("Palet"));
            p.SetTexture("_MetallicGlossMap", Doku("Palet_Metal"));
            p.EnableKeyword("_METALLICSPECGLOSSMAP");
            p.SetFloat("_Smoothness", 1f);
            var o = d["F16Kokpit"] = Yap("F16Kokpit", "Lit");
            o.SetTexture("_BaseMap", Doku("Kokpit"));
            o.SetTexture("_EmissionMap", Doku("Kokpit_Isik"));
            o.SetColor("_EmissionColor", Color.white * 1.3f);
            o.EnableKeyword("_EMISSION");
            o.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
            o.SetFloat("_Smoothness", .3f);
            var ortakCam = AssetDatabase.LoadAssetAtPath<Material>(Ortak + "Materials/Cam.mat");
            var c = d["F16Cam"] = Yap("F16Cam", null, ortakCam);
            c.SetColor("_BaseColor", new Color(.42f, .36f, .22f, .16f));
            var h = d["F16Hud"] = Yap("F16Hud", null, ortakCam);
            h.SetColor("_BaseColor", new Color(.35f, .6f, .42f, .10f));
            var a = d["F16Alev"] = Yap("F16Alev", "Particles/Unlit");
            a.SetTexture("_BaseMap", Doku("Alev"));
            a.SetColor("_BaseColor", new Color(1.6f, 1.6f, 1.6f, 1f));
            Saydam(a, true);
            var iz = d["F16Iz"] = Yap("F16Iz", "Particles/Unlit");
            iz.SetTexture("_BaseMap", Doku("Iz"));
            Saydam(iz, false);
            var mermi = d["F16IzMermisi"] = Yap("F16IzMermisi", "Particles/Unlit");
            mermi.SetTexture("_BaseMap", Doku("Iz"));
            mermi.SetColor("_BaseColor", new Color(5f, 2.4f, .7f, 1f));
            Saydam(mermi, true);
            var s = d["F16Parasut"] = Yap("F16Parasut", "Particles/Simple Lit");
            s.SetFloat("_Cull", 0f);
            return d;
        }

        // ------------------------------------------------ prefab
        static void Ata(Object o, params (string, object)[] alanlar)
        {
            var so = new SerializedObject(o);
            foreach (var (ad, deger) in alanlar)
            {
                var p = so.FindProperty(ad);
                if (p == null) throw new System.Exception(o.GetType().Name + "." + ad + " yok");
                switch (deger)
                {
                    case null: p.objectReferenceValue = null; break;
                    case float f: p.floatValue = f; break;
                    case int i: p.intValue = i; break;
                    case bool b: p.boolValue = b; break;
                    case string s: p.stringValue = s; break;
                    case Vector2 v: p.vector2Value = v; break;
                    case Vector3 v: p.vector3Value = v; break;
                    case Object u: p.objectReferenceValue = u; break;
                    case Object[] l:
                        p.arraySize = l.Length;
                        for (var i = 0; i < l.Length; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = l[i];
                        break;
                    default: throw new System.Exception(ad + " türü bilinmiyor");
                }
            }
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        static Dictionary<string, MeshRenderer> Model() => AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/F16.fbx").GetComponentsInChildren<MeshRenderer>(true).ToDictionary(r => r.name);

        static MeshRenderer Koy(MeshRenderer r, Transform t, Dictionary<string, Material> mal, bool golge = true)
        {
            t.gameObject.AddComponent<MeshFilter>().sharedMesh = r.GetComponent<MeshFilter>().sharedMesh;
            var q = t.gameObject.AddComponent<MeshRenderer>();
            q.sharedMaterials = r.sharedMaterials.Select(m => mal[m.name.Split('.')[0]]).ToArray();
            q.shadowCastingMode = golge ? ShadowCastingMode.On : ShadowCastingMode.Off;
            return q;
        }

        static TrailRenderer Iz(Transform t, Material m, float sure, float bas, float son, float alfa)
        {
            var z = t.gameObject.AddComponent<TrailRenderer>();
            z.sharedMaterial = m;
            z.time = sure;
            z.startWidth = bas;
            z.endWidth = son;
            z.minVertexDistance = 2f;
            z.shadowCastingMode = ShadowCastingMode.Off;
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(new Color(.85f, .87f, .9f), 1f) }, new[] { new GradientAlphaKey(alfa, 0f), new GradientAlphaKey(0f, 1f) });
            z.colorGradient = g;
            return z;
        }

        static F16Muhimmat Muhimmat(string ad, string mesh, bool gudumlu, float yaricap, float hasar, Dictionary<string, Material> mal)
        {
            var g = new GameObject(ad);
            Koy(Model()[mesh], g.transform, mal);
            TrailRenderer iz = null;
            GameObject alev = null;
            if (gudumlu)
            {
                var t = new GameObject("Iz").transform;
                t.SetParent(g.transform, false);
                t.localPosition = new Vector3(0f, 0f, -1.9f);
                iz = Iz(t, mal["F16Iz"], 2.6f, .5f, 2.6f, .75f);
                alev = new GameObject("Alev");
                alev.transform.SetParent(g.transform, false);
                alev.transform.localPosition = new Vector3(0f, 0f, -1.8f);
                alev.transform.localScale = new Vector3(.4f, .4f, 1.4f);
                Koy(Model()["F16_Alev"], alev.transform, mal, false);
            }
            Ata(g.AddComponent<F16Muhimmat>(), ("gudumlu", gudumlu), ("yaricap", yaricap), ("hasar", hasar), ("iz", iz), ("alev", alev), ("patlama", Ses("Patlama")));
            var p = PrefabUtility.SaveAsPrefabAsset(g, K + "Prefabs/" + ad + ".prefab");
            Object.DestroyImmediate(g);
            return p.GetComponent<F16Muhimmat>();
        }

        static Arac PrefabKur(Dictionary<string, Material> mal, F16Muhimmat fuze, F16Muhimmat bomba)
        {
            static float F(string s) => float.Parse(s, CultureInfo.InvariantCulture);
            var model = Model();
            var nokta = File.ReadAllLines(K + "Models/F16.txt").Select(s => s.Split(' ')).Where(s => s.Length >= 4).ToDictionary(s => s[0], s => new Vector3(F(s[1]), F(s[2]), F(s[3])));
            var kok = new GameObject("F16Ucak");
            Transform Bos(string isim, Vector3 yer, Transform ust = null) { var t = new GameObject(isim).transform; t.SetParent(ust != null ? ust : kok.transform, false); t.localPosition = yer; return t; }
            MeshRenderer Parca(string kaynak, Transform t, bool golge = true) => Koy(model[kaynak], t, mal, golge);

            var rb = kok.AddComponent<Rigidbody>();
            rb.mass = 9000f;
            var kaygan = AssetDatabase.LoadAssetAtPath<PhysicsMaterial>(Ortak + "Materials/Kaporta.physicMaterial");
            void Kutu(float en, float alt, float ust, float arka, float on) { var c = kok.AddComponent<BoxCollider>(); c.center = new Vector3(0f, (alt + ust) / 2f, (arka + on) / 2f); c.size = new Vector3(en, ust - alt, on - arka); c.sharedMaterial = kaygan; }
            Kutu(1.24f, .92f, 1.6f, -3.2f, 3.7f);     // hava alığı
            Kutu(1.7f, 1.55f, 2.85f, -6.6f, 2.9f);    // gövde
            Kutu(1.0f, 1.72f, 2.7f, 2.9f, 7.9f);      // burun
            Kutu(.9f, 2.7f, 3.25f, 2.4f, 5.4f);       // kubbe
            Kutu(9.5f, 2.08f, 2.32f, -2.95f, -1.1f);  // kanat ucu
            Kutu(5.6f, 2.08f, 2.32f, -1.1f, .7f);     // kanat dibi
            Kutu(5.6f, 1.75f, 2.1f, -6.7f, -5.2f);    // yatay kuyruk
            Kutu(.16f, 2.85f, 5f, -6.8f, -4.4f);      // dikey kuyruk

            var yakin = new List<Renderer> { Parca("F16", Bos("Govde", Vector3.zero)), Parca("F16_Cam", Bos("Cam", Vector3.zero), false), Parca("F16_Kabin", Bos("Kabin", Vector3.zero), false), Parca("F16_Hud", Bos("HudCam", Vector3.zero), false) };
            var pilot = Parca("F16_Pilot", Bos("Pilot", Vector3.zero), false);
            var kask = Parca("F16_Kask", Bos("Kask", Vector3.zero), false);
            yakin.Add(pilot);
            yakin.Add(kask);

            // ------------------------------------------------ kanatçıklar: (parça, menteşe ucu, oran)
            var yuzey = new List<(Transform t, Vector3 eksen, Vector3 oran)>();
            void Yuzey(string ad, Vector3 eksen, Vector3 oran)
            {
                var t = Bos(ad, nokta[ad]);
                yakin.Add(Parca("F16_" + ad, t));
                yuzey.Add((t, eksen.normalized, oran));
            }
            Vector3 Uc(string ad) => nokta[ad + "Uc"] - nokta[ad];
            Yuzey("KanatcikSag", Uc("KanatcikSag"), new Vector3(4f, 0f, -18f));
            Yuzey("KanatcikSol", -Uc("KanatcikSol"), new Vector3(4f, 0f, 18f));
            Yuzey("KuyrukSag", Vector3.right, new Vector3(17f, 0f, -6f));
            Yuzey("KuyrukSol", Vector3.right, new Vector3(17f, 0f, 6f));
            Yuzey("Dumen", Uc("Dumen"), new Vector3(0f, -22f, 0f));

            // ------------------------------------------------ iniş takımı
            var bacaklar = new Transform[3];
            var tekerler = new Transform[3];
            foreach (var (i, b, t, mesh) in new[] { (0, "TakimOn", "TekerOnYer", "F16_TekerOn"), (1, "TakimSag", "TekerSag", "F16_Teker"), (2, "TakimSol", "TekerSol", "F16_Teker") })
            {
                bacaklar[i] = Bos(b, nokta[b]);
                yakin.Add(Parca("F16_" + b, bacaklar[i]));
                tekerler[i] = Bos(t, nokta[t]);
                yakin.Add(Parca(mesh, tekerler[i]));
            }

            // ------------------------------------------------ mühimmat: her askı ateşlenince gizlenir
            var aski = new List<(GameObject g, bool bomba)>();
            foreach (var (ad, bombaMi) in new[] { ("Aim120", false), ("Aim9", false), ("Mk82", true) })
                foreach (var y in new[] { "Sag", "Sol" })
                {
                    var t = Bos(ad + y, nokta[ad + y]);
                    yakin.Add(Parca("F16_" + ad, t));
                    aski.Add((t.gameObject, bombaMi));
                }

            var orta = Parca("F16_L1", Bos("Orta", Vector3.zero));
            var uzak = Parca("F16_L2", Bos("Uzak", Vector3.zero), false);
            var lod = kok.AddComponent<LODGroup>();
            lod.SetLODs(new[] { new LOD(.5f, yakin.ToArray()), new LOD(.1f, new Renderer[] { orta }), new LOD(.01f, new Renderer[] { uzak }) });
            lod.RecalculateBounds();
            float Esik(float uz) => Mathf.Clamp(lod.size / (1.535f * uz) * 2f, .002f, .98f);
            var l = lod.GetLODs();
            l[0].screenRelativeTransitionHeight = Esik(55f);
            l[1].screenRelativeTransitionHeight = Esik(200f);
            l[2].screenRelativeTransitionHeight = Esik(3000f);
            lod.SetLODs(l);

            // ------------------------------------------------ ışık, alev, iz
            Light Isik(Transform t, LightType tur, float menzil, float guc, Color renk) { var i = t.gameObject.AddComponent<Light>(); (i.type, i.range, i.intensity, i.color, i.shadows) = (tur, menzil, guc, renk, LightShadows.None); return i; }
            var far = Bos("FarIsigi", new Vector3(0f, .8f, 3.2f));
            far.localRotation = Quaternion.Euler(5f, 0f, 0f);
            var fi = Isik(far, LightType.Spot, 70f, 160f, new Color(1f, .96f, .88f));
            fi.spotAngle = 60f;
            fi.innerSpotAngle = 25f;
            var stop = Bos("StopIsigi", new Vector3(0f, 5f, -6.9f));
            var alev = Bos("Alev", nokta["Lule"]);
            Parca("F16_Alev", alev, false);
            var alevIsigi = Isik(Bos("AlevIsigi", nokta["Lule"] + new Vector3(0f, 0f, -1.5f)), LightType.Point, 16f, 40f, new Color(1f, .62f, .3f));
            alevIsigi.enabled = false;
            var izler = new Object[] { Iz(Bos("IzSag", new Vector3(4.75f, 2.2f, -3.1f)), mal["F16Iz"], .9f, .10f, .34f, .5f), Iz(Bos("IzSol", new Vector3(-4.75f, 2.2f, -3.1f)), mal["F16Iz"], .9f, .10f, .34f, .5f) };
            var ps = Bos("RoketDumani", new Vector3(0f, 1.1f, -3.5f)).gameObject.AddComponent<ParticleSystem>();
            ps.Stop();
            var ana = ps.main;
            (ana.playOnAwake, ana.simulationSpace, ana.startLifetime, ana.startSpeed, ana.startSize, ana.maxParticles) = (false, ParticleSystemSimulationSpace.World, new ParticleSystem.MinMaxCurve(1.6f, 3f), new ParticleSystem.MinMaxCurve(6f, 16f), new ParticleSystem.MinMaxCurve(2f, 4.5f), 260);
            ana.startRotation = new ParticleSystem.MinMaxCurve(0f, Mathf.PI * 2f);
            ana.startColor = new ParticleSystem.MinMaxGradient(new Color(.86f, .84f, .8f, .7f), new Color(.6f, .58f, .55f, .6f));
            var yayim = ps.emission;
            yayim.rateOverTime = 95f;
            var bicim = ps.shape;
            (bicim.shapeType, bicim.angle, bicim.radius, bicim.rotation) = (ParticleSystemShapeType.Cone, 14f, .5f, new Vector3(150f, 0f, 0f));
            var boy = ps.sizeOverLifetime;
            boy.enabled = true;
            boy.size = new ParticleSystem.MinMaxCurve(1f, AnimationCurve.Linear(0f, .4f, 1f, 1.7f));
            var renk = ps.colorOverLifetime;
            renk.enabled = true;
            var gr = new Gradient();
            gr.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) }, new[] { new GradientAlphaKey(1f, 0f), new GradientAlphaKey(0f, 1f) });
            renk.color = gr;
            var pr = ps.GetComponent<ParticleSystemRenderer>();
            pr.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(Ortak + "Materials/Duman.mat");
            pr.shadowCastingMode = ShadowCastingMode.Off;

            AudioSource Kaynak(string ad, string klip, float enAz, bool dongu)
            {
                var s = Bos("Ses" + ad, new Vector3(0f, 2f, -3f)).gameObject.AddComponent<AudioSource>();
                (s.clip, s.loop, s.playOnAwake, s.spatialBlend, s.minDistance, s.maxDistance, s.dopplerLevel) = (klip != null ? Ses(klip) : null, dongu, false, 1f, enAz, 1500f, 0f);
                return s;
            }

            // ------------------------------------------------ araç
            Ata(kok.AddComponent<Health>(), ("max", 900f));
            var f = kok.AddComponent<AracFizik>();
            Ata(f, ("yaricap", nokta["TekerSag"].y), ("guc", 5200f), ("azamiIvme", 9.5f), ("azamiHiz", 160f), ("geriHiz", 5f), ("arkaPay", 1f), ("vitesSayisi", 1), ("tutunma", 1.5f), ("elFreniTutunma", .4f), ("frenIvmesi", 15f), ("direksiyonAcisi", 32f), ("yaylanma", .11f), ("denge", .8f), ("yatmaz", .8f), ("agirlikMerkezi", new Vector3(0f, 1.15f, -.3f)));
            var so = new SerializedObject(f);
            var dz = so.FindProperty("tekerler");
            dz.arraySize = 4;
            for (var i = 0; i < 4; i++)
            {
                var t = dz.GetArrayElementAtIndex(i);
                // Burun tekeri tektir; fizik iki yanında görünmeyen iki teker sanır, sıra sol sağ sol sağ
                var on = i < 2;
                var yer = on ? new Vector3(i == 0 ? -.6f : .6f, nokta["TekerSag"].y, nokta["TekerOnYer"].z) : nokta[i == 2 ? "TekerSol" : "TekerSag"];
                t.FindPropertyRelative("gorsel").objectReferenceValue = on ? Bos("SanalTeker" + i, yer) : tekerler[i == 2 ? 2 : 1];
                t.FindPropertyRelative("nokta").vector3Value = yer;
                t.FindPropertyRelative("on").boolValue = on;
            }
            so.ApplyModifiedPropertiesWithoutUndo();

            var a = kok.AddComponent<Arac>();
            var surucu = Bos("Surucu", new Vector3(0f, 2.2f, 3.8f));
            surucu.localScale = Vector3.one * .001f;   // yerine modeldeki pilot görünür
            var inis = new Object[] { Bos("Inis", new Vector3(2.2f, .1f, 4.4f)), Bos("InisSol", new Vector3(-2.2f, .1f, 4.4f)), Bos("InisOn", new Vector3(0f, .1f, 9.6f)) };
            Ata(a, ("ad", "F-16"), ("surucu", surucu), ("goz", Bos("Goz", nokta["Goz"])), ("inis", inis), ("direksiyon", Bos("Lovye", new Vector3(.3f, 2.4f, 4.33f))), ("farIsigi", far.gameObject), ("stopIsigi", stop.gameObject), ("boyali", yakin.Where(r => !aski.Any(q => q.g == r.gameObject)).Append(orta).Append(uzak).ToArray()), ("kameraUzakligi", 16f), ("kameraYuksekligi", 4f), ("korna", AssetDatabase.LoadAssetAtPath<AudioClip>(Ortak + "Audio/KornaKucuk.wav")));
            Ata(kok.AddComponent<Kaos.F1.F1Pilot>(), ("govde", pilot), ("kask", kask));
            kok.AddComponent<F16Ucus>();
            kok.AddComponent<F16Kamera>();

            var g = kok.AddComponent<F16Gorsel>();
            Ata(g, ("alev", alev), ("alevIsigi", alevIsigi), ("izler", izler), ("roketDumani", ps), ("rolanti", Kaynak("Rolanti", "Rolanti", 9f, true)), ("kukreme", Kaynak("Kukreme", "Kukreme", 28f, true)), ("yakici", Kaynak("Yakici", "ArtYakici", 40f, true)));
            so = new SerializedObject(g);
            dz = so.FindProperty("yuzeyler");
            dz.arraySize = yuzey.Count;
            for (var i = 0; i < yuzey.Count; i++)
            {
                var t = dz.GetArrayElementAtIndex(i);
                t.FindPropertyRelative("parca").objectReferenceValue = yuzey[i].t;
                t.FindPropertyRelative("eksen").vector3Value = yuzey[i].eksen;
                t.FindPropertyRelative("oran").vector3Value = yuzey[i].oran;
            }
            dz = so.FindProperty("takimlar");
            dz.arraySize = 3;
            for (var i = 0; i < 3; i++)
            {
                var t = dz.GetArrayElementAtIndex(i);
                t.FindPropertyRelative("bacak").objectReferenceValue = bacaklar[i];
                t.FindPropertyRelative("teker").objectReferenceValue = tekerler[i];
                t.FindPropertyRelative("aci").floatValue = i == 0 ? 95f : -95f;
            }
            so.ApplyModifiedPropertiesWithoutUndo();

            var namlu = Bos("Namlu", nokta["Namlu"]);
            var ni = Isik(Bos("NamluIsigi", nokta["Namlu"] + new Vector3(-.2f, .2f, .4f)), LightType.Point, 7f, 12f, new Color(1f, .8f, .45f));
            ni.enabled = false;
            var s = kok.AddComponent<F16Silah>();
            Ata(s, ("fuze", fuze), ("bomba", bomba), ("namlu", namlu), ("namluIsigi", ni), ("topSesi", Kaynak("Top", "Top", 25f, true)), ("tekSes", Kaynak("Tek", null, 25f, false)), ("fuzeSesi", Ses("Fuze")), ("kilitSesi", Ses("Kilit")));
            so = new SerializedObject(s);
            dz = so.FindProperty("askilar");
            dz.arraySize = aski.Count;
            for (var i = 0; i < aski.Count; i++)
            {
                dz.GetArrayElementAtIndex(i).FindPropertyRelative("gorsel").objectReferenceValue = aski[i].g;
                dz.GetArrayElementAtIndex(i).FindPropertyRelative("bomba").boolValue = aski[i].bomba;
            }
            so.ApplyModifiedPropertiesWithoutUndo();
            kok.AddComponent<F16Hud>();

            var p = PrefabUtility.SaveAsPrefabAsset(kok, K + "Prefabs/F16Ucak.prefab");
            Object.DestroyImmediate(kok);
            return p.GetComponent<Arac>();
        }
    }
}
