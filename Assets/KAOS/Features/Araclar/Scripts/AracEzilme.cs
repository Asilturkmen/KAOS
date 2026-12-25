using System;
using System.Collections.Generic;
using Unity.Burst;
using Unity.Collections;
using Unity.Jobs;
using Unity.Mathematics;
using UnityEngine;
using UnityEngine.Rendering;
using Object = UnityEngine.Object;

namespace Kaos.Araclar
{
    /// <summary>Gövdedeki bir ezik. Yer ve yön araca göredir, yön sacın itildiği taraftır.</summary>
    public struct Ezik
    {
        public float3 yer, yon;
        public float siddet;
        public float tohum;
    }

    /// <summary>
    /// Sacı ezer: her ezik mesh köşelerini darbe yönünde iter ve buruşturur. Mesh kopyası, ezik o parçaya ilk değdiğinde alınır;
    /// hesap Burst işlerinde sürer, sonucu sonraki karede mesh'e geçer. Asıl mesh'ler hiç değişmez. Modellerdeki düz yüzeylerin
    /// ortasında köşe olmadığı için kopya, uzun kenarları bölünmüş sık mesh'ten alınır.
    /// </summary>
    public sealed class AracEzilme : IDisposable
    {
        /// <summary>Aracın kutusu ve otomobile göre büyüklüğü. Ezilme sınırları bununla ölçeklenir.</summary>
        public struct Olcu
        {
            public float3 merkez, yari;
            public float olcek;

            public Olcu(Bounds kutu)
            {
                merkez = kutu.center;
                yari = kutu.extents;
                olcek = math.clamp(math.sqrt(kutu.size.z / 4.4f), 0.7f, 1.5f);
            }

            public readonly float Yaricap(float siddet) => math.lerp(0.34f, 1.25f, siddet) * olcek;
            public readonly float Derinlik(float siddet) => math.lerp(0.05f, 0.50f, siddet) * olcek;

            /// <summary>Burun ve kuyruk derin ezilir, kabin ve tavan daha az.</summary>
            public readonly float Sinir(float3 p)
            {
                var uc = math.saturate((math.abs(p.z - merkez.z) - yari.z + 1.05f * olcek) / (0.9f * olcek));
                var ust = (merkez.y + yari.y) * 0.74f;
                return math.lerp(math.lerp(0.26f, 0.62f, uc), 0.24f, math.saturate((p.y - ust) / 0.25f)) * olcek;
            }

            public static float3 Yumusat(float3 v, float sinir)
            {
                var boy = math.length(v);
                return boy < 1e-5f ? v : v / boy * (sinir * (1f - math.exp(-boy / sinir)));
            }
        }

        /// <summary>Ezilebilen bir parça. Dönmemiş hâliyle durduğu yer bilinir, kopyası gerekince alınır.</summary>
        public sealed class Parca
        {
            internal MeshFilter filtre;
            internal Mesh asil, mesh;
            internal float3 kaydir;
            internal Bounds kutu;
            internal bool ayrildi, kirli, bekliyor;
            internal JobHandle is_;
            internal NativeArray<float3> yer, normal, itme, itmeT, itmeB, sonYer, sonNormal;
            internal bool Dizili => yer.IsCreated;
            /// <summary>Kopyanın alındığı sık mesh. Üçgenleri ve köşeleri asıl mesh'inkinden çoktur.</summary>
            public Mesh Sik => AracEzilme.Sik(asil);
        }

        /// <summary>Bir karede bütün araçlar için yazılan köşe sınırı: zincirleme kazada yük birkaç kareye bölünür.</summary>
        const int KareBasinaKose = 50000;
        const float Adim = 0.02f;
        const MeshUpdateFlags Sessiz = MeshUpdateFlags.DontRecalculateBounds | MeshUpdateFlags.DontValidateIndices | MeshUpdateFlags.DontNotifyMeshUsers;
        static int kare, yazilan;
        static readonly Dictionary<Mesh, Mesh> sikler = new();

        readonly List<Parca> parcalar = new();
        readonly Olcu olcu;

        public AracEzilme(Olcu olcu) => this.olcu = olcu;

        /// <param name="yer">Parçanın araçtaki yeri (dönmemiş).</param>
        /// <param name="kutu">Mesh'in araca göre kutusu.</param>
        public Parca Tani(MeshFilter filtre, Vector3 yer, Bounds kutu)
        {
            var p = new Parca { filtre = filtre, asil = filtre.sharedMesh, kaydir = yer, kutu = kutu };
            parcalar.Add(p);
            return p;
        }

        /// <summary>Parçanın bu araca özel mesh kopyası.</summary>
        public Mesh Kopya(Parca p)
        {
            if (p.mesh != null) return p.mesh;
            p.mesh = Object.Instantiate(p.Sik);
            p.mesh.name = p.asil.name + " (hasarlı)";
            p.mesh.MarkDynamic();
            var b = p.mesh.bounds;
            b.Expand(0.6f);   // ezilen köşe kutunun dışına taşabilir, kamera erken elemesin
            p.mesh.bounds = b;
            return p.filtre.sharedMesh = p.mesh;
        }

        // Editör statikleri oyunlar arasında saklar; model yeniden içe aktarılınca eski mesh kalmasın
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            foreach (var m in sikler.Values) if (m != null) Object.DestroyImmediate(m);
            sikler.Clear();
        }

        public static bool Hazir(Mesh asil) => sikler.TryGetValue(asil, out var m) && m != null;

        /// <summary>Uzun kenarları bölünmüş mesh. Her model için bir kez hesaplanır, aynı modeldeki araçlar paylaşır.</summary>
        public static Mesh Sik(Mesh asil)
        {
            if (sikler.TryGetValue(asil, out var sik) && sik != null) return sik;
            using var veri = Mesh.AcquireReadOnlyMeshData(asil);
            var d = veri[0];
            var n = d.vertexCount;
            using var yer = new NativeList<float3>(n * 2, Allocator.TempJob);
            using var normal = new NativeList<float3>(n * 2, Allocator.TempJob);
            using var uv = new NativeList<float2>(n * 2, Allocator.TempJob);
            yer.ResizeUninitialized(n);
            normal.ResizeUninitialized(n);
            uv.Resize(n, NativeArrayOptions.ClearMemory);
            d.GetVertices(yer.AsArray().Reinterpret<Vector3>());
            d.GetNormals(normal.AsArray().Reinterpret<Vector3>());
            if (d.HasVertexAttribute(VertexAttribute.TexCoord0)) d.GetUVs(0, uv.AsArray().Reinterpret<Vector2>());
            var altlar = new NativeList<int>[d.subMeshCount];
            for (var i = 0; i < altlar.Length; i++)
            {
                var say = d.GetSubMesh(i).indexCount;
                altlar[i] = new NativeList<int>(say * 2, Allocator.TempJob);
                altlar[i].ResizeUninitialized(say);
                d.GetIndices(altlar[i].AsArray(), i);
                new BolmeIsi { yer = yer, normal = normal, uv = uv, ucgen = altlar[i], enUzun = math.max(0.2f, asil.bounds.size.z * 0.035f) }.Run();
            }
            sik = new Mesh { name = asil.name, indexFormat = yer.Length > 65000 ? IndexFormat.UInt32 : IndexFormat.UInt16 };
            sik.SetVertices(yer.AsArray());
            sik.SetNormals(normal.AsArray());
            sik.SetUVs(0, uv.AsArray());
            sik.subMeshCount = altlar.Length;
            for (var i = 0; i < altlar.Length; i++)
            {
                sik.SetIndices(altlar[i].AsArray(), MeshTopology.Triangles, i, false);
                altlar[i].Dispose();
            }
            sik.bounds = asil.bounds;
            return sikler[asil] = sik;
        }

        void Diz(Parca p)
        {
            Kopya(p);
            using var veri = Mesh.AcquireReadOnlyMeshData(p.Sik);
            var n = veri[0].vertexCount;
            NativeArray<float3> Bos(bool sil) => new(n, Allocator.Persistent, sil ? NativeArrayOptions.ClearMemory : NativeArrayOptions.UninitializedMemory);
            p.yer = Bos(false);
            p.normal = Bos(false);
            veri[0].GetVertices(p.yer.Reinterpret<Vector3>());
            veri[0].GetNormals(p.normal.Reinterpret<Vector3>());
            p.itme = Bos(true);
            p.itmeT = Bos(true);
            p.itmeB = Bos(true);
            p.sonYer = Bos(false);
            p.sonNormal = Bos(false);
        }

        /// <summary>Eziği köşelere ekler. Ezikler toplanır, hangisinin önce geldiği önemsizdir. Ardından Basla çağrılmalı.</summary>
        public void Ez(in Ezik e)
        {
            var uzan = olcu.Yaricap(e.siddet) * 1.15f;
            foreach (var p in parcalar)
            {
                if (p.ayrildi || p.kutu.SqrDistance(e.yer) > uzan * uzan) continue;
                if (!p.Dizili) Diz(p);
                p.is_ = new EzikIsi { yer = p.yer, normal = p.normal, kaydir = p.kaydir, ezik = e, olcu = olcu, itme = p.itme, itmeT = p.itmeT, itmeB = p.itmeB }.Schedule(p.yer.Length, 512, p.is_);
                p.kirli = true;
            }
        }

        /// <summary>Biriken eziklerin biçim hesabını başlatır.</summary>
        public void Basla()
        {
            foreach (var p in parcalar)
            {
                if (!p.kirli) continue;
                p.kirli = false;
                p.bekliyor = true;
                p.is_ = new BicimIsi { yer = p.yer, normal = p.normal, kaydir = p.kaydir, olcu = olcu, itme = p.itme, itmeT = p.itmeT, itmeB = p.itmeB, sonYer = p.sonYer, sonNormal = p.sonNormal }.Schedule(p.yer.Length, 512, p.is_);
            }
            JobHandle.ScheduleBatchedJobs();
        }

        public bool Mesgul
        {
            get
            {
                foreach (var p in parcalar) if (p.bekliyor) return true;
                return false;
            }
        }

        /// <summary>Hesabı biten parçaları mesh'e yazar, bitmeyeni beklemez.</summary>
        public void Topla()
        {
            if (kare != Time.frameCount) { kare = Time.frameCount; yazilan = 0; }
            foreach (var p in parcalar)
            {
                if (!p.bekliyor || yazilan > KareBasinaKose || !p.is_.IsCompleted) continue;
                yazilan += p.sonYer.Length;
                Yaz(p);
            }
        }

        static void Yaz(Parca p)
        {
            p.is_.Complete();
            p.bekliyor = false;
            p.mesh.SetVertices(p.sonYer, 0, p.sonYer.Length, Sessiz);
            p.mesh.SetNormals(p.sonNormal, 0, p.sonNormal.Length, Sessiz);
        }

        /// <summary>Kopan parçayı son hâliyle bırakır. Kopyası varsa onu verir ve silmek alana kalır, yoksa null.</summary>
        public Mesh Ayir(Parca p)
        {
            p.ayrildi = true;
            if (p.bekliyor) Yaz(p);
            Bosalt(p);
            var m = p.mesh;
            p.mesh = null;
            p.filtre.sharedMesh = p.asil;
            return m;
        }

        /// <summary>Bütün parçaları asıl mesh'lerine döndürür ve kopyaları siler. Araç yeniden ezilebilir.</summary>
        public void Onar()
        {
            foreach (var p in parcalar)
            {
                p.ayrildi = p.kirli = p.bekliyor = false;
                Bosalt(p);
                if (p.mesh == null) continue;
                Object.Destroy(p.mesh);
                p.mesh = null;
                if (p.filtre != null) p.filtre.sharedMesh = p.asil;
            }
        }

        public void Dispose() => Onar();

        static void Bosalt(Parca p)
        {
            if (!p.Dizili) return;
            p.is_.Complete();
            p.yer.Dispose();
            p.normal.Dispose();
            p.itme.Dispose();
            p.itmeT.Dispose();
            p.itmeB.Dispose();
            p.sonYer.Dispose();
            p.sonNormal.Dispose();
        }

        static void Eksenler(float3 n, out float3 t, out float3 b)
        {
            t = math.normalizesafe(math.cross(n, math.abs(n.y) < 0.9f ? new float3(0f, 1f, 0f) : new float3(1f, 0f, 0f)), new float3(1f, 0f, 0f));
            b = math.cross(n, t);
        }

        /// <summary>
        /// Uzun kenarları ortasından böler. Bölünmeye yalnızca kenarın boyu karar verdiği için komşu iki üçgen aynı yerden
        /// bölünür, arada yarık kalmaz.
        /// </summary>
        [BurstCompile]
        struct BolmeIsi : IJob
        {
            public NativeList<float3> yer, normal;
            public NativeList<float2> uv;
            public NativeList<int> ucgen;
            public float enUzun;

            public void Execute()
            {
                var orta = new NativeHashMap<long, int>(1024, Allocator.Temp);
                for (var tur = 0; tur < 7; tur++)
                {
                    var n = ucgen.Length;
                    for (var i = 0; i < n; i += 3)
                    {
                        var a = ucgen[i];
                        var b = ucgen[i + 1];
                        var c = ucgen[i + 2];
                        var ab = Bol(a, b, ref orta);
                        var bc = Bol(b, c, ref orta);
                        var ca = Bol(c, a, ref orta);
                        var say = (ab >= 0 ? 1 : 0) + (bc >= 0 ? 1 : 0) + (ca >= 0 ? 1 : 0);
                        if (say == 0) continue;
                        if (say == 3)
                        {
                            Koy(i, ab, bc, ca);
                            Ekle(a, ab, ca);
                            Ekle(ab, b, bc);
                            Ekle(ca, bc, c);
                            continue;
                        }
                        // tek bölünen ya da tek bölünmeyen kenar ab olana dek çevir
                        while (say == 1 ? ab < 0 : ab >= 0)
                        {
                            (a, b, c) = (b, c, a);
                            (ab, bc, ca) = (bc, ca, ab);
                        }
                        if (say == 1) { Koy(i, a, ab, c); Ekle(ab, b, c); }
                        else { Koy(i, ca, bc, c); Ekle(a, b, bc); Ekle(a, bc, ca); }
                    }
                    if (ucgen.Length == n) break;
                }
                orta.Dispose();
            }

            int Bol(int a, int b, ref NativeHashMap<long, int> orta)
            {
                if (math.distancesq(yer[a], yer[b]) <= enUzun * enUzun) return -1;
                var ad = (long)math.min(a, b) << 32 | (uint)math.max(a, b);
                if (orta.TryGetValue(ad, out var i)) return i;
                i = yer.Length;
                yer.Add((yer[a] + yer[b]) * 0.5f);
                normal.Add(math.normalizesafe(normal[a] + normal[b], normal[a]));
                uv.Add((uv[a] + uv[b]) * 0.5f);
                orta.Add(ad, i);
                return i;
            }

            void Koy(int i, int a, int b, int c) { ucgen[i] = a; ucgen[i + 1] = b; ucgen[i + 2] = c; }
            void Ekle(int a, int b, int c) { ucgen.Add(a); ucgen.Add(b); ucgen.Add(c); }
        }

        [BurstCompile(FloatPrecision.Low, FloatMode.Fast)]
        struct EzikIsi : IJobParallelFor
        {
            [ReadOnly] public NativeArray<float3> yer, normal;
            public NativeArray<float3> itme, itmeT, itmeB;
            public float3 kaydir;
            public Ezik ezik;
            public Olcu olcu;

            public void Execute(int i)
            {
                var p = yer[i] + kaydir;
                var q = p - ezik.yer;
                var boyuna = math.dot(q, ezik.yon);
                var r = olcu.Yaricap(ezik.siddet);
                var d = olcu.Derinlik(ezik.siddet);
                var uzan = r + Adim * 1.5f;
                if (math.lengthsq(q) - boyuna * boyuna > uzan * uzan || boyuna > d * 1.6f + 0.45f + Adim) return;

                Eksenler(normal[i], out var t, out var b);
                t *= Adim;
                b *= Adim;
                // İri kıvrımlar ve ince kırışıklar. Komşu iki noktanın gürültüsü yeniden hesaplanmaz, eğiminden bulunur
                var katOlcek = new float3(2.7f) / olcu.olcek;
                var kirisOlcek = new float3(5.2f, 6.5f, 4.4f) / olcu.olcek;
                var kat = noise.snoise(p * katOlcek + ezik.tohum, out float3 katEgim);
                var kiris = noise.snoise(p * kirisOlcek - ezik.tohum, out float3 kirisEgim);
                katEgim *= katOlcek;
                kirisEgim *= kirisOlcek;
                itme[i] += It(q, kat, kiris, r, d);
                itmeT[i] += It(q + t, kat + math.dot(katEgim, t), kiris + math.dot(kirisEgim, t), r, d);
                itmeB[i] += It(q + b, kat + math.dot(katEgim, b), kiris + math.dot(kirisEgim, b), r, d);
            }

            /// <summary>Bir noktanın bu ezikte ne kadar ve nereye itildiği. q: ezik merkezine göre yer.</summary>
            float3 It(float3 q, float kat, float kiris, float r, float d)
            {
                var boyuna = math.dot(q, ezik.yon);
                var yan = q - ezik.yon * boyuna;
                var uzak = math.length(yan);
                if (uzak >= r) return float3.zero;
                // Ortası düz, kenarı yumuşak çukur. Derindeki sac daha az itilir
                var w = 1f - uzak / r;
                w = math.saturate(w * w * (3f - 2f * w) * 1.35f);
                var arka = math.saturate(1f - boyuna / (d * 1.6f + 0.45f));
                // Sac keskin kat yerleriyle kırılır, hafif darbede pürüzsüz çöker
                var cizgi = 1f - math.abs(kiris) * 2f;
                var miktar = d * w * arka * (1f + (0.40f * kat + 0.17f * cizgi) * math.saturate(ezik.siddet * 3.5f));
                var topla = uzak > 0.001f ? -yan / uzak * (miktar * 0.12f) : float3.zero;
                return ezik.yon * miktar + topla + new float3(kat, cizgi * 0.5f, -kat) * (miktar * 0.10f);
            }
        }

        [BurstCompile(FloatPrecision.Low, FloatMode.Fast)]
        struct BicimIsi : IJobParallelFor
        {
            [ReadOnly] public NativeArray<float3> yer, normal, itme, itmeT, itmeB;
            [WriteOnly] public NativeArray<float3> sonYer, sonNormal;
            public float3 kaydir;
            public Olcu olcu;

            public void Execute(int i)
            {
                if (math.lengthsq(itme[i]) < 1e-10f && math.lengthsq(itmeT[i]) < 1e-10f)
                {
                    sonYer[i] = yer[i];
                    sonNormal[i] = normal[i];
                    return;
                }
                var eski = normal[i];
                Eksenler(eski, out var t, out var b);
                var sinir = olcu.Sinir(yer[i] + kaydir);
                var orta = Olcu.Yumusat(itme[i], sinir);
                var boy = t * Adim + Olcu.Yumusat(itmeT[i], sinir) - orta;
                var en = b * Adim + Olcu.Yumusat(itmeB[i], sinir) - orta;
                // Eksenler'de b = n x t olduğundan t x b = n
                var n = math.normalizesafe(math.cross(boy, en), eski);
                if (math.dot(n, eski) < -0.2f) n = math.normalizesafe(n + eski * 1.4f, eski);   // kat yerinde yüzey ters dönmesin
                sonYer[i] = yer[i] + orta;
                sonNormal[i] = n;
            }
        }
    }
}
