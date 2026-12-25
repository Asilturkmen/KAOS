using System;
using Kaos.Araclar;
using UnityEngine;

namespace Kaos.F16
{
    /// <summary>
    /// Uçağın görünen hareketleri ve sesi: kanatçıklar, iniş takımı, art yakıcı alevi, kanat ucu izleri. Online oyunda başkasının
    /// uçağında da çalışsın diye başkasınınkinde yalnızca konumdan hesaplar.
    /// </summary>
    [RequireComponent(typeof(F16Ucus)), DefaultExecutionOrder(50)]
    public class F16Gorsel : MonoBehaviour
    {
        [Serializable]
        public class Yuzey
        {
            public Transform parca;
            [Tooltip("Menteşe ekseni (yerel).")] public Vector3 eksen;
            [Tooltip("Yunuslama, sapma, yatış ile kaç derece oynar.")] public Vector3 oran;
        }

        [Serializable]
        public class Takim
        {
            public Transform bacak, teker;
            public float aci;
            [NonSerialized] public Vector3 tekerYeri;
        }

        [SerializeField] Yuzey[] yuzeyler;
        [SerializeField, Tooltip("0 ön, 1 sağ, 2 sol. Arka tekerleri araç fiziği döndürür.")] Takim[] takimlar;
        [SerializeField] Transform alev;
        [SerializeField] Light alevIsigi;
        [SerializeField] TrailRenderer[] izler;
        [SerializeField] ParticleSystem roketDumani;
        [SerializeField] AudioSource rolanti, kukreme, yakici;

        F16Ucus ucus;
        Vector3 oncekiYer, kumanda;
        float hiz, takim, ates, tekerAcisi;

        void Awake()
        {
            ucus = GetComponent<F16Ucus>();
            foreach (var t in takimlar) t.tekerYeri = t.teker.localPosition;
            oncekiYer = transform.position;
            foreach (var s in new[] { rolanti, kukreme, yakici }) { s.volume = 0f; s.time = UnityEngine.Random.value * 2f; }
        }

        void LateUpdate()
        {
            var dt = Time.deltaTime;
            if (dt <= 0f) return;
            var a = ucus.Arac;
            var benim = Arac.Surulen == a;
            var calisiyor = !a.Yandi && (benim ? a.MotorAcik : a.Mesgul);
            var yol = (transform.position - oncekiYer).magnitude / dt;
            oncekiYer = transform.position;
            hiz = yol > 400f ? hiz : Mathf.Lerp(hiz, yol, 1f - Mathf.Exp(-6f * dt));   // garajdan çağrılınca sıçrar

            // ------------------------------------------------ kanatçıklar
            kumanda = Vector3.Lerp(kumanda, benim ? ucus.Kumanda : Vector3.zero, 1f - Mathf.Exp(-9f * dt));
            foreach (var y in yuzeyler) y.parca.localRotation = Quaternion.AngleAxis(Vector3.Dot(y.oran, kumanda), y.eksen);

            // ------------------------------------------------ iniş takımı
            var kapali = ucus.Yukseklik > 6f && (hiz > 88f || ucus.Yukseklik > 70f) || benim && ucus.Rokette;
            takim = Mathf.MoveTowards(takim, kapali && !a.Yandi ? 1f : 0f, dt / 1.3f);
            tekerAcisi = Mathf.Repeat(tekerAcisi + (ucus.Yukseklik < 0.5f ? hiz / 0.24f * Mathf.Rad2Deg * dt : 0f), 360f);
            for (var i = 0; i < takimlar.Length; i++)
            {
                var t = takimlar[i];
                var gorunur = takim < 0.97f;
                if (t.bacak.gameObject.activeSelf != gorunur) { t.bacak.gameObject.SetActive(gorunur); t.teker.gameObject.SetActive(gorunur); }
                var q = Quaternion.Euler(t.aci * Mathf.SmoothStep(0f, 1f, takim), 0f, 0f);
                t.bacak.localRotation = q;
                if (i > 0 && takim <= 0f) continue;   // yerini araç fiziği verir
                t.teker.localPosition = t.bacak.localPosition + q * (t.tekerYeri - t.bacak.localPosition);
                t.teker.localRotation = q * Quaternion.Euler(i == 0 ? tekerAcisi : 0f, i == 0 ? a.Fizik.DireksiyonAcisi * (1f - takim) : 0f, 0f);
            }

            // ------------------------------------------------ motor
            var guc = !calisiyor ? 0f : benim ? ucus.Yakici || ucus.Rokette ? 1f : ucus.Havada ? 0.12f + 0.2f * ucus.GazKolu : Mathf.Abs(a.Fizik.Gaz) * 0.2f : hiz > 135f ? 1f : hiz > 40f ? 0.25f : 0.05f;
            ates = Mathf.Lerp(ates, guc, 1f - Mathf.Exp(-(guc > ates ? 7f : 4f) * dt));
            var yanar = ates > 0.09f;
            if (alev.gameObject.activeSelf != yanar) alev.gameObject.SetActive(yanar);
            if (yanar)
            {
                var titre = 1f + 0.08f * Mathf.Sin(Time.time * 71f) + 0.05f * Mathf.Sin(Time.time * 113f);
                alev.localScale = new Vector3(0.75f + 0.25f * ates, 0.75f + 0.25f * ates, Mathf.Lerp(0.25f, 4.6f, ates * ates) * titre);
                alevIsigi.enabled = ates > 0.45f;
                alevIsigi.intensity = 40f * ates * titre;
            }
            Ses(rolanti, calisiyor ? 0.32f : 0f, 0.8f + 0.35f * Mathf.InverseLerp(0f, 130f, hiz), dt);
            Ses(kukreme, calisiyor ? Mathf.Lerp(0.06f, 0.75f, Mathf.Max(Mathf.InverseLerp(10f, 120f, hiz), ates * 0.6f)) : 0f, 0.75f + 0.4f * Mathf.InverseLerp(0f, 185f, hiz), dt);
            Ses(yakici, ates > 0.4f ? ates * 0.95f : 0f, 0.92f + 0.12f * ates, dt);

            var iz = !a.Yandi && hiz > 70f && ucus.Yukseklik > 15f;
            foreach (var t in izler) t.emitting = iz && hiz < 400f;
            var duman = benim && ucus.Rokette;
            if (duman != roketDumani.isEmitting) { if (duman) roketDumani.Play(); else roketDumani.Stop(true, ParticleSystemStopBehavior.StopEmitting); }
        }

        static void Ses(AudioSource s, float siddet, float perde, float dt)
        {
            s.volume = PlayerView.Damp(s.volume, siddet, 5f, dt);
            s.pitch = PlayerView.Damp(s.pitch, perde, 4f, dt);
            if (s.volume > 0.01f) { if (!s.isPlaying) s.Play(); }
            else if (s.isPlaying && siddet <= 0f) s.Stop();
        }
    }
}
