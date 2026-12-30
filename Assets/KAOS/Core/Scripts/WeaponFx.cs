using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos
{
    /// <summary>Atışın görüntüsü ve sesi: her atışta değişen namlu alevi, fırlayan kovan, ince duman, ses katmanları ve ortama göre yankı.</summary>
    public abstract partial class Weapon
    {
        static readonly Dictionary<string, List<AudioClip>> library = new();
        static readonly int Seed = Shader.PropertyToID("_Tohum"), Power = Shader.PropertyToID("_Guc");
        static Material flashMaterial;
        static Mesh flashMesh;

        MeshRenderer flash;
        MaterialPropertyBlock flashBlock;
        Light flashLight;
        float lightPower, flashAge = 9f, smokeDebt, heat;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            library.Clear();
            flashMaterial = null;
            flashMesh = null;
        }

        /// <summary>Ses ailesi: dosya adının başı (tufek_kurma, tabanca_birak...).</summary>
        protected virtual string Family => Style == ReloadStyle.Pistol ? "tabanca" : "tufek";
        bool StagedReloadSounds => HasMagazineReload && Has(Family + "_sarjorgir");

        static void LoadLibrary()
        {
            if (library.Count > 0) return;
            library[""] = new List<AudioClip>();
            foreach (var clip in Resources.LoadAll<AudioClip>("KaosSilah"))
            {
                var name = clip.name;
                var cut = name.LastIndexOf('_');
                if (cut > 0 && int.TryParse(name[(cut + 1)..], out _)) name = name[..cut];
                if (!library.TryGetValue(name, out var list)) library[name] = list = new List<AudioClip>();
                list.Add(clip);
            }
        }

        static bool Has(string name)
        {
            LoadLibrary();
            return library.TryGetValue(name, out var l) && l.Count > 0;
        }

        /// <summary>Resources/KaosSilah içinden adıyla bir kayıt; yoksa null. Başka yer de kullanabilir (isabet, kovan).</summary>
        public static AudioClip Clip(string name) => Has(name) ? library[name][Random.Range(0, library[name].Count)] : null;

        protected void SoundLayer(string name, float volume, AudioClip fallback = null)
        {
            var clip = Clip(name);
            if (clip == null) clip = fallback;
            if (clip != null && Owner != null) Owner.Sounds.Play(clip, volume, 0.04f);
        }

        void InitFx()
        {
            LoadLibrary();
            if (OwnRunPose) Owner.Motor.Stepped += Rattle;
            if (muzzleFlash == null || !FiresBullets) return;
            if (muzzleFlash.TryGetComponent<Light>(out var near))
            {
                // Işık namlunun ucunda değil biraz önündedir, yoksa elleri bembeyaz patlatır
                near.enabled = false;
                flashLight = new GameObject("Namlu ışığı").AddComponent<Light>();
                flashLight.transform.SetParent(muzzleFlash.transform, false);
                flashLight.transform.localPosition = new Vector3(0f, 0.05f, Style == ReloadStyle.Pistol ? 0.6f : 0.35f);
                (flashLight.type, flashLight.color, flashLight.range, flashLight.shadows) = (LightType.Point, near.color, near.range, LightShadows.None);
                lightPower = near.intensity;
            }
            if (!flashMaterial) flashMaterial = Resources.Load<Material>("KaosSilah/NamluAlevi");
            if (!flashMaterial) return;
            foreach (var old in muzzleFlash.GetComponentsInChildren<MeshRenderer>(true)) old.enabled = false;
            var o = new GameObject("Alev Yıldızı", typeof(MeshFilter), typeof(MeshRenderer));
            o.transform.SetParent(muzzleFlash.transform, false);
            o.GetComponent<MeshFilter>().sharedMesh = flashMesh ? flashMesh : flashMesh = FlashMesh();
            flash = o.GetComponent<MeshRenderer>();
            (flash.sharedMaterial, flash.shadowCastingMode, flash.receiveShadows) = (flashMaterial, ShadowCastingMode.Off, false);
            flashBlock = new MaterialPropertyBlock();
        }

        void OnDestroy()
        {
            if (Owner != null && Owner.Motor != null) Owner.Motor.Stepped -= Rattle;
        }

        /// <summary>Koşarken her adımda silah ve kayış tıkırdar.</summary>
        void Rattle()
        {
            if (isActiveAndEnabled && sprint > 0.6f) SoundLayer("kos", 0.22f);
        }

        /// <summary>Namluya dik bir yıldız ve onu kesen iki uzun dil. uv2.x: 0 yıldız, 1 dil.</summary>
        static Mesh FlashMesh()
        {
            var v = new List<Vector3>();
            var u = new List<Vector3>();
            var t = new List<int>();
            void Quad(Vector3 center, Vector3 x, Vector3 y, float kind)
            {
                var i = v.Count;
                v.Add(center - x - y); v.Add(center + x - y); v.Add(center + x + y); v.Add(center - x + y);
                u.Add(new Vector3(0f, 0f, kind)); u.Add(new Vector3(1f, 0f, kind)); u.Add(new Vector3(1f, 1f, kind)); u.Add(new Vector3(0f, 1f, kind));
                t.AddRange(new[] { i, i + 2, i + 1, i, i + 3, i + 2 });
            }
            Quad(new Vector3(0f, 0f, 0.015f), Vector3.right * 0.11f, Vector3.up * 0.11f, 0f);
            Quad(new Vector3(0f, 0f, 0.055f), Vector3.right * 0.07f, Vector3.up * 0.07f, 0f);
            Quad(new Vector3(0f, 0f, 0.12f), Vector3.right * 0.055f, Vector3.forward * 0.13f, 1f);
            Quad(new Vector3(0f, 0f, 0.12f), Vector3.up * 0.055f, Vector3.forward * 0.13f, 1f);
            var m = new Mesh { name = "Namlu alevi" };
            m.SetVertices(v); m.SetUVs(0, u); m.SetTriangles(t, 0);
            m.bounds = new Bounds(Vector3.zero, Vector3.one);
            return m;
        }

        void FireFx()
        {
            flashAge = 0f;
            heat = Mathf.Min(1f, heat + 0.055f);
            if (muzzleFlash != null) muzzleFlash.SetActive(true);
            if (flash != null)
            {
                flash.transform.localRotation = Quaternion.Euler(0f, 0f, Random.value * 360f);
                flash.transform.localScale = Vector3.one * Random.Range(0.75f, 1.25f) * Mathf.Lerp(1f, 0.72f, Aim01);
                flashBlock.SetFloat(Seed, Random.value * 100f);
                flashBlock.SetFloat(Power, 1f);
                flash.SetPropertyBlock(flashBlock);
            }
            if (FiresBullets && muzzle != null) smokeDebt += 1.2f;

            Owner.Sounds.Play(ShotSound, 0.65f, 0.035f);
            if (!FiresBullets) return;
            SoundLayer(Family + "_mekanizma", 0.32f);
            var tail = Clip(Surroundings());
            if (tail != null && streak % 3 == 1) Owner.Sounds.Play(tail, 0.42f, 0.03f);
            if (EjectsCase) Shells.Eject(EjectPoint, transform.rotation, Owner.Motor.Velocity, Style == ReloadStyle.Pistol);
        }

        /// <summary>Kovan kendiliğinden fırlasın mı? Sürgülü ve kırma silah bunu kendi hareketinde yapar.</summary>
        protected virtual bool EjectsCase => HasMagazineReload;
        Vector3 EjectPoint => Style == ReloadStyle.Pistol ? transform.TransformPoint(new Vector3(0.012f, 0.032f, 0.045f)) : transform.TransformPoint(new Vector3(0.024f, 0.030f, 0.075f));

        float surroundingsAt = -9f;
        string surroundings = "kuyruk_acik";

        /// <summary>Atışın yankısı: tavan varsa içerisi, iki yanda duvar varsa sokak, yoksa açık alan.</summary>
        string Surroundings()
        {
            if (Time.time < surroundingsAt + 0.8f) return surroundings;
            surroundingsAt = Time.time;
            var p = Owner.transform.position + Vector3.up * 1.7f;
            if (Physics.Raycast(p, Vector3.up, 7f, ~0, QueryTriggerInteraction.Ignore)) return surroundings = "kuyruk_ic";
            var walls = 0;
            for (var i = 0; i < 8; i++) if (Physics.Raycast(p, Quaternion.Euler(0f, i * 45f, 0f) * Vector3.forward, 26f, ~0, QueryTriggerInteraction.Ignore)) walls++;
            return surroundings = walls >= 4 ? "kuyruk_sokak" : "kuyruk_acik";
        }

        void TickFx(float dt)
        {
            flashAge += dt;
            heat = Mathf.Max(0f, heat - dt * 0.32f);
            if (muzzleFlash != null && muzzleFlash.activeSelf)
            {
                // Bir iki kare tam parlak, sonra hızla söner; ışık çevreyi bir an aydınlatır
                var k = Mathf.Clamp01(1f - flashAge / 0.055f);
                if (flash != null) { flashBlock.SetFloat(Power, k * k); flash.SetPropertyBlock(flashBlock); }
                if (flashLight != null) flashLight.intensity = lightPower * k * Random.Range(0.85f, 1.15f);
                if (flashAge > 0.055f) muzzleFlash.SetActive(false);
            }
            if (muzzle == null || !FiresBullets) return;
            // Namlu ısındıysa ateş kesilince ince ince tüter; atarken hedefi kapatacak kadar duman çıkmaz
            if (heat > 0.35f && flashAge > 0.12f && flashAge < 2.4f) smokeDebt += dt * 16f * heat;
            for (; smokeDebt >= 1f; smokeDebt--) GunSmoke.Puff(muzzle.position + muzzle.forward * 0.02f, muzzle.forward * (flashAge < 0.1f ? 1.1f : 0.05f) + Vector3.up * 0.22f + Owner.Motor.Velocity * 0.6f, Mathf.Lerp(0.16f, 0.08f, Aim01));
        }

        void DropMagazine()
        {
            var source = magazine != null ? magazine.GetComponentInChildren<MeshFilter>() : null;
            if (source == null) return;
            var o = new GameObject("Boş şarjör", typeof(MeshFilter), typeof(MeshRenderer));
            o.transform.SetPositionAndRotation(source.transform.position, source.transform.rotation);
            o.GetComponent<MeshFilter>().sharedMesh = source.sharedMesh;
            o.GetComponent<MeshRenderer>().sharedMaterials = source.GetComponent<MeshRenderer>().sharedMaterials;
            var box = o.AddComponent<BoxCollider>();
            (box.center, box.size) = (source.sharedMesh.bounds.center, source.sharedMesh.bounds.size);
            foreach (var c in Owner.GetComponentsInChildren<Collider>()) Physics.IgnoreCollision(box, c);
            var body = o.AddComponent<Rigidbody>();
            (body.mass, body.interpolation) = (0.2f, RigidbodyInterpolation.Interpolate);
            body.linearVelocity = Owner.Motor.Velocity + transform.up * -1.6f;
            body.angularVelocity = Random.insideUnitSphere * 5f;
            o.AddComponent<DroppedPart>();
            Destroy(o, 12f);
        }
    }

    /// <summary>Yere düşünce bir kez ses çıkaran parça.</summary>
    public class DroppedPart : MonoBehaviour
    {
        bool sounded;

        void OnCollisionEnter(Collision c)
        {
            if (sounded) return;
            sounded = true;
            var clip = Weapon.Clip("sarjordus");
            if (clip != null) AudioSource.PlayClipAtPoint(clip, transform.position, 0.6f);
        }
    }

    /// <summary>Fırlayan kovanlar. Fizik gövdesi yoktur: uçar, bir iki kez seker, yerde bir süre kalır; hepsi tek toplu çizimdir.</summary>
    public class Shells : MonoBehaviour
    {
        const int Max = 64;
        struct Shell { public Vector3 p, v, axis; public Quaternion q; public float spin, born, size; public int bounces; public bool rest, on; }

        static Shells instance;
        readonly Shell[] shells = new Shell[Max];
        readonly Matrix4x4[] matrices = new Matrix4x4[Max];
        Mesh mesh;
        Material material;
        int next;

        public static void Eject(Vector3 at, Quaternion gun, Vector3 carried, bool pistol)
        {
            if (!instance) instance = new GameObject("Kovanlar").AddComponent<Shells>();
            if (!instance.material) return;
            instance.shells[instance.next] = new Shell
            {
                on = true, p = at, q = gun * Quaternion.Euler(0f, 90f + Random.Range(-15f, 15f), 0f), born = Time.time, size = pistol ? 0.72f : 1f,
                v = carried + gun * new Vector3(Random.Range(2.1f, 3.1f), Random.Range(1.1f, 1.9f), Random.Range(-0.9f, 0.1f)), axis = Random.onUnitSphere, spin = Random.Range(900f, 1900f),
            };
            instance.next = (instance.next + 1) % Max;
        }

        void Awake()
        {
            material = Resources.Load<Material>("KaosSilah/Kovan");
            const int n = 9;
            var v = new List<Vector3>(); var t = new List<int>();
            // dipten ağza: tırnak, gövde, omuz, boyun
            foreach (var (z, r) in new[] { (-0.0225f, 0.0048f), (-0.0210f, 0.0048f), (-0.0205f, 0.0042f), (0.0125f, 0.0045f), (0.0165f, 0.0031f), (0.0225f, 0.0031f) })
                for (var i = 0; i < n; i++) { var a = i * Mathf.PI * 2f / n; v.Add(new Vector3(Mathf.Cos(a) * r, Mathf.Sin(a) * r, z)); }
            for (var s = 0; s < 5; s++) for (var i = 0; i < n; i++) { int a = s * n + i, b = s * n + (i + 1) % n; t.AddRange(new[] { a, b, a + n, b, b + n, a + n }); }
            var c = v.Count; v.Add(new Vector3(0f, 0f, -0.0225f));
            for (var i = 0; i < n; i++) t.AddRange(new[] { c, (i + 1) % n, i });
            mesh = new Mesh { name = "Kovan" };
            mesh.SetVertices(v); mesh.SetTriangles(t, 0); mesh.RecalculateNormals();
        }

        void OnDestroy() { if (mesh) Destroy(mesh); }

        void LateUpdate()
        {
            var dt = Mathf.Min(Time.deltaTime, 0.04f);
            var count = 0;
            for (var i = 0; i < Max; i++)
            {
                ref var s = ref shells[i];
                if (!s.on) continue;
                if (Time.time > s.born + 14f) { s.on = false; continue; }
                if (!s.rest)
                {
                    s.v += Vector3.down * (13f * dt);
                    var d = s.v * dt;
                    if (Time.time > s.born + 0.12f && Physics.Raycast(s.p, d, out var h, d.magnitude + 0.006f, ~0, QueryTriggerInteraction.Ignore))
                    {
                        if (s.bounces == 0) Sound(h, s.v.magnitude);
                        s.p = h.point + h.normal * 0.0055f;
                        s.v = Vector3.Reflect(s.v, h.normal) * Random.Range(0.28f, 0.42f) + Random.insideUnitSphere * 0.3f;
                        s.spin *= 0.55f;
                        if (++s.bounces > 2 || s.v.sqrMagnitude < 0.25f) { s.rest = true; s.q = Quaternion.LookRotation(Vector3.ProjectOnPlane(s.q * Vector3.forward, h.normal), h.normal); }
                    }
                    else s.p += d;
                    s.q = s.rest ? s.q : Quaternion.AngleAxis(s.spin * dt, s.axis) * s.q;
                }
                matrices[count++] = Matrix4x4.TRS(s.p, s.q, Vector3.one * s.size);
            }
            if (count > 0) Graphics.RenderMeshInstanced(new RenderParams(material) { worldBounds = new Bounds(Vector3.zero, Vector3.one * 5000f), receiveShadows = true, shadowCastingMode = ShadowCastingMode.Off, layer = gameObject.layer }, mesh, 0, matrices, count);
        }

        static void Sound(RaycastHit h, float speed)
        {
            var clip = Weapon.Clip(Ses.SesZemini.Bul(h.point) switch
            {
                Ses.Yuzey.Cim or Ses.Yuzey.Toprak or Ses.Yuzey.Kum or Ses.Yuzey.Hali => "kovan_cim",
                Ses.Yuzey.Ahsap => "kovan_ahsap",
                _ => "kovan_beton",
            });
            if (clip != null) AudioSource.PlayClipAtPoint(clip, h.point, Mathf.Clamp01(speed * 0.10f));
        }
    }

    /// <summary>Namludan çıkan ince duman. Hedefi kapatmayacak kadar seyrek.</summary>
    public class GunSmoke : MonoBehaviour
    {
        static GunSmoke instance;
        ParticleSystem system;

        public static void Puff(Vector3 at, Vector3 velocity, float alpha)
        {
            if (!instance) instance = new GameObject("Namlu dumanı").AddComponent<GunSmoke>();
            if (!instance.system) return;
            instance.system.Emit(new ParticleSystem.EmitParams { position = at, velocity = velocity + Random.insideUnitSphere * 0.12f, startSize = Random.Range(0.03f, 0.06f), startLifetime = Random.Range(0.5f, 1.1f), rotation = Random.value * 360f, startColor = new Color(0.86f, 0.87f, 0.9f, alpha * Random.Range(0.6f, 1f)) }, 1);
        }

        void Awake()
        {
            var material = Resources.Load<Material>("KaosSilah/Duman");
            if (!material) return;
            system = gameObject.AddComponent<ParticleSystem>();
            var m = system.main;
            (m.simulationSpace, m.loop, m.maxParticles, m.gravityModifier) = (ParticleSystemSimulationSpace.World, true, 160, -0.015f);
            var e = system.emission;
            e.enabled = false;
            var s = system.sizeOverLifetime;
            (s.enabled, s.size) = (true, new ParticleSystem.MinMaxCurve(1f, new AnimationCurve(new Keyframe(0f, 1f), new Keyframe(1f, 6.5f))));
            var c = system.colorOverLifetime;
            var g = new Gradient();
            g.SetKeys(new[] { new GradientColorKey(Color.white, 0f), new GradientColorKey(Color.white, 1f) }, new[] { new GradientAlphaKey(0f, 0f), new GradientAlphaKey(1f, 0.08f), new GradientAlphaKey(0.35f, 0.5f), new GradientAlphaKey(0f, 1f) });
            (c.enabled, c.color) = (true, g);
            var l = system.limitVelocityOverLifetime;
            (l.enabled, l.drag) = (true, 4f);
            var r = GetComponent<ParticleSystemRenderer>();
            (r.sharedMaterial, r.shadowCastingMode) = (material, ShadowCastingMode.Off);
            system.Play();
        }
    }
}
