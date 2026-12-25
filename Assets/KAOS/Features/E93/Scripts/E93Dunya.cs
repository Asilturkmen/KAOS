using Kaos.Araclar;
using Kaos.Online;
using UnityEngine;

namespace Kaos.E93
{
    /// <summary>Haritadaki tek E93'ü park yerine koyar, haritada gösterir, yanarsa bir süre sonra yenisini getirir.</summary>
    public class E93Dunya : MonoBehaviour
    {
        const short Numara = -2;

        [SerializeField] Arac prefab;
        [SerializeField] Vector3 parkYeri;
        [SerializeField, Tooltip("Burnun baktığı yön, derece.")] float parkYonu;

        float yanma = -1f;

        public static Arac Araba { get; private set; }

        void Start()
        {
            Araba = Instantiate(prefab, transform);
            Araba.name = prefab.name;
            Araba.ParkYeri = Numara;
            Koy();
            OzelAraclar.Sabit[Numara] = Araba;
            Minimap.Minimap.Ekle(Araba.transform, Minimap.Simge.Araba, Araba.Ad, new Color(0.35f, 0.65f, 1f));
        }

        void OnDestroy()
        {
            OzelAraclar.Sabit.Remove(Numara);
            Araba = null;
        }

        void Koy()
        {
            var yer = parkYeri;
            if (Physics.Raycast(yer + Vector3.up * 3f, Vector3.down, out var h, 6f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) && h.rigidbody == null) yer.y = h.point.y;
            Araba.Kur(null, yer, Quaternion.Euler(0f, parkYonu, 0f));
        }

        void Update()
        {
            if (!Araba.Yandi) { yanma = -1f; return; }
            if (yanma < 0f) yanma = Time.time;
            if (KaosPlayer.Local == null) return;
            var uzak = (KaosPlayer.Local.transform.position - Araba.transform.position).sqrMagnitude > 900f;
            if (Time.time > yanma + (uzak ? 15f : 60f)) Koy();
        }
    }
}
