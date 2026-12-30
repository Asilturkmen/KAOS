using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Araclar
{
    /// <summary>
    /// Sürülen aracın motor, lastik ve korna sesleri ile çarpma, kapı gibi tek seferlik sesler. Motor sesi aracın
    /// MotorKatmanlari asset'inden gelir: bütün devir katmanları aynı anda, ateşlemeleri üst üste binecek hızda döner,
    /// yalnızca ses düzeyleri değişir. Katmanı olmayan araçta (elektrikli) tek klibin perdesi değişir.
    /// </summary>
    public class AracSes : MonoBehaviour
    {
        [SerializeField] AudioSource motor;
        [SerializeField] AudioLowPassFilter motorSuzgeci;
        [SerializeField] AudioSource yol;
        [SerializeField] AudioSource kayma;
        [SerializeField] AudioSource korna;
        [SerializeField] AudioSource alarm;
        [SerializeField] AudioClip mars;
        [SerializeField] AudioClip patlama, yangin;
        [SerializeField] AudioClip[] carpmalar;

        readonly AudioSource[] tekler = new AudioSource[8];
        int sira;
        float yukleme, havada, dusus;

        const float KesmeSuresi = 0.17f;   // vites geçişinde gazın kesildiği an
        readonly List<(AudioSource ses, AudioLowPassFilter suzgec)> katmanlar = new();
        readonly float[] agirlik = new float[16];
        MotorKatmanlari takim;
        float yuk, ana, devirOrani, kesik, teklemeZamani, patlakZamani;
        int oncekiVites, patlakSayisi;
        bool gazdaydi;
        double baslangic;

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

        /// <summary>Sert çarpmada son klip (uzun, parçalı kaza sesi), hafifte ötekilerden biri.</summary>
        public void Carpma(Vector3 yer, float guc) => Cal(carpmalar[guc > 0.55f ? carpmalar.Length - 1 : Random.Range(0, Mathf.Max(1, carpmalar.Length - 1))], yer, Mathf.Lerp(0.15f, 1f, guc), Mathf.Lerp(1.25f, 0.9f, guc));
        public void Patlama(Vector3 yer) => Cal(patlama, yer, 1f);

        /// <summary>Alev alan aracın sesi. Patlamaya yaklaştıkça yükselir ve incelir: yanındaki tehlikeyi duyar.</summary>
        public void Yangin(Arac a)
        {
            if (yangin) StartCoroutine(YanginCal(a));
        }

        System.Collections.IEnumerator YanginCal(Arac a)
        {
            var s = new GameObject("Yangın").AddComponent<AudioSource>();
            s.transform.SetParent(a.transform, false);
            (s.clip, s.loop, s.spatialBlend, s.minDistance, s.maxDistance, s.dopplerLevel, s.volume) = (yangin, true, 1f, 4f, 60f, 0f, 0f);
            s.time = Random.value * yangin.length;
            s.Play();
            while (a && a.Yaniyor && s)
            {
                var t = 1f - Mathf.Clamp01(a.PatlamayaKalan / 4.5f);
                (s.volume, s.pitch) = (Mathf.Lerp(0.35f, 1f, t), Mathf.Lerp(0.92f, 1.22f, t * t));
                yield return null;
            }
            if (s) Destroy(s.gameObject);
        }

        void LateUpdate()
        {
            var a = Arac.Surulen;
            if (a != null) transform.position = a.transform.position;
            var dt = Time.deltaTime;
            var calisiyor = a != null && a.MotorAcik;
            Motor(calisiyor ? a : null, dt);
            calisiyor = calisiyor && a.MotorKatmanlari == null;   // aşağısı tek klipli araçlar için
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

        // ------------------------------------------------------------ katmanlı motor
        void Motor(Arac a, float dt)
        {
            var yeni = a != null ? a.MotorKatmanlari : null;
            if (yeni != null && (yeni != takim || !katmanlar[0].ses.isPlaying && AudioSettings.dspTime > baslangic + 0.5)) Baslat(yeni);
            if (takim == null) return;

            var calisiyor = yeni != null;
            float gaz = 0f, hedef = 0f;
            if (calisiyor)
            {
                var f = a.Fizik;
                devirOrani = Mathf.InverseLerp(0.12f, 1f, f.Devir);
                gaz = Mathf.Clamp01(f.Vites == 0 ? -f.Gaz : f.Gaz);   // öne giderken S fren demek, motoru yüklemez
                Kesintiler(a, gaz, dt);
                if (kesik > 0f) gaz = 0f;
                hedef = (0.42f + 0.28f * yuk + 0.12f * devirOrani) * (kesik > 0f ? 0.8f : 1f) * takim.siddet;
            }
            else devirOrani = PlayerView.Damp(devirOrani, 0f, 6f, dt);
            kesik -= dt;
            yuk = PlayerView.Damp(yuk, gaz, kesik > 0f ? 30f : 11f, dt);
            ana = PlayerView.Damp(ana, hedef, calisiyor ? 18f : 7f, dt);
            if (!calisiyor && ana < 0.004f) { Durdur(); return; }

            var devir = Mathf.Lerp(takim.rolantiDevri, takim.azamiDevir, devirOrani);
            devir *= 1f + 0.012f * (1f - devirOrani) * Mathf.Sin(Time.time * 5.3f) * Mathf.Sin(Time.time * 1.7f);
            takim.Agirliklar(devir, yuk, agirlik);
            var acik = Mathf.Lerp(2200f, 14000f, 0.65f * yuk + 0.35f * devirOrani);
            for (var i = 0; i < takim.Sayi; i++)
            {
                var (ses, suzgec) = katmanlar[i];
                ses.pitch = devir / takim[i].devir;
                ses.volume = agirlik[i] * ana;
                suzgec.cutoffFrequency = acik;
            }
        }

        /// <summary>Vites geçişi, havada devir kesici, hasarlı motorun teklemesi ve gaz kesilince egzoz patlaması.</summary>
        void Kesintiler(Arac a, float gaz, float dt)
        {
            var f = a.Fizik;
            var vitesAtti = f.Vites > oncekiVites && oncekiVites > 0 && gaz > 0.3f;
            oncekiVites = f.Vites;
            if (vitesAtti) kesik = KesmeSuresi;
            else if (kesik <= -0.05f && gaz > 0.5f && f.Devir > 0.985f && f.Vites < f.VitesSayisi) kesik = 0.045f;
            if (f.MotorSagligi < 0.7f && Time.time > teklemeZamani)
            {
                teklemeZamani = Time.time + Random.Range(0.12f, 1.1f) * Mathf.Lerp(0.4f, 1f, f.MotorSagligi / 0.7f);
                kesik = Mathf.Max(kesik, Random.Range(0.05f, 0.12f));
            }

            if (takim.patlaklar == null || takim.patlaklar.Length == 0) return;
            var birakti = gazdaydi && gaz < 0.1f;
            gazdaydi = gaz > 0.1f && yuk > 0.7f || gazdaydi && gaz > 0.1f;
            if (devirOrani > 0.5f && (vitesAtti || birakti))
            {
                patlakSayisi = vitesAtti ? Random.Range(1, 3) : Random.Range(2, 6);
                patlakZamani = Time.time + 0.05f;
            }
            if (patlakSayisi <= 0 || Time.time < patlakZamani) return;
            patlakSayisi = gaz > 0.1f && kesik <= 0f ? 0 : patlakSayisi - 1;
            patlakZamani = Time.time + Random.Range(0.06f, 0.24f);
            Cal(takim.patlaklar[Random.Range(0, takim.patlaklar.Length)], a.transform.position - a.transform.forward * 2f, Random.Range(0.25f, 0.55f) * devirOrani, Random.Range(0.85f, 1.15f));
        }

        void Baslat(MotorKatmanlari yeni)
        {
            Durdur();
            takim = yeni;
            oncekiVites = patlakSayisi = 0;
            gazdaydi = false;
            // hepsi aynı örnekte başlar; döngüler ateşlemenin aynı anından kesildiği için geçişte birbirini söndürmez
            baslangic = AudioSettings.dspTime + 0.05;
            for (var i = 0; i < yeni.Sayi; i++)
            {
                if (i == katmanlar.Count) katmanlar.Add(YeniKatman());
                var ses = katmanlar[i].ses;
                ses.clip = yeni[i].klip;
                ses.volume = 0f;
                ses.PlayScheduled(baslangic);
            }
        }

        void Durdur()
        {
            foreach (var (ses, _) in katmanlar) ses.Stop();
            takim = null;
            ana = yuk = 0f;
        }

        (AudioSource, AudioLowPassFilter) YeniKatman()
        {
            var s = new GameObject("Katman").AddComponent<AudioSource>();
            s.transform.SetParent(motor.transform, false);
            s.playOnAwake = false;
            s.loop = true;
            s.volume = 0f;
            s.spatialBlend = motor.spatialBlend;
            s.rolloffMode = motor.rolloffMode;
            s.minDistance = motor.minDistance;
            s.maxDistance = motor.maxDistance;
            s.dopplerLevel = 0f;
            return (s, s.gameObject.AddComponent<AudioLowPassFilter>());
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
