using UnityEngine;

namespace Kaos
{
    /// <summary>Mermi izi ve isabet kıvılcımı. Objeler baştan yaratılır, atış başına yeni obje çıkmaz.</summary>
    public class CombatFx : MonoBehaviour
    {
        const int TracerCount = 12;
        const float TracerSpeed = 430f, TracerLength = 9f;

        /// <summary>Bir yüzeye mermi geldi: yer, yüzeyin yönü, merminin yönü, çarpılan. Ses, iz ve yayalar bunu dinler.</summary>
        public static event System.Action<Vector3, Vector3, Vector3, Collider> Isabet;

        [SerializeField] ParticleSystem sparks;
        [SerializeField] LineRenderer tracerTemplate;

        readonly LineRenderer[] tracers = new LineRenderer[TracerCount];
        readonly (Vector3 from, Vector3 to, float born)[] flights = new (Vector3, Vector3, float)[TracerCount];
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
            foreach (var tracer in tracers)
            {
                tracer.enabled = false;
                // kuyruk ince ve soluk, uç parlak
                (tracer.startWidth, tracer.endWidth, tracer.numCapVertices) = (0.002f, 0.016f, 2);
                var c = tracer.endColor;
                (tracer.startColor, tracer.endColor) = (new Color(c.r, c.g, c.b, 0f), new Color(c.r, c.g, c.b, 0.85f));
            }
        }

        void Update()
        {
            for (var i = 0; i < TracerCount; i++)
                if (tracers[i].enabled) Fly(i);
        }

        public void Tracer(Vector3 from, Vector3 to)
        {
            flights[next] = (from, to, Time.time);
            tracers[next].enabled = true;
            Fly(next);
            next = (next + 1) % TracerCount;
        }

        /// <summary>İz, namludan hedefe uçan kısa bir çizgidir; silaha yapışık bir ışın gibi durmaz.</summary>
        void Fly(int i)
        {
            var (from, to, born) = flights[i];
            var all = Vector3.Distance(from, to);
            var head = 2.5f + (Time.time - born) * TracerSpeed;
            var tail = Mathf.Max(0.6f, head - TracerLength);
            if (tail >= all) { tracers[i].enabled = false; return; }
            var d = (to - from) / Mathf.Max(0.01f, all);
            tracers[i].SetPosition(0, from + d * tail);
            tracers[i].SetPosition(1, from + d * Mathf.Min(head, all));
            // uzaklaştıkça incelip yok olmasın diye kalınlık mesafeyle az artar
            tracers[i].widthMultiplier = 1f + head * 0.035f;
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
