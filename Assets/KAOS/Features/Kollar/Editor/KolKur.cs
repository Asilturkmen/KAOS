using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using UnityEditor;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Kaos.Kollar
{
    /// <summary>
    /// Kolların malzemesini, prefab'ını ve tutuş listesini kurar. Tutuş tablosu yalnız avucun yerini ve yönünü söyler;
    /// avuç eşyanın yüzeyine oturtulur, parmaklar değene kadar kapatılır.
    /// </summary>
    public static class KolKur
    {
        const string K = "Assets/KAOS/Features/Kollar/";
        const float ParmakKalinligi = 0.0078f;

        class Tutus
        {
            public Vector3 Avuc, Yuz, Bas, Dirsek;
            /// <summary>Parmakların en çok bükülmesi. Sabit olan parmak yüzeye göre kapanmaz (tetik parmağı).</summary>
            public (float a, float b, float c)[] Kivrim = { (80, 95, 60), (80, 98, 62), (82, 98, 62), (84, 98, 60) };
            public float[] Acik = { 3, 0, -3, -7 };
            public bool TetikParmagi;
            /// <summary>Baş parmak eşyayı öteki yandan sarar: avucun altına dönme, öne yatma ve son iki boğumun en çok kapanması.</summary>
            public (float karsi, float ileri, float b, float c) Sar = (12, 0, 45, 60);
        }

        static Vector3 V(float x, float y, float z) => new(x, y, z);

        static readonly Dictionary<string, Tutus> Tablo = new()
        {
            ["Tufek_SagEl"] = new() { Avuc = V(.021f, -.075f, -.050f), Yuz = V(-.86f, .05f, .50f), Bas = V(0, .96f, .26f), Dirsek = V(.35f, -.42f, -.80f), TetikParmagi = true },
            ["Tufek_SolEl"] = new() { Avuc = V(-.012f, -.010f, .270f), Yuz = V(.60f, .79f, -.02f), Bas = V(-.45f, .35f, .82f), Dirsek = V(-.46f, -.60f, -.65f) },
            ["Tabanca_SagEl"] = new() { Avuc = V(.020f, -.050f, -.052f), Yuz = V(-.86f, .05f, .50f), Bas = V(0, .96f, .26f), Dirsek = V(.30f, -.50f, -.80f), TetikParmagi = true },
            ["Tabanca_SolEl"] = new() { Avuc = V(-.036f, -.060f, -.020f), Yuz = V(.86f, .05f, .50f), Bas = V(-.05f, .88f, .46f), Dirsek = V(-.44f, -.50f, -.74f) },
            ["Dipcik_SagEl"] = new() { Avuc = V(.0225f, -.004f, -.012f), Yuz = V(-.95f, .28f, .10f), Bas = V(0, .42f, .90f), Dirsek = V(.36f, -.42f, -.83f), TetikParmagi = true },
            ["Kundak_SolEl"] = new() { Avuc = V(-.012f, -.025f, 0), Yuz = V(.55f, .83f, -.02f), Bas = V(-.45f, .35f, .82f), Dirsek = V(-.46f, -.60f, -.65f) },
            ["Kabza_SagEl"] = new() { Avuc = V(.0185f, .004f, 0), Yuz = V(-.96f, -.28f, 0), Bas = V(0, 0, 1), Dirsek = V(.45f, .10f, -.88f) },
            ["Kabza_SolEl"] = new() { Avuc = V(-.0185f, .004f, 0), Yuz = V(.96f, -.28f, 0), Bas = V(0, 0, 1), Dirsek = V(-.45f, .10f, -.88f) },
            ["Bardak_SagEl"] = new() { Avuc = V(.044f, 0, -.016f), Yuz = V(-.90f, 0, .43f), Bas = V(0, 1, 0), Dirsek = V(.42f, -.55f, -.72f), Sar = (20, 10, 35, 45) },
            ["FincanKucuk_SagEl"] = new() { Avuc = V(.032f, 0, -.018f), Yuz = V(-.88f, 0, .47f), Bas = V(0, 1, 0), Dirsek = V(.42f, -.55f, -.72f), Sar = (20, 10, 35, 45) },
            ["Kulp_SagEl"] = new() { Avuc = V(.022f, 0, -.020f), Yuz = V(-.80f, 0, .60f), Bas = V(0, 1, .05f), Dirsek = V(.40f, -.50f, -.77f) },
            ["Sap_SagEl"] = new() { Avuc = V(.018f, -.008f, 0), Yuz = V(-.90f, .43f, 0), Bas = V(0, .12f, 1), Dirsek = V(.36f, -.42f, -.83f) },
        };

        /// <summary>El noktası olmayan, silahın oynarken kullandığı tutuşlar: ad, eşya, dayandığı parça, tutuş.</summary>
        static readonly (string ad, string esya, string parca, bool sol, Tutus t)[] Ekler =
        {
            ("Tufek_Sarjor_SolEl", "Core/Weapons/Tufek", "Tufek_Sarjor", true, new() { Yuz = V(.90f, .10f, .43f), Bas = V(-.1f, .93f, .35f), Dirsek = V(-.40f, -.70f, -.60f) }),
            ("Tabanca_Sarjor_SolEl", "Core/Weapons/Tabanca", "Tabanca_Sarjor", true, new() { Yuz = V(.88f, .15f, .45f), Bas = V(-.1f, .93f, .35f), Dirsek = V(-.40f, -.70f, -.60f) }),
            ("Surgu_SagEl", "Features/Silahlar/Prefabs/Nisanci", "Nisanci_Kol", false, new() { Yuz = V(-.45f, -.80f, .40f), Bas = V(-.35f, .45f, .82f), Dirsek = V(.55f, -.35f, -.75f), Kivrim = new[] { (42f, 58f, 34f), (46f, 60f, 36f), (52f, 64f, 38f), (58f, 66f, 40f) }, Sar = (15, 10, 35, 40) }),
            ("Fisek_SagEl", "Features/Silahlar/Prefabs/Cifte", "Cifte_Fisek", false, new() { Yuz = V(-.55f, -.83f, 0), Bas = V(-.2f, .1f, .97f), Dirsek = V(.50f, -.45f, -.75f), Kivrim = new[] { (48f, 62f, 40f), (52f, 66f, 42f), (70f, 85f, 55f), (74f, 88f, 55f) }, Sar = (20, 12, 35, 40) }),
        };

        /// <summary>Direksiyon tutuşu (x sağ, +y sürücüye, +z çemberin üstü). Bütün araçların çemberi aynı ölçüdedir, E93'ünkü örnek alınır.</summary>
        static readonly (string ad, bool sol, Tutus t)[] Direksiyon =
        {
            ("Direksiyon_SagEl", false, new() { Avuc = V(.184f, .008f, .062f), Yuz = V(-.88f, -.44f, -.16f), Bas = V(-.22f, .06f, .97f), Dirsek = V(.30f, .80f, -.52f), Sar = (14, 6, 40, 45) }),
            ("Direksiyon_SolEl", true, new() { Avuc = V(-.184f, .008f, .062f), Yuz = V(.88f, -.44f, -.16f), Bas = V(.22f, .06f, .97f), Dirsek = V(-.30f, .80f, -.52f), Sar = (14, 6, 40, 45) }),
        };

        [MenuItem("KAOS/Kolları kur")]
        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            Ice();
            var prefab = Prefab();
            var rapor = new StringBuilder();
            var liste = Tutuslar(prefab, rapor);
            Baslangic(prefab, liste);
            AssetDatabase.SaveAssets();
            return rapor.ToString();
        }

        static void Ice()
        {
            var m = (ModelImporter)AssetImporter.GetAtPath(K + "Models/KollarV2.fbx");
            m.animationType = ModelImporterAnimationType.Generic;   // None deri bağını da atar
            m.avatarSetup = ModelImporterAvatarSetup.NoAvatar;
            m.importAnimation = m.importCameras = m.importLights = m.importBlendShapes = false;
            m.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            m.importNormals = ModelImporterNormals.Import;
            m.importTangents = ModelImporterTangents.CalculateMikk;
            m.optimizeGameObjects = false;
            m.isReadable = true;
            m.SaveAndReimport();
            foreach (var ad in new[] { "TenV2", "TenNormalV2", "TenMaskeV2", "DokumaV2", "DokumaNormalV2", "DokumaMaskeV2", "EldivenV2", "EldivenNormalV2" })
            {
                var t = (TextureImporter)AssetImporter.GetAtPath(K + $"Textures/V2/{ad}.png");
                t.textureType = ad.Contains("Normal") ? TextureImporterType.NormalMap : TextureImporterType.Default;
                t.sRGBTexture = !ad.Contains("Maske") && !ad.Contains("Normal");
                t.maxTextureSize = ad is "TenV2" or "TenNormalV2" ? 4096 : 2048;
                t.textureCompression = TextureImporterCompression.CompressedHQ;
                t.anisoLevel = 8;
                t.mipmapEnabled = t.streamingMipmaps = true;
                t.SaveAndReimport();
            }
        }

        static Material Malzeme(string ad, string doku, bool deri, float kabart, float puruz, bool maske = true)
        {
            var yol = K + $"Materials/{ad}.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(yol);
            if (m == null) AssetDatabase.CreateAsset(m = new Material(Shader.Find("Kaos/Kol")), yol);
            Texture2D T(string d) => AssetDatabase.LoadAssetAtPath<Texture2D>(K + $"Textures/V2/{doku}{d}V2.png");
            m.SetTexture("_BaseMap", T(""));
            m.SetTexture("_BumpMap", T("Normal"));
            if (maske) m.SetTexture("_MaskMap", T("Maske"));
            m.SetFloat("_BumpScale", kabart);
            m.SetFloat("_Deri", deri ? 1f : 0f);
            m.SetFloat("_Puruz", puruz);
            EditorUtility.SetDirty(m);
            return m;
        }

        static GameObject Prefab()
        {
            var g = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/KollarV2.fbx"));
            g.name = "KolModeli";
            foreach (var r in g.GetComponentsInChildren<SkinnedMeshRenderer>())
            {
                r.sharedMaterials = r.sharedMaterials.Select(m => m.name.StartsWith("Ten") ? Malzeme("KolTenV2", "Ten", true, 0.8f, 1f) : Malzeme("KolDokumaV2", "Dokuma", false, 0.8f, 1f)).ToArray();
                r.quality = SkinQuality.Bone4;
                r.updateWhenOffscreen = true;
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            }
            var p = PrefabUtility.SaveAsPrefabAsset(g, K + "Models/KolModeli.prefab");
            Object.DestroyImmediate(g);
            return p;
        }

        [Serializable] class ElTutuslari { public Kavrama[] liste; }

        /// <summary>Elle pozlanmış tutuşlar (ArtSource/kollar_v2/KavramalarV2.json) kendiliğinden kapanan parmakların yerine geçer.</summary>
        static void ElleVerilen(List<Kavrama> bulunan, StringBuilder rapor)
        {
            var verilen = JsonUtility.FromJson<ElTutuslari>(File.ReadAllText("ArtSource/kollar_v2/KavramalarV2.json")).liste.ToDictionary(k => k.ad);
            foreach (var (eski, yeni) in new[] { ("Tufek_SagEl", "Tufek_Tetik_SagEl"), ("Tufek_SolEl", "Tufek_Yan_SolEl"), ("Tabanca_SagEl", "Tabanca_SagEl_V2"), ("Tabanca_SolEl", "Tabanca_SolEl_V2"), ("Tufek_Sarjor_SolEl", "Tufek_Sarjor_V2_SolEl"), ("Tabanca_Sarjor_SolEl", "Tabanca_Sarjor_V2_SolEl") })
                for (var i = 0; i < bulunan.Count; i++)
                    if (bulunan[i].ad == eski || bulunan[i].ad.EndsWith("/" + eski)) { bulunan[i] = Kopya(verilen[yeni], bulunan[i].ad); rapor.AppendLine(bulunan[i].ad + " elle: " + yeni); }
            // Şarjör tutuşu eski modelin sıfır noktasına göre verildi; yeni modelde parçanın ekseni kendi üstünde
            foreach (var silah in new[] { "Tufek", "Tabanca" })
            {
                var eksen = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/KAOS/Core/Weapons/{silah}.prefab").GetComponentsInChildren<Transform>(true).First(t => t.name == silah + "_Sarjor").localPosition;
                foreach (var k in bulunan.Where(k => k.ad == silah + "_Sarjor_SolEl")) k.bilek -= eksen;
            }
            foreach (var ad in new[] { "Tufek_Duz_SagEl", "Tufek_Kurma_SolEl", "Tabanca_Surgu_SolEl" }) bulunan.Add(verilen[ad]);
        }

        static void Baslangic(GameObject model, KavramaListesi liste)
        {
            var yol = K + "Resources/KaosFeatures/Kollar.prefab";
            var g = new GameObject("Kollar");
            foreach (var b in new MonoBehaviour[] { g.AddComponent<Kollar>(), g.AddComponent<SurusKollari>() })
            {
                var so = new SerializedObject(b);
                so.FindProperty("model").objectReferenceValue = model;
                so.FindProperty("kavramalar").objectReferenceValue = liste;
                so.FindProperty("eldiven").objectReferenceValue = Malzeme("KolEldivenV2", "Eldiven", false, 0.8f, 0.8f, false);
                so.ApplyModifiedPropertiesWithoutUndo();
            }
            PrefabUtility.SaveAsPrefabAsset(g, yol);
            Object.DestroyImmediate(g);
        }

        static KavramaListesi Tutuslar(GameObject model, StringBuilder rapor)
        {
            var bulunan = new List<Kavrama>();
            var prefablar = AssetDatabase.FindAssets("t:Prefab", new[] { "Assets/KAOS" }).Select(AssetDatabase.GUIDToAssetPath).Select(AssetDatabase.LoadAssetAtPath<GameObject>).Where(p => p.GetComponent<HandItem>()).OrderBy(p => p.name).ToList();
            foreach (var p in prefablar)
            {
                var esya = Sahne(p, out var carpan);
                try
                {
                    foreach (var f in esya.GetComponentsInChildren<MeshFilter>(true).Where(f => ElMi(f)))
                    {
                        if (!Tablo.TryGetValue(f.sharedMesh.name, out var t)) { rapor.AppendLine("TUTUŞ YOK: " + p.name + " " + f.sharedMesh.name); continue; }
                        var k = Sigdir(model, f.transform, t, f.sharedMesh.name.EndsWith("_SolEl"), null, rapor, p.name + "/" + f.sharedMesh.name);
                        bulunan.Add(k);
                        if (bulunan.All(x => x.ad != f.sharedMesh.name)) bulunan.Add(Kopya(k, f.sharedMesh.name));
                    }
                    foreach (var e in Ekler.Where(e => AssetDatabase.GetAssetPath(p) == $"Assets/KAOS/{e.esya}.prefab"))
                    {
                        var parca = esya.GetComponentsInChildren<MeshFilter>(true).First(f => f.name == e.parca);
                        bulunan.Add(Sigdir(model, parca.transform, e.t, e.sol, parca, rapor, e.ad));
                    }
                }
                finally { Object.DestroyImmediate(esya); }
            }
            var cember = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/KAOS/Features/Araclar/Models/E93.fbx").GetComponentsInChildren<MeshFilter>(true).First(f => f.name == "E93_Direksiyon");
            var gecici = new GameObject("Direksiyon");
            gecici.AddComponent<MeshFilter>().sharedMesh = cember.sharedMesh;
            var direksiyon = Sahne(gecici, out _);
            try { foreach (var d in Direksiyon) bulunan.Add(Sigdir(model, direksiyon.transform, d.t, d.sol, null, rapor, d.ad)); }
            finally { Object.DestroyImmediate(direksiyon); Object.DestroyImmediate(gecici); }
            var yol = K + "Models/Kavramalar.asset";
            var liste = AssetDatabase.LoadAssetAtPath<KavramaListesi>(yol);
            if (liste == null) AssetDatabase.CreateAsset(liste = ScriptableObject.CreateInstance<KavramaListesi>(), yol);
            ElleVerilen(bulunan, rapor);
            liste.liste = bulunan.ToArray();
            EditorUtility.SetDirty(liste);
            AssetDatabase.SaveAssets();   // diske yazılmadan prefab onu boş görür
            return liste;
        }

        static Kavrama Kopya(Kavrama k, string ad) => new() { ad = ad, sol = k.sol, bilek = k.bilek, yon = k.yon, dirsek = k.dirsek, parmak = k.parmak };

        static bool ElMi(MeshFilter f) => f.sharedMesh != null && (f.sharedMesh.name.EndsWith("_SagEl") || f.sharedMesh.name.EndsWith("_SolEl"));

        /// <summary>Eşyayı sahnenin çok uzağına, yüzeylerine çarpışma verip koyar.</summary>
        static GameObject Sahne(GameObject p, out int carpan)
        {
            var g = Object.Instantiate(p, new Vector3(0f, 4000f, 0f), Quaternion.identity);
            g.hideFlags = HideFlags.DontSave;
            g.SetActive(true);
            carpan = 0;
            foreach (var c in g.GetComponentsInChildren<Collider>(true)) Object.DestroyImmediate(c);
            foreach (var f in g.GetComponentsInChildren<MeshFilter>())
            {
                if (f.sharedMesh == null || ElMi(f) || f.name.StartsWith("Parlama") || f.name == "Nokta" || f.name == "Sivi") continue;
                f.gameObject.AddComponent<MeshCollider>().sharedMesh = f.sharedMesh;
                carpan++;
            }
            Physics.SyncTransforms();
            return g;
        }

        static Kavrama Sigdir(GameObject model, Transform nokta, Tutus t, bool sol, MeshFilter parca, StringBuilder rapor, string ad)
        {
            var g = Object.Instantiate(model, Vector3.zero, Quaternion.identity);
            g.hideFlags = HideFlags.DontSave;
            var sahne = nokta.root.gameObject.scene.GetPhysicsScene();
            try
            {
                var kol = new Kol(g.transform, sol);
                var sag = sol ? -1f : 1f;
                // Avuç yüzeyi: parmak kökünün biraz gerisi, elin altı
                var avucYeri = AvucYuzeyi(g, kol, sag);
                Vector3 uc3(int p) => g.transform.InverseTransformPoint(kol.Parmak(p * 3 + 2).position) + (g.transform.InverseTransformPoint(kol.Parmak(p * 3 + 2).position) - g.transform.InverseTransformPoint(kol.Parmak(p * 3 + 1).position)).normalized * 0.021f;
                var uclar = Enumerable.Range(0, 5).Select(p => kol.Parmak(p * 3 + 2).InverseTransformPoint(g.transform.TransformPoint(uc3(p)))).ToArray();

                Vector3 yuz = t.Yuz.normalized, bas = Vector3.ProjectOnPlane(t.Bas, yuz).normalized;
                var yon = Quaternion.LookRotation(bas, -yuz);
                var avuc = t.Avuc;
                if (parca != null) avuc = (ad.StartsWith("Surgu") ? Topuz(parca.sharedMesh) : parca.sharedMesh.bounds.center) + (ad.StartsWith("Tufek") ? new Vector3(0f, -0.035f, 0f) : Vector3.zero) - yuz * (ad.StartsWith("Surgu") ? 0.034f : ad.StartsWith("Fisek") ? 0.026f : 0.02f);

                Vector3 D(Vector3 v) => nokta.TransformPoint(v);
                Vector3 Y(Vector3 v) => nokta.TransformDirection(v);
                RaycastHit h = default;
                var oturdu = !ad.StartsWith("Surgu") && !ad.StartsWith("Fisek") && sahne.Raycast(D(avuc - yuz * 0.07f), Y(yuz), out h, 0.13f);
                if (oturdu) avuc = nokta.InverseTransformPoint(h.point);
                var bilek = avuc - yon * avucYeri - yuz * 0.001f;

                var parmak = Enumerable.Repeat(Quaternion.identity, 15).ToArray();
                kol.El.SetPositionAndRotation(D(bilek), nokta.rotation * yon * kolElYon(kol, g));
                var son = "";
                for (var p = 0; p < 4; p++)
                {
                    var sabit = t.TetikParmagi && p == 0;
                    var en = new[] { t.Kivrim[p].a, t.Kivrim[p].b, t.Kivrim[p].c };
                    if (sabit) en = new[] { 20f, 38f, 22f };
                    var aci = new float[3];
                    var dur = new bool[3];
                    for (var s = sabit ? 1f : 0.04f; s <= 1.001f; s += 0.02f)
                    {
                        for (var j = 0; j < 3; j++)
                        {
                            if (!dur[j]) aci[j] = en[j] * s;
                            parmak[p * 3 + j] = Bukul(sag, aci[j], j == 0 ? t.Acik[p] : 0f);
                            kol.BukTek(p * 3 + j, parmak[p * 3 + j]);
                        }
                        if (sabit) break;
                        for (var j = 0; j < 3; j++)
                        {
                            var a = kol.Parmak(p * 3 + j).position;
                            var b = j < 2 ? kol.Parmak(p * 3 + j + 1).position : kol.Parmak(p * 3 + 2).TransformPoint(uclar[p]);
                            var kalin = ParmakKalinligi * (1f - 0.1f * j);
                            if (!Degdi(sahne, Vector3.Lerp(a, b, 0.25f), b, kalin)) continue;
                            for (var i = 0; i <= j; i++) dur[i] = true;
                        }
                        if (dur[2]) break;
                    }
                    son += $" {aci[0]:0}/{aci[1]:0}/{aci[2]:0}{(dur[2] ? "" : dur[0] ? "*" : "-")}";
                }
                son += BasParmak(kol, t, sag, sahne, uclar[4], parmak);
                rapor.AppendLine($"{ad} avuc {(oturdu ? "oturdu" : "BOŞTA")}{son}");
                return new Kavrama { ad = ad, sol = sol, bilek = bilek, yon = yon, dirsek = t.Dirsek.normalized, parmak = parmak };
            }
            finally { Object.DestroyImmediate(g); }
        }

        static Quaternion kolElYon(Kol k, GameObject g) => elYonleri.TryGetValue(k.Sol, out var q) ? q : elYonleri[k.Sol] = Quaternion.Inverse(g.transform.rotation) * AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/KolModeli.prefab").GetComponentsInChildren<Transform>().First(t => t.name == (k.Sol ? "hand_l" : "hand_r")).rotation;
        static readonly Dictionary<bool, Quaternion> elYonleri = new();

        /// <summary>Durağan duruşta parmak yana (x), avuç aşağı bakar: bükülme z, açılma y ekseninde.</summary>
        static Quaternion Bukul(float sag, float derece, float acik) => Quaternion.AngleAxis(-derece * sag, Vector3.forward) * Quaternion.AngleAxis(-acik * sag, Vector3.up);

        /// <summary>Baş parmak bilek tarafından aşağı iner, değene kadar eşyaya yaklaşır, sonra uçtaki iki boğumu kapanır. İşaret ve orta parmağın içinden geçmez.</summary>
        static string BasParmak(Kol kol, Tutus t, float sag, PhysicsScene sahne, Vector3 uc, Quaternion[] parmak)
        {
            var engel = new List<GameObject>();
            for (var i = 0; i < 6; i++)
            {
                var a = kol.Parmak(i).position;
                var b = i % 3 < 2 ? kol.Parmak(i + 1).position : a + (a - kol.Parmak(i - 1).position).normalized * 0.021f;
                for (var n = 0; n < 4; n++)
                {
                    var e = new GameObject("engel") { hideFlags = HideFlags.DontSave };
                    e.transform.position = Vector3.Lerp(a, b, (n + 0.5f) / 4f);
                    e.AddComponent<SphereCollider>().radius = 0.0075f;
                    engel.Add(e);
                }
            }
            Physics.SyncTransforms();
            const float r = ParmakKalinligi * 1.15f;
            Quaternion Kok(float z) => Quaternion.AngleAxis(t.Sar.karsi, Vector3.right) * Quaternion.AngleAxis(-t.Sar.ileri * sag, Vector3.up) * Quaternion.AngleAxis(z * sag, Vector3.forward);
            void Ver(int j, Quaternion q) { parmak[12 + j] = q; kol.BukTek(12 + j, q); }
            Vector3 P(int j) => j < 3 ? kol.Parmak(12 + j).position : kol.Parmak(14).TransformPoint(uc);
            bool Seg(int j) => Degdi(sahne, Vector3.Lerp(P(j), P(j + 1), 0.35f), P(j + 1), r);
            Ver(1, Quaternion.identity);
            Ver(2, Quaternion.identity);
            float kokAci = -70f, b1 = 0f, c1 = 0f;
            for (; kokAci < 15f; kokAci += 1.5f)
            {
                Ver(0, Kok(kokAci));
                if (Seg(1) || Seg(2)) break;
            }
            for (; b1 < t.Sar.b; b1 += 1.5f)
            {
                Ver(1, Quaternion.AngleAxis(b1 * sag, Vector3.forward));
                if (Seg(1) && b1 > 0f || Seg(2)) break;
            }
            for (; c1 < t.Sar.c; c1 += 1.5f)
            {
                Ver(2, Quaternion.AngleAxis(c1 * sag, Vector3.forward));
                if (Seg(2)) break;
            }
            foreach (var e in engel) Object.DestroyImmediate(e);
            return $" | baş {kokAci:0}/{b1:0}/{c1:0}";
        }

        /// <summary>Sürgü kolunun ucundaki topuz: en sağdaki köşelerin ortası.</summary>
        static Vector3 Topuz(Mesh m)
        {
            var v = m.vertices.Where(p => p.x > m.bounds.max.x - 0.012f).ToArray();
            return v.Aggregate(Vector3.zero, (a, b) => a + b) / v.Length;
        }

        static readonly Collider[] degen = new Collider[4];
        static bool Degdi(PhysicsScene s, Vector3 a, Vector3 b, float r) => s.OverlapCapsule(a, b, r, degen, ~0, QueryTriggerInteraction.Ignore) > 0;

        static Vector3 AvucYuzeyi(GameObject g, Kol kol, float sag)
        {
            var r = g.GetComponentsInChildren<SkinnedMeshRenderer>().First(x => x.name == "TenV2");
            var m = new Mesh();
            r.BakeMesh(m, true);
            var orta = kol.DuraganBilek + new Vector3(0.066f * sag, 0f, 0.004f);
            var alt = float.MaxValue;
            foreach (var v in m.vertices)
            {
                var p = g.transform.InverseTransformPoint(r.transform.TransformPoint(v));
                if (Mathf.Abs(p.x - orta.x) < 0.014f && Mathf.Abs(p.z - orta.z) < 0.02f) alt = Mathf.Min(alt, p.y);
            }
            Object.DestroyImmediate(m);
            return new Vector3(0.066f * sag, alt - kol.DuraganBilek.y, 0.004f);
        }
    }
}
