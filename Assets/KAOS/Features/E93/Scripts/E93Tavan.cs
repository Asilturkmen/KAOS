using Kaos.Araclar;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.E93
{
    /// <summary>
    /// Üç parça çelik açılır tavan (F). Sıra gerçeğindeki gibi: camlar iner, bagaj kapağı geriye doğru açılır, ön parça orta parçanın,
    /// ikisi birden camlı arka parçanın üstüne biner, üst üste bagaja iner ve kapak kapanır. Kapanırken aynı yol geri gidilir.
    /// </summary>
    [DefaultExecutionOrder(60)]   // kapı, kapak ve hasar yerlerini koyduktan sonra
    public class E93Tavan : MonoBehaviour
    {
        const float Sure = 14f, EnCokHiz = 50f / 3.6f, CamInis = 0.12f, CamBoyu = 0.36f, CamYatikligi = 33f;

        readonly struct Poz
        {
            public readonly float t, y, z, egim, ez;
            public Poz(float t, float y, float z, float egim, float ez = 1f) { this.t = t; this.y = y; this.z = z; this.egim = egim; this.ez = ez; }
        }

        // Aracın içinde, parçaların modeldeki merkezine göre (ArtSource/e93/e93.py, piv)
        static readonly Poz[][] Yol =
        {
            new Poz[] { new(.16f, 1.33f, -.26f, 0f), new(.21f, 1.40f, -.30f, 0f), new(.35f, 1.43f, -.70f, 0f), new(.48f, 1.43f, -1.28f, -20f), new(.60f, 1.60f, -1.44f, -10f), new(.72f, 1.36f, -1.78f, 0f, .85f), new(.82f, .895f, -1.86f, 0f, .60f) },
            new Poz[] { new(.35f, 1.36f, -.70f, 0f), new(.48f, 1.36f, -1.30f, -20f), new(.60f, 1.52f, -1.46f, -10f), new(.72f, 1.28f, -1.78f, 0f, .85f), new(.82f, .85f, -1.86f, 0f, .60f) },
            new Poz[] { new(.47f, 1.17f, -1.38f, 0f), new(.60f, 1.32f, -1.52f, 10f), new(.72f, 1.10f, -1.80f, 20f, .85f), new(.82f, .71f, -1.86f, 22f, .60f) },
        };
        static readonly Vector3 KapakMili = new(0f, 0.585f, -2.38f);

        [SerializeField, Tooltip("Ön, orta, arka.")] Transform[] parcalar;
        [SerializeField] Transform arkaCam, bagaj, raf;
        [SerializeField, Tooltip("Sağ ve sol kapının camı, sonra kapıların kendisi.")] Transform[] kapiCamlari;
        [SerializeField] Transform[] kapilar;
        [SerializeField, Tooltip("Sağ ve sol arka yan cam.")] Transform[] yanCamlar;
        [SerializeField] AudioClip kilit;

        Arac arac;
        AracHasar hasar;
        E93Araba araba;
        LODGroup lod;
        AudioSource motor;
        Renderer[] kapiCizimi, kapiCamCizimi, yanCamCizimi;
        Vector3[] kapiYeri, kapiCamYeri, yanCamYeri;
        Vector3 arkaCamYeri, bagajYeri;
        float t;
        int lodHali = -1;

        /// <summary>Hedef: açık mı?</summary>
        public bool Acik { get; private set; }
        public bool Oynuyor => t != (Acik ? 1f : 0f);

        void Awake()
        {
            arac = GetComponent<Arac>();
            hasar = GetComponent<AracHasar>();
            araba = GetComponent<E93Araba>();
            lod = GetComponent<LODGroup>();
            Renderer Ciz(Transform x) => x.GetComponent<Renderer>();
            Vector3 Yer(Transform x) => x.localPosition;
            kapiCizimi = System.Array.ConvertAll(kapilar, Ciz);
            kapiCamCizimi = System.Array.ConvertAll(kapiCamlari, Ciz);
            yanCamCizimi = System.Array.ConvertAll(yanCamlar, Ciz);
            kapiYeri = System.Array.ConvertAll(kapilar, Yer);
            kapiCamYeri = System.Array.ConvertAll(kapiCamlari, Yer);
            yanCamYeri = System.Array.ConvertAll(yanCamlar, Yer);
            arkaCamYeri = arkaCam.localPosition;
            bagajYeri = bagaj.localPosition;
            arac.EkTus = "F tavan";
        }

        void Update()
        {
            var k = Keyboard.current;
            var p = KaosPlayer.Local;
            if (arac != Arac.Surulen || k == null || p == null || p.MenuOpen || !k.fKey.wasPressedThisFrame) return;
            if (hasar.Hasarli || arac.Yandi || Mathf.Abs(arac.Fizik.Hiz) > EnCokHiz) return;
            Ayarla(!Acik);
            araba.Bildir();
        }

        public void Ayarla(bool acik)
        {
            if (acik == Acik) return;
            Acik = acik;
            AracDunya.Instance.Ses.Cal(kilit, transform.position);
        }

        /// <summary>Odaya sonradan giren ya da test: ara durum göstermeden.</summary>
        public void Hemen(bool acik)
        {
            Acik = acik;
            t = acik ? 1f : 0f;
            Yerlestir();
        }

        void LateUpdate()
        {
            if (Oynuyor)
            {
                if (hasar.Hasarli) t = Acik ? 1f : 0f;   // ezilmiş araçta düzenek çalışmaz, yarıda da kalmaz
                else t = Mathf.MoveTowards(t, Acik ? 1f : 0f, Time.deltaTime / Sure);
                Yerlestir();
                if (!Oynuyor) AracDunya.Instance.Ses.Cal(kilit, transform.position);
            }
            else if (t > 0f) Panolar();   // onarım parçaları kapalı yerine koyar
            Camlar();
            Seslendir();
            LodAyarla();
        }

        void Yerlestir()
        {
            Panolar();
            if (hasar.Hasarli) return;
            var kapak = Ara(.06f, .22f) * (1f - Ara(.84f, .97f));
            var don = Quaternion.Euler(-62f * kapak, 0f, 0f);
            bagaj.SetLocalPositionAndRotation(KapakMili + don * (bagajYeri - KapakMili), don);
            raf.localScale = new Vector3(1f, 1f, Mathf.Lerp(1f, 0.04f, Ara(.10f, .24f) * (1f - Ara(.84f, .95f))));
        }

        float Ara(float a, float b) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(a, b, t));

        void Panolar()
        {
            for (var i = 0; i < parcalar.Length; i++)
            {
                var y = Yol[i];
                var n = 0;
                while (n < y.Length - 2 && t > y[n + 1].t) n++;
                Poz a = y[n], b = y[n + 1];
                var f = Ara(a.t, b.t);
                parcalar[i].SetLocalPositionAndRotation(new Vector3(0f, Mathf.Lerp(a.y, b.y, f), Mathf.Lerp(a.z, b.z, f)), Quaternion.Euler(Mathf.Lerp(a.egim, b.egim, f), 0f, 0f));
                var ez = Mathf.Lerp(a.ez, b.ez, f);   // bagajın içine sığsın: görünmeden biraz yassılır
                parcalar[i].localScale = new Vector3(Mathf.Lerp(1f, 0.90f, (1f - ez) / 0.4f), ez, 1f);
            }
            var arka = parcalar[2];
            var yer = Vector3.Scale(arkaCamYeri - new Vector3(0f, Yol[2][0].y, Yol[2][0].z), arka.localScale);
            arkaCam.SetLocalPositionAndRotation(arka.localPosition + arka.localRotation * yer, arka.localRotation);
            arkaCam.localScale = arka.localScale;
        }

        void Camlar()
        {
            var inis = Ara(0f, CamInis);
            for (var i = 0; i < 2; i++)
            {
                var yan = i == 0 ? 1f : -1f;
                // cam kapının içine inerken dikleşir
                var egim = Quaternion.Euler(0f, 0f, -yan * CamYatikligi * Mathf.Clamp01(inis * 2f));
                var in_ = new Vector3(-0.02f * yan, -CamBoyu, 0f) * inis;
                var kapi = kapilar[i];
                kapiCamlari[i].SetLocalPositionAndRotation(kapi.localPosition + kapi.localRotation * (kapiCamYeri[i] - kapiYeri[i] + in_), kapi.localRotation * egim);
                yanCamlar[i].SetLocalPositionAndRotation(yanCamYeri[i] + in_, egim);
                kapiCamCizimi[i].forceRenderingOff = inis >= 1f || !kapiCizimi[i].enabled;
                yanCamCizimi[i].forceRenderingOff = inis >= 1f;
            }
        }

        /// <summary>Uzak modelin tavanı hep kapalıdır: açıkken yakından bakana ayrıntılı model gösterilir.</summary>
        void LodAyarla()
        {
            var kam = Camera.main;
            var istenen = t > 0f && kam != null && (kam.transform.position - transform.position).sqrMagnitude < 150f * 150f ? 0 : -1;
            if (istenen == lodHali) return;
            lodHali = istenen;
            lod.ForceLOD(istenen);
        }

        // ------------------------------------------------------------ hidrolik pompa sesi
        static AudioClip pompa;

        void Seslendir()
        {
            if (!Oynuyor)
            {
                if (motor != null && motor.isPlaying) motor.Stop();
                return;
            }
            if (motor == null)
            {
                motor = gameObject.AddComponent<AudioSource>();
                motor.clip = pompa != null ? pompa : pompa = Pompa();
                motor.loop = true;
                motor.spatialBlend = 1f;
                motor.minDistance = 2f;
                motor.maxDistance = 30f;
                motor.rolloffMode = AudioRolloffMode.Linear;
                motor.volume = 0.22f;
            }
            if (!motor.isPlaying) motor.Play();
            // parçalar yer değiştirirken pompa zorlanır
            motor.pitch = 0.92f + 0.12f * Mathf.Abs(Mathf.Sin(t * Mathf.PI * 5f));
        }

        static AudioClip Pompa()
        {
            const int n = 22050;
            var d = new float[n];
            var r = new System.Random(3);
            var g = 0f;
            for (var i = 0; i < n; i++)
            {
                var f = i * Mathf.PI * 2f / n;   // bir saniyede tam sayıda dalga: döngü tıklamaz
                g += ((float)r.NextDouble() * 2f - 1f - g) * 0.12f;
                d[i] = 0.34f * Mathf.Sin(f * 104f) + 0.22f * Mathf.Sin(f * 208f + 0.6f) + 0.10f * Mathf.Sin(f * 624f) * (0.7f + 0.3f * Mathf.Sin(f * 13f)) + 0.05f * Mathf.Sin(f * 1248f) + g * 0.35f;
            }
            var c = AudioClip.Create("TavanPompasi", n, 1, n, false);
            c.SetData(d, 0);
            return c;
        }
    }
}
