using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using Kaos.Araclar;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace Kaos.Kumarhane.Editor
{
    /// <summary>
    /// Kumarhanenin oynanan kısmını kurar: KAOS > Kumarhaneyi Kur. Yerler Ekor'un Data/EkorIc.json dosyasından gelir, önce
    /// KAOS > Ekor'u Kur çalışmış olmalı. Prefab'ı elle düzenleme, bir sonraki kurulumda silinir.
    /// </summary>
    public static class KumarhaneKur
    {
        const string K = "Assets/KAOS/Features/Kumarhane/", Ekor = "Assets/KAOS/Features/Ekor/", Cekirdek = "Assets/KAOS/Core/";

#pragma warning disable 0649
        [Serializable] class Plan { public Yerler kumar; public float[] yer; }
        [Serializable] class Yerler { public MasaV[] masa; public float zemin, fuaye; public float[] kapi, merkez; }
        [Serializable] class MasaV { public string tur; public float[] yer, otur; }
#pragma warning restore 0649

        [MenuItem("KAOS/Kumarhaneyi Kur")] public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            foreach (var d in new[] { "Materials", "Meshes", "Prefabs", "Resources/KaosFeatures" }) Directory.CreateDirectory(K + d);
            var hepsi = JsonUtility.FromJson<Plan>(File.ReadAllText(Ekor + "Data/EkorIc.json"));
            var plan = hepsi.kumar;
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(Ekor + "Models/EkorIc.fbx").GetComponentsInChildren<MeshFilter>(true).ToDictionary(m => m.name, m => m.sharedMesh);
            Mesh Es(string ad) => model["IC_ES_" + ad];
            AnimationClip Klip(string ad) => AssetDatabase.LoadAssetAtPath<AnimationClip>(Cekirdek + "Animations/" + ad + ".anim");

            // malzemeler
            var ic = AssetDatabase.LoadAssetAtPath<Material>(Ekor + "Materials/EkorIc.mat");
            var esya = Malzeme("Esya", "Kaos/EkorIc");      // ışığı pişmemiş küçük parçalar: sabit ışık alır
            esya.SetFloat("_Dip", 0.8f);
            var kapi = Malzeme("Kapi", "Kaos/EkorIc");
            kapi.SetFloat("_Dip", 0.3f);
            var kart = Malzeme("Kartlar", "Universal Render Pipeline/Unlit");
            kart.SetTexture("_BaseMap", DokuAyarla(K + "Textures/Kartlar.png"));
            kart.SetColor("_BaseColor", new Color(0.86f, 0.84f, 0.8f));
            var huzme = Malzeme("Huzme", "Kaos/IsikHuzmesi");
            huzme.SetColor("_Renk", new Color(1f, 0.78f, 0.42f, 0.12f));
            huzme.SetFloat("_Kenar", 1.4f);
            var vurgu = Malzeme("Vurgu", "Kaos/IsikHuzmesi");
            vurgu.SetColor("_Renk", new Color(1f, 0.85f, 0.45f, 0.3f));
            var yaziMal = Malzeme("Yazi", "Kaos/IcYazi");
            var altin = Malzeme("Altin", "Universal Render Pipeline/Lit");
            altin.SetColor("_BaseColor", new Color(0.95f, 0.66f, 0.2f));
            altin.SetFloat("_Metallic", 0.9f);
            altin.SetFloat("_Smoothness", 0.72f);

            var kok = new GameObject("Kumarhane");
            var ek = AssetDatabase.LoadAssetAtPath<GameObject>(Ekor + "Resources/KaosFeatures/Ekor.prefab").transform;
            kok.transform.SetPositionAndRotation(ek.position, ek.rotation);
            var merkez = kok.AddComponent<Kumarhane>();
            var icerisi = Alt(kok, "Icerisi");

            // ---------------------------------------------------- masalar
            var masalar = new List<MasaYeri>();
            foreach (var m in plan.masa)
            {
                float don = m.yer[2];
                var g = Alt(kok, m.tur == "21" ? "21 Masası" : m.tur == "RULET" ? "Rulet Masası" : "Poker Masası");
                g.transform.SetLocalPositionAndRotation(new Vector3(m.yer[0], plan.zemin, m.yer[1]), Quaternion.Euler(0f, -don, 0f));
                MasaYeri masa = m.tur == "21" ? g.AddComponent<MasaYirmibir>() : m.tur == "RULET" ? g.AddComponent<MasaRulet>() : g.AddComponent<MasaPoker>();
                var oturma = m.tur == "POKER" ? 0.46f : 0.66f;
                var koltuklar = new List<Transform>();
                for (var i = 0; i + 2 < m.otur.Length; i += 3)
                {
                    var o = Alt(kok, "Koltuk");
                    o.transform.SetLocalPositionAndRotation(new Vector3(m.otur[i], plan.zemin + oturma - 0.46f, m.otur[i + 1]), Quaternion.Euler(0f, 90f - m.otur[i + 2], 0f));
                    o.transform.SetParent(g.transform, true);
                    var k = o.AddComponent<BoxCollider>();
                    k.isTrigger = true;
                    k.size = new Vector3(0.56f, 0.7f, 0.56f);
                    k.center = new Vector3(0f, 0.6f, 0f);
                    o.AddComponent<MasaKoltugu>();
                    koltuklar.Add(o.transform);
                }
                var krupiye = Gorevli(icerisi, "Krupiye", Kaos.Kumarhane.Gorevli.Is.Krupiye, Klip("Idle_Loop"), Klip("Interact"));
                krupiye.transform.position = g.transform.TransformPoint(m.tur == "RULET" ? new Vector3(0.92f, 0f, -0.35f) : m.tur == "21" ? new Vector3(0.95f, 0f, 0f) : new Vector3(1.2f, 0f, 0f));
                krupiye.transform.rotation = g.transform.rotation * Quaternion.Euler(0f, -90f, 0f);
                var so = new SerializedObject(masa);
                Diz(so.FindProperty("koltuklar"), koltuklar);
                so.FindProperty("krupiye").objectReferenceValue = krupiye;
                if (m.tur == "RULET")
                {
                    var cark = Ciz(Alt(g, "Cark"), Es("CARK"), esya);
                    cark.transform.localPosition = new Vector3(0f, 0.92f, 0.98f);
                    so.FindProperty("cark").objectReferenceValue = cark.transform;
                    so.FindProperty("top").objectReferenceValue = Ciz(Alt(g, "Top"), Es("TOP"), esya).transform;
                    so.FindProperty("vurgu").objectReferenceValue = vurgu;
                }
                if (m.tur == "POKER")
                {
                    so.FindProperty("dagitan").objectReferenceValue = Ciz(Alt(g, "Dagitan"), Es("DAGITAN"), esya).transform;
                    // bilardo lambasının huzmeleri: camın ağzından (1,70) masaya (0,77)
                    var h = HuzmeAgi();
                    foreach (var z in new[] { -0.66f, 0f, 0.66f })
                    {
                        var hz = Ciz(Alt(icerisi, "Huzme"), h, huzme);
                        hz.transform.position = g.transform.TransformPoint(0f, 0.775f, z);
                    }
                }
                so.ApplyModifiedPropertiesWithoutUndo();
                masalar.Add(masa);
            }

            // ---------------------------------------------------- VIP kapısı ve korumalar
            var kapiYeri = Alt(kok, "VIP Kapisi");
            kapiYeri.transform.SetLocalPositionAndRotation(new Vector3(plan.kapi[0], plan.zemin, plan.kapi[1]), Quaternion.Euler(0f, -plan.kapi[2], 0f));
            var kanat = Alt(kapiYeri, "Kanat");
            kanat.transform.localPosition = new Vector3(0f, 0f, -plan.kapi[3] + 0.01f);
            Ciz(kanat, Es("KAPI"), kapi);
            var kk = kanat.AddComponent<BoxCollider>();
            kk.center = new Vector3(0f, 1.15f, plan.kapi[3]);
            kk.size = new Vector3(0.1f, 2.3f, plan.kapi[3] * 2f);
            var kapiKorumasi = Koruma(kapiYeri, "Kapı Koruması", new Vector3(-0.75f, 0f, 0f), -90f);
            var vip = kapiYeri.AddComponent<VipKapisi>();
            var vs = new SerializedObject(vip);
            vs.FindProperty("kanat").objectReferenceValue = kanat.transform;
            vs.FindProperty("koruma").objectReferenceValue = kapiKorumasi;
            vs.FindProperty("oda").vector4Value = new Vector4(0.35f, -4.6f, 11.6f, 4.6f);
            vs.ApplyModifiedPropertiesWithoutUndo();
            var masaKorumasi = Koruma(kapiYeri, "Masa Koruması", new Vector3(3.2f, 0f, 1.5f), 100f);
            var giris = Koruma(icerisi, "Giriş Koruması", new Vector3(18.7f, plan.fuaye, 34.7f), 150f);

            // ---------------------------------------------------- kasa ve vestiyer
            var tezgahlar = new[]
            {
                TezgahKur(kok, icerisi, "Kasa", Tezgah.Tur.Kasa, new Vector3(15.225f, plan.fuaye, 39f), 1f, -1.25f),
                TezgahKur(kok, icerisi, "Vestiyer", Tezgah.Tur.Dukkan, new Vector3(28.225f, plan.fuaye, 39f), -1f, 0f),
            };

            // ---------------------------------------------------- dükkân
            var dukkan = Alt(kok, "Dukkan").AddComponent<Dukkan>();
            var ds = new SerializedObject(dukkan);
            Diz(ds.FindProperty("silahlar"), new[] { AltinSilah("Tabanca", "Altın Tabanca", 18, altin), AltinSilah("Tufek", "Altın Tüfek", 45, altin) });
            ds.FindProperty("arabaPrefab").objectReferenceValue = AltinAraba();
            ds.FindProperty("arabaBoyasi").objectReferenceValue = altin;
            var parklar = new List<Transform>();
            // Ekor'un önündeki yolun yakın şeridi; yol kaldırımla birlikte 7 derece eğiktir
            foreach (var x in new[] { 6f, 12f, 0f, -6f })
            {
                var y = Alt(dukkan.gameObject, "Park");
                y.transform.localPosition = new Vector3(x, 0.4f, -22.2f - (x - 2f) * 0.125f);
                y.transform.localRotation = Quaternion.Euler(0f, 97f, 0f);
                parklar.Add(y.transform);
            }
            Diz(ds.FindProperty("parklar"), parklar);
            ds.ApplyModifiedPropertiesWithoutUndo();

            // ---------------------------------------------------- tahsildar
            var tg = Alt(kok, "Tahsildar");
            var cc = tg.AddComponent<CharacterController>();
            cc.height = 1.8f;
            cc.radius = 0.32f;
            cc.center = new Vector3(0f, 0.92f, 0f);
            cc.stepOffset = 0.45f;
            cc.slopeLimit = 60f;
            var can = tg.AddComponent<Health>();
            var cs = new SerializedObject(can);
            cs.FindProperty("max").floatValue = 220f;
            cs.ApplyModifiedPropertiesWithoutUndo();
            var tahsildar = tg.AddComponent<Tahsildar>();
            var ts = new SerializedObject(tahsildar);
            ts.FindProperty("govde").objectReferenceValue = cc;
            ts.FindProperty("can").objectReferenceValue = can;
            ts.FindProperty("yumruk").objectReferenceValue = Klip("Interact");
            ts.ApplyModifiedPropertiesWithoutUndo();

            // ---------------------------------------------------- günün zengini
            var ad = Yazi(kok, "Zengin Adı", new Vector3(plan.merkez[0], plan.zemin + SahneH + 4.12f, plan.merkez[1] + 18.42f), 0.05f, yaziMal, new Color(1f, 0.93f, 0.78f));
            var cip = Yazi(kok, "Zengin Çipi", new Vector3(plan.merkez[0], plan.zemin + SahneH + 3.58f, plan.merkez[1] + 18.42f), 0.06f, yaziMal, new Color(1f, 0.74f, 0.3f));

            // ---------------------------------------------------- sahnedeki sazcı: ortadaki dans yerinin arkasında, biraz yanda
            var sazci = SazciKur(icerisi);
            const float sazAci = 85f * Mathf.Deg2Rad, sazUzak = 17.3f;
            var yon = new Vector3(Mathf.Cos(sazAci), 0f, Mathf.Sin(sazAci));
            sazci.transform.SetLocalPositionAndRotation(new Vector3(plan.merkez[0], plan.zemin + SahneH, plan.merkez[1]) + yon * sazUzak, Quaternion.LookRotation(-yon));

            // ---------------------------------------------------- dansöz: altın dairede, sazcının önünde, yüzü salona dönük
            var dansoz = DansozKur(icerisi);
            dansoz.transform.SetLocalPositionAndRotation(new Vector3(plan.merkez[0], plan.zemin + SahneH + 0.02f, plan.merkez[1] + 15.9f), Quaternion.Euler(0f, 180f, 0f));

            // ---------------------------------------------------- merkez
            var bos = new GameObject("Bos El").AddComponent<BosEl>();
            var bosEl = PrefabUtility.SaveAsPrefabAsset(bos.gameObject, K + "Prefabs/BosEl.prefab").GetComponent<BosEl>();
            Object.DestroyImmediate(bos.gameObject);
            var s = new SerializedObject(merkez);
            Diz(s.FindProperty("masalar"), masalar);
            Diz(s.FindProperty("tezgahlar"), tezgahlar);
            s.FindProperty("vipKapisi").objectReferenceValue = vip;
            s.FindProperty("dukkan").objectReferenceValue = dukkan;
            s.FindProperty("tahsildar").objectReferenceValue = tahsildar;
            s.FindProperty("girisKorumasi").objectReferenceValue = giris;
            s.FindProperty("masaKorumasi").objectReferenceValue = masaKorumasi;
            s.FindProperty("icerisi").objectReferenceValue = icerisi;
            s.FindProperty("bosEl").objectReferenceValue = bosEl;
            s.FindProperty("karakter").objectReferenceValue = AssetDatabase.LoadAssetAtPath<GameObject>(Cekirdek + "KaosKarakter.prefab").GetComponent<KaosCharacter>();
            s.FindProperty("oturma").objectReferenceValue = Klip("Sitting_Idle_Loop");
            s.FindProperty("kartMalzemesi").objectReferenceValue = kart;
            s.FindProperty("esyaMalzemesi").objectReferenceValue = esya;
            Diz(s.FindProperty("pullar"), new[] { Es("PUL500"), Es("PUL100"), Es("PUL50"), Es("PUL10") });
            s.FindProperty("vipListesi").objectReferenceValue = AssetDatabase.LoadAssetAtPath<TextAsset>(K + "Data/VipListesi.txt");
            s.FindProperty("zenginAdi").objectReferenceValue = ad;
            s.FindProperty("zenginCipi").objectReferenceValue = cip;
            s.ApplyModifiedPropertiesWithoutUndo();

            // korumalar kapının yanında ama yalnızca yer altındayken görünür
            PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/Kumarhane.prefab");
            Object.DestroyImmediate(kok);
            AssetDatabase.SaveAssets();
            return $"Kumarhane kuruldu: {masalar.Count} masa, {masalar.Sum(m => 0) + plan.masa.Sum(m => m.otur.Length / 3)} yer.";
        }

        const float SahneH = 0.9f;

        // ------------------------------------------------------------ parçalar
        static Gorevli Gorevli(GameObject ust, string ad, Gorevli.Is gorev, AnimationClip durus, AnimationClip isaret)
        {
            var g = Alt(ust, ad).AddComponent<Gorevli>();
            var so = new SerializedObject(g);
            so.FindProperty("gorev").enumValueIndex = (int)gorev;
            so.FindProperty("durus").objectReferenceValue = durus;
            so.FindProperty("isaret").objectReferenceValue = isaret;
            so.ApplyModifiedPropertiesWithoutUndo();
            return g;
        }

        /// <summary>Sandalyede bağlama çalan adam. Model ve dokular: ArtSource/sazci/sazci.py.</summary>
        static GameObject SazciKur(GameObject ust)
        {
            var im = (ModelImporter)AssetImporter.GetAtPath(K + "Models/Sazci.fbx");
            if (im.animationType != ModelImporterAnimationType.Generic || im.materialImportMode != ModelImporterMaterialImportMode.None)
            {
                im.animationType = ModelImporterAnimationType.Generic;   // None kemikleri atar
                im.avatarSetup = ModelImporterAvatarSetup.NoAvatar;
                im.materialImportMode = ModelImporterMaterialImportMode.None;
                im.importAnimation = false;
                im.optimizeGameObjects = false;
                im.importBlendShapes = false;
                im.SaveAndReimport();
            }
            var m = Malzeme("Sazci", "Universal Render Pipeline/Lit");
            m.SetTexture("_BaseMap", KisiDokusu("SazciRenk", true));
            m.SetTexture("_MetallicGlossMap", KisiDokusu("SazciParlak", false));
            m.EnableKeyword("_METALLICSPECGLOSSMAP");
            m.SetFloat("_Smoothness", 0.85f);

            var g = Alt(ust, "Sazci");
            var model = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/Sazci.fbx"), g.transform);
            model.name = "Model";
            foreach (var a in model.GetComponentsInChildren<Animator>(true)) Object.DestroyImmediate(a);
            var r = model.GetComponentInChildren<SkinnedMeshRenderer>();
            r.sharedMaterial = m;
            r.quality = SkinQuality.Bone4;
            var c = g.AddComponent<BoxCollider>();
            c.center = new Vector3(0f, 0.7f, 0.12f);
            c.size = new Vector3(0.7f, 1.4f, 0.95f);
            var ses = g.AddComponent<AudioSource>();
            ses.playOnAwake = false;
            ses.spatialBlend = 1f;
            ses.dopplerLevel = 0f;
            ses.spread = 60f;
            ses.volume = 0.55f;                                          // konuşmaların altında kalsın
            ses.rolloffMode = AudioRolloffMode.Custom;                   // sahne önünde tam, salonun ucunda kısık
            ses.SetCustomCurve(AudioSourceCurveType.CustomRolloff, new AnimationCurve(new Keyframe(0f, 1f), new Keyframe(0.12f, 1f), new Keyframe(0.45f, 0.42f), new Keyframe(1f, 0f)));
            ses.maxDistance = 55f;
            var muzik = new SerializedObject(g.AddComponent<SahneMuzigi>());
            var sayi = 0;
            while (File.Exists(K + $"Audio/Sarki{sayi + 1}.ogg")) sayi++;
            Diz(muzik.FindProperty("sarkilar"), Enumerable.Range(1, sayi).Select(Sarki).ToArray());
            Diz(muzik.FindProperty("agizlar"), Enumerable.Range(1, sayi).Select(i => AssetDatabase.LoadAssetAtPath<TextAsset>(K + $"Audio/Sarki{i}.txt")).ToArray());
            muzik.ApplyModifiedPropertiesWithoutUndo();
            g.AddComponent<Sazci>();
            return g;
        }

        static AudioClip Sarki(int no)
        {
            var yol = K + $"Audio/Sarki{no}.ogg";
            var im = (AudioImporter)AssetImporter.GetAtPath(yol);
            var a = im.defaultSampleSettings;
            if (a.loadType != AudioClipLoadType.CompressedInMemory || !im.loadInBackground)
            {
                a.loadType = AudioClipLoadType.CompressedInMemory;
                a.compressionFormat = AudioCompressionFormat.Vorbis;
                a.quality = 0.7f;
                im.defaultSampleSettings = a;
                im.loadInBackground = true;
                im.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<AudioClip>(yol);
        }

        static Texture2D KisiDokusu(string ad, bool renk, bool normal = false)
        {
            var yol = K + "Textures/" + ad + ".png";
            var ti = (TextureImporter)AssetImporter.GetAtPath(yol);
            var tur = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
            if (ti.textureType != tur || (!normal && ti.sRGBTexture != renk) || ti.wrapMode != TextureWrapMode.Clamp || ti.anisoLevel != 4)
            {
                ti.textureType = tur;
                if (!normal) ti.sRGBTexture = renk;
                ti.wrapMode = TextureWrapMode.Clamp;
                ti.anisoLevel = 4;
                ti.maxTextureSize = 2048;
                ti.textureCompression = TextureImporterCompression.CompressedHQ;
                ti.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Texture2D>(yol);
        }

        /// <summary>Hazır gelen dansöz: model, iskelet ve sekiz saniyelik dans tek FBX'te. Etek ve takılar da animasyonda, o yüzden Generic.</summary>
        static GameObject DansozKur(GameObject ust)
        {
            var yol = K + "Models/Dansoz.fbx";
            var im = (ModelImporter)AssetImporter.GetAtPath(yol);
            if (im.animationType != ModelImporterAnimationType.Generic || im.materialImportMode != ModelImporterMaterialImportMode.ImportViaMaterialDescription || im.clipAnimations.Length != 1 || !im.clipAnimations[0].loopTime)
            {
                im.animationType = ModelImporterAnimationType.Generic;
                im.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
                im.importAnimation = true;
                im.optimizeGameObjects = false;
                im.SaveAndReimport();
                var klipler = im.defaultClipAnimations;
                foreach (var k in klipler) { k.name = "Dans"; k.loopTime = true; }
                im.clipAnimations = klipler;
                im.SaveAndReimport();
            }
            var klip = AssetDatabase.LoadAllAssetsAtPath(yol).OfType<AnimationClip>().First(k => k.name == "Dans");
            var renk = KisiDokusu("DansozRenk", true);
            var govde = Malzeme("Dansoz", "Universal Render Pipeline/Lit");
            govde.SetTexture("_BaseMap", renk);
            govde.SetTexture("_BumpMap", KisiDokusu("DansozNormal", false, true));
            govde.EnableKeyword("_NORMALMAP");
            govde.SetFloat("_Smoothness", 0.25f);
            govde.SetFloat("_Cull", (float)CullMode.Off);
            var taki = Malzeme("DansozTaki", "Universal Render Pipeline/Lit");
            taki.SetTexture("_BaseMap", renk);
            taki.SetFloat("_Smoothness", 0.5f);
            taki.SetFloat("_Cull", (float)CullMode.Off);
            taki.SetFloat("_AlphaClip", 1f);
            taki.SetFloat("_Cutoff", 0.5f);
            taki.EnableKeyword("_ALPHATEST_ON");
            taki.renderQueue = (int)RenderQueue.AlphaTest;

            var g = Alt(ust, "Dansoz");
            var model = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(yol), g.transform);
            model.name = "Model";
            foreach (var r in model.GetComponentsInChildren<SkinnedMeshRenderer>())
            {
                r.sharedMaterials = r.sharedMaterials.Select(m => m && m.name.StartsWith("Takilar") ? taki : govde).ToArray();
                r.quality = SkinQuality.Bone4;
            }
            var c = g.AddComponent<CapsuleCollider>();
            c.center = new Vector3(0f, 0.9f, 0f);
            c.radius = 0.35f;
            c.height = 1.8f;

            var kyol = K + "Animations/Dansoz.controller";
            Directory.CreateDirectory(K + "Animations");
            var kon = AssetDatabase.LoadAssetAtPath<UnityEditor.Animations.AnimatorController>(kyol);
            if (!kon) kon = UnityEditor.Animations.AnimatorController.CreateAnimatorControllerAtPath(kyol);
            var makine = kon.layers[0].stateMachine;
            var hal = makine.states.Length > 0 ? makine.states[0].state : makine.AddState("Dans");
            hal.motion = klip;
            makine.defaultState = hal;
            EditorUtility.SetDirty(kon);
            var an = model.GetComponent<Animator>();
            an.runtimeAnimatorController = kon;
            an.applyRootMotion = false;
            an.cullingMode = AnimatorCullingMode.CullUpdateTransforms;
            g.AddComponent<Dansoz>();
            return g;
        }

        static Gorevli Koruma(GameObject ust, string ad, Vector3 yer, float yon)
        {
            var g = Gorevli(ust, ad, Kaos.Kumarhane.Gorevli.Is.Koruma, AssetDatabase.LoadAssetAtPath<AnimationClip>(Cekirdek + "Animations/Idle_FoldArms_Loop.anim"), null);
            g.transform.SetLocalPositionAndRotation(yer, Quaternion.Euler(0f, yon, 0f));
            var c = g.gameObject.AddComponent<CapsuleCollider>();
            c.radius = 0.34f;
            c.height = 1.85f;
            c.center = new Vector3(0f, 0.93f, 0f);
            return g;
        }

        static Tezgah TezgahKur(GameObject kok, GameObject icerisi, string ad, Tezgah.Tur tur, Vector3 duvar, float yon, float yan)
        {
            var klip = AssetDatabase.LoadAssetAtPath<AnimationClip>(Cekirdek + "Animations/Idle_Loop.anim");
            var kisi = Gorevli(icerisi, ad + " Görevlisi", Kaos.Kumarhane.Gorevli.Is.Krupiye, klip, null);
            kisi.transform.SetLocalPositionAndRotation(duvar + new Vector3(0.25f * yon, 0f, yan), Quaternion.Euler(0f, 90f * yon, 0f));
            var g = Alt(kok, ad);
            g.transform.localPosition = duvar + new Vector3(yon, 1.4f, 0f);
            var k = g.AddComponent<BoxCollider>();
            k.isTrigger = true;
            k.size = new Vector3(0.2f, 1.9f, 5f);
            var t = g.AddComponent<Tezgah>();
            var so = new SerializedObject(t);
            so.FindProperty("tur").enumValueIndex = (int)tur;
            so.FindProperty("gorevli").objectReferenceValue = kisi;
            so.ApplyModifiedPropertiesWithoutUndo();
            return t;
        }

        /// <summary>Ortak silahın altın kaplaması: şarjörü bir buçuk katıdır, gerisi aynıdır.</summary>
        static Weapon AltinSilah(string asil, string ad, int sarjor, Material altin)
        {
            void Kapla(GameObject g)
            {
                foreach (var r in g.GetComponentsInChildren<Renderer>(true))
                    r.sharedMaterials = r.sharedMaterials.Select(m => m && m.name is "SilahMetal" or "SilahKum" or "SilahAcik" or "SilahAksan" ? altin : m).ToArray();
            }
            var dis = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(Cekirdek + $"Weapons/{asil}_Dis.prefab"));
            Kapla(dis);
            var disPrefab = PrefabUtility.SaveAsPrefabAsset(dis, K + $"Prefabs/Altin{asil}_Dis.prefab").GetComponent<HeldModel>();
            Object.DestroyImmediate(dis);
            var g = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(Cekirdek + $"Weapons/{asil}.prefab"));
            Kapla(g);
            var so = new SerializedObject(g.GetComponent<Weapon>());
            so.FindProperty("displayName").stringValue = ad;
            so.FindProperty("magazineSize").intValue = sarjor;
            so.FindProperty("bodyModel").objectReferenceValue = disPrefab;
            so.ApplyModifiedPropertiesWithoutUndo();
            var p = PrefabUtility.SaveAsPrefabAsset(g, K + $"Prefabs/Altin{asil}.prefab").GetComponent<Weapon>();
            Object.DestroyImmediate(g);
            return p;
        }

        static Arac AltinAraba()
        {
            var g = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/KAOS/Features/Araclar/Prefabs/Spor.prefab"));
            var so = new SerializedObject(g.GetComponent<Arac>());
            so.FindProperty("ad").stringValue = "Altın Araba";
            so.ApplyModifiedPropertiesWithoutUndo();
            var p = PrefabUtility.SaveAsPrefabAsset(g, K + "Prefabs/AltinAraba.prefab").GetComponent<Arac>();
            Object.DestroyImmediate(g);
            return p;
        }

        static TextMesh Yazi(GameObject ust, string ad, Vector3 yer, float boy, Material m, Color renk)
        {
            var g = Alt(ust, ad);
            g.transform.localPosition = yer;
            var t = g.AddComponent<TextMesh>();
            t.font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            t.fontSize = 80;
            t.characterSize = boy;
            t.fontStyle = FontStyle.Bold;
            t.anchor = TextAnchor.MiddleCenter;
            t.alignment = TextAlignment.Center;
            t.color = renk;
            m.mainTexture = t.font.material.mainTexture;
            g.GetComponent<MeshRenderer>().sharedMaterial = m;
            return t;
        }

        /// <summary>Tepesi dar, altı geniş, iki ucu açık koni; tabanı y = 0.</summary>
        static Mesh HuzmeAgi()
        {
            const int N = 32;
            const float Alt = 0.52f, Ust = 0.235f, Boy = 0.94f;
            var v = new Vector3[(N + 1) * 2];
            var n = new Vector3[v.Length];
            var u = new Vector2[v.Length];
            var f = new List<int>();
            for (var i = 0; i <= N; i++)
            {
                var a = Mathf.PI * 2f * i / N;
                var d = new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a));
                v[i * 2] = d * Alt;
                v[i * 2 + 1] = d * Ust + Vector3.up * Boy;
                n[i * 2] = n[i * 2 + 1] = d;
                u[i * 2] = new Vector2(0f, 0.25f);
                u[i * 2 + 1] = new Vector2(0f, 1f);
                if (i < N) f.AddRange(new[] { i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3 });
            }
            var yol = K + "Meshes/Huzme.asset";
            var m = AssetDatabase.LoadAssetAtPath<Mesh>(yol);
            if (!m) { m = new Mesh { name = "Huzme" }; AssetDatabase.CreateAsset(m, yol); }
            m.Clear();
            m.vertices = v;
            m.normals = n;
            m.uv = u;
            m.triangles = f.ToArray();
            m.RecalculateBounds();
            EditorUtility.SetDirty(m);
            return m;
        }

        static Texture2D DokuAyarla(string yol)
        {
            var i = (TextureImporter)AssetImporter.GetAtPath(yol);
            if (i.maxTextureSize != 2048 || i.wrapMode != TextureWrapMode.Clamp || i.npotScale != TextureImporterNPOTScale.None || i.anisoLevel != 8)
            {
                i.maxTextureSize = 2048;
                i.wrapMode = TextureWrapMode.Clamp;
                i.npotScale = TextureImporterNPOTScale.None;
                i.anisoLevel = 8;
                i.mipmapEnabled = true;
                i.textureCompression = TextureImporterCompression.CompressedHQ;
                i.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Texture2D>(yol);
        }

        static Material Malzeme(string ad, string golgelendirici)
        {
            var yol = K + "Materials/" + ad + ".mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(yol);
            if (!m) { m = new Material(Shader.Find(golgelendirici)); AssetDatabase.CreateAsset(m, yol); }
            EditorUtility.SetDirty(m);
            return m;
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
            return r;
        }

        static void Diz<T>(SerializedProperty p, IReadOnlyList<T> l) where T : Object
        {
            p.arraySize = l.Count;
            for (var i = 0; i < l.Count; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = l[i];
        }
    }
}
