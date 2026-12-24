using UnityEngine;

namespace Kaos.SalamisYolu
{
    /// <summary>
    /// Dükkân içlerini yalnızca kamera yakındayken çizer. LODGroup kullanılmaz: camlar 34 m'den sonra koyulaşır,
    /// kalite ayarındaki LOD çarpanı içi daha önce kapatırsa camın arkası boş görünürdü.
    /// </summary>
    public class DukkanIci : MonoBehaviour
    {
        [SerializeField] Renderer[] odalar;
        [SerializeField, Tooltip("Bu uzaklıktan sonra oda çizilmez (m). Camın koyulaştığı uzaklıktan büyük olmalı.")] float uzaklik = 36f;

        Bounds[] kutu;
        Camera kam;

        void Awake()
        {
            kutu = System.Array.ConvertAll(odalar, r => r.bounds);
            foreach (var r in odalar) r.enabled = false;
        }

        void LateUpdate()
        {
            if (!kam || !kam.isActiveAndEnabled)
            {
                kam = Camera.main;
                if (!kam) foreach (var c in Camera.allCameras) if (!c.targetTexture) { kam = c; break; }
                if (!kam) return;
            }
            var p = kam.transform.position;
            for (int i = 0; i < odalar.Length; i++)
            {
                bool ac = kutu[i].SqrDistance(p) < uzaklik * uzaklik;
                if (odalar[i].enabled != ac) odalar[i].enabled = ac;
            }
        }
    }
}
