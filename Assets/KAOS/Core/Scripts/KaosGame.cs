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

        /// <summary>Dünya 1500x1500 m, merkezi (0,0,0), zemin y = 0.</summary>
        public const float WorldSize = 1500f;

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

        /// <summary>Merkezden en fazla radius uzakta, zemin üstünde rastgele nokta.</summary>
        public static Vector3 RandomPoint(float radius = 740f)
        {
            var p = Random.insideUnitCircle * radius;
            return new Vector3(p.x, 0f, p.y);
        }

        public Transform RandomSpawn() => spawnPoints[Random.Range(0, spawnPoints.Length)];
    }
}
