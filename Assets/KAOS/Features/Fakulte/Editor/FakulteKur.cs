using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.Fakulte.Editor
{
    /// <summary>
    /// Models, Textures ve Data klasörlerinden fakültenin malzemelerini ve prefab'ını baştan kurar (KAOS > Fakülteyi Kur).
    /// Hepsi ArtSource/fakulte içindeki betiklerle üretilir; prefab'ı elle düzenleme, bir sonraki kurulumda silinir.
    /// </summary>
    public static class FakulteKur
    {
        const string K = "Assets/KAOS/Features/Fakulte/", Cekirdek = "Assets/KAOS/Core/";
        // plan.py YER = (-69.1, 61.5, 21.4 derece); kampüsün kaydırması (303, 120)
        static readonly Vector3 Yer = new(-69.1f + 303f, 0f, 61.5f + 120f);
        const float Aci = 21.4f;

        [MenuItem("KAOS/Fakülteyi Kur")] public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            foreach (var d in new[] { "Materials", "Prefabs", "Resources/KaosFeatures" }) Directory.CreateDirectory(K + d);
            Modeller();
            Dokular();
            var veri = JsonUtility.FromJson<Veri>(File.ReadAllText(K + "Data/Fakulte.json"));
            var ic = Malzeme("IcMekan", "Kaos/IcMekan");
            ic.SetTexture("_Doku", Doku("Fakulte"));
            ic.SetTexture("_Isik", Doku("Isik"));
            ic.SetVector("_Yer", new Vector4(Yer.x, Yer.z, Mathf.Cos(Aci * Mathf.Deg2Rad), Mathf.Sin(Aci * Mathf.Deg2Rad)));
            ic.SetVector("_Alan", new Vector4(veri.alan[0], veri.alan[1], veri.alan[2], veri.alan[3]));
            ic.SetVector("_Kat", new Vector4(veri.kat[0].alt, veri.kat[1].alt, veri.kat[2].alt, 0f));
            EditorUtility.SetDirty(ic);
            var cam = Malzeme("IcCam", "Kaos/IcCam");
            var ogrenci = OgrenciKur();

            var kok = new GameObject("Fakulte");
            kok.transform.SetPositionAndRotation(Yer, Quaternion.Euler(0f, -Aci, 0f));
            var f = kok.AddComponent<Fakulte>();
            var kabuk = AssetDatabase.LoadAllAssetsAtPath(K + "Models/Ic.fbx").OfType<Mesh>().ToDictionary(m => m.name);
            var bolgeler = new List<Bolge>();
            foreach (var b in veri.bolge)
            {
                var g = Nesne(b.kod, kok.transform, kabuk[b.kod], ic);
                g.AddComponent<MeshCollider>().sharedMesh = kabuk[b.kod + "_C"];
                var c = g.AddComponent<Bolge>();
                Yaz(c, s => { s.FindProperty("kabuk").objectReferenceValue = g.GetComponent<MeshRenderer>(); s.FindProperty("kod").stringValue = b.kod; });
                bolgeler.Add(c);
            }
            var kanat = AssetDatabase.LoadAllAssetsAtPath(K + "Models/Mobilya.fbx").OfType<Mesh>().ToDictionary(m => m.name);
            var kapilar = new List<Kapi>();
            foreach (var k in veri.kapi)
            {
                var g = Nesne("Kapi_" + (string.IsNullOrEmpty(k.dis) ? k.oda : k.dis), kok.transform, kanat[k.tur], ic, cam);
                g.transform.SetLocalPositionAndRotation(new Vector3(k.p[0], k.p[2], k.p[1]), Quaternion.Euler(0f, k.don, 0f));
                g.transform.localScale = new Vector3(k.en, k.boy / 2.1f, 1f);
                var kutu = g.AddComponent<BoxCollider>();
                (kutu.center, kutu.size) = (new Vector3(0.52f, 1.05f, 0f), new Vector3(1.04f, 2.1f, 0.07f));
                var kapi = g.AddComponent<Kapi>();
                Yaz(kapi, s =>
                {
                    s.FindProperty("kutu").objectReferenceValue = kutu;
                    s.FindProperty("bolge").objectReferenceValue = bolgeler.Find(b => b.Kod == k.oda);
                    s.FindProperty("disKapi").boolValue = !string.IsNullOrEmpty(k.dis);
                    s.FindProperty("acSesi").objectReferenceValue = AssetDatabase.LoadAssetAtPath<AudioClip>(K + "Audio/KapiAc.wav");
                    s.FindProperty("kapatSesi").objectReferenceValue = AssetDatabase.LoadAssetAtPath<AudioClip>(K + "Audio/KapiKapat.wav");
                });
                if (k.cift && kapilar.Count > 0 && kapilar[^1].name == g.name && kapilar.Count(x => x.name == g.name) % 2 == 1)
                {
                    var es = kapilar[^1];
                    Yaz(kapi, s => s.FindProperty("es").objectReferenceValue = es);
                    Yaz(es, s => s.FindProperty("es").objectReferenceValue = kapi);
                }
                kapilar.Add(kapi);
            }
            var bilgisayar = BilgisayarKur(kok.transform);
            Yaz(f, s =>
            {
                s.FindProperty("veri").objectReferenceValue = AssetDatabase.LoadAssetAtPath<TextAsset>(K + "Data/Fakulte.json");
                s.FindProperty("mobilya").objectReferenceValue = AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/Mobilya.fbx");
                s.FindProperty("bilgisayar").objectReferenceValue = bilgisayar;
                s.FindProperty("ogrenci").objectReferenceValue = ogrenci;
                s.FindProperty("oturma").objectReferenceValue = Klip("Sitting_Idle_Loop");
                Dizi(s.FindProperty("bolgeler"), bolgeler);
                Dizi(s.FindProperty("kapilar"), kapilar);
            });
            PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/Fakulte.prefab");
            Object.DestroyImmediate(kok);
            AssetDatabase.SaveAssets();
            return $"Fakülte: {bolgeler.Count} bölge, {kapilar.Count} kapı kanadı, {veri.yer.Length} eşya";
        }

        static void Modeller()
        {
            foreach (var ad in new[] { "Ic", "Mobilya" })
            {
                var i = (ModelImporter)AssetImporter.GetAtPath(K + "Models/" + ad + ".fbx");
                var once = EditorJsonUtility.ToJson(i);
                i.materialImportMode = ModelImporterMaterialImportMode.None;
                i.animationType = ModelImporterAnimationType.None;
                i.importAnimation = i.importCameras = i.importLights = i.importBlendShapes = i.importVisibility = i.generateSecondaryUV = i.addCollider = false;
                i.isReadable = true;   // Mobilya oyunda birleştirilir, Ic çarpışma için okunur
                i.importNormals = ModelImporterNormals.Import;
                i.importTangents = ModelImporterTangents.None;
                if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
            }
        }

        static void Dokular()
        {
            foreach (var ad in new[] { "Fakulte", "Isik" })
            {
                var i = (TextureImporter)AssetImporter.GetAtPath(K + "Textures/" + ad + ".png");
                var once = EditorJsonUtility.ToJson(i);
                var isik = ad == "Isik";
                i.sRGBTexture = !isik;
                i.mipmapEnabled = !isik;
                i.wrapMode = TextureWrapMode.Clamp;
                i.maxTextureSize = 2048;
                i.npotScale = TextureImporterNPOTScale.None;
                i.anisoLevel = isik ? 1 : 8;
                i.alphaSource = TextureImporterAlphaSource.None;
                i.textureCompression = isik ? TextureImporterCompression.CompressedHQ : TextureImporterCompression.CompressedHQ;
                if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
            }
        }

        static Texture2D Doku(string ad) => AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/" + ad + ".png");
        static AnimationClip Klip(string ad) => AssetDatabase.LoadAssetAtPath<AnimationClip>(Cekirdek + "Animations/" + ad + ".anim");

        static Material Malzeme(string ad, string golge)
        {
            var yol = K + "Materials/" + ad + ".mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(yol);
            if (m == null) AssetDatabase.CreateAsset(m = new Material(Shader.Find(golge)), yol);
            m.shader = Shader.Find(golge);
            return m;
        }

        static GameObject Nesne(string ad, Transform ust, Mesh mesh, params Material[] m)
        {
            var g = new GameObject(ad);
            g.transform.SetParent(ust, false);
            g.AddComponent<MeshFilter>().sharedMesh = mesh;
            var r = g.AddComponent<MeshRenderer>();
            r.sharedMaterials = m.Take(mesh.subMeshCount).ToArray();
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            r.lightProbeUsage = LightProbeUsage.Off;
            r.reflectionProbeUsage = ReflectionProbeUsage.Off;
            return g;
        }

        static Bilgisayar BilgisayarKur(Transform ust)
        {
            var g = new GameObject("Bilgisayar");
            g.transform.SetParent(ust, false);
            var arka = GameObject.CreatePrimitive(PrimitiveType.Quad);
            Object.DestroyImmediate(arka.GetComponent<Collider>());
            arka.name = "Zemin";
            arka.transform.SetParent(g.transform, false);
            arka.transform.localPosition = new Vector3(0f, 0f, -0.0015f);
            arka.transform.localScale = new Vector3(0.53f, 0.305f, 1f);
            var zemin = Malzeme("EkranZemin", "Universal Render Pipeline/Unlit");
            zemin.SetColor("_BaseColor", new Color(0.035f, 0.045f, 0.07f));
            var r = arka.GetComponent<MeshRenderer>();
            r.sharedMaterial = zemin;
            r.shadowCastingMode = ShadowCastingMode.Off;
            var y = new GameObject("Yazi");
            y.transform.SetParent(g.transform, false);
            y.transform.localPosition = new Vector3(-0.253f, 0.143f, -0.003f);
            var t = y.AddComponent<TextMesh>();
            (t.fontSize, t.characterSize, t.anchor, t.alignment, t.richText, t.lineSpacing) = (44, 0.0043f, TextAnchor.UpperLeft, TextAlignment.Left, true, 1f);
            y.GetComponent<MeshRenderer>().sharedMaterial = Malzeme("EkranYazi", "Kaos/IcYazi");
            var ses = g.AddComponent<AudioSource>();
            ses.clip = AssetDatabase.LoadAssetAtPath<AudioClip>(K + "Audio/Klavye.wav");
            (ses.loop, ses.playOnAwake, ses.spatialBlend, ses.volume, ses.minDistance, ses.maxDistance) = (true, false, 1f, 0.5f, 0.8f, 12f);
            var b = g.AddComponent<Bilgisayar>();
            Yaz(b, s => { s.FindProperty("yazi").objectReferenceValue = t; s.FindProperty("zemin").objectReferenceValue = r; s.FindProperty("klavye").objectReferenceValue = ses; });
            return b;
        }

        static Ogrenci OgrenciKur()
        {
            var yol = AssetDatabase.FindAssets("KaosKarakter t:Prefab", new[] { "Assets/KAOS/Core" }).Select(AssetDatabase.GUIDToAssetPath).First();
            var g = new GameObject("Ogrenci");
            var k = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(yol), g.transform);
            var karakter = k.GetComponentInChildren<KaosCharacter>();
            var govde = g.AddComponent<CapsuleCollider>();
            (govde.center, govde.radius, govde.height) = (new Vector3(0f, 0.92f, 0f), 0.27f, 1.8f);
            var o = g.AddComponent<Ogrenci>();
            var mont = new List<(Renderer r, int i)>();
            foreach (var r in k.GetComponentsInChildren<Renderer>(true))
                for (var i = 0; i < r.sharedMaterials.Length; i++) if (r.sharedMaterials[i] != null && r.sharedMaterials[i].name == "Mont") mont.Add((r, i));
            Yaz(karakter, s => s.FindProperty("selfDriven").boolValue = true);
            Yaz(o, s =>
            {
                s.FindProperty("karakter").objectReferenceValue = karakter;
                s.FindProperty("govde").objectReferenceValue = govde;
                Dizi(s.FindProperty("montlar"), mont.Select(m => (Object)m.r).ToList());
                var d = s.FindProperty("montSirasi");
                d.arraySize = mont.Count;
                for (var i = 0; i < mont.Count; i++) d.GetArrayElementAtIndex(i).intValue = mont[i].i;
                s.FindProperty("oturma").objectReferenceValue = Klip("Sitting_Idle_Loop");
                s.FindProperty("oturmaKonusma").objectReferenceValue = Klip("Sitting_Talking_Loop");
                s.FindProperty("anlatma").objectReferenceValue = Klip("Idle_Talking_Loop");
                s.FindProperty("bekleme").objectReferenceValue = Klip("Idle_FoldArms_Loop");
            });
            var p = PrefabUtility.SaveAsPrefabAsset(g, K + "Prefabs/Ogrenci.prefab");
            Object.DestroyImmediate(g);
            return p.GetComponent<Ogrenci>();
        }

        static void Yaz(Object o, System.Action<SerializedObject> is_)
        {
            var s = new SerializedObject(o);
            is_(s);
            s.ApplyModifiedPropertiesWithoutUndo();
        }

        static void Dizi<T>(SerializedProperty p, List<T> l) where T : Object
        {
            p.arraySize = l.Count;
            for (var i = 0; i < l.Count; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = l[i];
        }
    }
}
