using UnityEngine;

namespace Kaos.Silahlar
{
    /// <summary>Sürgülü keskin nişancı tüfeği: her atıştan sonra kol kalkar, sürgü gider gelir, kovan fırlar. Sağ tık dürbün.</summary>
    public class KeskinNisanci : HitscanWeapon
    {
        const float Gecikme = 0.24f, Sure = 0.86f, Geri = 0.085f;

        [SerializeField] Transform kol, mekanizma, sagEl;
        [SerializeField] Rigidbody kovan;
        [SerializeField] AudioClip mekanizmaSesi;
        [SerializeField] float durbunFov = 9f;

        Vector3 kolYeri, mekanizmaYeri;
        Renderer[] cizimler;
        float gecen = 10f, durbun;
        bool sesCaldi = true, atildi = true, gizli;
        static Texture2D cam;

        bool Kuruyor => gecen < Sure;
        bool Bakiyor => durbun > 0.85f && IsAiming && !Kuruyor;
        public override float AimFov => !IsAiming || Kuruyor ? 0f : Bakiyor ? durbunFov : base.AimFov;

        void Awake()
        {
            (kolYeri, mekanizmaYeri) = (kol.localPosition, mekanizma.localPosition);
            cizimler = GetComponentsInChildren<Renderer>(true);
        }

        protected override void Shoot(Ray aim)
        {
            base.Shoot(aim);
            gecen = -Gecikme;
            sesCaldi = atildi = false;
        }

        public override void Unequip()
        {
            Goster(true);
            durbun = 0f;
            base.Unequip();
        }

        public override void Tick(HandInput input)
        {
            base.Tick(input);
            gecen += Time.deltaTime;
            if (!sesCaldi && gecen >= 0f)
            {
                sesCaldi = true;
                Owner.Sounds.Play(mekanizmaSesi, 0.7f, 0.03f);
            }
            if (!atildi && gecen > 0.2f)
            {
                atildi = true;
                KovanAt();
            }
            durbun = PlayerView.Damp(durbun, IsAiming && !Kuruyor ? 1f : 0f, 11f, Time.deltaTime);
            Goster(!Bakiyor);

            // Şarjör değişirken sürgü açık bekler
            var r = ReloadProgress * 1.75f;
            var don = r > 0f ? Yol(r, 0f, 0.09f) - Yol(r, 1.52f, 1.62f) : Yol(gecen, 0f, 0.09f) - Yol(gecen, 0.6f, 0.7f);
            var cek = r > 0f ? Yol(r, 0.08f, 0.22f) - Yol(r, 1.34f, 1.48f) : Yol(gecen, 0.08f, 0.22f) - Yol(gecen, 0.42f, 0.56f);
            var el = r > 0f ? Yol(r, 0f, 0.05f) - Yol(r, 0.24f, 0.4f) + Yol(r, 1.2f, 1.33f) - Yol(r, 1.6f, 1.75f) : Yol(gecen, -0.12f, 0.02f) - Yol(gecen, 0.68f, 0.84f);
            var kay = Vector3.back * (Geri * cek);
            kol.SetLocalPositionAndRotation(kolYeri + kay, Quaternion.Euler(0f, 0f, 62f * don));
            mekanizma.localPosition = mekanizmaYeri + kay;
            sagEl.localPosition = new Vector3(0.035f, 0.075f, 0.1f) * el + kay * el;
        }

        static float Yol(float t, float a, float b) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(a, b, t));

        void Goster(bool acik)
        {
            if (gizli != acik) return;
            gizli = !acik;
            foreach (var c in cizimler) c.forceRenderingOff = gizli;
        }

        void KovanAt()
        {
            var k = Instantiate(kovan, transform.TransformPoint(new Vector3(0.02f, 0.075f, 0.12f)), transform.rotation);
            foreach (var c in Owner.GetComponentsInChildren<Collider>()) Physics.IgnoreCollision(k.GetComponent<Collider>(), c);
            k.linearVelocity = Owner.Motor.Velocity + transform.right * Random.Range(1.8f, 2.6f) + Vector3.up * Random.Range(1.4f, 2.2f);
            k.angularVelocity = Random.insideUnitSphere * 25f;
            Destroy(k.gameObject, 8f);
        }

        void OnGUI()
        {
            if (!Bakiyor || Event.current.type != EventType.Repaint || Owner.MenuOpen) return;
            if (cam == null) cam = CamYap();
            GUI.depth = 5;
            float w = Screen.width, h = Screen.height, x = (w - h) * 0.5f;
            GUI.DrawTexture(new Rect(x, 0f, h, h), cam);
            Boya(0f, 0f, x + 1f, h);
            Boya(x + h - 1f, 0f, x + 1f, h);
            // Almanya tipi nişan çizgileri: kalın kollar, ortada ince artı ve mesafe noktaları
            float cx = w * 0.5f, cy = h * 0.5f, ince = Mathf.Max(1f, h / 900f), kalin = h / 170f, ic = h * 0.13f, dis = h * 0.47f;
            Boya(cx - dis, cy - kalin * 0.5f, dis - ic, kalin);
            Boya(cx + ic, cy - kalin * 0.5f, dis - ic, kalin);
            Boya(cx - kalin * 0.5f, cy + ic, kalin, dis - ic);
            Boya(cx - ic, cy - ince * 0.5f, ic * 2f, ince);
            Boya(cx - ince * 0.5f, cy - ic, ince, ic * 2f);
            for (var i = 1; i <= 4; i++)
            {
                var a = ic * i / 5f;
                Boya(cx - a, cy - ince * 2.5f, ince, ince * 5f);
                Boya(cx + a, cy - ince * 2.5f, ince, ince * 5f);
                Boya(cx - ince * 2.5f, cy + a, ince * 5f, ince);
            }
        }

        static void Boya(float x, float y, float w, float h) => GUI.DrawTexture(new Rect(x, y, w, h), Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, new Color(0.01f, 0.01f, 0.012f), 0f, 0f);

        /// <summary>Dürbünün yuvarlak camı: dışı siyah, kenarı yumuşak kararır.</summary>
        static Texture2D CamYap()
        {
            const int N = 512;
            var t = new Texture2D(N, N, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, hideFlags = HideFlags.HideAndDontSave };
            var p = new Color32[N * N];
            for (var y = 0; y < N; y++)
                for (var x = 0; x < N; x++)
                {
                    var d = new Vector2(x - N * 0.5f + 0.5f, y - N * 0.5f + 0.5f).magnitude / (N * 0.5f);
                    var a = Mathf.Max(Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.955f, 0.975f, d)), 0.75f * Mathf.Pow(Mathf.InverseLerp(0.62f, 0.97f, d), 2.2f));
                    p[y * N + x] = new Color32(2, 2, 3, (byte)(a * 255f));
                }
            t.SetPixels32(p);
            t.Apply(false, true);
            return t;
        }
    }
}
