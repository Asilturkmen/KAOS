using UnityEngine;

namespace Kaos.Silahlar
{
    /// <summary>
    /// Karakterin elindeki kılıcın duruşu. Koşarken iki el göğüste kilitli kalmaz: sağ kol kılıcı yanda taşıyıp adımla sallanır,
    /// sol kol kabzayı bırakıp karşı adımla gider. Kendi gövdemizde ve ötekilerde aynıdır.
    /// </summary>
    public class KilicGovde : MonoBehaviour
    {
        KaosCharacter karakter;
        HeldModel eldeki;
        Transform model, sol;
        Vector3 solYer;
        Quaternion solYon;
        float kos;

        void Awake()
        {
            eldeki = GetComponent<HeldModel>();
            karakter = GetComponentInParent<KaosCharacter>();
            model = transform.Find("Model");
            sol = eldeki.leftHand.wrist;
            if (sol != null) (solYer, solYon) = (sol.localPosition, sol.localRotation);
        }

        /// <param name="kosabilir">Savurma sırasında kapalı: kılıç iki elle vurur.</param>
        public void Uygula(Vector3 yer, Quaternion yon, bool kosabilir)
        {
            if (model == null || karakter == null) return;
            var hiz = kosabilir ? Mathf.InverseLerp(4.8f, 7f, karakter.MoveSpeed) : 0f;
            kos = PlayerView.Damp(kos, hiz, kosabilir ? 8f : 26f, Time.deltaTime);
            if (kos < 0.002f)
            {
                model.SetLocalPositionAndRotation(yer, yon);
                if (sol != null) sol.SetLocalPositionAndRotation(solYer, solYon);
                return;
            }
            // Eşya bakışla birlikte eğilir; koşan kol ise gövdeye bağlıdır
            var duz = Quaternion.Inverse(Quaternion.Inverse(karakter.transform.rotation) * transform.rotation);
            var s = Mathf.Sin(karakter.StridePhase * Mathf.PI);
            Vector3 Gogus(Vector3 p) => duz * p - eldeki.holdPosition;
            var kosYer = Gogus(new Vector3(0.27f - 0.02f * s, -0.27f + 0.05f * Mathf.Abs(s), 0.12f + 0.17f * s));
            var kosYon = duz * Savurus.Bak(new Vector3(0.20f, 0.82f, -0.50f - 0.12f * s), new Vector3(0.1f, 0.5f, 0.85f));
            model.SetLocalPositionAndRotation(Vector3.Lerp(yer, kosYer, kos), Quaternion.Slerp(yon, kosYon, kos));
            if (sol == null) return;
            sol.SetLocalPositionAndRotation(solYer, solYon);
            var (tutYer, tutYon) = (sol.position, sol.rotation);
            var bosYer = transform.TransformPoint(Gogus(new Vector3(-0.23f + 0.05f * Mathf.Max(0f, -s), -0.27f + 0.05f * Mathf.Abs(s), 0.12f - 0.19f * s)));
            var bosYon = karakter.transform.rotation * Quaternion.LookRotation(new Vector3(0.25f, 0.15f - 0.35f * s, 1f), new Vector3(-1f, 0.1f, 0.1f));
            sol.SetPositionAndRotation(Vector3.Lerp(tutYer, bosYer, kos), Quaternion.Slerp(tutYon, bosYon, kos));
        }
    }
}
