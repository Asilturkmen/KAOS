using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Silahlar
{
    /// <summary>Kan: sıçrayan damlalar, atardamar gibi vuran fışkırma, yere ve duvara yapışan lekeler. Ayarlar'dan kapatılır, kapalıyken uzuv da kopmaz.</summary>
    public class Kan : MonoBehaviour
    {
        const int LekeSayisi = 90;
        static Kan ornek;
        static int? acik;

        public static bool Acik
        {
            get => (acik ??= PlayerPrefs.GetInt("kaos.kan", 1)) == 1;
            set { acik = value ? 1 : 0; PlayerPrefs.SetInt("kaos.kan", acik.Value); }
        }

        class Pinar { public Transform ust; public Vector3 yer, yon; public float basladi, guc, son; }
        class Buyuyen { public Transform t; public float basladi, boy, sure; }

        readonly Transform[] lekeler = new Transform[LekeSayisi];
        readonly List<Pinar> pinarlar = new();
        readonly List<Buyuyen> buyuyen = new();
        readonly Mesh[] kareler = new Mesh[4];
        ParticleSystem damla;
        Material izMal;
        int sira;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Ayar() => KaosMenu.AyarEkle("Kan", () => { if (GUILayout.Button(Acik ? "Kan ve uzuv kopması: Açık" : "Kan ve uzuv kopması: Kapalı", GUILayout.Height(30f))) Acik = !Acik; });

        static Kan Al() => ornek ? ornek : ornek = new GameObject("Kan").AddComponent<Kan>();

        void Awake()
        {
            izMal = Resources.Load<Material>("KaosKatana/KanIzi");
            for (var i = 0; i < 4; i++)
            {
                float u = i * 0.25f, v = 0.5f;
                kareler[i] = new Mesh { name = "Kan izi", vertices = new[] { new Vector3(-.5f, -.5f), new Vector3(.5f, -.5f), new Vector3(.5f, .5f), new Vector3(-.5f, .5f) }, normals = new[] { Vector3.forward, Vector3.forward, Vector3.forward, Vector3.forward }, uv = new[] { new Vector2(u, v), new Vector2(u + .25f, v), new Vector2(u + .25f, 1f), new Vector2(u, 1f) }, triangles = new[] { 0, 2, 1, 0, 3, 2 } };
            }
            damla = new GameObject("Damlalar").AddComponent<ParticleSystem>();
            damla.transform.SetParent(transform, false);
            var m = damla.main;
            (m.simulationSpace, m.loop, m.playOnAwake, m.maxParticles) = (ParticleSystemSimulationSpace.World, true, true, 900);
            (m.gravityModifier, m.startLifetime, m.startSize) = (1.25f, new ParticleSystem.MinMaxCurve(0.35f, 0.9f), new ParticleSystem.MinMaxCurve(0.02f, 0.075f));
            var e = damla.emission;
            e.enabled = false;
            damla.Play();
            var s = damla.sizeOverLifetime;
            (s.enabled, s.size) = (true, new ParticleSystem.MinMaxCurve(1f, AnimationCurve.EaseInOut(0f, 1f, 1f, 0.25f)));
            var ta = damla.textureSheetAnimation;
            (ta.enabled, ta.numTilesX, ta.numTilesY, ta.animation, ta.rowMode, ta.rowIndex, ta.startFrame, ta.frameOverTime) = (true, 4, 2, ParticleSystemAnimationType.SingleRow, ParticleSystemAnimationRowMode.Custom, 1, new ParticleSystem.MinMaxCurve(0f, 0.999f), new ParticleSystem.MinMaxCurve(0f));
            var r = damla.GetComponent<ParticleSystemRenderer>();
            (r.sharedMaterial, r.renderMode, r.lengthScale, r.velocityScale, r.maxParticleSize) = (Resources.Load<Material>("KaosKatana/Kan"), ParticleSystemRenderMode.Stretch, 1.1f, 0.045f, 0.12f);
            r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
        }

        void OnDestroy() { foreach (var k in kareler) if (k) Destroy(k); }

        /// <summary>Darbeden saçılan kan. Bir kısmı arkadaki yüzeye ve yere leke olur.</summary>
        public static void Sicra(Vector3 yer, Vector3 yon, int adet, float hiz)
        {
            if (!Acik) return;
            var k = Al();
            k.Damla(yer, yon, adet, hiz, 0.55f);
            for (var i = 0; i < 2 + adet / 14; i++)
            {
                var d = (yon + Random.insideUnitSphere * 0.7f + Vector3.down * Random.Range(0.1f, 1.4f)).normalized;
                if (Physics.Raycast(yer, d, out var h, 4.5f, ~0, QueryTriggerInteraction.Ignore) && !h.rigidbody && !h.collider.GetComponentInParent<Health>()) Leke(h.point, h.normal, Random.Range(0.18f, 0.55f));
            }
        }

        void Damla(Vector3 yer, Vector3 yon, int adet, float hiz, float sacilma)
        {
            var e = new ParticleSystem.EmitParams { applyShapeToPosition = false };
            for (var i = 0; i < adet; i++)
            {
                e.position = yer + Random.insideUnitSphere * 0.04f;
                e.velocity = (yon + Random.insideUnitSphere * sacilma) * (hiz * Random.Range(0.35f, 1.1f));
                damla.Emit(e, 1);
            }
        }

        /// <summary>Kesikten nabız gibi fışkırma. ust hareket ettikçe onunla gider.</summary>
        public static void Kesik(Transform ust, Vector3 yer, Vector3 yon, float guc)
        {
            if (!Acik) return;
            var k = Al();
            k.Damla(yer, yon, (int)(34 * guc), 4.5f * guc, 0.6f);
            k.pinarlar.Add(new Pinar { ust = ust, yer = ust.InverseTransformPoint(yer), yon = ust.InverseTransformDirection(yon), basladi = Time.time, guc = guc });
            if (k.pinarlar.Count > 16) k.pinarlar.RemoveAt(0);
        }

        /// <summary>Yüzeye yapışan leke; birkaç anda yayılır. buyume saniye verilirse yavaşça göl olur.</summary>
        public static void Leke(Vector3 yer, Vector3 normal, float boy, Transform ust = null, float buyume = 0.25f)
        {
            if (!Acik) return;
            var k = Al();
            if (!k.izMal) return;
            var i = k.sira;
            k.sira = (k.sira + 1) % LekeSayisi;
            var t = k.lekeler[i];
            if (!t)
            {
                var o = new GameObject("Kan izi", typeof(MeshFilter), typeof(MeshRenderer));
                k.lekeler[i] = t = o.transform;
                var r = o.GetComponent<MeshRenderer>();
                (r.sharedMaterial, r.shadowCastingMode) = (k.izMal, UnityEngine.Rendering.ShadowCastingMode.Off);
            }
            t.GetComponent<MeshFilter>().sharedMesh = k.kareler[Random.Range(0, 4)];
            t.SetParent(null, false);
            t.SetPositionAndRotation(yer + normal * (0.006f + (i % 8) * 0.0008f), Quaternion.LookRotation(normal, Random.onUnitSphere));
            t.localScale = Vector3.one * (boy * 0.3f);
            t.SetParent(ust ? ust : k.transform, true);
            t.gameObject.SetActive(true);
            k.buyuyen.RemoveAll(b => b.t == t);
            k.buyuyen.Add(new Buyuyen { t = t, basladi = Time.time, boy = t.localScale.x / 0.3f, sure = buyume });
        }

        void Update()
        {
            for (var i = pinarlar.Count - 1; i >= 0; i--)
            {
                var p = pinarlar[i];
                var y = Time.time - p.basladi;
                if (!p.ust || y > 3.4f) { pinarlar.RemoveAt(i); continue; }
                var guc = p.guc * Mathf.Exp(-y * 1.1f) * (0.35f + 0.65f * Mathf.Pow(Mathf.Abs(Mathf.Sin(y * 5.2f)), 3f));   // nabız
                Vector3 yer = p.ust.TransformPoint(p.yer), yon = p.ust.TransformDirection(p.yon);
                var adet = guc * 150f * Time.deltaTime + p.son;
                p.son = adet - (int)adet;
                Damla(yer, yon, (int)adet, 1.2f + 3.6f * guc, 0.16f);
                if (y is > 1.1f and < 5f && p.guc > 0.9f && Physics.Raycast(yer + Vector3.up * 0.2f, Vector3.down, out var h, 2f, ~0, QueryTriggerInteraction.Ignore) && !h.rigidbody)
                {
                    Leke(h.point, h.normal, Random.Range(1.1f, 1.7f) * p.guc, null, 4f);   // altında biriken göl
                    p.guc *= 0.85f;
                    if (p.guc > 0.9f) p.guc = 0.89f;
                }
            }
            for (var i = buyuyen.Count - 1; i >= 0; i--)
            {
                var b = buyuyen[i];
                var g = Mathf.Clamp01((Time.time - b.basladi) / b.sure);
                if (b.t) b.t.localScale = Vector3.one * (b.boy * Mathf.Lerp(0.3f, 1f, 1f - (1f - g) * (1f - g)));
                if (g >= 1f || !b.t) buyuyen.RemoveAt(i);
            }
        }
    }

    /// <summary>Kısa süre ağır çekim. Online'da çalışmaz, herkesin zamanı aynı akmalı.</summary>
    public class AgirCekim : MonoBehaviour
    {
        static AgirCekim ornek;
        float biter, olcek = 1f, fizik;

        public static void Yap(float olcek, float sure)
        {
            if (Online.OnlineSistemi.Ornek && Online.OnlineSistemi.Ornek.Bagli) return;
            if (!ornek) { ornek = new GameObject("Ağır çekim").AddComponent<AgirCekim>(); ornek.fizik = Time.fixedDeltaTime; }
            ornek.olcek = Mathf.Min(olcek, ornek.biter > Time.unscaledTime ? ornek.olcek : 1f);
            ornek.biter = Mathf.Max(ornek.biter, Time.unscaledTime + sure);
            ornek.enabled = true;
        }

        void Update()
        {
            var bitti = Time.unscaledTime >= biter;
            var h = bitti ? 1f : olcek;
            Time.timeScale = Mathf.MoveTowards(Time.timeScale, h, Time.unscaledDeltaTime * (bitti ? 5f : 40f));
            Time.fixedDeltaTime = fizik * Mathf.Max(0.2f, Time.timeScale);
            if (bitti && Time.timeScale >= 1f) { olcek = 1f; enabled = false; }
        }

        void OnDisable() { Time.timeScale = 1f; if (fizik > 0f) Time.fixedDeltaTime = fizik; }
    }
}
