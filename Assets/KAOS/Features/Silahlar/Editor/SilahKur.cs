using System;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Kaos.Silahlar
{
    /// <summary>ArtSource/silahlar çıktılarından beş silahın malzeme ve prefab'larını kurar.</summary>
    public static class SilahKur
    {
        const string K = "Assets/KAOS/Features/Silahlar/", Cekirdek = "Assets/KAOS/Core/";

        [Serializable] class Kavrama { public string ad; public bool sol; public float[] bilek, parmak, yuz, dirsek, parmaklar; }
        [Serializable] class KavramaListesi { public Kavrama[] liste; }

        static Kavrama[] kavramalar;
        static GameObject modeller, eller;

        [MenuItem("KAOS/Silahları kur")]
        public static string Kur()
        {
            kavramalar = JsonUtility.FromJson<KavramaListesi>(File.ReadAllText("ArtSource/silahlar/kavramalar.json")).liste;
            Doku();
            foreach (var f in new[] { "SilahModelleri", "SilahElleri" })
            {
                var im = (ModelImporter)AssetImporter.GetAtPath(K + $"Models/{f}.fbx");
                im.importAnimation = false;
                im.animationType = ModelImporterAnimationType.None;
                im.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
                im.SaveAndReimport();
            }
            modeller = AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/SilahModelleri.fbx");
            eller = AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/SilahElleri.fbx");

            var bomba = BombaKur();
            var silahlar = new[] { Nisanci(), CifteKur(), YakinKur(false), YakinKur(true), ElBombasiKur(bomba) };

            var kok = new GameObject("Silahlar");
            Yaz(kok.AddComponent<Silahlar>(), s =>
            {
                Dizi(s.FindProperty("silahlar"), silahlar);
                Dizi(s.FindProperty("atisSesleri"), Ses("Nisanci"), Ses("Cifte"), null, null, null);
                Koy(s, "katanaSavurma", Ses("KatanaSavur"));
                Koy(s, "balyozSavurma", Ses("BalyozSavur"));
                Koy(s, "bombaPrefab", bomba);
            });
            Kaydet(kok, "Resources/KaosFeatures/Silahlar");
            AssetDatabase.SaveAssets();
            return string.Join(", ", silahlar.Select(s => s.DisplayName + " " + s.GetComponentsInChildren<MeshFilter>(true).Sum(m => m.sharedMesh.triangles.Length / 3)));
        }

        // ------------------------------------------------------------ silahlar
        static Weapon Nisanci()
        {
            var dis = Dis("Nisanci", new Vector3(0.15f, 0.07f, 0.17f), Quaternion.identity, 36f, new Vector3(0.13f, -0.30f, -0.35f), Bak(new Vector3(-0.36f, 0.93f, 0f), Vector3.back),
                m => { Parca(m, "Nisanci_Govde"); Parca(m, "Nisanci_Kol", new Vector3(0f, 0.063f, 0.115f)); Parca(m, "Nisanci_Mekanizma", new Vector3(0f, 0.063f, 0.115f)); },
                ("Dipcik_SagEl", new Vector3(0f, -0.004f, 0f)), ("Kundak_SolEl", new Vector3(0f, 0.036f, 0.235f)));
            var g = new GameObject("Nisanci");
            Parca(g.transform, "Nisanci_Govde");
            var kol = Parca(g.transform, "Nisanci_Kol", new Vector3(0f, 0.063f, 0.115f));
            var mek = Parca(g.transform, "Nisanci_Mekanizma", new Vector3(0f, 0.063f, 0.115f));
            El(g.transform, "Dipcik_SagEl", new Vector3(0f, -0.004f, 0f));
            var sol = El(g.transform, "Kundak_SolEl", new Vector3(0f, 0.036f, 0.30f));
            var namlu = Namlu(g.transform, new Vector3(0f, 0.058f, 0.95f), 1.3f);

            var kv = new GameObject("Kovan");
            Parca(kv.transform, "Nisanci_Kovan");
            var kc = kv.AddComponent<CapsuleCollider>();
            (kc.direction, kc.radius, kc.height) = (2, 0.007f, 0.055f);
            var kr = kv.AddComponent<Rigidbody>();
            (kr.mass, kr.interpolation) = (0.02f, RigidbodyInterpolation.Interpolate);
            var kovan = Kaydet(kv, "Prefabs/Kovan").GetComponent<Rigidbody>();

            Yaz(g.AddComponent<KeskinNisanci>(), s =>
            {
                Temel(s, "Keskin Nişancı", dis, new Vector3(0.15f, -0.215f, 0.27f));
                Atis(s, false, 0.88f, 5, 30, 1.75f, 5.5f, 1.2f, 3.2f, 330f, new Vector3(0.014f, -0.094f, 0.19f), 46f);
                Sesler(s, "Nisanci", "NisanciDoldur");
                Mermi(s, 105f, 1200f, 1, 14f, 2.6f, 0f);
                NamluKoy(s, namlu, sol.transform);
                Koy(s, "kol", kol.transform);
                Koy(s, "mekanizma", mek.transform);
                Koy(s, "kovan", kovan);
                Koy(s, "mekanizmaSesi", Ses("Mekanizma"));
            });
            return Kaydet(g, "Prefabs/Nisanci").GetComponent<Weapon>();
        }

        static Weapon CifteKur()
        {
            var mente = new Vector3(0f, 0.022f, 0.160f);
            var dis = Dis("Cifte", new Vector3(0.15f, 0.06f, 0.18f), Quaternion.identity, 34f, new Vector3(0.20f, -0.45f, -0.24f), Bak(new Vector3(-1f, 0.12f, 0f), Vector3.back),
                m => { Parca(m, "Cifte_Govde"); Parca(m, "Cifte_Namlu", mente); },
                ("Dipcik_SagEl", new Vector3(0f, 0.006f, -0.01f)), ("Kundak_SolEl", new Vector3(0f, 0.038f, 0.225f)));
            var g = new GameObject("Cifte");
            Parca(g.transform, "Cifte_Govde");
            var kirma = Parca(g.transform, "Cifte_Namlu", mente);
            var fisek = new Transform[2];
            for (var i = 0; i < 2; i++)
            {
                fisek[i] = Parca(kirma.transform, "Cifte_Fisek", new Vector3(i == 0 ? -0.0118f : 0.0118f, 0.030f, -0.0330f)).transform;
                fisek[i].gameObject.SetActive(false);
            }
            El(g.transform, "Dipcik_SagEl", new Vector3(0f, 0.006f, -0.01f));
            var sol = El(g.transform, "Kundak_SolEl", new Vector3(0f, 0.038f, 0.25f));
            var namlu = Namlu(g.transform, new Vector3(0.0118f, 0.052f, 0.525f), 1.5f);
            Yaz(g.AddComponent<Cifte>(), s =>
            {
                Temel(s, "Çifte", dis, new Vector3(0.15f, -0.19f, 0.42f));
                Atis(s, false, 4.5f, 2, 32, 1.6f, 6f, 1.6f, 3.6f, 380f, new Vector3(0f, -0.080f, 0.43f), 56f);
                Sesler(s, "Cifte", "CifteDoldur");
                Mermi(s, 13f, 120f, 10, 5f, 3.6f, 2.5f);
                NamluKoy(s, namlu, sol.transform);
                Koy(s, "namlu", kirma.transform);
                Dizi(s.FindProperty("fisekler"), fisek);
            });
            return Kaydet(g, "Prefabs/Cifte").GetComponent<Weapon>();
        }

        static Weapon YakinKur(bool balyoz)
        {
            var ad = balyoz ? "Balyoz" : "Katana";
            var (yer, yon) = Savurus.Durus(balyoz, null, 0f);
            var solYer = balyoz ? new Vector3(0f, 0f, -0.24f) : new Vector3(0f, 0.004f, -0.125f);
            var sirt = balyoz ? Bak(new Vector3(-0.34f, 0.94f, 0f), Vector3.right) : Bak(new Vector3(-0.52f, -0.85f, 0f), Vector3.left);
            var dis = Dis(ad, balyoz ? new Vector3(0.12f, -0.16f, 0.33f) : new Vector3(0.09f, -0.14f, 0.34f), yon, 12f, balyoz ? new Vector3(0.12f, -0.34f, -0.38f) : new Vector3(0.24f, 0.30f, -0.31f), sirt * Quaternion.Inverse(yon),
                m => Parca(m, ad), ("Kabza_SagEl", Vector3.zero), ("Kabza_SolEl", solYer));
            var g = new GameObject(ad);
            Parca(g.transform, ad);
            El(g.transform, "Kabza_SagEl", Vector3.zero);
            El(g.transform, "Kabza_SolEl", solYer);
            if (!balyoz)
            {
                KatanaMalzemeleri();
                Yaz(g.AddComponent<Katana>(), s =>
                {
                    Temel(s, ad, dis, yer);
                    Atis(s, false, 2f, 1, 0, 1f, 0f, 0f, 0f, 0f, Vector3.zero, 0f);
                    Koy(s, "savurma", Ses("KatanaSavur"));
                    Koy(s, "vurus", Ses("KatanaVurus"));
                });
                return Kaydet(g, "Prefabs/" + ad).GetComponent<Weapon>();
            }
            Yaz(g.AddComponent<YakinSilah>(), s =>
            {
                Temel(s, ad, dis, yer);
                Atis(s, false, 2f, 1, 0, 1f, 0f, 0f, 0f, 0f, Vector3.zero, 0f);
                s.FindProperty("balyoz").boolValue = balyoz;
                s.FindProperty("hasar").floatValue = balyoz ? 85f : 48f;
                s.FindProperty("menzil").floatValue = balyoz ? 2.1f : 2.3f;
                s.FindProperty("itme").floatValue = balyoz ? 15f : 4f;
                s.FindProperty("ozelBekleme").floatValue = balyoz ? 2.2f : 1.4f;
                Koy(s, "savurma", Ses(ad + "Savur"));
                Koy(s, "vurus", Ses(ad + "Vurus"));
            });
            return Kaydet(g, "Prefabs/" + ad).GetComponent<Weapon>();
        }

        /// <summary>Oyunda koddan yüklenen malzemeler: kan, kesik eti, kılıç izi.</summary>
        static void KatanaMalzemeleri()
        {
            const string R = K + "Resources/KaosKatana/";
            var i = (TextureImporter)AssetImporter.GetAtPath(R + "KanDokusu.png");
            if (i.wrapMode != TextureWrapMode.Clamp || !i.alphaIsTransparency) { i.wrapMode = TextureWrapMode.Clamp; i.alphaIsTransparency = true; i.mipmapEnabled = true; i.SaveAndReimport(); }
            var doku = AssetDatabase.LoadAssetAtPath<Texture2D>(R + "KanDokusu.png");
            foreach (var (ad, golge) in new[] { ("Et", "Kaos/Et"), ("Kan", "Kaos/Kan"), ("KanIzi", "Kaos/Iz"), ("Iz", "Kaos/KatanaIz") })
            {
                var m = AssetDatabase.LoadAssetAtPath<Material>(R + ad + ".mat");
                if (!m) AssetDatabase.CreateAsset(m = new Material(Shader.Find(golge)), R + ad + ".mat");
                m.shader = Shader.Find(golge);
                if (m.HasProperty("_BaseMap")) m.SetTexture("_BaseMap", doku);
                if (m.HasProperty("_Parlak")) m.SetFloat("_Parlak", 1f);
                EditorUtility.SetDirty(m);
            }
        }

        static Weapon ElBombasiKur(Bomba bomba)
        {
            var yon = Bak(new Vector3(-0.22f, 0.86f, 0.46f), Vector3.forward);
            var dis = Dis("ElBombasi", new Vector3(0.21f, -0.08f, 0.30f), yon, 14f, new Vector3(-0.19f, -0.36f, -0.10f), Bak(Vector3.up, Vector3.left) * Quaternion.Inverse(yon),
                m => Parca(m, "Bomba"), ("Kabza_SagEl", Vector3.zero));
            var g = new GameObject("ElBombasi");
            var ic = new GameObject("Model").transform;
            ic.SetParent(g.transform, false);
            ic.localRotation = yon;
            var gorsel = Parca(ic, "Bomba");
            El(ic, "Kabza_SagEl", Vector3.zero);
            Yaz(g.AddComponent<ElBombasi>(), s =>
            {
                Temel(s, "El Bombası", dis, new Vector3(0.19f, -0.21f, 0.46f));
                Atis(s, false, 1.2f, 1, 7, 0.75f, 0f, 0f, -4.2f, -330f, new Vector3(0.17f, -0.24f, 0.44f), 0f);
                Sesler(s, "BombaAt", null);
                Koy(s, "bombaPrefab", bomba);
                Koy(s, "gorsel", gorsel);
            });
            return Kaydet(g, "Prefabs/ElBombasi").GetComponent<Weapon>();
        }

        static Bomba BombaKur()
        {
            var g = new GameObject("Bomba");
            var m = Parca(g.transform, "Bomba", new Vector3(0f, 0f, -0.12f));   // ağırlık kafada
            m.GetComponent<Renderer>().shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            var kafa = g.AddComponent<CapsuleCollider>();
            (kafa.direction, kafa.radius, kafa.height, kafa.center) = (2, 0.042f, 0.13f, new Vector3(0f, 0f, 0.085f));
            var sap = g.AddComponent<CapsuleCollider>();
            (sap.direction, sap.radius, sap.height, sap.center) = (2, 0.018f, 0.24f, new Vector3(0f, 0f, -0.10f));
            var rb = g.AddComponent<Rigidbody>();
            (rb.mass, rb.angularDamping, rb.linearDamping) = (0.6f, 1.6f, 0.12f);
            rb.interpolation = RigidbodyInterpolation.Interpolate;
            rb.collisionDetectionMode = CollisionDetectionMode.ContinuousDynamic;
            var ses = g.AddComponent<AudioSource>();
            (ses.playOnAwake, ses.spatialBlend, ses.minDistance, ses.maxDistance) = (false, 1f, 2f, 45f);
            Yaz(g.AddComponent<Bomba>(), s =>
            {
                Koy(s, "govde", rb);
                Koy(s, "ses", ses);
                Koy(s, "sekme", Ses("BombaSek"));
                Koy(s, "patlama", Ses("BombaPatla"));
            });
            return Kaydet(g, "Prefabs/Bomba").GetComponent<Bomba>();
        }

        // ------------------------------------------------------------ parçalar
        /// <summary>Uç +Z, keskin taraf veya alt -Y; ikinci yön -Y'nin baktığı yer.</summary>
        static Quaternion Bak(Vector3 uc, Vector3 alt) => Quaternion.LookRotation(uc, -alt);

        static GameObject Parca(Transform ust, string ad, Vector3 yer = default)
        {
            var k = modeller.transform.Find(ad);
            var g = new GameObject(ad);
            g.transform.SetParent(ust, false);
            g.transform.localPosition = yer;
            g.AddComponent<MeshFilter>().sharedMesh = k.GetComponent<MeshFilter>().sharedMesh;
            var r = g.AddComponent<MeshRenderer>();
            r.sharedMaterials = k.GetComponent<Renderer>().sharedMaterials.Select(m => Malzeme(m.name)).ToArray();
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return g;
        }

        static GameObject El(Transform ust, string ad, Vector3 yer)
        {
            var k = eller.transform.Find(ad);
            var kok = new GameObject(ad);           // kod bu kökü oynatır, sıfırı elin yeri değil silahtır
            kok.transform.SetParent(ust, false);
            var g = new GameObject("El");
            g.transform.SetParent(kok.transform, false);
            g.transform.localPosition = yer;
            g.AddComponent<MeshFilter>().sharedMesh = k.GetComponent<MeshFilter>().sharedMesh;
            var r = g.AddComponent<MeshRenderer>();
            r.sharedMaterials = k.GetComponent<Renderer>().sharedMaterials.Select(m => AssetDatabase.LoadAssetAtPath<Material>(Cekirdek + $"Models/Materials/{m.name}.mat")).ToArray();
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            return kok;
        }

        /// <summary>Tüfeğin namlu ucu ve alevi.</summary>
        static Transform Namlu(Transform ust, Vector3 yer, float boy)
        {
            var kaynak = AssetDatabase.LoadAssetAtPath<GameObject>(Cekirdek + "Weapons/Tufek.prefab").transform.Find("Namlu");
            var n = Object.Instantiate(kaynak.gameObject, ust).transform;
            n.name = "Namlu";
            n.localPosition = yer;
            n.localScale = Vector3.one * boy;
            return n;
        }

        static HeldModel Dis(string ad, Vector3 tutus, Quaternion yon, float durus, Vector3 sirtYer, Quaternion sirtYon, Action<Transform> kur, params (string el, Vector3 yer)[] ellerim)
        {
            var g = new GameObject(ad + "_Dis");
            var model = new GameObject("Model").transform;
            model.SetParent(g.transform, false);
            model.localRotation = yon;
            kur(model);
            foreach (var r in g.GetComponentsInChildren<Renderer>()) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            var h = g.AddComponent<HeldModel>();
            (h.holdPosition, h.stance, h.stowOnBack, h.stowPosition, h.stowRotation) = (tutus, durus, true, sirtYer, sirtYon.eulerAngles);
            h.rightHand = new HandGrip();
            h.leftHand = new HandGrip();
            foreach (var (el, yer) in ellerim)
            {
                var k = kavramalar.First(x => x.ad == el);
                Vector3 V(float[] f) => new(f[0], f[1], f[2]);
                var b = new GameObject(k.sol ? "SolTutus" : "SagTutus").transform;
                b.SetParent(model, false);
                b.localPosition = V(k.bilek) + yer;
                b.localRotation = Quaternion.LookRotation(V(k.parmak), -V(k.yuz));
                var t = k.sol ? h.leftHand : h.rightHand;
                t.wrist = b;
                t.elbow = V(k.dirsek);
                var s = k.sol ? 1f : -1f;
                t.fingers = Enumerable.Range(0, 15).Select(i => new Quaternion(-k.parmaklar[i * 4 + 1], s * k.parmaklar[i * 4 + 3], s * k.parmaklar[i * 4 + 2], k.parmaklar[i * 4])).ToArray();
            }
            return Kaydet(g, "Prefabs/" + ad + "_Dis").GetComponent<HeldModel>();
        }

        // ------------------------------------------------------------ alanlar
        static void Temel(SerializedObject s, string ad, HeldModel dis, Vector3 kalca)
        {
            s.FindProperty("displayName").stringValue = ad;
            Koy(s, "bodyModel", dis);
            s.FindProperty("hipPosition").vector3Value = kalca;
        }

        static void Atis(SerializedObject s, bool seri, float hiz, int sarjor, int yedek, float doldurma, float tepme, float yan, float geri, float kalkma, Vector3 nisan, float fov)
        {
            s.FindProperty("automatic").boolValue = seri;
            s.FindProperty("shotsPerSecond").floatValue = hiz;
            s.FindProperty("magazineSize").intValue = sarjor;
            s.FindProperty("startReserve").intValue = yedek;
            s.FindProperty("reloadTime").floatValue = doldurma;
            s.FindProperty("recoilUp").floatValue = tepme;
            s.FindProperty("recoilSide").floatValue = yan;
            s.FindProperty("kickBack").floatValue = geri;
            s.FindProperty("kickUp").floatValue = kalkma;
            s.FindProperty("aimPosition").vector3Value = nisan;
            s.FindProperty("aimFov").floatValue = fov;
        }

        static void Mermi(SerializedObject s, float hasar, float menzil, int sacma, float itme, float kalca, float nisan)
        {
            s.FindProperty("damage").floatValue = hasar;
            s.FindProperty("range").floatValue = menzil;
            s.FindProperty("pellets").intValue = sacma;
            s.FindProperty("hitForce").floatValue = itme;
            s.FindProperty("hipSpread").floatValue = kalca;
            s.FindProperty("aimSpread").floatValue = nisan;
        }

        static void Sesler(SerializedObject s, string atis, string doldur)
        {
            Koy(s, "shotSound", Ses(atis));
            if (doldur != null) Koy(s, "reloadSound", Ses(doldur));
            Koy(s, "emptySound", AssetDatabase.LoadAssetAtPath<AudioClip>(Cekirdek + "Audio/Bos.wav"));
        }

        static void NamluKoy(SerializedObject s, Transform namlu, Transform sol)
        {
            Koy(s, "muzzle", namlu);
            Koy(s, "muzzleFlash", namlu.GetChild(0).gameObject);
            Koy(s, "supportHand", sol);
        }

        static AudioClip Ses(string ad) => AssetDatabase.LoadAssetAtPath<AudioClip>(K + $"Audio/{ad}.wav");
        static void Koy(SerializedObject s, string alan, Object o) => s.FindProperty(alan).objectReferenceValue = o;

        static void Dizi(SerializedProperty p, params Object[] o)
        {
            p.arraySize = o.Length;
            for (var i = 0; i < o.Length; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = o[i];
        }

        static void Yaz(Object o, Action<SerializedObject> yaz)
        {
            var s = new SerializedObject(o);
            yaz(s);
            s.ApplyModifiedPropertiesWithoutUndo();
        }

        static GameObject Kaydet(GameObject g, string yol)
        {
            var p = PrefabUtility.SaveAsPrefabAsset(g, K + yol + ".prefab");
            Object.DestroyImmediate(g);
            return p;
        }

        // ------------------------------------------------------------ doku ve malzeme
        static void Doku()
        {
            foreach (var y in Directory.GetFiles(K + "Textures").Where(y => !y.EndsWith(".meta")).Select(y => y.Replace('\\', '/')))
            {
                var im = (TextureImporter)AssetImporter.GetAtPath(y);
                if (im.userData == "kuruldu") continue;
                im.textureType = y.Contains("_nor_gl") ? TextureImporterType.NormalMap : TextureImporterType.Default;
                im.sRGBTexture = y.Contains("_diff");
                im.maxTextureSize = y.Contains("rifle_7_62_diff") || y.Contains("rifle_7_62_nor") ? 2048 : 1024;
                im.textureCompression = TextureImporterCompression.CompressedHQ;
                im.anisoLevel = 4;
                im.userData = "kuruldu";
                im.SaveAndReimport();
            }
        }

        static Material Malzeme(string ad)
        {
            var yol = K + $"Materials/{ad}.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(yol);
            if (!m) AssetDatabase.CreateAsset(m = new Material(Shader.Find("Universal Render Pipeline/Lit")), yol);
            Texture2D D(string ek) => Directory.GetFiles(K + "Textures", ek).Select(y => AssetDatabase.LoadAssetAtPath<Texture2D>(y.Replace('\\', '/'))).FirstOrDefault();
            void Kapla(string t, string son)
            {
                m.SetTexture("_BaseMap", D(t + "_diff" + son + ".jpg"));
                m.SetTexture("_BumpMap", D(t + "_nor_gl" + son + ".jpg"));
                m.SetTexture("_MetallicGlossMap", D(t + "_maske" + son + ".png"));
                m.EnableKeyword("_NORMALMAP");
                m.EnableKeyword("_METALLICSPECGLOSSMAP");
                m.SetFloat("_Smoothness", 1f);
            }
            void Duz(Color c, float metal, float parlak)
            {
                m.SetColor("_BaseColor", c);
                m.SetFloat("_Metallic", metal);
                m.SetFloat("_Smoothness", parlak);
            }
            switch (ad)
            {
                case "CifteAhsap": Kapla("ceviz", ""); m.SetColor("_BaseColor", new Color(0.92f, 0.70f, 0.55f)); m.SetFloat("_Smoothness", 1.25f); break;
                case "CifteCelik": Duz(new Color(0.105f, 0.115f, 0.145f), 0.85f, 0.62f); break;
                case "CifteKasa": Duz(new Color(0.40f, 0.385f, 0.36f), 0.9f, 0.55f); break;
                case "CifteSari": Duz(new Color(0.78f, 0.57f, 0.27f), 0.95f, 0.66f); break;
                case "CifteFisek": Duz(new Color(0.55f, 0.035f, 0.03f), 0f, 0.42f); break;
                case "bolt_action_rifle_7_62_accesories_glass": Duz(new Color(0.03f, 0.05f, 0.07f), 0.2f, 0.95f); break;
                default: Kapla(ad, ad.StartsWith("sledge") || ad.StartsWith("stick") ? "_1k" : "_2k"); break;
            }
            EditorUtility.SetDirty(m);
            return m;
        }
    }
}
