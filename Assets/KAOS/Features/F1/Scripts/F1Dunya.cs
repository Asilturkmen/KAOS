using Kaos.Araclar;
using UnityEngine;

namespace Kaos.F1
{
    /// <summary>
    /// Haritadaki tek F1 arabasını park yerine koyar, haritada gösterir, yanarsa bir süre sonra yenisini getirir.
    /// Oyuncu onu garajdan (Features/Garaj, F1 tuşu) yanına çağırabilir.
    /// </summary>
    public class F1Dunya : MonoBehaviour
    {
        [SerializeField] Arac prefab;
        [SerializeField] Vector3 parkYeri;
        [SerializeField, Tooltip("Burnun baktığı yön, derece.")] float parkYonu;

        Arac araba;
        float yanma = -1f;

        public static Arac Araba { get; private set; }

        void Start()
        {
            araba = Instantiate(prefab, transform);
            araba.name = prefab.name;
            Araba = araba;
            Koy();
            Minimap.Minimap.Ekle(araba.transform, Minimap.Simge.Yildiz, araba.Ad, new Color(1f, 0.78f, 0.1f));
        }

        void Koy()
        {
            var yer = parkYeri;
            if (Physics.Raycast(yer + Vector3.up * 3f, Vector3.down, out var h, 6f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) && h.rigidbody == null) yer.y = h.point.y;
            araba.Kur(null, yer, Quaternion.Euler(0f, parkYonu, 0f));
        }

        void Update()
        {
            if (!araba.Yandi) { yanma = -1f; return; }
            if (yanma < 0f) yanma = Time.time;
            if (KaosPlayer.Local == null) return;
            // Oyuncu uzaktaysa 15, yanındaysa 60 saniye sonra: diğer araçlarla aynı kural
            var uzak = (KaosPlayer.Local.transform.position - araba.transform.position).sqrMagnitude > 900f;
            if (Time.time > yanma + (uzak ? 15f : 60f)) Koy();
        }
    }
}
