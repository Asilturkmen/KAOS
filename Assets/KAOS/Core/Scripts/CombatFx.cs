using UnityEngine;

namespace Kaos
{
    /// <summary>Mermi izi ve isabet kıvılcımı. Objeler baştan yaratılır, atış başına yeni obje çıkmaz.</summary>
    public class CombatFx : MonoBehaviour
    {
        const int TracerCount = 12;
        const float TracerTime = 0.06f;

        /// <summary>Bir yüzeye mermi geldi: yer, yüzeyin yönü, merminin yönü, çarpılan. Ses, iz ve yayalar bunu dinler.</summary>
        public static event System.Action<Vector3, Vector3, Vector3, Collider> Isabet;

        [SerializeField] ParticleSystem sparks;
        [SerializeField] LineRenderer tracerTemplate;

        readonly LineRenderer[] tracers = new LineRenderer[TracerCount];
        readonly float[] hideAt = new float[TracerCount];
        int next;

        void Awake()
        {
            var kivilcim = Resources.Load<Material>("KaosGorunum/Kivilcim");
            if (kivilcim)
            {
                var r = sparks.GetComponent<ParticleSystemRenderer>();
                (r.sharedMaterial, r.renderMode, r.lengthScale, r.velocityScale, r.maxParticleSize) = (kivilcim, ParticleSystemRenderMode.Stretch, 1.2f, 0.035f, 0.05f);
                var m = sparks.main;
                (m.startSize, m.startLifetime, m.startColor) = (new ParticleSystem.MinMaxCurve(0.012f, 0.024f), new ParticleSystem.MinMaxCurve(0.12f, 0.42f), Color.white);
            }
            tracers[0] = tracerTemplate;
            for (var i = 1; i < TracerCount; i++) tracers[i] = Instantiate(tracerTemplate, tracerTemplate.transform.parent);
            foreach (var tracer in tracers) tracer.enabled = false;
        }

        void Update()
        {
            for (var i = 0; i < TracerCount; i++)
                if (tracers[i].enabled && Time.time >= hideAt[i]) tracers[i].enabled = false;
        }

        public void Tracer(Vector3 from, Vector3 to)
        {
            tracers[next].SetPosition(0, from);
            tracers[next].SetPosition(1, to);
            tracers[next].enabled = true;
            hideAt[next] = Time.time + TracerTime;
            next = (next + 1) % TracerCount;
        }

        public void Impact(Vector3 point, Vector3 normal, int count = 8, Collider hit = null, Vector3 direction = default)
        {
            if (hit) Isabet?.Invoke(point, normal, direction, hit);
            var emit = new ParticleSystem.EmitParams { position = point + normal * 0.02f };
            for (var i = 0; i < count; i++)
            {
                emit.velocity = (normal + Random.insideUnitSphere * 0.8f) * Random.Range(2f, 5f);
                sparks.Emit(emit, 1);
            }
        }
    }
}
