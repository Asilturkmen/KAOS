using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace Kaos.BinaIci.Editor
{
    /// <summary>
    /// Models/*.fbx ve Data/*.json'dan (ArtSource/icler) bina içlerini kurar. Prefab'ı elle düzenleme, bir sonraki kurulumda silinir.
    /// Bina ekseni: x uzun kenar, z kuzey (Python'daki y), y yükseklik.
    /// </summary>
    public static class BinaIciKur
    {
        const string K = "Assets/KAOS/Features/BinaIci/";
        static readonly Vector3 Kaydir = new(303f, 0f, 120f);   // kampüs metresi -> oyun

#pragma warning disable 0649
        [Serializable] class Plan { public string ad, kod; public float[] yer; public float f0, kh, uzaklik; public float[] kot; public int kat; public bool tasinir = true; public int[] kopru; public float[] alan; public ParcaV[] parca; public KapiV[] kapi; public AsansorV[] asansor; public DonerV[] doner; public OturV[] otur; }
        [Serializable] class ParcaV { public string parca, ad, grup, tur; public float x, y, z, don; public float[] alan; public int kat = -1; }
        [Serializable] class KapiV { public string model, grup, yazi; public float x, y, z, don, en, boy; public int oda = -1, kat = -1, es; }
        [Serializable] class AsansorV { public float x, y, don; public string blok; }
        [Serializable] class DonerV { public float x, y, z, r; }
        [Serializable] class OturV { public string parca; public float[] n; }
#pragma warning restore 0649

        [MenuItem("KAOS/Bina İçlerini Kur")] public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            var kok = new GameObject("BinaIci");
            kok.transform.position = Kaydir;
            var ozet = string.Join(" | ", Directory.GetFiles(K + "Data", "*.json").Select(f => BinaKur(kok, Path.GetFileNameWithoutExtension(f))));
            foreach (var t in kok.GetComponentsInChildren<Transform>(true)) GameObjectUtility.SetStaticEditorFlags(t.gameObject, 0);
            Directory.CreateDirectory(K + "Resources/KaosFeatures");
            PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/BinaIci.prefab");
            Object.DestroyImmediate(kok);
            AssetDatabase.SaveAssets();
            return ozet;
        }

        static string BinaKur(GameObject kok, string ad)
        {
            var plan = JsonUtility.FromJson<Plan>(File.ReadAllText(K + "Data/" + ad + ".json"));
            ModelAyarla(ad);
            var model = AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/" + ad + ".fbx").GetComponentsInChildren<MeshFilter>(true).ToDictionary(m => m.name, m => m.sharedMesh);
            var ic = AssetDatabase.LoadAssetAtPath<Material>("Assets/KAOS/Features/SalamisYolu/Materials/Ic.mat");
            var cam = AssetDatabase.LoadAssetAtPath<Material>("Assets/KAOS/Features/SalamisYolu/Materials/IcCam.mat");
            var oturma = plan.otur.ToDictionary(o => o.parca, o => o.n);
            var klip = AssetDatabase.LoadAssetAtPath<AnimationClip>("Assets/KAOS/Core/Animations/Sitting_Idle_Loop.anim");

            var bina = Alt(kok, plan.ad);
            bina.transform.SetLocalPositionAndRotation(new Vector3(plan.yer[0], 0f, plan.yer[1]), Quaternion.Euler(0f, -plan.yer[2], 0f));
            var sabit = Alt(bina, "Sabit");
            var kat = Alt(bina, "Kat");
            var ust = Alt(kat, "Ust");
            var tipa = Alt(kat, "Tipa");
            var rakam = Alt(kat, "Rakam");
            kat.transform.localPosition = new Vector3(0f, plan.f0, 0f);
            GameObject Grup(string g) => g switch { "kat" => kat, "ust" => ust, "tipa" => tipa, "rakam" => rakam, _ => sabit };

            var b = bina.AddComponent<Bina>();
            var so = new SerializedObject(b);
            var bol = so.FindProperty("bolumler");
            bol.arraySize = plan.parca.Length;
            long ucgen = 0;
            for (int i = 0; i < plan.parca.Length; i++)
            {
                var p = plan.parca[i];
                var g = Alt(Grup(p.grup), p.ad);
                g.transform.SetLocalPositionAndRotation(new Vector3(p.x, p.z, p.y), Quaternion.Euler(0f, -p.don, 0f));
                var cizim = new List<Renderer> { Ciz(g, model["IC_" + p.parca], ic) };
                ucgen += Ucgen(model["IC_" + p.parca]);
                if (model.TryGetValue("IC_" + p.parca + "_C", out var c)) g.AddComponent<MeshCollider>().sharedMesh = c;
                if (model.TryGetValue("IC_" + p.parca + "_G", out var s)) cizim.Add(Ciz(Alt(g, "Cam"), s, cam));
                if (oturma.TryGetValue(p.parca, out var n))
                    for (int j = 0; j + 3 < n.Length; j += 4)
                    {
                        var o = Alt(g, "Otur");
                        o.transform.SetLocalPositionAndRotation(new Vector3(n[j], n[j + 2] - .46f, n[j + 1]), Quaternion.Euler(0f, 90f - n[j + 3], 0f));
                        var k = o.AddComponent<BoxCollider>();
                        k.isTrigger = true;
                        k.size = new Vector3(.5f, .5f, .5f);
                        k.center = new Vector3(0f, .55f, 0f);   // nokta ayak hizası, kutu minderin üstü
                        Yaz(o.AddComponent<Otur>(), ("klip", klip));
                    }
                var e = bol.GetArrayElementAtIndex(i);
                e.FindPropertyRelative("ad").stringValue = p.ad;
                e.FindPropertyRelative("tur").enumValueIndex = (int)Enum.Parse<Bina.Tur>(p.tur, true);
                bool tasinir = p.grup != "sabit";
                e.FindPropertyRelative("tasinir").boolValue = tasinir;
                e.FindPropertyRelative("kat").intValue = p.grup == "rakam" ? (int)p.alan[0] : tasinir ? 0 : p.kat >= 0 ? p.kat : Mathf.RoundToInt((p.z - plan.f0) / plan.kh);
                if (p.alan.Length == 4) e.FindPropertyRelative("alan").vector4Value = new Vector4(p.alan[0], p.alan[1], p.alan[2], p.alan[3]);
                Diz(e.FindPropertyRelative("cizim"), cizim);
            }

            var kapilar = new List<Kapi>();
            var ac = Ses("KapiAc");
            var kapat = Ses("KapiKapat");
            foreach (var k in plan.kapi)
            {
                var g = Alt(Grup(k.grup), "Kapi");
                g.transform.SetLocalPositionAndRotation(new Vector3(k.x, k.z, k.y), Quaternion.Euler(0f, -k.don, 0f));
                var cizim = Ciz(g, model["IC_" + k.model], ic);
                cizim.receiveShadows = false;
                if (model.TryGetValue("IC_" + k.model + "_G", out var s)) Ciz(Alt(g, "Cam"), s, cam);
                var kutu = g.AddComponent<BoxCollider>();
                kutu.center = new Vector3(k.en / 2f, k.boy / 2f, 0f);
                kutu.size = new Vector3(k.en, k.boy, .07f);
                var kp = g.AddComponent<Kapi>();
                Yaz(kp, ("kutu", kutu), ("bolum", k.oda), ("kat", k.kat), ("tasinir", k.grup != "sabit"), ("kapanma", k.kat >= 0 ? 2.6f : 7f), ("isim", k.yazi), ("acSesi", ac), ("kapatSesi", kapat));
                kapilar.Add(kp);
            }
            for (int i = 0; i < plan.kapi.Length; i++) if (plan.kapi[i].es != 0) Yaz(kapilar[i], ("es", kapilar[i + plan.kapi[i].es]));

            Diz(so.FindProperty("kapilar"), kapilar);
            so.FindProperty("kat").objectReferenceValue = plan.tasinir ? kat.transform : null;
            so.FindProperty("ustParcalar").objectReferenceValue = ust;
            so.FindProperty("tipalar").objectReferenceValue = tipa;
            var kop = so.FindProperty("kopruKatlari");
            kop.arraySize = plan.kopru.Length;
            for (int i = 0; i < plan.kopru.Length; i++) kop.GetArrayElementAtIndex(i).intValue = plan.kopru[i];
            so.FindProperty("zemin").floatValue = plan.f0;
            so.FindProperty("katBoyu").floatValue = plan.kh;
            so.FindProperty("katSayisi").intValue = plan.kat;
            var kot = so.FindProperty("kotlar");
            kot.arraySize = plan.kot?.Length ?? 0;
            for (int i = 0; i < kot.arraySize; i++) kot.GetArrayElementAtIndex(i).floatValue = plan.kot[i];
            if (plan.uzaklik > 0f) so.FindProperty("lobiUzakligi").floatValue = plan.uzaklik;
            so.FindProperty("alan").vector4Value = new Vector4(plan.alan[0], plan.alan[1], plan.alan[2], plan.alan[3]);
            so.ApplyModifiedPropertiesWithoutUndo();

            foreach (var a in plan.asansor) AsansorKur(a, plan, b, sabit, kat, model, ic);
            foreach (var d in plan.doner)
            {
                var g = Alt(sabit, "Doner Kapi");
                g.transform.localPosition = new Vector3(d.x, d.z, d.y);
                var kn = Alt(g, "Kanatlar");
                Ciz(kn, model["IC_DONER"], ic);
                Ciz(Alt(kn, "Cam"), model["IC_DONER_G"], cam);
                Yaz(g.AddComponent<DonerKapi>(), ("kanatlar", kn.transform), ("yaricap", d.r));
            }
            return $"{plan.ad}: {plan.parca.Length} bölüm, {kapilar.Count} kapı, {plan.asansor.Length} asansör, {ucgen / 1000}k üçgen (yerleştirilmiş)";
        }

        static void AsansorKur(AsansorV a, Plan plan, Bina bina, GameObject sabit, GameObject kat, Dictionary<string, Mesh> model, Material ic)
        {
            var kabin = Alt(sabit, "Asansor " + a.blok);
            var don = Quaternion.Euler(0f, -a.don, 0f);   // 0: kapı kuzeye, 180: güneye bakar
            var esik = new Vector3(a.x, 0f, a.y) + don * new Vector3(0f, 0f, -.15f);
            kabin.transform.SetLocalPositionAndRotation(esik + Vector3.up * plan.f0, don);
            Ciz(kabin, model["IC_KABIN"], ic);
            kabin.AddComponent<MeshCollider>().sharedMesh = model["IC_KABIN_C"];
            var on = Alt(kat, "Asansor Onu " + a.blok);
            on.transform.SetLocalPositionAndRotation(esik, don);
            Transform Kanat(GameObject ust, float x, float z, float yon)
            {
                var g = Alt(ust, "Kanat");
                g.transform.SetLocalPositionAndRotation(new Vector3(x, 0f, z), Quaternion.Euler(0f, yon, 0f));
                Ciz(g, model["IC_AS_KANAT"], ic);
                var k = g.AddComponent<BoxCollider>();
                k.center = new Vector3(.28f, 1.09f, 0f);
                k.size = new Vector3(.56f, 2.18f, .06f);
                return g.transform;
            }
            var icK = new[] { Kanat(kabin, -.56f, -.02f, 0f), Kanat(kabin, 0f, -.02f, 0f) };
            var disK = new[] { Kanat(on, -.56f, .08f, 0f), Kanat(on, 0f, .08f, 0f) };
            var ses = kabin.AddComponent<AudioSource>();
            ses.playOnAwake = false;
            ses.spatialBlend = 1f;
            ses.minDistance = 2f;
            ses.maxDistance = 14f;
            ses.rolloffMode = AudioRolloffMode.Linear;
            var yazilar = new List<TextMesh> { Gosterge(kabin, new Vector3(.768f, 1.54f, -.52f), 90f, .011f), Gosterge(on, new Vector3(0f, 2.42f, .196f), 180f, .013f) };
            var s = kabin.AddComponent<Asansor>();
            Yaz(s, ("bina", bina), ("kabin", kabin.transform), ("ses", ses), ("zil", Ses("Zil")), ("kapi", Ses("AsansorKapi")), ("motor", Ses("AsansorMotor")));
            var so = new SerializedObject(s);
            Diz(so.FindProperty("icKanat"), icK);
            Diz(so.FindProperty("disKanat"), disK);
            Diz(so.FindProperty("gosterge"), yazilar);
            so.ApplyModifiedPropertiesWithoutUndo();
            // içeride iki sıra kat düğmesi, dışarıda çağırma düğmesi
            for (int k = 0; k < plan.kat; k++)
                Dugme(kabin, s, k, new Vector3(.779f, .98f + .1f * (k / 2), -.52f + (k % 2 == 0 ? .05f : -.05f)), Quaternion.Euler(0f, -90f, 0f), model, ic, k == 0 ? "Z" : k.ToString());
            Dugme(on, s, -1, new Vector3(.86f, 1.15f, .172f), Quaternion.identity, model, ic, null);
        }

        static void Dugme(GameObject ust, Asansor s, int kat, Vector3 yer, Quaternion don, Dictionary<string, Mesh> model, Material ic, string yazi)
        {
            var g = Alt(ust, kat < 0 ? "Cagir" : "Dugme " + kat);
            g.transform.SetLocalPositionAndRotation(yer, don);
            var d = Alt(g, "Kapak");
            d.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);   // parça +y'ye (Unity) bakar, düğme +z'ye
            Ciz(d, model["IC_DUGME"], ic);
            var k = g.AddComponent<BoxCollider>();
            k.isTrigger = true;
            k.size = kat < 0 ? new Vector3(.16f, .26f, .1f) : new Vector3(.095f, .095f, .06f);
            if (yazi != null) { var t = Gosterge(g, new Vector3(0f, 0f, .0135f), 180f, .0075f); t.text = yazi; t.color = new Color(.1f, .1f, .12f); }
            var a = g.AddComponent<AsansorDugmesi>();
            Yaz(a, ("asansor", s), ("kat", kat));
        }

        static TextMesh Gosterge(GameObject ust, Vector3 yer, float yon, float boy)
        {
            var g = Alt(ust, "Yazi");
            g.transform.SetLocalPositionAndRotation(yer, Quaternion.Euler(0f, yon, 0f));
            var t = g.AddComponent<TextMesh>();
            t.font = Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
            t.fontSize = 60;
            t.characterSize = boy;
            t.anchor = TextAnchor.MiddleCenter;
            t.alignment = TextAlignment.Center;
            t.color = new Color(1f, .35f, .2f);
            t.text = "Z";
            var m = AssetDatabase.LoadAssetAtPath<Material>(K + "Materials/Yazi.mat");
            if (!m) { m = new Material(Shader.Find("Kaos/IcYazi")); AssetDatabase.CreateAsset(m, K + "Materials/Yazi.mat"); }
            m.mainTexture = t.font.material.mainTexture;
            g.GetComponent<MeshRenderer>().sharedMaterial = m;
            return t;
        }

        static void ModelAyarla(string ad)
        {
            var i = (ModelImporter)AssetImporter.GetAtPath(K + "Models/" + ad + ".fbx");
            var once = EditorJsonUtility.ToJson(i);
            i.materialImportMode = ModelImporterMaterialImportMode.None;
            i.animationType = ModelImporterAnimationType.None;
            i.importAnimation = false;
            i.importCameras = i.importLights = i.importBlendShapes = i.importVisibility = false;
            i.importNormals = ModelImporterNormals.Import;
            i.importTangents = ModelImporterTangents.None;
            i.meshCompression = ModelImporterMeshCompression.Off;
            i.isReadable = true;
            i.generateSecondaryUV = false;
            i.indexFormat = ModelImporterIndexFormat.Auto;
            i.preserveHierarchy = true;
            if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
        }

        static AudioClip Ses(string ad) => AssetDatabase.LoadAssetAtPath<AudioClip>(K + "Audio/" + ad + ".wav");
        static long Ucgen(Mesh m) { long n = 0; for (int i = 0; i < m.subMeshCount; i++) n += m.GetIndexCount(i) / 3; return n; }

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

        static void Yaz(Object hedef, params (string ad, object deger)[] alanlar)
        {
            var so = new SerializedObject(hedef);
            foreach (var (ad, deger) in alanlar)
            {
                var p = so.FindProperty(ad);
                switch (deger)
                {
                    case int i: p.intValue = i; break;
                    case float f: p.floatValue = f; break;
                    case bool x: p.boolValue = x; break;
                    case string s: p.stringValue = s; break;
                    default: p.objectReferenceValue = (Object)deger; break;
                }
            }
            so.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
