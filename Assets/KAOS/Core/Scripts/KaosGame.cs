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

        /// <summary>Dünya 2000x2000 m, merkezi (0,0,0), zemin y = 0. Kenarlar dağlarla çevrili.</summary>
        public const float WorldSize = 2000f;

        [SerializeField] KaosPlayer playerPrefab;
        [SerializeField] Transform[] spawnPoints;

        public static KaosGame Instance { get; private set; }

        void Awake() => Instance = this;

        void Start()
        {
            var spawn = RandomSpawn();
            Instantiate(playerPrefab, spawn.position, spawn.rotation);

            foreach (var feature in Resources.LoadAll<GameObject>(FeaturePath))
            {
                Instantiate(feature).name = feature.name;
                Debug.Log($"[KAOS] Özellik yüklendi: {feature.name}");
            }
        }

        /// <summary>Merkezden en fazla radius uzakta, zemin üstünde rastgele nokta. Ortadaki kafenin üstüne düşmez.</summary>
        public static Vector3 RandomPoint(float radius = 940f)
        {
            var p = Random.insideUnitCircle.normalized * Mathf.Lerp(CafeRadius, Mathf.Max(radius, CafeRadius), Mathf.Sqrt(Random.value));
            return new Vector3(p.x, 0f, p.y);
        }

        public Transform RandomSpawn() => spawnPoints[Random.Range(0, spawnPoints.Length)];
    }
}
