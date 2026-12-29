using UnityEngine;

namespace Kaos
{
    /// <summary>
    /// Oyunu başlatır: oyuncuyu doğurur, sonra herhangi bir "Resources/KaosFeatures" klasöründeki
    /// tüm prefab'ları sahneye ekler. Böylece kimse harita sahnesine dokunmadan özellik ekler.
    /// </summary>
    public class KaosGame : MonoBehaviour
    {
        const string FeaturePath = "KaosFeatures";
        const float CafeRadius = 18f;

        /// <summary>Dünya 2000x2000 m. Merkezdeki kafe sıfır kotunda. Kenarlar dağlarla çevrili.</summary>
        public const float WorldSize = 2000f;

        [SerializeField] KaosPlayer playerPrefab;
        [SerializeField] Transform[] spawnPoints;

        public static KaosGame Instance { get; private set; }

        void Awake()
        {
            Instance = this;
            KaosSettings.ApplyGraphics();
        }

        void Start()
        {
            // Aynı noktaları yeniden doğma ve çevrimiçi katılım da kullanır.
            foreach (var nokta in spawnPoints)
                nokta.position += Vector3.up * Kampus.KampusKotu.Yukseklik(nokta.position);
            var spawn = RandomSpawn();
            Instantiate(playerPrefab, spawn.position, spawn.rotation);

            foreach (var feature in Resources.LoadAll<GameObject>(FeaturePath))
            {
                if (feature.name == "Ornek") continue;   // kopyalanacak örnek (_Ornek): oyunda görünmez, kopyası kendi adıyla yüklenir
                Instantiate(feature).name = feature.name;
                Debug.Log($"[KAOS] Özellik yüklendi: {feature.name}");
            }
            // Park yerlerinin Start içindeki ilk ışınından önce, Ekor oluştuktan sonra.
            Kampus.KampusTaban.Kur();
            StartCoroutine(ArayuzHizi.Uygula());
        }

        /// <summary>Merkezden en fazla radius uzakta, zemin üstünde rastgele nokta. Kafenin ve binaların içine düşmez.</summary>
        public static Vector3 RandomPoint(float radius = 940f)
        {
            var point = Vector3.zero;
            for (int i = 0; i < 40; i++)
            {
                var p = Random.insideUnitCircle.normalized * Mathf.Lerp(CafeRadius, Mathf.Max(radius, CafeRadius), Mathf.Sqrt(Random.value));
                point = new Vector3(p.x, Kampus.KampusKotu.Yukseklik(p.x, p.y), p.y);
                // yukarıdan bakınca yarım metreden yüksek bir şey varsa orası çatı ya da duvardır
                if (!Physics.SphereCast(point + Vector3.up * 150f, 1.5f, Vector3.down, out _, 147.5f, ~0, QueryTriggerInteraction.Ignore)) break;
            }
            return point;
        }

        public Transform RandomSpawn() => spawnPoints[Random.Range(0, spawnPoints.Length)];
    }
}
