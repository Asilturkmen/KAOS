using UnityEngine;

namespace Kaos
{
    /// <summary>Silahın elde duruşu: kalça, nişan, koşu, çekme, duvara yaklaşma ve aşama aşama şarjör değiştirme.</summary>
    public abstract partial class Weapon
    {
        /// <summary>Hareketin bir anı: zaman (0-1), yer (m) ve dönüş (derece), kalça duruşuna eklenir.</summary>
        readonly struct Frame
        {
            public readonly float T;
            public readonly Vector3 P, R;
            public Frame(float t, Vector3 p, Vector3 r) => (T, P, R) = (t, p, r);
        }

        // Namlu hep ileri bakar, silah şarjör yuvası görünsün diye yatar. Sağ el kabzayı hiç bırakmaz.
        static readonly Frame[] RifleTactical =
        {
            new(0f, Vector3.zero, Vector3.zero), new(0.11f, new(-0.030f, 0.030f, -0.020f), new(-9f, 9f, -21f)), new(0.20f, new(-0.034f, 0.026f, -0.012f), new(-7f, 11f, -26f)),
            new(0.25f, new(-0.030f, 0.012f, -0.006f), new(-3f, 11f, -24f)), new(0.42f, new(-0.034f, 0.032f, -0.016f), new(-9f, 9f, -20f)), new(0.55f, new(-0.034f, 0.030f, -0.012f), new(-8f, 10f, -23f)),
            new(0.60f, new(-0.028f, 0.052f, -0.012f), new(-13f, 9f, -21f)), new(0.68f, new(-0.028f, 0.034f, -0.010f), new(-7f, 7f, -16f)), new(0.72f, new(-0.024f, 0.044f, -0.010f), new(-10f, 6f, -14f)),
            new(0.88f, new(0.004f, -0.012f, 0.012f), new(3f, -3f, 5f)), new(1f, Vector3.zero, Vector3.zero),
        };
        static readonly Frame[] RifleEmpty =
        {
            new(0f, Vector3.zero, Vector3.zero), new(0.08f, new(-0.030f, 0.032f, -0.020f), new(-10f, 9f, -22f)), new(0.15f, new(-0.040f, 0.020f, -0.004f), new(4f, 13f, -34f)),
            new(0.21f, new(-0.030f, 0.026f, -0.012f), new(-7f, 10f, -22f)), new(0.34f, new(-0.034f, 0.032f, -0.016f), new(-9f, 9f, -20f)), new(0.43f, new(-0.034f, 0.030f, -0.012f), new(-8f, 10f, -23f)),
            new(0.47f, new(-0.028f, 0.054f, -0.012f), new(-14f, 9f, -21f)), new(0.55f, new(-0.018f, 0.014f, 0.030f), new(-6f, 5f, -10f)), new(0.63f, new(-0.020f, -0.022f, 0.115f), new(-3f, -3f, 3f)),
            new(0.70f, new(-0.020f, -0.026f, 0.110f), new(-5f, -4f, 5f)), new(0.735f, new(-0.018f, -0.020f, 0.135f), new(2f, -2f, 2f)), new(0.90f, new(0.004f, -0.010f, 0.020f), new(3f, -2f, 2f)), new(1f, Vector3.zero, Vector3.zero),
        };
        static readonly Frame[] PistolTactical =
        {
            new(0f, Vector3.zero, Vector3.zero), new(0.12f, new(-0.030f, 0.030f, -0.060f), new(-16f, 10f, -24f)), new(0.22f, new(-0.034f, 0.040f, -0.070f), new(-20f, 14f, -32f)),
            new(0.45f, new(-0.032f, 0.036f, -0.070f), new(-18f, 12f, -28f)), new(0.56f, new(-0.032f, 0.036f, -0.066f), new(-17f, 13f, -30f)), new(0.61f, new(-0.028f, 0.062f, -0.064f), new(-24f, 11f, -26f)),
            new(0.82f, new(0.002f, -0.010f, 0.014f), new(4f, -3f, 5f)), new(1f, Vector3.zero, Vector3.zero),
        };
        static readonly Frame[] PistolEmpty =
        {
            new(0f, Vector3.zero, Vector3.zero), new(0.09f, new(-0.030f, 0.030f, -0.060f), new(-16f, 10f, -24f)), new(0.16f, new(-0.040f, 0.030f, -0.055f), new(-6f, 18f, -42f)),
            new(0.36f, new(-0.032f, 0.036f, -0.070f), new(-18f, 12f, -28f)), new(0.46f, new(-0.032f, 0.036f, -0.066f), new(-17f, 13f, -30f)), new(0.50f, new(-0.028f, 0.062f, -0.064f), new(-24f, 11f, -26f)),
            new(0.64f, new(-0.012f, 0.030f, -0.050f), new(-12f, -4f, 10f)), new(0.71f, new(-0.012f, 0.030f, -0.088f), new(-18f, -5f, 14f)), new(0.75f, new(-0.010f, 0.026f, -0.020f), new(-4f, -4f, 10f)),
            new(0.90f, new(0.002f, -0.010f, 0.012f), new(4f, -2f, -3f)), new(1f, Vector3.zero, Vector3.zero),
        };

        // İnceleme: sol yanını, sonra sağ yanını ve namlu üstünü gösterir
        static readonly Frame[] Inspect =
        {
            new(0f, Vector3.zero, Vector3.zero), new(0.14f, new(-0.070f, 0.060f, 0.020f), new(-10f, 26f, -30f)), new(0.24f, new(-0.085f, 0.075f, 0.030f), new(-13f, 38f, -46f)), new(0.42f, new(-0.080f, 0.080f, 0.030f), new(-15f, 42f, -42f)),
            new(0.56f, new(-0.040f, 0.060f, 0.040f), new(-12f, -8f, 24f)), new(0.66f, new(-0.030f, 0.066f, 0.050f), new(-14f, -28f, 48f)), new(0.82f, new(-0.032f, 0.070f, 0.050f), new(-12f, -31f, 44f)), new(0.94f, new(0.002f, -0.010f, 0.006f), new(2f, -2f, -3f)), new(1f, Vector3.zero, Vector3.zero),
        };
        const float InspectTime = 3.1f;

        Spring heave;
        float inspectStarted = -9f, inspect;

        void BeginInspect()
        {
            if (!HasMagazineReload || IsAiming || sprint > 0.1f || Time.time < inspectStarted + InspectTime) return;
            inspectStarted = Time.time;
            SoundLayer("incele", 0.5f);
        }

        Vector3 noise;
        float drawStarted = -9f, sprint, wall, slideBack, aimDip;
        Vector3 magazineRest, slideRest;
        Quaternion magazineRot;
        bool partsKnown, portOpen;
        float triggerPull, triggerNow, portNow;
        Vector3 handleRest;

        /// <summary>Koşu duruşunda ne kadar: 1 silah aşağıda, 0 ateşe hazır.</summary>
        public float Sprint01 => sprint;
        /// <summary>Şarjörün yuvaya oturduğu an (0-1).</summary>
        float InsertAt => Style == ReloadStyle.Pistol ? (emptyReload ? 0.485f : 0.59f) : emptyReload ? 0.455f : 0.585f;
        float OutAt => Style == ReloadStyle.Pistol ? (emptyReload ? 0.11f : 0.17f) : emptyReload ? 0.11f : 0.19f;
        /// <summary>Sürgünün çekildiği ve bırakıldığı an, yalnız boş şarjörde.</summary>
        float RackAt => emptyReload ? (Style == ReloadStyle.Pistol ? 0.69f : 0.68f) : 2f;
        float ReleaseAt => RackAt + 0.045f;

        /// <summary>Sol el şarjörde mi: 0 kundakta, 1 şarjörde. Kollar bunu okur.</summary>
        public float MagazineHand
        {
            get
            {
                if (!IsReloading || !HasMagazineReload) return 0f;
                var t = ReloadProgress;
                return Ease(t, OutAt - 0.13f, OutAt - 0.02f) - Ease(t, InsertAt + 0.05f, InsertAt + (emptyReload ? 0.11f : 0.20f));
            }
        }

        /// <summary>Sol el kurma kolunda / sürgüde mi: 0-1.</summary>
        public float RackHand
        {
            get
            {
                if (!IsReloading || !HasMagazineReload || !emptyReload) return 0f;
                var t = ReloadProgress;
                return Ease(t, RackAt - 0.11f, RackAt - 0.03f) - Ease(t, ReleaseAt + 0.02f, ReleaseAt + 0.16f);
            }
        }

        /// <summary>Kurma kolu ya da sürgüyle birlikte geri giden nokta; sol elin tutuşu buna göredir.</summary>
        public Transform RackPoint { get; private set; }
        /// <summary>Sol elin kurma tutuşu (Kollar listesindeki ad).</summary>
        public string RackGrip => Style == ReloadStyle.Pistol ? "Tabanca_Surgu_SolEl" : "Tufek_Kurma_SolEl";
        /// <summary>Kurma kolu ne kadar geride, 0-1. Yavaş çekilir, bırakınca bir anda döner.</summary>
        float RackPull => IsReloading && emptyReload && HasMagazineReload ? Ease(ReloadProgress, RackAt - 0.045f, RackAt) - Mathf.InverseLerp(ReleaseAt, ReleaseAt + 0.012f, ReloadProgress) : 0f;

        protected static float Ease(float t, float a, float b) => Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(a, b, t));

        static (Vector3 p, Vector3 r) Sample(Frame[] f, float t)
        {
            var i = 1;
            while (i < f.Length - 1 && f[i].T < t) i++;
            Frame a = f[i - 1], b = f[i], o = f[Mathf.Max(0, i - 2)], c = f[Mathf.Min(f.Length - 1, i + 1)];
            var u = Mathf.InverseLerp(a.T, b.T, t);
            // Zaman aralığına göre teğet: hızlı kısımlar sert, yavaşlar yumuşak
            Vector3 Curve(Vector3 v0, Vector3 v1, Vector3 v2, Vector3 v3)
            {
                var span = b.T - a.T;
                var m1 = (v2 - v0) / Mathf.Max(0.02f, b.T - o.T) * span * 0.9f;
                var m2 = (v3 - v1) / Mathf.Max(0.02f, c.T - a.T) * span * 0.9f;
                float u2 = u * u, u3 = u2 * u;
                return v1 * (2f * u3 - 3f * u2 + 1f) + m1 * (u3 - 2f * u2 + u) + v2 * (-2f * u3 + 3f * u2) + m2 * (u3 - u2);
            }
            return (Curve(o.P, a.P, b.P, c.P), Curve(o.R, a.R, b.R, c.R));
        }

        void BeginDraw()
        {
            if (!FiresBullets) return;   // yakın dövüş ve bomba kendi kalkış hareketini kullanır
            drawStarted = Time.time;
            sprint = 0f;
            SkipRaise();
            SoundLayer("cek", 0.5f);
        }

        void ResetPose()
        {
            sprint = wall = 0f;
            heave = default;
            RestoreParts();
        }

        void Pose(float dt)
        {
            var m = Owner.Motor;
            var pistol = Style == ReloadStyle.Pistol;
            if (IsReloading || IsAiming) StayReady(0.2f);
            var running = OwnRunPose && Calm && m.IsGrounded && !m.IsSliding && !IsReloading && m.Speed > m.RunSpeed * 0.8f;
            sprint = Mathf.MoveTowards(sprint, running ? 1f : 0f, dt / (running ? 0.30f : Mathf.Max(0.05f, sprintToFire)));
            var run = Mathf.SmoothStep(0f, 1f, sprint);
            var aim = Aim01 * Aim01 * (3f - 2f * Aim01);

            // nişana girerken silah kısa bir yay çizer, düz bir çizgide kaymaz
            var arc = Mathf.Sin(Aim01 * Mathf.PI);
            var pos = Vector3.Lerp(hipPosition, aimPosition, aim) + new Vector3(0.004f, -0.016f, -0.012f) * arc;
            var rot = new Vector3(2.2f, 1.6f, IsAiming ? -5.5f : 4f) * arc;

            // koşu: tüfek göğse çapraz iner, tabanca namlusu yukarı kalkar; kol adımla sekiz çizer
            var step = m.StridePhase * Mathf.PI;
            float sin = Mathf.Sin(step), cos = Mathf.Cos(step * 2f);
            pos += (pistol ? new Vector3(-0.015f, -0.045f, -0.070f) : new Vector3(-0.055f, -0.060f, -0.045f)) * run + new Vector3(sin * 0.026f, cos * 0.015f, sin * 0.010f) * run;
            rot += (pistol ? new Vector3(-24f, -9f, 7f) : new Vector3(13f, -34f, 17f)) * run + new Vector3(cos * 2.6f, sin * 4.5f, sin * 5f) * run;

            // duvara dayanınca namlu içine girmez, silah geri çekilip kalkar
            var view = Owner.View.transform;
            var near = FiresBullets && Owner.RaycastPastSelf(view.position, view.forward, out var hit, 0.95f) && hit.collider.GetComponentInParent<Health>() == null ? Mathf.InverseLerp(0.95f, 0.38f, hit.distance) : 0f;
            wall = PlayerView.Damp(wall, near, 12f, dt);
            pos += new Vector3(0f, -0.02f, -0.16f) * wall;
            rot += new Vector3(-24f, -8f, 6f) * (wall * (1f - aim * 0.6f));

            // el hiç tam durmaz
            var n = Time.time * 0.55f + seed;
            noise = new Vector3(Mathf.PerlinNoise(n, 0.2f) - 0.5f, Mathf.PerlinNoise(0.4f, n) - 0.5f, Mathf.PerlinNoise(n, n + 3f) - 0.5f);
            rot += noise * Mathf.Lerp(1.7f, 0.22f, aim);
            heave.Step(Vector3.zero, 9f, 0.72f, dt);
            pos += heave.Value;

            if (IsReloading && HasMagazineReload)
            {
                var (p, r) = Sample(pistol ? emptyReload ? PistolEmpty : PistolTactical : emptyReload ? RifleEmpty : RifleTactical, ReloadProgress);
                // Şarjör yuvası ekranın altında kalmasın: silah yüze doğru kalkar
                if (!pistol) (p, r) = (Vector3.Scale(p, new Vector3(2.3f, 2.4f, 1f)), r * 1.28f);
                pos += p;
                rot += r;
                ReloadCues();
            }
            else if (IsReloading && Style == ReloadStyle.None)
            {
                var b = Ease(ReloadProgress, 0f, 0.12f) - Ease(ReloadProgress, 0.86f, 1f);
                pos += new Vector3(-0.06f, 0.055f, 0.02f) * b;
                rot += new Vector3(-14f, 12f, -28f) * b;
            }

            // inceleme ateş, nişan, koşu ya da şarjörle hemen kesilir
            var look = Time.time < inspectStarted + InspectTime;
            if (look && (IsAiming || IsReloading || running || Time.time - lastShot < 0.2f || buffered > inspectStarted)) { inspectStarted = -9f; look = false; }
            inspect = PlayerView.Damp(inspect, look ? 1f : 0f, look ? 30f : 14f, dt);
            if (look) inspectPose = Sample(Inspect, (Time.time - inspectStarted) / InspectTime);
            if (inspect > 0.001f) { pos += inspectPose.p * inspect; rot += inspectPose.r * inspect; }

            // çekme: aşağıdan gelir, hedefi biraz aşar, oturur
            var d = Mathf.Clamp01((Time.time - drawStarted) / Mathf.Max(0.05f, drawTime));
            if (d < 1f)
            {
                var k = d - 1f;
                var back = 1f + 2.2f * k * k * k + 1.2f * k * k;
                pos += Vector3.LerpUnclamped(new Vector3(0.05f, -0.34f, -0.10f), Vector3.zero, back);
                rot += Vector3.LerpUnclamped(pistol ? new Vector3(46f, -16f, 24f) : new Vector3(38f, -30f, 34f), Vector3.zero, back);
            }

            // Nişan alırken savrulma azalır, nokta ortada kalır
            PoseInHand(pos, rot - kickRotation.Value * (aim * 0.72f), 1f - aim * 0.88f, dt);
            MoveParts(dt);
        }

        // ------------------------------------------------------------ parçalar
        float cue;
        (Vector3 p, Vector3 r) inspectPose;

        void BeginReload() => cue = 0f;

        /// <summary>Hareketin anlarına ses ve sarsıntı bağlar.</summary>
        void ReloadCues()
        {
            var t = ReloadProgress;
            bool At(float when) => cue < when && t >= when;
            var f = Family;
            var pistol = Style == ReloadStyle.Pistol;
            // Kayıtların içinde darbe biraz sonra gelir: ses o kadar erken başlar ki görüntüyle aynı anda vursun
            bool Lead(float when, float seconds) => At(when - seconds / reloadLength);
            if (Lead(InsertAt, pistol ? 0.042f : 0.054f)) SoundLayer(f + "_sarjorgir", 0.85f);
            if (Lead(RackAt, pistol ? 0.062f : 0.190f)) SoundLayer(f + "_kurma", 0.8f);
            if (Lead(ReleaseAt, 0.018f)) SoundLayer(f + "_birak", 0.9f);
            if (At(OutAt)) { SoundLayer(f + "_sarjorcik", 0.75f); kickRotation.Push(new Vector3(26f, 0f, -20f)); if (emptyReload) DropMagazine(); }
            if (At(InsertAt)) { kickPosition.Push(new Vector3(0f, 0.55f, 0f)); kickRotation.Push(new Vector3(-55f, 0f, 12f)); Owner.CameraRig.Kick(Vector2.zero, new Vector3(-5f, 0f, 3f), 0f); }
            if (Style == ReloadStyle.Rifle && !emptyReload && At(0.715f)) { SoundLayer("tufek_vur", 0.7f); kickPosition.Push(new Vector3(0f, 0.35f, 0f)); }
            if (At(RackAt)) { kickPosition.Push(new Vector3(0f, 0f, -0.5f)); }
            if (At(ReleaseAt)) { kickPosition.Push(new Vector3(0f, 0.1f, 0.7f)); kickRotation.Push(new Vector3(40f, 0f, 0f)); Owner.CameraRig.Kick(Vector2.zero, new Vector3(6f, 0f, -2f), 0f); }
            cue = t;
        }

        void KnowParts()
        {
            if (partsKnown) return;
            partsKnown = true;
            if (magazine != null) (magazineRest, magazineRot) = (magazine.localPosition, magazine.localRotation);
            if (slide != null) slideRest = slide.localPosition;
            if (chargingHandle != null) handleRest = chargingHandle.localPosition;
            if (!HasMagazineReload) return;
            RackPoint = new GameObject("Kurma noktası").transform;
            RackPoint.SetParent(transform, false);
        }

        void RestoreParts()
        {
            if (!partsKnown) return;
            if (magazine != null) { magazine.SetLocalPositionAndRotation(magazineRest, magazineRot); magazine.gameObject.SetActive(true); }
            if (slide != null) slide.localPosition = slideRest;
            if (chargingHandle != null) chargingHandle.localPosition = handleRest;
        }

        /// <summary>Şarjör yuvadan aşağı iner, ekranın altında yenisiyle değişir, eğik gelip yuvaya hizalanır. Sürgü atışta geri gider, boşta açık kalır.</summary>
        void MoveParts(float dt)
        {
            KnowParts();
            if (magazine != null && HasMagazineReload)
            {
                var p = Vector3.zero;
                var r = Vector3.zero;
                if (IsReloading)
                {
                    float t = ReloadProgress, o = OutAt, i = InsertAt, mid = Mathf.Lerp(o, i, 0.45f);
                    if (t < mid)
                    {
                        float a = Ease(t, o, o + 0.05f), b = Mathf.Pow(Mathf.InverseLerp(o + 0.035f, mid, t), 1.6f);
                        p = new Vector3(0f, -0.11f, -0.012f) * a + new Vector3(-0.10f, -0.36f, -0.10f) * b;
                        r = new Vector3(18f, 0f, 24f) * b;
                    }
                    else if (t < i + 0.02f)
                    {
                        float b = 1f - Ease(t, mid, i - 0.055f), a = 1f - Mathf.Pow(Mathf.InverseLerp(i - 0.055f, i, t), 2f);
                        p = new Vector3(0f, -0.105f, -0.010f) * a + new Vector3(-0.09f, -0.34f, -0.08f) * b;
                        r = new Vector3(-16f, 6f, 20f) * b + new Vector3(-5f, 0f, 3f) * a;
                    }
                }
                if (Style == ReloadStyle.Pistol) p.z += p.y * 0.12f;   // tabancanın yuvası kabza gibi eğiktir
                magazine.SetLocalPositionAndRotation(magazineRest + p, magazineRot * Quaternion.Euler(r));
            }

            var open = Ammo == 0 && !(IsReloading && loaded) ? 1f : 0f;
            if (IsReloading && emptyReload && HasMagazineReload) open = ReloadProgress < ReleaseAt ? 1f : 0f;
            slideBack = PlayerView.Damp(slideBack, open, 34f, dt);
            if (RackPoint != null) RackPoint.localPosition = Vector3.back * (Style == ReloadStyle.Pistol ? 0.012f * RackPull : 0.075f * RackPull);
            if (slide != null) slide.localPosition = slideRest + Vector3.back * (slideTravel * Mathf.Clamp01(slideBack));
            if (chargingHandle != null) chargingHandle.localPosition = handleRest + Vector3.back * (0.075f * RackPull);
            triggerNow = Mathf.MoveTowards(triggerNow, triggerPull, dt * 14f);
            if (trigger != null) trigger.localRotation = Quaternion.Euler(13f * triggerNow, 0f, 0f);
            // Kovan kapağı ilk atışta ya da kurmada açılır, açık kalır
            if (RackPull > 0.2f) portOpen = true;
            portNow = Mathf.MoveTowards(portNow, portOpen ? 1f : 0f, dt * 16f);
            if (portCover != null) portCover.localRotation = Quaternion.Euler(0f, 0f, -160f * portNow);
            // Horoz kurulu bekler, atışta bir an düşer ve sürgü onu yeniden kurar
            if (hammer != null) hammer.localRotation = Quaternion.Euler(flashAge < 0.02f ? 0f : -48f, 0f, 0f);
            if (topRound != null) topRound.gameObject.SetActive(Ammo > 1 || IsReloading && ReloadProgress > Mathf.Lerp(OutAt, InsertAt, 0.45f));
        }
    }
}
