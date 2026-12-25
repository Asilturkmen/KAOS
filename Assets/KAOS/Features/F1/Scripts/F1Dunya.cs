using Kaos.Araclar;
using Kaos.Garaj;
using UnityEngine;

namespace Kaos.F1
{
    /// <summary>
    /// F1 arabalarını (odadaki her oyuncuya bir tane) park yerlerine koyar. Oyuncu kendininkini garajdan (Features/Garaj, F1 tuşu)
    /// yanına çağırabilir.
    /// </summary>
    public class F1Dunya : MonoBehaviour
    {
        [SerializeField] Arac prefab;
        [SerializeField] Vector3 parkYeri;
        [SerializeField, Tooltip("Burnun baktığı yön, derece.")] float parkYonu;
        [SerializeField, Tooltip("Öteki oyuncularınkilerin park yerleri: konum ve yön (w).")]
        Vector4[] yedekler = { new(299.15f, 0f, 291.03f, 322f), new(303.11f, 0f, 294.25f, 322f), new(305.09f, 0f, 295.86f, 322f) };

        static KisiselAraclar araclar;

        /// <summary>Garajdan çağrılınca gelecek araç.</summary>
        public static Arac Sec() => araclar?.Sec();

        void Start() => araclar = new KisiselAraclar(prefab, transform, -1, parkYeri, parkYonu, yedekler, Minimap.Simge.Yildiz, new Color(1f, 0.78f, 0.1f));

        void OnDestroy()
        {
            araclar?.Birak();
            araclar = null;
        }

        void Update() => araclar.Guncelle();
    }
}
