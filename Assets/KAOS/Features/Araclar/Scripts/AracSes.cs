using UnityEngine;

namespace Kaos.Araclar
{
    /// <summary>Sürülen aracın motor, lastik ve korna sesleri ile çarpma, kapı gibi tek seferlik sesler.</summary>
    public class AracSes : MonoBehaviour
    {
        [SerializeField] AudioSource motor;
        [SerializeField] AudioLowPassFilter motorSuzgeci;
        [SerializeField] AudioSource yol;
        [SerializeField] AudioSource kayma;
        [SerializeField] AudioSource korna;
        [SerializeField] AudioSource alarm;
        [SerializeField] AudioClip mars;
        [SerializeField] AudioClip patlama;
        [SerializeField] AudioClip[] carpmalar;

        readonly AudioSource[] tekler = new AudioSource[8];
        int sira;
        float yukleme, havada, dusus;

        void Awake()
        {
            for (var i = 0; i < tekler.Length; i++)
            {
                var s = new GameObject("Tek").AddComponent<AudioSource>();
                s.transform.SetParent(transform, false);
                s.playOnAwake = false;
                s.spatialBlend = 1f;
                s.minDistance = 4f;
                s.maxDistance = 140f;
                s.dopplerLevel = 0f;
                tekler[i] = s;
            }
        }

        public void Cal(AudioClip klip, Vector3 yer, float siddet = 0.8f, float perde = 1f)
        {
            if (klip == null) return;
            var s = tekler[sira = (sira + 1) % tekler.Length];
            s.transform.position = yer;
            s.clip = klip;
            s.volume = siddet;
            s.pitch = perde * Random.Range(0.95f, 1.06f);
            s.Play();
        }

        public void Mars(Arac a)
        {
            if (a.Fizik.VitesSayisi > 1) Cal(mars, a.transform.position, 0.6f, a.YolcuKapisi ? 0.72f : 1f);
        }

        public void Carpma(Vector3 yer, float guc) => Cal(carpmalar[Random.Range(0, carpmalar.Length)], yer, Mathf.Lerp(0.15f, 1f, guc), Mathf.Lerp(1.25f, 0.9f, guc));
        public void Patlama(Vector3 yer) => Cal(patlama, yer, 1f);

        void LateUpdate()
        {
            var a = Arac.Surulen;
            if (a != null) transform.position = a.transform.position;
            var dt = Time.deltaTime;
            var calisiyor = a != null && a.MotorAcik;
            if (calisiyor && motor.clip != a.MotorSesi) { motor.clip = a.MotorSesi; motor.Play(); }
            var gaz = calisiyor ? Mathf.Abs(a.Fizik.Gaz) : 0f;
            yukleme = PlayerView.Damp(yukleme, gaz, 8f, dt);
            if (calisiyor) motor.pitch = Mathf.Lerp(a.MotorPerdesi.x, a.MotorPerdesi.y, a.Fizik.Devir) * (1f + 0.012f * Mathf.Sin(Time.time * 9f) * (1f - a.Fizik.Devir));
            motorSuzgeci.cutoffFrequency = Mathf.Lerp(900f, 7500f, Mathf.Clamp01(yukleme * 0.6f + (calisiyor ? a.Fizik.Devir : 0f) * 0.5f));
            Ayarla(motor, calisiyor ? Mathf.Lerp(0.3f, 0.62f, yukleme) : 0f, 10f, dt);

            float kay = 0f, hiz = 0f;
            if (a != null)
            {
                foreach (var t in a.Fizik.Tekerler) if (t.yerde) kay = Mathf.Max(kay, t.kayma);
                hiz = a.Fizik.YerdekiTeker > 0 ? Mathf.Abs(a.Fizik.Hiz) : 0f;
            }
            Inis(a, dt);
            kayma.pitch = Mathf.Lerp(0.8f, 1.1f, kay / 9f);
            Ayarla(kayma, Mathf.Clamp01((kay - 1.4f) / 6f) * 0.5f, 14f, dt);
            yol.pitch = 0.7f + hiz * 0.018f;
            Ayarla(yol, Mathf.Clamp01(hiz / 38f) * 0.42f, 8f, dt);
            if (a != null && korna.clip != a.Korna) korna.clip = a.Korna;
            Ayarla(korna, a != null && a.KornaCaliyor ? 0.75f : 0f, 40f, dt);
            Ayarla(alarm, a != null && Time.time < a.AlarmBitis ? 0.32f : 0f, 30f, dt);
        }

        /// <summary>Havalanan araç yere inince süspansiyon güm eder, kamera sarsılır.</summary>
        void Inis(Arac a, float dt)
        {
            if (a == null) { havada = 0f; return; }
            if (a.Fizik.YerdekiTeker == 0)
            {
                havada += dt;
                dusus = -a.Fizik.Govde.linearVelocity.y;
                return;
            }
            if (havada > 0.22f && dusus > 1.5f)
            {
                var guc = Mathf.Clamp01(dusus / 11f);
                Cal(carpmalar[0], a.transform.position, 0.12f + 0.55f * guc, 0.62f);
                AracDunya.Instance.Kamera.Sars(1.5f + guc * 6f);
            }
            havada = 0f;
        }

        static void Ayarla(AudioSource s, float hedef, float hizi, float dt)
        {
            s.volume = PlayerView.Damp(s.volume, hedef, hizi, dt);
            if (s.volume > 0.004f) { if (!s.isPlaying && s.clip != null) s.Play(); }
            else if (hedef <= 0f && s.isPlaying) s.Stop();
        }
    }
}
