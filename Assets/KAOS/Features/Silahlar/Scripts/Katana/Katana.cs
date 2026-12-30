using System.Collections.Generic;
using Kaos.Araclar;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Silahlar
{
    /// <summary>
    /// Katana. Sol tık: hızlanan altılı kombo, düşmana atılarak keser. Sol tık basılı: iaido, yolundaki herkesi biçen atılma.
    /// Sağ tık: savuşturma, tam anında basılırsa mermiyi geri yollar. F: atılma. Havada aşağı bakıp sol tık: yere saplama.
    /// Duvarda W ile koşar, Space ile duvardan seker. Hareket kısmı KatanaParkur.cs içinde.
    /// </summary>
    public partial class Katana : Weapon
    {
        enum Hal { Bos, Savur, Gerilim, Atilis, Sapla, Savun }

        [Header("Katana")]
        [SerializeField] float hasar = 38f;
        [SerializeField] float menzil = 2.6f;
        [SerializeField] AudioClip savurma, vurus;

        const float TamSavunma = 0.24f, GerilimSuresi = 0.5f, KomboSuresi = 2.4f;
        const int Iaido = 6, Saplama = 7, Karsilik = 8;

        class Hedef { public Health can; public Rigidbody cisim; public Collider c; public Vector3 yer; public KaosCharacter kisi; }

        readonly Collider[] cevre = new Collider[96];
        readonly HashSet<Object> vurulan = new();
        readonly List<Hedef> hedefler = new();
        readonly List<Hedef> bekleyen = new();
        readonly Dictionary<string, List<AudioClip>> sesler = new();
        Savurus savurus;
        KatanaIzi iz;
        Transform solEl;
        Hal hal;
        int sira, kombo, enCokKombo;
        float gecen = 10f, dur, istekSaati = -9f, basili, gerilim, savunBas = -9f, komboBiter, karsilikBiter, kos, tempo = 1f, bekleyenSaat, ekranKan, sonVurus, ipucuBiter, poz;
        bool vurdu = true, karsilik;
        Vector3 pozYer;
        Quaternion pozYon = Quaternion.identity;

        public override bool FiresBullets => false;
        public override bool ShowsAmmo => false;
        public int Kombo => Time.time < komboBiter ? kombo : 0;
        protected override void Shoot(Ray aim) { }

        void Awake() => useGUILayout = false;

        public override void Init(KaosPlayer owner)
        {
            base.Init(owner);
            foreach (var s in Resources.LoadAll<AudioClip>("KaosKatana"))
            {
                var ad = s.name;
                var alt = ad.LastIndexOf('_');
                if (alt > 0 && int.TryParse(ad[(alt + 1)..], out _)) ad = ad[..alt];
                if (!sesler.TryGetValue(ad, out var l)) sesler[ad] = l = new List<AudioClip>();
                l.Add(s);
            }
            iz = gameObject.AddComponent<KatanaIzi>();
        }

        void Cal(string ad, float guc, float oynama = 0.05f, AudioClip yedek = null)
        {
            var k = sesler.TryGetValue(ad, out var l) && l.Count > 0 ? l[Random.Range(0, l.Count)] : yedek;
            if (k) Owner.Sounds.Play(k, guc, oynama);
        }

        public override void Equip()
        {
            base.Equip();
            hal = Hal.Bos;
            gecen = 10f;
            vurdu = true;
            savurus = null;
            Owner.Health.Filter = Savustur;
            ipucuBiter = Time.time + 9f;
            Cal("cek", 0.6f);
        }

        public override void Unequip()
        {
            if (Owner)
            {
                if (Owner.Health.Filter == Savustur) Owner.Health.Filter = null;
                ParkurBirak();
            }
            bekleyen.Clear();
            base.Unequip();
        }

        // ------------------------------------------------------------ her kare
        public override void Tick(HandInput input)
        {
            var dt = Time.deltaTime;
            StayReady(0.2f);
            if (input.FirePressed) istekSaati = Time.time;
            basili = input.FireHeld ? basili + dt : 0f;
            if (Time.time > komboBiter && kombo > 0) (enCokKombo, kombo) = (Mathf.Max(enCokKombo, kombo), 0);
            tempo = Mathf.Min(1.75f, 1f + Kombo * 0.075f);

            Parkur(dt);
            Karar(input);
            Ilerlet(dt);
            BekleyenKesik();
            PozVer(dt);
        }

        void Karar(HandInput input)
        {
            var istek = Time.time - istekSaati < 0.32f;
            var savuruyor = hal == Hal.Savur && gecen < savurus.Sure;
            var zincir = !savuruyor || gecen > savurus.VurusAni + (savurus.Sure - savurus.VurusAni) * 0.30f;
            switch (hal)
            {
                case Hal.Atilis or Hal.Sapla: return;
                case Hal.Savun:
                    if (istek && Time.time < karsilikBiter) { karsilik = true; Basla(Karsilik); return; }
                    if (!input.AimHeld) hal = Hal.Bos;
                    else if (!istek) return;
                    break;
                case Hal.Gerilim:
                    var once = gerilim;
                    gerilim = Mathf.Min(1f, gerilim + Time.deltaTime / GerilimSuresi);
                    if (once < 1f && gerilim >= 1f) { Owner.CameraRig.AddRecoil(-0.6f, 0f); kickPosition.Push(new Vector3(0f, 0f, -0.35f)); }
                    if (input.FireHeld) return;
                    if (gerilim > 0.45f) IaidoYap();
                    else Basla(sira);
                    return;
            }
            if (input.AimHeld && zincir && !istek)
            {
                hal = Hal.Savun;
                savunBas = Time.time;
                Cal("blok", 0.35f);
                return;
            }
            if (istek && zincir)
            {
                istekSaati = -9f;
                var m = Owner.Motor;
                if (!m.IsGrounded && Owner.CameraRig.Pitch > 38f && Yukseklik() > 1.6f) SaplamaYap();
                else Basla(sira);
            }
            else if (basili > 0.26f && zincir && hal != Hal.Gerilim)
            {
                hal = Hal.Gerilim;
                gerilim = 0f;
                Cal("gerilim", 0.5f, 0f);
            }
        }

        float Yukseklik() => Physics.Raycast(Owner.transform.position + Vector3.up * 0.2f, Vector3.down, out var h, 40f, ~0, QueryTriggerInteraction.Ignore) ? h.distance - 0.2f : 40f;

        void Basla(int no)
        {
            var g = Owner.View.transform;
            hal = Hal.Savur;
            savurus = Savurus.Al(false, no);
            gecen = 0f;
            vurdu = false;
            if (no < Iaido) sira = (no + 1) % Iaido;
            var son = no == Iaido - 1;
            Cal(son ? "agir" : "savur", son ? 0.95f : 0.8f, 0.05f + Kombo * 0.004f, savurma);
            Silahlar.SavurusBildir(false, no, tempo);
            // düşmana doğru atılma: araya giren boşluğu vuruş anına kadar kapatır
            if (HedefBul(6.2f, 34f) is { } h)
            {
                var d = Vector3.ProjectOnPlane(h.yer - Owner.transform.position, Vector3.up);
                var u = d.magnitude - 1.45f;
                kilit = h;
                if (u > 0.15f) Atilma(d.normalized * Mathf.Min(20f, u / Mathf.Max(0.07f, savurus.VurusAni / tempo * 0.85f)), savurus.VurusAni / tempo * 0.85f, !Owner.Motor.IsGrounded);
            }
            else
            {
                kilit = null;
                if (Owner.Motor.IsGrounded) Owner.Motor.AddVelocity(Vector3.ProjectOnPlane(g.forward, Vector3.up).normalized * 2.2f);
            }
            var yon = Vector3.Cross(savurus.basUc, savurus.sonUc).normalized;
            Owner.CameraRig.AddRecoil(yon.x * -1.1f, yon.y * -1.4f);
        }

        void Ilerlet(float dt)
        {
            dur -= dt;
            if (dur > 0f) return;
            gecen += dt * tempo;
            if (kilit != null && hal == Hal.Savur && gecen < savurus.VurusAni) Don(kilit, dt);
            if (hal != Hal.Savur) return;
            if (!vurdu && gecen >= savurus.VurusAni) { vurdu = true; Vur(); }
            if (gecen >= savurus.Sure) hal = Hal.Bos;
        }

        /// <summary>Bakışı hedefe hafifçe çeker; oyuncunun fareyle verdiği yönü ezmez.</summary>
        void Don(Hedef h, float dt)
        {
            if (!h.c) return;
            var d = Vector3.ProjectOnPlane(h.c.bounds.center - Owner.transform.position, Vector3.up);
            if (d.sqrMagnitude < 0.2f) return;
            var aci = Vector3.SignedAngle(Vector3.ProjectOnPlane(Owner.transform.forward, Vector3.up), d, Vector3.up);
            Owner.transform.Rotate(0f, Mathf.Clamp(aci, -110f * dt, 110f * dt), 0f);
        }

        // ------------------------------------------------------------ hedef
        Hedef kilit;

        void Topla(Vector3 orta, float yaricap)
        {
            hedefler.Clear();
            vurulan.Clear();
            var n = Physics.OverlapSphereNonAlloc(orta, yaricap, cevre, ~0, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++)
            {
                var c = cevre[i];
                if (c.transform.IsChildOf(Owner.transform)) continue;
                var can = c.GetComponentInParent<Health>();
                var rb = c.attachedRigidbody;
                if (!can && (!rb || rb.isKinematic)) continue;
                Object anahtar = can ? can : rb;
                var yer = c is MeshCollider { convex: false } ? c.bounds.ClosestPoint(orta) : c.ClosestPoint(orta);
                if (!vurulan.Add(anahtar))
                {
                    var eski = hedefler.Find(q => (Object)(q.can ? q.can : q.cisim) == anahtar);
                    if (eski != null && (yer - orta).sqrMagnitude < (eski.yer - orta).sqrMagnitude) (eski.yer, eski.c, eski.cisim) = (yer, c, rb);
                    continue;
                }
                hedefler.Add(new Hedef { can = can, cisim = rb, c = c, yer = yer, kisi = can && !can.GetComponent<Arac>() ? can.GetComponentInChildren<KaosCharacter>() : null });
            }
        }

        Hedef HedefBul(float uzak, float yariAci)
        {
            var g = Owner.View.transform;
            Topla(g.position + g.forward * (uzak * 0.5f), uzak * 0.62f);
            Hedef en = null;
            var puan = float.MaxValue;
            foreach (var h in hedefler)
            {
                if (!h.can || h.can.IsDead || h.can.GetComponent<Arac>()) continue;
                var d = h.c.bounds.center - g.position;
                var a = Vector3.Angle(Vector3.ProjectOnPlane(g.forward, Vector3.up), Vector3.ProjectOnPlane(d, Vector3.up));
                if (a > yariAci || d.magnitude > uzak || Arada(g.position, h)) continue;
                var p = d.magnitude + a * 0.09f;
                if (p < puan) (puan, en) = (p, h);
            }
            return en;
        }

        /// <summary>Duvarın arkasındaki kesilmesin.</summary>
        bool Arada(Vector3 goz, Hedef h)
        {
            var d = h.c.bounds.center - goz;
            return d.magnitude > 0.6f && Owner.RaycastPastSelf(goz, d.normalized, out var on, d.magnitude - 0.2f) && on.collider != h.c && !on.rigidbody && !on.collider.GetComponentInParent<Health>();
        }

        // ------------------------------------------------------------ vuruş
        void Vur()
        {
            var g = Owner.View.transform;
            var no = System.Array.IndexOf(Savurus.Kombo, savurus);
            var son = no == Iaido - 1;
            var genis = son ? 100f : no == 4 || no == Karsilik ? 34f : 62f;
            Topla(g.position + g.forward * (menzil * 0.45f), menzil + 0.4f);
            var canli = false;
            var degdi = false;
            var kopar = 0;
            for (var i = 0; i < hedefler.Count; i++)
            {
                var h = hedefler[i];
                var d = h.yer - g.position;
                if (d.magnitude > menzil || d.magnitude > 0.8f && Vector3.Angle(g.forward, d) > genis || Arada(g.position, h)) continue;
                degdi = true;
                if (Isabet(h, KesmeNormali(), (son ? 1.7f : 1f) * (karsilik ? 2.4f : 1f), son || karsilik, ref kopar)) canli = true;
            }
            karsilik = false;
            if (degdi) Carpti(canli, son, kopar);
            else if (Owner.RaycastPastSelf(g.position, g.forward, out var y, 1.9f) && !y.rigidbody) Kivilcim(y.point, y.normal, 0.5f);
        }

        /// <summary>Kılıcın süpürdüğü düzlemin dünyadaki normali.</summary>
        Vector3 KesmeNormali() => Owner.View.transform.rotation * Vector3.Cross(savurus.basUc, savurus.sonUc).normalized;

        bool Isabet(Hedef h, Vector3 normal, float guc, bool agir, ref int kopar)
        {
            var g = Owner.View.transform;
            var yon = (Vector3.ProjectOnPlane(h.yer - Owner.transform.position, Vector3.up).normalized + Vector3.up * 0.25f).normalized;
            var arac = h.can ? h.can.GetComponent<Arac>() : null;
            if (arac)
            {
                if (arac.TryGetComponent<AracHasar>(out var ah)) ah.Vur(arac.transform.InverseTransformPoint(h.yer), arac.transform.InverseTransformDirection(g.forward), 0.3f * guc);
                h.can.TakeDamage(hasar * guc, Owner.gameObject);
                Kivilcim(h.yer, -g.forward, 0.8f);
                return false;
            }
            if (!h.can)
            {
                h.cisim.AddForceAtPosition(yon * (4.5f * guc), h.yer, ForceMode.VelocityChange);
                if (h.c.GetComponentInParent<KopanParca>()) { Kan.Sicra(h.yer, yon, 10, 3f); return true; }
                return false;
            }

            var bakis = new Ray(g.position, g.forward);
            var uzuv = Uzuv.Kafa;
            var kafa = 9f;
            var insan = h.kisi && Kesme.Kesilir(h.kisi) && Kesme.Sec(h.kisi, bakis, agir, out uzuv, out kafa);
            var oluydu = h.can.IsDead;
            Kan.Sicra(h.yer, (yon + g.right * (Vector3.Dot(savurus.sonUc - savurus.basUc, Vector3.right) * 0.4f)).normalized, agir ? 30 : 18, 5f);
            ekranKan = Mathf.Min(1f, ekranKan + (agir ? 0.5f : 0.22f));
            if (!oluydu)
            {
                var m = hasar * guc * (1f + Mathf.Min(12, Kombo) * 0.05f) * (Owner.Motor.IsGrounded ? 1f : 1.35f);
                if (insan && uzuv == Uzuv.Kafa && kafa < 0.20f) m *= 2.7f;
                h.can.TakeDamage(m, Owner.gameObject);
                kombo = Kombo + 1;
                komboBiter = Time.time + KomboSuresi;
                Owner.Weapons.ReportHit(h.can.IsDead);
            }
            if (!h.can.IsDead) return true;
            var savrul = yon * (agir ? 5.5f : 3.4f) + Vector3.up * (uzuv == Uzuv.Kafa ? 3.6f : 1.6f) + g.right * (Vector3.Dot(savurus.sonUc - savurus.basUc, Vector3.right) * 1.6f);
            if (insan && Kesme.Kes(h.kisi, uzuv, normal, savrul)) { kopar += uzuv is Uzuv.Kafa or Uzuv.Bel ? 2 : 1; Cal("kopma", 0.95f, 0.06f, vurus); }
            if (h.kisi && h.kisi.TryGetComponent<Yigilma>(out var y) && y.Acik) Yigilma.Baslat(h.kisi, default, h.yer, yon * (agir ? 5f : 3f));
            return true;
        }

        void Carpti(bool canli, bool agir, int kopar)
        {
            var sert = agir || kopar > 0;
            dur = canli ? (sert ? 0.10f : 0.055f) : 0.04f;
            Cal(canli ? "et" : "metal", 0.95f, 0.06f, vurus);
            Owner.CameraRig.Shake(sert ? 0.75f : 0.42f);
            Owner.CameraRig.AddRecoil(0.5f, Random.Range(-0.6f, 0.6f));
            kickPosition.Push(new Vector3(0f, 0.12f, -0.6f));
            sonVurus = Time.time;
            if (kopar >= 2) AgirCekim.Yap(0.16f, 0.42f);
            else if (kopar == 1) AgirCekim.Yap(0.3f, 0.20f);
        }

        void Kivilcim(Vector3 yer, Vector3 normal, float guc)
        {
            Owner.Fx.Impact(yer, normal, 14);
            Cal("metal", 0.7f, 0.08f, vurus);
            dur = 0.05f;
            Owner.CameraRig.Shake(0.35f * guc + 0.1f);
            kickPosition.Push(new Vector3(0f, 0.2f, -1.1f) * guc);
        }

        // ------------------------------------------------------------ iaido
        void IaidoYap()
        {
            var g = Owner.View.transform;
            var m = Owner.Motor;
            var yon = m.IsGrounded ? Vector3.ProjectOnPlane(g.forward, Vector3.up).normalized : g.forward;
            var boy = Mathf.Lerp(5.5f, 10f, Mathf.InverseLerp(0.45f, 1f, gerilim));
            var p = Owner.transform.position + Vector3.up * 0.9f;
            if (Physics.SphereCast(p, 0.35f, yon, out var d, boy, ~0, QueryTriggerInteraction.Ignore) && !d.rigidbody && !d.collider.GetComponentInParent<Health>()) boy = Mathf.Max(0.5f, d.distance - 0.3f);
            // yolun üstündekiler: kılıç geçtikten bir an sonra hep birlikte ayrılırlar
            bekleyen.Clear();
            Topla(p + yon * (boy * 0.5f), boy * 0.5f + 1.8f);
            foreach (var h in hedefler)
            {
                var k = h.c.bounds.center - p;
                var ileri = Vector3.Dot(k, yon);
                if (ileri < -0.6f || ileri > boy + 1.9f || (k - yon * ileri).magnitude > 1.9f || Arada(g.position, h)) continue;
                bekleyen.Add(h);
            }
            foreach (var h in bekleyen) foreach (var c in (h.can ? h.can.gameObject : h.cisim.gameObject).GetComponentsInChildren<Collider>()) Physics.IgnoreCollision(c, Owner.GetComponent<CharacterController>(), true);
            hal = Hal.Atilis;
            savurus = Savurus.Al(false, Iaido);
            gecen = savurus.VurusAni * 0.45f;
            vurdu = true;
            var sure = 0.17f;
            bekleyenSaat = Time.time + sure + 0.13f;
            Atilma(yon * (boy / sure), sure, true);
            dokunulmaz = Time.time + sure + 0.12f;
            Cal("agir", 1f, 0.03f, savurma);
            Silahlar.SavurusBildir(false, Iaido, 1f);
            Owner.CameraRig.Shake(0.4f);
        }

        void BekleyenKesik()
        {
            if (hal == Hal.Atilis && gecen >= savurus.Sure) hal = Hal.Bos;
            if (bekleyen.Count == 0 || Time.time < bekleyenSaat) return;
            var kopar = 0;
            var canli = false;
            var n = Vector3.Cross(Owner.View.transform.right, Vector3.up) * 0.25f + Vector3.up;
            foreach (var h in bekleyen)
            {
                if (!h.c || !h.can && !h.cisim) continue;
                foreach (var c in (h.can ? h.can.gameObject : h.cisim.gameObject).GetComponentsInChildren<Collider>()) Physics.IgnoreCollision(c, Owner.GetComponent<CharacterController>(), false);
                h.yer = h.c.bounds.center;
                canli |= Isabet(h, n, 3.2f, true, ref kopar);
            }
            bekleyen.Clear();
            Carpti(canli, true, kopar);
        }

        // ------------------------------------------------------------ savuşturma
        float dokunulmaz = -9f;

        float Savustur(float miktar, GameObject kaynak)
        {
            if (Time.time < dokunulmaz) return 0f;
            if (hal != Hal.Savun || !kaynak) return miktar;
            var d = kaynak.transform.position + Vector3.up - Owner.View.transform.position;
            if (Vector3.Angle(Vector3.ProjectOnPlane(Owner.View.transform.forward, Vector3.up), Vector3.ProjectOnPlane(d, Vector3.up)) > 70f) return miktar;
            var tam = Time.time - savunBas < TamSavunma;
            var yer = transform.TransformPoint(0f, 0f, 0.45f);
            Owner.Fx.Impact(yer, d.normalized, tam ? 26 : 10);
            Cal(tam ? "savustur" : "blok", tam ? 1f : 0.7f, 0.04f, vurus);
            Owner.CameraRig.Shake(tam ? 0.5f : 0.25f);
            kickPosition.Push(new Vector3(0f, 0.25f, -1.2f));
            if (!tam) return miktar * 0.2f;
            AgirCekim.Yap(0.25f, 0.28f);
            karsilikBiter = Time.time + 0.9f;
            savunBas = Time.time;   // art arda mermi gelirse her biri yeniden savuşturulabilsin
            kombo = Kombo + 1;
            komboBiter = Time.time + KomboSuresi;
            if (d.magnitude > 4f && kaynak.GetComponentInParent<Health>() is { IsDead: false } k && k != Owner.Health && !k.GetComponent<Arac>())
            {
                Owner.Fx.Tracer(yer, kaynak.transform.position + Vector3.up * 1.2f);
                k.TakeDamage(45f, Owner.gameObject);
                Owner.Weapons.ReportHit(k.IsDead);
            }
            return 0f;
        }

        // ------------------------------------------------------------ duruş
        void PozVer(float dt)
        {
            var d = Savurus.Durus(false, savurus, gecen);
            var hedef = hal switch
            {
                Hal.Savun => 1f,
                Hal.Gerilim => Mathf.SmoothStep(0f, 1f, Mathf.Min(1f, gerilim * 2.2f)),
                Hal.Sapla => 1f,
                _ => 0f,
            };
            if (hedef > 0f)
                (pozYer, pozYon) = hal switch
                {
                    Hal.Savun => (new Vector3(0.13f, -0.13f, 0.46f), Savurus.Bak(new Vector3(-0.86f, 0.44f, 0.20f), new Vector3(0.05f, 0.25f, 1f))),
                    Hal.Gerilim => (new Vector3(-0.20f, -0.27f, 0.36f) + Random.insideUnitSphere * (0.0022f * gerilim), Savurus.Bak(new Vector3(-0.84f, -0.12f, 0.30f), new Vector3(0.1f, 0.9f, 0.3f))),
                    _ => (new Vector3(0.03f, -0.06f, 0.48f), Savurus.Bak(new Vector3(0f, -0.94f, 0.34f), Vector3.forward)),
                };
            poz = PlayerView.Damp(poz, hedef, hedef > poz ? 30f : 22f, dt);
            Kos(ref d, dt);
            d = (Vector3.Lerp(d.yer, pozYer, poz), Quaternion.Slerp(d.yon, pozYon, poz));
            PoseInHand(d.yer, d.yon.eulerAngles, 1f, dt);
            SolEliAyir();
            Savurus.GovdeyeUygula(Owner.Character.Held, false, savurus, gecen);
            var hizli = hal == Hal.Atilis || hal == Hal.Sapla;
            var savur = savurus != null && gecen > savurus.VurusAni * 0.5f && gecen < savurus.VurusAni * 1.75f && hal is Hal.Savur or Hal.Atilis;
            iz.Guc = savur ? 0.8f + 0.5f * Mathf.InverseLerp(1f, 1.75f, tempo) + (hizli ? 0.8f : 0f) : hal == Hal.Sapla ? 1f : 0f;
            iz.Renk = Color.Lerp(new Color(0.72f, 0.88f, 1f), new Color(1f, 0.42f, 0.16f), Mathf.InverseLerp(4f, 14f, Kombo));
            ekranKan = Mathf.Max(0f, ekranKan - dt * 0.45f);
        }

        void Kos(ref (Vector3 yer, Quaternion yon) d, float dt)
        {
            var m = Owner.Motor;
            var mesgul = hal != Hal.Bos;
            var hedef = mesgul || !m.IsGrounded || m.IsSliding ? 0f : Mathf.InverseLerp(5f, 7.5f, m.Speed);
            kos = PlayerView.Damp(kos, hedef, mesgul ? 28f : 8f, dt);
            var k = Savurus.KosuDurusu(m.StridePhase);
            d = (Vector3.Lerp(d.yer, k.yer, kos), Quaternion.Slerp(d.yon, k.yon, kos));
        }

        void SolEliAyir()
        {
            if (solEl == null) solEl = transform.Find("Kabza_SolEl");
            if (solEl == null || solEl.childCount == 0) return;
            solEl.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
            if (kos < 0.002f) return;
            var kam = Owner.View.transform;
            var k = Savurus.KosuSolEl(Owner.Motor.StridePhase);
            var yon = Quaternion.Slerp(solEl.rotation, kam.rotation * k.yon, kos);
            var tutus = Vector3.Lerp(solEl.GetChild(0).position, kam.TransformPoint(k.yer), kos);
            solEl.SetPositionAndRotation(tutus - yon * solEl.GetChild(0).localPosition, yon);
        }

        // ------------------------------------------------------------ ekran
        static readonly string[] Unvan = { "", "KESKİN", "ACIMASIZ", "USTA İŞİ", "KAOS!" };
        GUIStyle sayi, yazi, ipucu;
        Texture2D kanDoku;

        void OnGUI()
        {
            if (Event.current.type != EventType.Repaint || !Owner || Owner.MenuOpen || Owner.Health.IsDead) return;
            var olcek = Screen.height / 720f;
            GUI.matrix = Matrix4x4.Scale(new Vector3(olcek, olcek, 1f));
            var en = Screen.width / olcek;
            if (ekranKan > 0.02f && Kan.Acik)
            {
                if (!kanDoku) kanDoku = Resources.Load<Texture2D>("KaosKatana/KanDokusu");
                if (kanDoku)
                {
                    // kenarlara sıçrar; harita, can ve silah kutusu açık kalır
                    GUI.color = new Color(1f, 1f, 1f, Mathf.Clamp01(ekranKan * 1.5f) * 0.92f);
                    GUI.DrawTextureWithTexCoords(new Rect(-150f, 250f, 330f, 330f), kanDoku, new Rect(0f, 0.5f, 0.25f, 0.5f));
                    GUI.DrawTextureWithTexCoords(new Rect(120f, -170f, 300f, 300f), kanDoku, new Rect(0.75f, 0.5f, 0.25f, 0.5f));
                    if (ekranKan > 0.4f) GUI.DrawTextureWithTexCoords(new Rect(en - 170f, 440f, 300f, 300f), kanDoku, new Rect(0.25f, 0.5f, 0.25f, 0.5f));
                    GUI.color = Color.white;
                }
            }
            var k = Kombo;
            if (k >= 2)
            {
                sayi ??= new GUIStyle(Arayuz.Baslik) { fontSize = 64, alignment = TextAnchor.MiddleRight };
                yazi ??= new GUIStyle(Arayuz.Kucuk) { fontSize = 17, alignment = TextAnchor.MiddleRight, wordWrap = false };
                var vur = Mathf.Clamp01(1f - (Time.time - sonVurus) / 0.16f);
                sayi.fontSize = (int)(64f + 22f * vur);
                var r = Color.Lerp(Color.white, Arayuz.Vurgu, Mathf.InverseLerp(3f, 12f, k));
                Arayuz.Golgeli(new Rect(en - 330f, 300f, 280f, 84f), "x" + k, sayi, r);
                Arayuz.Golgeli(new Rect(en - 330f, 374f, 280f, 24f), Unvan[Mathf.Min(4, k / 3)], yazi, r);
                var kalan = Mathf.Clamp01((komboBiter - Time.time) / KomboSuresi);
                Arayuz.Doldur(new Rect(en - 190f, 402f, 140f, 4f), new Color(0f, 0f, 0f, 0.45f), 2f);
                Arayuz.Doldur(new Rect(en - 50f - 140f * kalan, 402f, 140f * kalan, 4f), r, 2f);
            }
            if (Time.time < ipucuBiter)
            {
                ipucu ??= new GUIStyle(Arayuz.Kucuk) { fontSize = 15, alignment = TextAnchor.MiddleCenter, wordWrap = false };
                var a = Mathf.Clamp01(ipucuBiter - Time.time);
                Arayuz.Doldur(new Rect(en * 0.5f - 300f, 590f, 600f, 30f), new Color(0.04f, 0.05f, 0.07f, 0.6f * a), 6f);
                Arayuz.Golgeli(new Rect(en * 0.5f - 300f, 590f, 600f, 30f), "Sol tık kombo  ·  basılı tut iaido  ·  sağ tık savuştur  ·  F atıl  ·  duvarda W koş, Space sek", ipucu, new Color(1f, 1f, 1f, a));
            }
            if (hal == Hal.Gerilim)
            {
                Arayuz.Doldur(new Rect(en * 0.5f - 40f, 392f, 80f, 4f), new Color(0f, 0f, 0f, 0.5f), 2f);
                Arayuz.Doldur(new Rect(en * 0.5f - 40f, 392f, 80f * gerilim, 4f), gerilim >= 1f ? Arayuz.Vurgu : Color.white, 2f);
            }
            GUI.matrix = Matrix4x4.identity;
        }
    }
}
