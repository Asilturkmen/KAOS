using UnityEngine;

namespace Kaos.Araclar
{
    /// <summary>Ambulansın mavi lambaları: araç sürülürken iki grup sırayla çakar.</summary>
    public class TepeLambasi : MonoBehaviour
    {
        [SerializeField] GameObject[] isiklar;
        Arac arac;

        void Awake() => arac = GetComponent<Arac>();
        void OnDisable() { foreach (var i in isiklar) if (i) i.SetActive(false); }

        void Update()
        {
            var acik = !arac.Yandi && (Arac.Surulen == arac || arac.Mesgul);
            var t = Time.time * 1.8f % 1f;
            for (var i = 0; i < isiklar.Length; i++)
            {
                var k = t * isiklar.Length - i;
                var yan = acik && k is > 0f and < 0.8f && k * 4f % 1f < 0.6f;
                if (isiklar[i].activeSelf != yan) isiklar[i].SetActive(yan);
            }
        }
    }
}
