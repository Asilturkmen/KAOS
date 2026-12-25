using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace Kaos.Soygun.Editor
{
    /// <summary>
    /// Rektörlük soygununu kurar: içi Models/Rektorluk.fbx ve Data/Rektorluk.json'dan (ArtSource/soygun), eşyalar Models/Esyalar.fbx'ten.
    /// Kampüsün rektörlük modelinin odaları ve kapıları oyulmuş kopyasını da burada çıkarır; kampüs yeniden üretilirse tekrar çalıştır.
    /// Prefab'ı elle düzenleme, bir sonraki kurulumda silinir.
    /// </summary>
    public static class SoygunKur
    {
        const string K = "Assets/KAOS/Features/Soygun/", Cekirdek = "Assets/KAOS/Core/", BinaAdi = "RECTORS";
        static readonly Vector3 Kaydir = new(303f, 0f, 120f);   // kampüs metresi -> oyun

        // alıcının bekleyebileceği yerler (oyun metresi, yön) ve iş panoları
        static readonly (string ad, Vector4 yer)[] Alicilar =
        {
            ("Bilgisayar Mühendisliği otoparkı", new Vector4(287f, 0f, 176f, 200f)),
            ("Sabancı otoparkı", new Vector4(494f, 0f, -452f, 20f)),
            ("Little Little otoparkı", new Vector4(687f, 0f, -318f, 300f)),
        };
        static readonly Vector4[] Panolar = { new(282.5f, 0.4f, -210.5f, 173.5f), new(0f, 0f, 0f, 0f) };

#pragma warning disable 0649
        [Serializable] class Veri { public float[] yer, nokta, lamba, hucre, ekran, alarm, birak; public float f0, h; public string[] oda, nokta_ad; public int[] yol; public KapiV[] kapi; public YerV[] mal, kart; public KameraV[] kamera; }
        [Serializable] class KapiV { public string ad, model, tur; public float x, y, don, en, yon; }
        [Serializable] class YerV { public float x, y, z, don; public string[] tur; }
        [Serializable] class KameraV { public string ad; public float x, y, z, don; }
#pragma warning restore 0649

        [MenuItem("KAOS/Soygunu Kur")] public static void Menu() => Debug.Log(Kur());

        public static string Kur()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode) return "Önce Play'i durdur.";
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            foreach (var d in new[] { "Prefabs", "Materials", "Resources/KaosFeatures" }) Directory.CreateDirectory(K + d);
            var json = File.ReadAllText(K + "Data/Rektorluk.json");
            var v = JsonUtility.FromJson<Veri>(json);
            ModelAyarla("Rektorluk", false);
            ModelAyarla("Esyalar", true);
            var ic = AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/Rektorluk.fbx").GetComponentsInChildren<MeshFilter>(true).ToDictionary(m => m.name, m => m.sharedMesh);
            var esya = AssetDatabase.LoadAssetAtPath<GameObject>(K + "Models/Esyalar.fbx").GetComponentsInChildren<MeshRenderer>(true).ToDictionary(m => m.name);
            var mal = Malzemeler();
            var icMal = AssetDatabase.LoadAssetAtPath<Material>("Assets/KAOS/Features/SalamisYolu/Materials/Ic.mat");
            var camMal = AssetDatabase.LoadAssetAtPath<Material>("Assets/KAOS/Features/SalamisYolu/Materials/IcCam.mat");

            GameObject Esya(string ad, GameObject ust)
            {
                var g = Alt(ust, ad);
                g.AddComponent<MeshFilter>().sharedMesh = esya[ad].GetComponent<MeshFilter>().sharedMesh;
                var r = g.AddComponent<MeshRenderer>();
                r.sharedMaterials = esya[ad].sharedMaterials.Select(m => mal[m.name.Split('.')[0]]).ToArray();
                return g;
            }

            var kok = new GameObject("Soygun");
            kok.transform.SetPositionAndRotation(Kaydir + new Vector3(v.yer[0], v.f0, v.yer[1]), Quaternion.Euler(0f, -v.yer[2], 0f));
            var gorsel = Alt(kok, "Ic");
            var carpisma = Alt(kok, "Carpisma");
            var ucgen = 0L;
            foreach (var o in v.oda)
            {
                var g = Alt(gorsel, o);
                Ciz(g, ic["IC_" + o], icMal);
                ucgen += ic["IC_" + o].GetIndexCount(0) / 3;
                if (ic.TryGetValue("IC_" + o + "_G", out var cam)) Ciz(Alt(g, "Cam"), cam, camMal);
                if (ic.TryGetValue("IC_" + o + "_C", out var c)) Alt(carpisma, o).AddComponent<MeshCollider>().sharedMesh = c;
            }

            // ------------------------------------------------ kapılar
            var kapiKok = Alt(kok, "Kapilar");
            var kapilar = new List<SoygunKapi>();
            foreach (var k in v.kapi)
            {
                var g = Alt(kapiKok, k.ad);
                g.transform.SetLocalPositionAndRotation(new Vector3(k.x, 0f, k.y), Quaternion.Euler(0f, -k.don, 0f));
                Ciz(g, ic["IC_" + k.model], icMal);
                if (ic.TryGetValue("IC_" + k.model + "_G", out var cam)) Ciz(Alt(g, "Cam"), cam, camMal);
                var b = g.AddComponent<BoxCollider>();
                b.center = new Vector3(k.en / 2f, 1.135f, 0f);
                b.size = new Vector3(k.en, 2.27f, k.tur == "kasa" ? 0.3f : 0.08f);
                var kp = g.AddComponent<SoygunKapi>();
                Yaz(kp, ("tur", Enum.Parse<KapiTuru>(k.tur, true)), ("ad", k.ad), ("kutu", b), ("iceri", new Vector3(Mathf.Cos(k.yon * Mathf.Deg2Rad), 0f, Mathf.Sin(k.yon * Mathf.Deg2Rad))));
                kapilar.Add(kp);
            }
            for (var i = 1; i < kapilar.Count; i++)
                if (v.kapi[i].tur == "es") { Yaz(kapilar[i], ("es", kapilar[i - 1])); Yaz(kapilar[i - 1], ("es", kapilar[i])); }

            // ------------------------------------------------ kameralar ve panolar
            var kameralar = new List<Transform>();
            foreach (var k in v.kamera)
            {
                var g = Alt(kok, "Kamera " + k.ad);
                g.transform.SetLocalPositionAndRotation(new Vector3(k.x, k.z, k.y), Quaternion.Euler(22f, 90f - k.don, 0f));
                var bas = Esya("KameraBas", g);
                bas.transform.localPosition = new Vector3(0f, -0.05f, 0.1f);
                var ayak = Esya("KameraAyak", g);
                ayak.transform.localRotation = Quaternion.Euler(-22f, 0f, 0f);
                var c = g.AddComponent<SphereCollider>();
                c.radius = 0.2f;
                c.center = new Vector3(0f, -0.03f, 0.14f);
                var can = g.AddComponent<Health>();
                Yaz(can, ("max", 20f));
                kameralar.Add(g.transform);
            }
            var panolar = new List<Transform>();
            foreach (var p in PanoYerleri())
            {
                var g = Esya("Pano", kok);
                g.transform.SetPositionAndRotation(p, Quaternion.Euler(0f, p.w, 0f));
                var c = g.AddComponent<BoxCollider>();
                c.center = new Vector3(0f, 1.1f, 0f);
                c.size = new Vector3(1.8f, 2.2f, 0.16f);
                panolar.Add(g.transform);
            }

            // ------------------------------------------------ parça prefab'ları
            GameObject Kaydet(GameObject g, string ad)
            {
                var p = PrefabUtility.SaveAsPrefabAsset(g, K + "Prefabs/" + ad + ".prefab");
                Object.DestroyImmediate(g);
                return p;
            }
            GameObject EsyaPrefab(string ad)
            {
                var ust = new GameObject("gecici");
                var g = Esya(ad, ust);
                g.transform.SetParent(null, false);
                Object.DestroyImmediate(ust);
                return Kaydet(g, ad);
            }
            var mallar = Enum.GetNames(typeof(MalTuru)).Select(EsyaPrefab).ToArray();
            var kart = EsyaPrefab("Kart");
            var civi = EsyaPrefab("Civi");
            var mk = new GameObject("Matkap");
            Esya("Matkap", mk).name = "Govde";
            var govde = mk.transform.GetChild(0).GetComponent<MeshFilter>().sharedMesh;
            var kap = new GameObject("MatkapKok");
            mk.transform.SetParent(kap.transform, false);
            var matkap = Kaydet(kap, "Matkap");

            var gv = new GameObject("Guvenlik");
            var cc = gv.AddComponent<CharacterController>();
            (cc.height, cc.radius, cc.center, cc.stepOffset, cc.slopeLimit, cc.skinWidth) = (1.8f, 0.3f, Vector3.up * 0.93f, 0.35f, 50f, 0.03f);
            var kp2 = gv.AddComponent<CapsuleCollider>();
            (kp2.height, kp2.radius, kp2.center) = (1.8f, 0.34f, Vector3.up * 0.92f);
            var hc = gv.AddComponent<Health>();
            Yaz(hc, ("max", 100f));
            Yaz(gv.AddComponent<Guvenlik>(), ("govde", cc), ("kapsul", kp2), ("can", hc));
            var guvenlik = Kaydet(gv, "Guvenlik").GetComponent<Guvenlik>();

            var yuk = new GameObject("Yuk_Dis");
            var h = yuk.AddComponent<HeldModel>();
            (h.holdPosition, h.stance, h.stowOnBack) = (new Vector3(0f, -0.3f, 0.3f), 0f, true);
            HandGrip El(string ad, float yan)
            {
                var t = Alt(yuk, ad).transform;
                t.localPosition = new Vector3(0.2f * yan, 0f, -0.03f);
                t.localRotation = Quaternion.LookRotation(new Vector3(-0.25f * yan, 0f, 1f), Vector3.right * yan + Vector3.down * 0.5f);
                return new HandGrip { wrist = t, elbow = new Vector3(0.35f * yan, -0.5f, -0.8f) };
            }
            h.rightHand = El("SagTutus", 1f);
            h.leftHand = El("SolTutus", -1f);
            var yukDis = Kaydet(yuk, "Yuk_Dis").GetComponent<HeldModel>();
            var tg = new GameObject("TasinanMal");
            Yaz(tg.AddComponent<TasinanMal>(), ("displayName", "Yük"), ("bodyModel", yukDis));
            var tasinan = Kaydet(tg, "TasinanMal").GetComponent<TasinanMal>();
            var sok = SokTabancasiKur(mal);

            // ------------------------------------------------ ana bileşen
            var s = kok.AddComponent<Soygun>();
            var so = new SerializedObject(s);
            PlanYaz(so.FindProperty("plan"), v, json);
            var ses = so.FindProperty("sesler");
            void SesYaz(string alan, string yol) => ses.FindPropertyRelative(alan).objectReferenceValue = AssetDatabase.LoadAssetAtPath<AudioClip>(yol) ?? throw new Exception("Ses yok: " + yol);
            SesYaz("kapiAc", "Assets/KAOS/Features/BinaIci/Audio/KapiAc.wav");
            SesYaz("kapiKapat", "Assets/KAOS/Features/BinaIci/Audio/KapiKapat.wav");
            foreach (var a in new[] { "Kilitle", "KilitAc", "Maymuncuk", "Matkap", "Alarm", "Sok", "Kelepce", "Para", "Birak", "Kirilma", "Lastik", "Fark", "Telsiz" }) SesYaz(char.ToLowerInvariant(a[0]) + a[1..], K + "Audio/" + a + ".wav");
            Diz(so.FindProperty("kapilar"), kapilar);
            Diz(so.FindProperty("malModelleri"), mallar);
            Diz(so.FindProperty("kameralar"), kameralar);
            Diz(so.FindProperty("panolar"), panolar);
            void Koy(string alan, Object o) => so.FindProperty(alan).objectReferenceValue = o ? o : throw new Exception("Eksik: " + alan);
            Koy("guvenlikPrefab", guvenlik);
            Koy("karakterPrefab", KarakterBul());
            Koy("kartModeli", kart);
            Koy("matkapModeli", matkap);
            Koy("civiModeli", civi);
            Koy("ic", gorsel);
            Koy("sokPrefab", sok);
            Koy("tasinanPrefab", tasinan);
            so.ApplyModifiedPropertiesWithoutUndo();

            var kesik = KabukKur(kok, v, json);
            foreach (var t in kok.GetComponentsInChildren<Transform>(true)) GameObjectUtility.SetStaticEditorFlags(t.gameObject, 0);
            PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/Soygun.prefab");
            Object.DestroyImmediate(kok);
            AssetDatabase.SaveAssets();
            return $"Soygun kuruldu: {v.oda.Length} oda, {ucgen / 1000}k üçgen, {kapilar.Count} kapı, {v.mal.Length} mal yeri, {v.nokta_ad.Length} yol noktası. {kesik}";
        }

        static IEnumerable<Vector4> PanoYerleri()
        {
            yield return Panolar[0];
            // kafenin yanı: kafe prefab'ı taşınırsa pano da onunla gider
            var kafe = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/KAOS/Features/Kafe/Resources/KaosFeatures/Kafe.prefab").transform;
            var p = kafe.TransformPoint(KafePanosu);
            yield return new Vector4(p.x, p.y, p.z, kafe.eulerAngles.y + KafeYonu);
        }
        static readonly Vector3 KafePanosu = new(3.9f, 0f, 7.5f);
        const float KafeYonu = 0f;

        static KaosCharacter KarakterBul() =>
            AssetDatabase.FindAssets("t:Prefab", new[] { "Assets/KAOS/Core" }).Select(g => AssetDatabase.LoadAssetAtPath<GameObject>(AssetDatabase.GUIDToAssetPath(g)).GetComponent<KaosCharacter>()).First(c => c);

        static SokTabancasi SokTabancasiKur(Dictionary<string, Material> mal)
        {
            void Boya(GameObject g)
            {
                foreach (var r in g.GetComponentsInChildren<MeshRenderer>(true))
                    r.sharedMaterials = r.sharedMaterials.Select(m => m && m.name is "SilahKum" or "SilahAcik" ? mal["Sari"] : m && m.name is "SilahMetal" or "SilahPolimer" ? mal["Siyah"] : m && m.name == "SilahAksan" ? mal["Mavi"] : m).ToArray();
            }
            var d = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(Cekirdek + "Weapons/Tabanca_Dis.prefab"));
            Boya(d);
            var dis = PrefabUtility.SaveAsPrefabAsset(d, K + "Prefabs/SokTabancasi_Dis.prefab").GetComponent<HeldModel>();
            Object.DestroyImmediate(d);

            var g = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(Cekirdek + "Weapons/Tabanca.prefab"));
            Boya(g);
            foreach (var r in g.GetComponentsInChildren<Renderer>(true)) if (r.name.EndsWith("_Sarjor")) r.name = "Kartus";   // Kollar bunu şarjör sanıp değiştirmeye kalkmasın
            var w = new SerializedObject(g.GetComponent<Weapon>());
            var namlu = (Transform)w.FindProperty("muzzle").objectReferenceValue;
            var kalca = w.FindProperty("hipPosition").vector3Value;
            Object.DestroyImmediate(g.GetComponent<Weapon>());
            var t = g.AddComponent<SokTabancasi>();
            Yaz(t, ("displayName", "Şok tabancası"), ("bodyModel", dis), ("hipPosition", kalca), ("namlu", namlu), ("ses", AssetDatabase.LoadAssetAtPath<AudioClip>(K + "Audio/Sok.wav")));
            var p = PrefabUtility.SaveAsPrefabAsset(g, K + "Prefabs/SokTabancasi.prefab").GetComponent<SokTabancasi>();
            Object.DestroyImmediate(g);
            return p;
        }

        // ------------------------------------------------------------ plan
        static void PlanYaz(SerializedProperty p, Veri v, string json)
        {
            void Yerler(string alan, YerV[] l)
            {
                var a = p.FindPropertyRelative(alan);
                a.arraySize = l.Length;
                for (var i = 0; i < l.Length; i++)
                {
                    var e = a.GetArrayElementAtIndex(i);
                    e.FindPropertyRelative("yer").vector3Value = new Vector3(l[i].x, l[i].z, l[i].y);
                    e.FindPropertyRelative("yon").floatValue = 90f - l[i].don;
                    e.FindPropertyRelative("turler").stringValue = string.Join(" ", l[i].tur ?? Array.Empty<string>());
                }
            }
            Yerler("mallar", v.mal);
            Yerler("kartlar", v.kart);
            var km = p.FindPropertyRelative("kameralar");
            km.arraySize = v.kamera.Length;
            for (var i = 0; i < v.kamera.Length; i++)
            {
                km.GetArrayElementAtIndex(i).FindPropertyRelative("ad").stringValue = v.kamera[i].ad;
                km.GetArrayElementAtIndex(i).FindPropertyRelative("yer").vector3Value = new Vector3(v.kamera[i].x, v.kamera[i].z, v.kamera[i].y);
                km.GetArrayElementAtIndex(i).FindPropertyRelative("yon").floatValue = 90f - v.kamera[i].don;
            }
            void Noktalar(string alan, float[] d, float y)
            {
                var a = p.FindPropertyRelative(alan);
                a.arraySize = d.Length / 2;
                for (var i = 0; i < d.Length / 2; i++) a.GetArrayElementAtIndex(i).vector3Value = new Vector3(d[i * 2], y, d[i * 2 + 1]);
            }
            Noktalar("noktalar", v.nokta, 0f);
            Noktalar("lambalar", v.lamba, 2.75f);
            var ad = p.FindPropertyRelative("noktaAdlari");
            ad.arraySize = v.nokta_ad.Length;
            for (var i = 0; i < v.nokta_ad.Length; i++) ad.GetArrayElementAtIndex(i).stringValue = v.nokta_ad[i];
            Sayilar(p.FindPropertyRelative("yollar"), v.yol);
            var dv = IcIce(json, "devriye");
            var dp = p.FindPropertyRelative("devriyeler");
            dp.arraySize = dv.Count;
            for (var i = 0; i < dv.Count; i++) Sayilar(dp.GetArrayElementAtIndex(i).FindPropertyRelative("noktalar"), dv[i].Select(x => (int)x).ToArray());
            var od = new Vector4[] { new(-14.9f, -17.4f, 14f, -8.7f), new(13.9f, -13.9f, 19f, -11.1f), new(18.7f, -19.8f, 28.4f, 16.6f), new(-27.3f, -7.5f, -17.4f, 7.4f), new(-19.1f, -13.9f, -14.7f, -7.4f) };
            var op = p.FindPropertyRelative("odalar");
            op.arraySize = od.Length;
            for (var i = 0; i < od.Length; i++) op.GetArrayElementAtIndex(i).vector4Value = od[i];
            void Yer(string alan, float[] d, float y) => p.FindPropertyRelative(alan).vector3Value = new Vector3(d[0], y, d[1]);
            Yer("hucre", v.hucre, 0f);
            Yer("ekran", v.ekran, 1.3f);
            Yer("alarm", v.alarm, 0.9f);
            Yer("birak", v.birak, 0f);
            var al = p.FindPropertyRelative("alicilar");
            var aa = p.FindPropertyRelative("aliciAdlari");
            al.arraySize = aa.arraySize = Alicilar.Length;
            for (var i = 0; i < Alicilar.Length; i++) { al.GetArrayElementAtIndex(i).vector4Value = Alicilar[i].yer; aa.GetArrayElementAtIndex(i).stringValue = Alicilar[i].ad; }
        }

        static void Sayilar(SerializedProperty p, int[] d)
        {
            p.arraySize = d.Length;
            for (var i = 0; i < d.Length; i++) p.GetArrayElementAtIndex(i).intValue = d[i];
        }

        /// <summary>JsonUtility iç içe dizi okuyamaz: "ad":[[..],[..]] burada açılır.</summary>
        static List<float[]> IcIce(string json, string ad)
        {
            var bas = json.IndexOf($"\"{ad}\":[[", StringComparison.Ordinal) + ad.Length + 5;
            var son = json.IndexOf("]]", bas, StringComparison.Ordinal);
            return json[bas..son].Split("],[").Select(s => s.Split(',').Select(x => float.Parse(x, System.Globalization.CultureInfo.InvariantCulture)).ToArray()).ToList();
        }

        // ------------------------------------------------------------ kabuk
        static string KabukKur(GameObject kok, Veri v, string json)
        {
            var kampus = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/KAOS/Features/Kampus/Resources/KaosFeatures/Kampus.prefab").transform;
            var bina = kampus.GetComponentsInChildren<Transform>(true).First(t => t.name == BinaAdi);
            var yakin = bina.Find("Yakin").GetComponent<MeshFilter>().sharedMesh;
            var carp = bina.GetComponent<MeshCollider>().sharedMesh;
            var kutular = IcIce(json, "kes").Select(k => new Bounds { min = new Vector3(k[0], k[4], k[1]), max = new Vector3(k[2], k[5], k[3]) }).ToArray();
            var yerel = kok.transform.worldToLocalMatrix * bina.localToWorldMatrix;
            Mesh Yap(Mesh m, string ad)
            {
                var y = Oy(m, yerel, kutular);
                var yol = K + "Models/" + ad + ".asset";
                var eski = AssetDatabase.LoadAssetAtPath<Mesh>(yol);
                if (eski) { EditorUtility.CopySerialized(y, eski); eski.name = ad; Object.DestroyImmediate(y); return eski; }
                y.name = ad;
                AssetDatabase.CreateAsset(y, yol);
                return y;
            }
            var a = Yap(yakin, "RektorlukKabuk");
            var b = Yap(carp, "RektorlukKabukCarpisma");
            Yaz(kok.AddComponent<RektorlukKabugu>(), ("bina", BinaAdi), ("asilGorunus", yakin), ("asilCarpisma", carp), ("gorunus", a), ("carpisma", b), ("nokta", yakin.vertexCount));
            return $"Kabuk {yakin.triangles.Length / 3} -> {a.triangles.Length / 3} üçgen, çarpışma {carp.triangles.Length / 3} -> {b.triangles.Length / 3}";
        }

        struct Nokta
        {
            public Vector3 p, n; public Vector4 t, u0, u1; public Color c;
            public static Nokta Ara(in Nokta a, in Nokta b, float s) => new() { p = Vector3.Lerp(a.p, b.p, s), n = Vector3.Lerp(a.n, b.n, s), t = Vector4.Lerp(a.t, b.t, s), u0 = Vector4.Lerp(a.u0, b.u0, s), u1 = Vector4.Lerp(a.u1, b.u1, s), c = Color.Lerp(a.c, b.c, s) };
        }

        /// <summary>Modelden kutuların içine düşen yüzeyleri çıkarır, sınırdan geçen üçgenleri keser.</summary>
        static Mesh Oy(Mesh m, Matrix4x4 yerel, Bounds[] kutular)
        {
            var P = m.vertices; var N = m.normals; var T = m.tangents; var C = m.colors;
            var U0 = new List<Vector4>(); var U1 = new List<Vector4>();
            m.GetUVs(0, U0); m.GetUVs(1, U1);
            Nokta Al(int i) => new() { p = P[i], n = N.Length > 0 ? N[i] : Vector3.up, t = T.Length > 0 ? T[i] : default, u0 = U0.Count > 0 ? U0[i] : default, u1 = U1.Count > 0 ? U1[i] : default, c = C.Length > 0 ? C[i] : Color.white };
            var yeni = new List<Nokta>();
            var alt = new List<List<int>>();
            for (var s = 0; s < m.subMeshCount; s++)
            {
                var f = m.GetTriangles(s);
                var y = new List<int>(f.Length);
                for (var i = 0; i < f.Length; i += 3)
                {
                    var parcalar = new List<List<Nokta>> { new() { Al(f[i]), Al(f[i + 1]), Al(f[i + 2]) } };
                    var degisti = false;
                    foreach (var k in kutular)
                    {
                        var sonra = new List<List<Nokta>>();
                        foreach (var q in parcalar)
                        {
                            var b = new Bounds(yerel.MultiplyPoint3x4(q[0].p), Vector3.zero);
                            foreach (var x in q) b.Encapsulate(yerel.MultiplyPoint3x4(x.p));
                            if (!(b.min.x < k.max.x && b.max.x > k.min.x && b.min.y < k.max.y && b.max.y > k.min.y && b.min.z < k.max.z && b.max.z > k.min.z)) { sonra.Add(q); continue; }
                            var kalan = q;
                            var disari = new List<List<Nokta>>();
                            for (var d = 0; d < 6 && kalan.Count > 2; d++)
                            {
                                float Uzak(in Nokta a) { var e = yerel.MultiplyPoint3x4(a.p); return d % 2 == 0 ? e[d / 2] - k.min[d / 2] : k.max[d / 2] - e[d / 2]; }   // > 0 içeride
                                var ic = new List<Nokta>(); var dis = new List<Nokta>();
                                for (var j = 0; j < kalan.Count; j++)
                                {
                                    var a = kalan[j]; var c = kalan[(j + 1) % kalan.Count];
                                    float ua = Uzak(a), uc = Uzak(c);
                                    (ua >= 0f ? ic : dis).Add(a);
                                    if (ua >= 0f != uc >= 0f) { var o = Nokta.Ara(a, c, ua / (ua - uc)); ic.Add(o); dis.Add(o); }
                                }
                                if (dis.Count > 2) disari.Add(dis);
                                kalan = ic;
                            }
                            if (kalan.Count < 3) { sonra.Add(q); continue; }   // yalnızca çevre kutusu değmiş
                            sonra.AddRange(disari);
                            degisti = true;
                        }
                        parcalar = sonra;
                    }
                    if (!degisti) { y.Add(f[i]); y.Add(f[i + 1]); y.Add(f[i + 2]); continue; }
                    foreach (var q in parcalar)
                        for (var j = 1; j + 1 < q.Count; j++) { var b = P.Length + yeni.Count; yeni.Add(q[0]); yeni.Add(q[j]); yeni.Add(q[j + 1]); y.Add(b); y.Add(b + 1); y.Add(b + 2); }
                }
                alt.Add(y);
            }
            var o2 = new Mesh { indexFormat = P.Length + yeni.Count > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
            o2.vertices = P.Concat(yeni.Select(v => v.p)).ToArray();
            if (N.Length > 0) o2.normals = N.Concat(yeni.Select(v => v.n.normalized)).ToArray();
            if (T.Length > 0) o2.tangents = T.Concat(yeni.Select(v => v.t)).ToArray();
            if (C.Length > 0) o2.colors = C.Concat(yeni.Select(v => v.c)).ToArray();
            if (U0.Count > 0) o2.SetUVs(0, U0.Concat(yeni.Select(v => v.u0)).ToList());
            if (U1.Count > 0) o2.SetUVs(1, U1.Concat(yeni.Select(v => v.u1)).ToList());
            o2.subMeshCount = alt.Count;
            for (var s = 0; s < alt.Count; s++) o2.SetTriangles(alt[s], s);
            o2.RecalculateBounds();
            return o2;
        }

        // ------------------------------------------------------------ yardımcılar
        static Dictionary<string, Material> Malzemeler()
        {
            var d = new Dictionary<string, Material>();
            void M(string ad, string renk, float metal, float parlak, string doku = null, float isik = 0f)
            {
                var yol = K + "Materials/" + ad + ".mat";
                var m = AssetDatabase.LoadAssetAtPath<Material>(yol);
                if (!m) { m = new Material(Shader.Find("Universal Render Pipeline/Lit")); AssetDatabase.CreateAsset(m, yol); }
                ColorUtility.TryParseHtmlString("#" + renk, out var c);
                m.SetColor("_BaseColor", c);
                m.SetFloat("_Metallic", metal);
                m.SetFloat("_Smoothness", parlak);
                if (doku != null) m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/" + doku + ".png"));
                if (isik > 0f) { m.EnableKeyword("_EMISSION"); m.SetColor("_EmissionColor", c * isik); m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None; }
                EditorUtility.SetDirty(m);
                d[ad] = m;
            }
            M("Altin", "D9A63A", 0.85f, 0.72f); M("Ahsap", "4B2D1B", 0f, 0.45f); M("Siyah", "19191C", 0.1f, 0.5f); M("Metal", "A9AEB4", 0.8f, 0.65f); M("Bronz", "7A5230", 0.75f, 0.55f);
            M("Beyaz", "EDEBE5", 0f, 0.4f); M("Kirmizi", "B3221F", 0f, 0.5f); M("Mavi", "2563B8", 0f, 0.5f); M("Kumas", "2F3A30", 0f, 0.12f); M("Sari", "E8B62C", 0f, 0.45f); M("Cini", "1F5E9A", 0.05f, 0.85f);
            M("Ekran", "3F7FB0", 0f, 0.7f, null, 1.1f); M("Yesil", "3C6B4A", 0.2f, 0.45f); M("Para", "6E9A6A", 0f, 0.2f); M("Antrasit", "3A3D43", 0.55f, 0.55f); M("Mantar", "A9794C", 0f, 0.1f); M("Kagit", "E9DDBB", 0f, 0.1f);
            for (var i = 1; i < 4; i++) M("Tablo" + i, "FFFFFF", 0f, 0.35f, "Tablo" + i);
            return d;
        }

        static void ModelAyarla(string ad, bool malzemeli)
        {
            var i = (ModelImporter)AssetImporter.GetAtPath(K + "Models/" + ad + ".fbx");
            var once = EditorJsonUtility.ToJson(i);
            i.materialImportMode = malzemeli ? ModelImporterMaterialImportMode.ImportViaMaterialDescription : ModelImporterMaterialImportMode.None;
            i.animationType = ModelImporterAnimationType.None;
            i.importAnimation = i.importCameras = i.importLights = i.importBlendShapes = i.importVisibility = false;
            i.importNormals = ModelImporterNormals.Import;
            i.importTangents = ModelImporterTangents.None;
            i.meshCompression = ModelImporterMeshCompression.Off;
            i.isReadable = !malzemeli;   // çarpışma modelleri açılışta okunur
            i.preserveHierarchy = true;
            if (once != EditorJsonUtility.ToJson(i)) i.SaveAndReimport();
        }

        static GameObject Alt(GameObject ust, string ad)
        {
            var g = new GameObject(ad);
            g.transform.SetParent(ust.transform, false);
            return g;
        }

        static void Ciz(GameObject g, Mesh m, Material mal)
        {
            g.AddComponent<MeshFilter>().sharedMesh = m;
            var r = g.AddComponent<MeshRenderer>();
            r.sharedMaterial = mal;
            r.shadowCastingMode = ShadowCastingMode.Off;
            r.receiveShadows = false;
            r.lightProbeUsage = LightProbeUsage.Off;
            r.reflectionProbeUsage = ReflectionProbeUsage.Off;
        }

        static void Diz<T>(SerializedProperty p, IReadOnlyList<T> l) where T : Object
        {
            p.arraySize = l.Count;
            for (var i = 0; i < l.Count; i++) p.GetArrayElementAtIndex(i).objectReferenceValue = l[i];
        }

        static void Yaz(Object o, params (string alan, object deger)[] alanlar)
        {
            var so = new SerializedObject(o);
            foreach (var (alan, deger) in alanlar)
            {
                var p = so.FindProperty(alan) ?? throw new Exception($"{o.GetType().Name}.{alan} yok");
                switch (deger)
                {
                    case Object x: p.objectReferenceValue = x; break;
                    case string x: p.stringValue = x; break;
                    case float x: p.floatValue = x; break;
                    case int x: p.intValue = x; break;
                    case Vector3 x: p.vector3Value = x; break;
                    case Enum x: p.enumValueIndex = Convert.ToInt32(x); break;
                    default: throw new Exception("Tür: " + deger);
                }
            }
            so.ApplyModifiedPropertiesWithoutUndo();
        }
    }
}
