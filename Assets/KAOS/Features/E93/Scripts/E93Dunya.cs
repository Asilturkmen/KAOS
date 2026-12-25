using Kaos.Araclar;
using Kaos.Garaj;
using UnityEngine;

namespace Kaos.E93
{
    /// <summary>E93'leri (odadaki her oyuncuya bir tane) park yerlerine koyar. Oyuncu kendininkini garajdan çağırabilir.</summary>
    public class E93Dunya : MonoBehaviour
    {
        [SerializeField] Arac prefab;
        [SerializeField] Vector3 parkYeri;
        [SerializeField, Tooltip("Burnun baktığı yön, derece.")] float parkYonu;
        [SerializeField, Tooltip("Öteki oyuncularınkilerin park yerleri: konum ve yön (w).")]
        Vector4[] yedekler = { new(309.05f, 0f, 299.07f, 322f), new(298.55f, 0f, 308.64f, 322f), new(300.53f, 0f, 310.25f, 322f) };

        static KisiselAraclar araclar;

        /// <summary>Garajdan çağrılınca gelecek araç.</summary>
        public static Arac Sec() => araclar?.Sec();

        void Start() => araclar = new KisiselAraclar(prefab, transform, -2, parkYeri, parkYonu, yedekler, Minimap.Simge.Araba, new Color(0.35f, 0.65f, 1f));

        void OnDestroy()
        {
            araclar?.Birak();
            araclar = null;
        }

        void Update() => araclar.Guncelle();
    }
}
