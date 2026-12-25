using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// Sahnenin yanındaki gizli kapı. Listedeki biri yaklaşınca koruma kenara çekilir ve kapı açılır; listede olmayana kodunu söyler.
    /// Yerel +x odanın içine bakar.
    /// </summary>
    public class VipKapisi : MonoBehaviour
    {
        const float Yakin = 3.4f;

        [SerializeField] Transform kanat;
        [SerializeField] Gorevli koruma;
        [SerializeField, Tooltip("Odanın içi: x0, z0, x1, z1")] Vector4 oda;

        Vector3 yer;
        float acik, sozSaati;

        void Start() => yer = koruma.transform.localPosition;

        bool Icinde(Vector3 p) => p.y is > -1f and < 4f && p.x > oda.x && p.x < oda.z && p.z > oda.y && p.z < oda.w;
        bool Yaninda(Vector3 p) => new Vector2(p.x, p.z).sqrMagnitude < Yakin * Yakin && p.y is > -1f and < 3f;

        public void Guncelle()
        {
            var k = Kumarhane.Ornek;
            var p = KaosPlayer.Local;
            var ben = transform.InverseTransformPoint(p.transform.position);
            var yakin = Yaninda(ben);
            var ac = yakin && k.Vip.Benim;
            foreach (var u in k.VipOyuncular()) ac |= Yaninda(transform.InverseTransformPoint(u.position));

            if (yakin && ben.x < 0f && Time.time > sozSaati)
            {
                sozSaati = Time.time + 5f;
                koruma.Soyle(k.Vip.Benim ? $"Buyur {k.Vip.Isim(k.Vip.Kodum)}, masan hazır." : $"Listede yoksun. Kodun: {k.Vip.Kodum}", 4.5f);
            }
            // başkasına açılan kapıdan arkasına takılıp giren geri çevrilir
            if (!k.Vip.Benim && Icinde(ben))
            {
                p.Teleport(transform.TransformPoint(-2.2f, 0.1f, 0f), Quaternion.LookRotation(transform.right));
                k.Mesaj("Listede olmayan içeri giremez.");
            }

            acik = Mathf.MoveTowards(acik, ac ? 1f : 0f, Time.deltaTime * 1.8f);
            var y = Mathf.SmoothStep(0f, 1f, acik);
            koruma.transform.localPosition = yer + new Vector3(0f, 0f, 1.25f * Mathf.Clamp01(y * 1.6f));
            kanat.localRotation = Quaternion.Euler(0f, 92f * Mathf.Clamp01(y * 1.6f - 0.6f), 0f);
        }

        public void Ciz(Camera k) => koruma.Ciz(k);
    }
}
