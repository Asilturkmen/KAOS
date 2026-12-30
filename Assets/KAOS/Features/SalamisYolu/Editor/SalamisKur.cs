using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using Kaos.Kampus;
using Kaos.Minimap;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.SalamisYolu.Editor
{
    /// <summary>
    /// Models ve Data klasörlerinden Salamis Yolu prefab'ını kurar. Kampüsün malzemelerini ve ağaç/eşya modellerini paylaşır,
    /// kampüsün hiçbir dosyasını değiştirmez. Prefab'ı elle düzenleme, bir sonraki kurulumda silinir.
    /// </summary>
    public static class SalamisKur
    {
        const string K = "Assets/KAOS/Features/SalamisYolu/", Kampus = "Assets/KAOS/Features/Kampus/";
        static readonly Vector3 Kaydir = new(303f, 0f, 120f);   // kampüs metresi -> oyun

        static readonly (string ad, float x, float z, Simge simge)[] Mekanlar =
        {
            ("Crown Hotel", 654, 23, Simge.Yildiz), ("Gloria Jean's", 675, -4, Simge.Kahve), ("Barcode", 748, -98, Simge.Nokta), ("Q Bar", 772, -143, Simge.Nokta),
            ("Crash Coffee", 693, -183, Simge.Kahve), ("Okka Coffee", 893, -409, Simge.Kahve), ("Park Tiara", 855, -250, Simge.Nokta),
        };

        [MenuItem("KAOS/Salamis Yolu'nu Kur")] public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            ModelAyarla("Binalar", false);
            ModelAyarla("Zemin", true);
            ModelAyarla("Icler", false);
            ModelAyarla("Esyalar", false);
            var mal = Malzemeler();
            var kok = new GameObject("SalamisYolu");
            kok.transform.position = Kaydir;
            Zemin(Alt(kok, "Zemin"), mal);
            var ozet = Binalar(Alt(kok, "Binalar"), mal);
            ozet += Icler(Alt(kok, "Icler"), mal);
            Esya(kok, mal);
            Isaretler(kok);
            foreach (var t in kok.GetComponentsInChildren<Transform>(true)) GameObjectUtility.SetStaticEditorFlags(t.gameObject, 0);
            Directory.CreateDirectory(K + "Resources/KaosFeatures");
            PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/SalamisYolu.prefab");
            Object.DestroyImmediate(kok);
            AssetDatabase.SaveAssets();
            return ozet;
        }

        static void ModelAyarla(string ad, bool teget)
        {
            var i = (ModelImporter)AssetImporter.GetAtPath(K + "Models/" + ad + ".fbx");
            var once = EditorJsonUtility.ToJson(i);
            i.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription;
            i.animationType = ModelImporterAnimationType.None;
            i.importAnimation = i.importCameras = i.importLights = i.importBlendShapes = i.importVisibility = false;
            i.importNormals = ModelImporterNormals.Import;
            i.importTangents = teget ? ModelImporterTangents.CalculateMikk : ModelImporterTangents.None;
            i.generateSecondaryUV = i.addCollider = false;
            i.isReadable = ad == "Esyalar";   // direk ve babaların çarpışması oyun açılınca ölçeklenerek kurulur; okunamazsa build'de içinden geçilir
            i.weldVertices = true;
            i.meshCompression = ModelImporterMeshCompression.Off;
            if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
        }

        static readonly Vector4 DisAlan = new(-64f + 303f, -494f, 768f, 1114f);   // x, z, en, boy (oyun koordinatı)

        static Dictionary<string, Material> Malzemeler()
        {
            var d = AssetDatabase.FindAssets("t:Material", new[] { Kampus + "Materials" }).Select(g => AssetDatabase.LoadAssetAtPath<Material>(AssetDatabase.GUIDToAssetPath(g))).ToDictionary(m => m.name);
            // tek yeni malzeme: binaların arasındaki arsa toprağı
            Directory.CreateDirectory(K + "Materials");
            var y = K + "Materials/Toprak.mat";
            var t = AssetDatabase.LoadAssetAtPath<Material>(y);
            if (!t) { t = new Material(d["Kum"]); AssetDatabase.CreateAsset(t, y); }
            t.CopyPropertiesFromMaterial(d["Kum"]);
            Zemin(t, "AcikToprak", 0, .06f);
            t.SetColor("_BaseColor", new Color(.8f, .82f, .88f));   // uydudaki gibi griye çalan toprak
            EditorUtility.SetDirty(t);
            d["Toprak"] = t;
            var kt = d["KirmiziToprak"] = Yeni("KirmiziToprak", d["Kum"].shader.name);   // çit dibi ve çiçeklik
            kt.CopyPropertiesFromMaterial(d["Kum"]);
            Zemin(kt, "KirmiziToprak", 0, .06f);
            kt.SetColor("_BaseColor", Color.white);
            EditorUtility.SetDirty(kt);
            foreach (var (ad, doku) in new[] { ("KuruOt", "KuruOt"), ("Cimen", "Cim") })   // şehrin dışındaki arazi, göbeğin çimi
            {
                var z = d[ad] = Yeni(ad, d["Kum"].shader.name);
                z.CopyPropertiesFromMaterial(d["Kum"]);
                Zemin(z, doku, 4, .06f);
                z.SetColor("_BaseColor", Color.white);
                EditorUtility.SetDirty(z);
            }
            // şehrin dışındaki boş arazi: kampüs zeminiyle aynı dokular, kendi karışım haritası (salamis_zemin.py'deki kir_dokusu)
            var hy = K + "Textures/Dis_Kontrol.png";
            var hi = (TextureImporter)AssetImporter.GetAtPath(hy);
            var hOnce = EditorJsonUtility.ToJson(hi);
            hi.sRGBTexture = false;
            hi.alphaSource = TextureImporterAlphaSource.FromInput;
            hi.alphaIsTransparency = false;
            hi.wrapMode = TextureWrapMode.Clamp;
            hi.anisoLevel = 1;
            hi.textureCompression = TextureImporterCompression.CompressedHQ;
            if (hOnce != EditorJsonUtility.ToJson(hi)) hi.SaveAndReimport();
            var dis = d["KuruOt"];
            dis.shader = d["Zemin"].shader;
            dis.CopyPropertiesFromMaterial(d["Zemin"]);
            dis.SetTexture("_Kontrol", AssetDatabase.LoadAssetAtPath<Texture2D>(hy));
            dis.SetVector("_Alan", DisAlan);
            EditorUtility.SetDirty(dis);
            var pk = d["ParkeKoyu"] = Yeni("ParkeKoyu", d["Parke"].shader.name);   // Novel'in önündeki desenli meydan
            pk.CopyPropertiesFromMaterial(d["Parke"]);
            pk.SetColor("_BaseColor", new Color(.36f, .37f, .4f));
            EditorUtility.SetDirty(pk);
            d["Ic"] = Yeni("Ic", "Kaos/SalamisIc");
            var cam = d["IcCam"] = Yeni("IcCam", "Kaos/IcCam");   // fakültenin camı: yakından saydam, uzaktan koyu
            cam.SetColor("_Renk", new Color(.72f, .82f, .86f, .07f));
            cam.SetColor("_Uzak", new Color(.075f, .095f, .115f, 1f));
            cam.SetVector("_Aralik", new Vector4(23f, 33f, 0, 0));
            EditorUtility.SetDirty(cam);
            return d;
        }

        // Taranmış zemin dokusu, pürüz ve yüzey türü (Gorunum/Shaders/Yuzey)
        static void Zemin(Material m, string doku, int tur, float parlaklik)
        {
            Texture2D T(string ad) { var j = AssetDatabase.LoadAssetAtPath<Texture2D>(Kampus + "Textures/" + ad + ".jpg"); return j ? j : AssetDatabase.LoadAssetAtPath<Texture2D>(Kampus + "Textures/" + ad + ".png"); }
            m.SetTexture("_BaseMap", T(doku));
            if (m.HasProperty("_BumpMap")) m.SetTexture("_BumpMap", T(doku + "_NR"));
            m.SetFloat("_Tur", tur);
            m.SetFloat("_Smoothness", parlaklik);
        }

        static Material Yeni(string ad, string golgelendirici)
        {
            var y = K + "Materials/" + ad + ".mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(y);
            var g = Shader.Find(golgelendirici);
            if (!m) { m = new Material(g); AssetDatabase.CreateAsset(m, y); }
            m.shader = g;
            return m;
        }

        static Material[] Esle(MeshRenderer r, Dictionary<string, Material> mal) => r.sharedMaterials.Select(m =>
        {
            var ad = m ? m.name.Split('.')[0] : "Duvar";
            if (mal.TryGetValue(ad, out var x)) return x;
            Debug.LogError("Salamis Yolu: malzeme yok: " + ad);
            return mal["Duvar"];
        }).ToArray();

        static GameObject Alt(GameObject kok, string ad)
        {
            var g = new GameObject(ad);
            g.transform.SetParent(kok.transform, false);
            return g;
        }

        static MeshRenderer[] Model(string ad) => AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/" + ad + ".fbx").GetComponentsInChildren<MeshRenderer>(true);
        static Mesh Mesh(MeshRenderer r) => r.GetComponent<MeshFilter>().sharedMesh;

        static MeshRenderer Ciz(GameObject g, MeshRenderer kaynak, Dictionary<string, Material> mal, bool golge)
        {
            g.AddComponent<MeshFilter>().sharedMesh = Mesh(kaynak);
            var r = g.AddComponent<MeshRenderer>();
            r.sharedMaterials = Esle(kaynak, mal);
            r.shadowCastingMode = golge ? ShadowCastingMode.On : ShadowCastingMode.Off;
            return r;
        }

        // Ekranda kaplanan oran: 75 derece görüş ve lodBias 2 için istenen uzaklıktan (KampusKur ile aynı hesap)
        static float Esik(float boy, float uzaklik) => Mathf.Clamp(boy / (1.535f * uzaklik) * 2f, .0005f, .98f);

        static void Zemin(GameObject kap, Dictionary<string, Material> mal)
        {
            foreach (var r in Model("Zemin"))
            {
                var ad = r.name.Replace("Zemin_", "");
                var g = Alt(kap, ad);
                if (ad == "CARPISMA") { g.AddComponent<MeshCollider>().sharedMesh = Mesh(r); continue; }
                var q = Ciz(g, r, mal, false);
                if (!ad.StartsWith("Bordur") && !ad.StartsWith("Cizgi")) continue;
                // bordür ve çizgi 280 m'den sonra bir pikselden ince
                var b = Mesh(r).bounds.size;
                var l = g.AddComponent<LODGroup>();
                l.SetLODs(new[] { new LOD(Esik(Mathf.Max(b.x, b.z), 280f + b.magnitude * .5f), new Renderer[] { q }) });
                l.RecalculateBounds();
            }
        }

        static string Binalar(GameObject kap, Dictionary<string, Material> mal)
        {
            var hep = Model("Binalar").ToDictionary(r => r.name);
            int say = 0; long yakin = 0, uzak = 0;
            foreach (var (ad, r) in hep)
            {
                if (ad.EndsWith("_L1") || ad.EndsWith("_C")) continue;
                say++;
                var g = Alt(kap, ad);
                var b = Mesh(r).bounds.size;
                float boy = Mathf.Max(b.x, b.y, b.z), sinir = ad.StartsWith("DIREK") ? 320f : boy < 6f ? 150f : boy < 25f ? 900f : 4000f;
                float d0 = Esik(boy, Mathf.Clamp(boy * 1.7f, 26f, 60f)), d1 = Esik(boy, sinir);
                var a = Ciz(Alt(g, "Yakin"), r, mal, !ad.StartsWith("DIREK"));
                yakin += Mesh(r).GetTotalTriangles();
                var l = g.AddComponent<LODGroup>();
                if (hep.TryGetValue(ad + "_L1", out var u))
                {
                    uzak += Mesh(u).GetTotalTriangles();
                    l.SetLODs(new[] { new LOD(Mathf.Max(d0, d1 * 1.5f), new Renderer[] { a }), new LOD(d1, new Renderer[] { Ciz(Alt(g, "Uzak"), u, mal, false) }) });
                }
                else l.SetLODs(new[] { new LOD(d1, new Renderer[] { a }) });
                l.RecalculateBounds();
                if (hep.TryGetValue(ad + "_C", out var c)) g.AddComponent<MeshCollider>().sharedMesh = Mesh(c);
            }
            return $"Salamis Yolu kuruldu: {say} yapı, yakın {yakin / 1000}k, uzak {uzak / 1000}k üçgen";
        }

        /// <summary>Gezilen dükkânların içi. Çizimi DukkanIci uzaklığa göre açar, çarpışması hep durur.</summary>
        static string Icler(GameObject kap, Dictionary<string, Material> mal)
        {
            var hep = Model("Icler").ToDictionary(r => r.name);
            var odalar = new List<Renderer>();
            long ucgen = 0;
            foreach (var (ad, r) in hep)
            {
                if (ad.EndsWith("_C")) continue;
                var g = Alt(kap, ad);
                odalar.Add(Ciz(g, r, mal, false));
                ucgen += Mesh(r).GetTotalTriangles();
                if (hep.TryGetValue(ad + "_C", out var c)) g.AddComponent<MeshCollider>().sharedMesh = Mesh(c);
            }
            var so = new SerializedObject(kap.AddComponent<DukkanIci>());
            var p = so.FindProperty("odalar");
            p.arraySize = odalar.Count;
            for (int i = 0; i < odalar.Count; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = odalar[i];
            so.ApplyModifiedPropertiesWithoutUndo();
            return $", {odalar.Count} dükkân içi {ucgen / 1000}k üçgen";
        }

        static long GetTotalTriangles(this Mesh m) { long n = 0; for (int i = 0; i < m.subMeshCount; i++) n += m.GetIndexCount(i) / 3; return n; }

        /// <summary>Ağaç, lamba, çöp ve bank: kampüsün toplu çizicisi kendi yerleşimimizle. Kampüste olmayan türler Models/Esyalar'dan gelir.</summary>
        static void Esya(GameObject kok, Dictionary<string, Material> mal)
        {
            var asil = AssetDatabase.LoadAssetAtPath<GameObject>(Kampus + "Resources/KaosFeatures/Kampus.prefab").GetComponentInChildren<KampusCizer>(true);
            var alan = typeof(KampusCizer).GetField("turler", BindingFlags.NonPublic | BindingFlags.Instance);
            var hazir = ((KampusCizer.Tur[])alan.GetValue(asil)).ToDictionary(t => t.ad);
            var agac = AssetDatabase.LoadAssetAtPath<GameObject>(Kampus + "Models/Agaclar.fbx").GetComponentsInChildren<MeshRenderer>(true).ToDictionary(r => r.name);
            var ozel = Model("Esyalar").ToDictionary(r => r.name);
            var liste = new List<KampusCizer.Tur>();
            foreach (var ad in File.ReadAllLines(K + "Data/Yerlesim_turler.txt").Where(a => a.Length > 0))
            {
                if (hazir.TryGetValue(ad, out var t)) liste.Add(t);
                else if (agac.ContainsKey(ad + "_L0")) liste.Add(AgacTuru(ad, agac, mal));
                else if (ozel.ContainsKey(ad)) liste.Add(EsyaTuru(ad, ozel, mal));
                else Debug.LogError("Salamis Yolu: tanınmayan tür " + ad);
            }
            var c = Alt(kok, "Bitki ve Esya").AddComponent<KampusCizer>();
            alan.SetValue(c, liste.ToArray());
            var so = new SerializedObject(c);
            so.FindProperty("yerlesim").objectReferenceValue = AssetDatabase.LoadAssetAtPath<TextAsset>(K + "Data/Yerlesim.bytes");
            so.ApplyModifiedPropertiesWithoutUndo();
        }

        static KampusCizer.Duzey Duzey(MeshRenderer r, Dictionary<string, Material> mal, float uzaklik) => new()
        {
            mesh = Mesh(r), uzaklik = uzaklik,
            malzeme = r.sharedMaterials.Select(m => m.name.Split('.')[0]).Select(a => mal[a == "Duvar" ? "DuvarEsya" : a]).ToArray(),
        };

        // kampüste dikili olmayan ağaçlar; uzaklıklar KampusKur.Uzaklik ile aynı
        static KampusCizer.Tur AgacTuru(string ad, Dictionary<string, MeshRenderer> m, Dictionary<string, Material> mal)
        {
            bool ot = ad.StartsWith("cayir") || ad.StartsWith("ot") || ad.StartsWith("cicek");
            var d = new List<KampusCizer.Duzey> { Duzey(m[ad + "_L0"], mal, ot ? 12 : 32), Duzey(m[ad + "_L1"], mal, ot ? 34 : 85) };
            if (m.TryGetValue(ad + "_L2", out var uzak)) d.Add(Duzey(uzak, mal, 1500));
            var govde = ad.Split('_')[0] switch { "okaliptus" => new Vector3(.4f, 6f), "kazuarina" => new Vector3(.24f, 5f), "topficus" => new Vector3(.12f, 2f), "dut" => new Vector3(.2f, 2f), "hurma" => new Vector3(.4f, 4f), _ => Vector3.zero };
            return new KampusCizer.Tur { ad = ad, duzey = d.ToArray(), golge = Duzey(m[ad + "_L1"], mal, ot ? 0 : 54), govde = govde };
        }

        static KampusCizer.Tur EsyaTuru(string ad, Dictionary<string, MeshRenderer> m, Dictionary<string, Material> mal)
        {
            bool direk = ad.StartsWith("kobra");
            return new KampusCizer.Tur
            {
                ad = ad, golge = Duzey(m[ad + "_L1"], mal, direk ? 54 : 30), carpisma = Mesh(m[ad + "_C"]),
                duzey = new[] { Duzey(m[ad], mal, direk ? 26 : 16), Duzey(m[ad + "_L1"], mal, direk ? 320 : 110) },
            };
        }

        static void Isaretler(GameObject kok)
        {
            var so = new SerializedObject(kok.AddComponent<SalamisYolu>());
            var p = so.FindProperty("mekanlar");
            p.arraySize = Mekanlar.Length;
            for (int i = 0; i < Mekanlar.Length; i++)
            {
                var (ad, x, z, simge) = Mekanlar[i];
                var e = p.GetArrayElementAtIndex(i);
                e.FindPropertyRelative("ad").stringValue = ad;
                e.FindPropertyRelative("yer").vector3Value = new Vector3(x, 0, z);
                e.FindPropertyRelative("simge").enumValueIndex = (int)simge;
            }
            so.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
