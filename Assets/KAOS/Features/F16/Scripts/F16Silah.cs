using System;
using Kaos.Araclar;
using UnityEngine;
using UnityEngine.InputSystem;
using Random = UnityEngine.Random;

namespace Kaos.F16
{
    /// <summary>
    /// Uçağın silahları: sol fare 20 mm top, sağ fare güdümlü füze, F bomba. Askıdaki füze ve bombalar bir süre sonra yenilenir.
    /// Hasarı yalnızca atanın bilgisayarı verir; ötekiler F16Dunya üzerinden görüntüyü oynatır.
    /// </summary>
    [RequireComponent(typeof(F16Ucus)), DefaultExecutionOrder(80)]
    public class F16Silah : MonoBehaviour
    {
        [Serializable]
        public class Aski
        {
            public GameObject gorsel;
            public bool bomba;
            [NonSerialized] public float dolar;
        }

        const float AtisArasi = 1f / 28f, Menzil = 1600f, TopHasari = 40f, KilitMenzili = 1500f, KilitAcisi = 14f;
        const float FuzeDolma = 7f, BombaDolma = 5f, TopDolma = 5f;
        public const int EnCokMermi = 510;

        [SerializeField] Aski[] askilar;
        [SerializeField] F16Muhimmat fuze, bomba;
        [SerializeField] Transform namlu;
        [SerializeField] Light namluIsigi;
        [SerializeField] AudioSource topSesi, tekSes;
        [SerializeField] AudioClip fuzeSesi, kilitSesi;

        readonly RaycastHit[] vurus = new RaycastHit[16];
        F16Ucus ucus;
        F16Kamera kamera;
        Rigidbody rb;
        Health[] adaylar = Array.Empty<Health>();
        float sonrakiAtis, adaySaati, hedefSaati, bipSaati, paketSaati, topDolar;
        int atis;

        public int Mermi { get; private set; } = EnCokMermi;
        public bool Doluyor => Mermi == 0;
        public bool HedefVar { get; private set; }
        public Vector3 HedefYeri => hedef != null ? hedef.transform.position + Vector3.up : parkYeri;
        Health hedef;
        Vector3 parkYeri;

        void Start()
        {
            ucus = GetComponent<F16Ucus>();
            kamera = GetComponent<F16Kamera>();
            rb = GetComponent<Rigidbody>();
            namluIsigi.enabled = false;
        }

        public int Hazir(bool bombaMi)
        {
            var n = 0;
            foreach (var a in askilar) if (a.bomba == bombaMi && a.gorsel.activeSelf) n++;
            return n;
        }

        void LateUpdate()
        {
            foreach (var a in askilar) if (!a.gorsel.activeSelf && Time.time > a.dolar) a.gorsel.SetActive(true);
            if (Mermi == 0 && Time.time > topDolar) Mermi = EnCokMermi;
            var p = KaosPlayer.Local;
            var m = Mouse.current;
            var k = Keyboard.current;
            var hazir = Arac.Surulen == ucus.Arac && ucus.Arac.MotorAcik && p != null && !p.MenuOpen && m != null && k != null && Cursor.lockState == CursorLockMode.Locked;
            var ates = hazir && m.leftButton.isPressed && Mermi > 0;
            namluIsigi.enabled = ates && Time.frameCount % 2 == 0;
            if (ates != topSesi.isPlaying) { if (ates) topSesi.Play(); else topSesi.Stop(); }
            if (!hazir) { HedefVar = false; return; }
            HedefAra();
            if (ates) TopAt(p);
            if (m.rightButton.wasPressedThisFrame) At(false, p);
            if (k.fKey.wasPressedThisFrame) At(true, p);
        }

        /// <summary>Namlunun baktığı yön. Fare burna yakınsa top oraya doğru biraz döner, vurmak kolaylaşır.</summary>
        public Vector3 NisanYonu => Vector3.RotateTowards(transform.forward, ucus.Nisan, 2.5f * Mathf.Deg2Rad, 0f);

        /// <summary>Mermi, namlu yanda olsa da nişanın gösterdiği yere gider. Hedef nişana çok yakınsa ona yönelir.</summary>
        Vector3 AtisYonu
        {
            get
            {
                var nisan = NisanYonu;
                var hedefe = HedefYeri - transform.position;
                var kilitli = HedefVar && Vector3.Angle(nisan, hedefe) < 2.5f;
                return ((kilitli ? HedefYeri - Vector3.up * 0.3f : transform.position + nisan * 600f) - namlu.position).normalized;
            }
        }

        void TopAt(KaosPlayer p)
        {
            if (Time.time < sonrakiAtis) return;
            if (sonrakiAtis < Time.time - 0.1f) sonrakiAtis = Time.time;
            for (var n = 0; n < 4 && sonrakiAtis <= Time.time && Mermi > 0; n++)
            {
                sonrakiAtis += AtisArasi;
                if (--Mermi == 0) topDolar = Time.time + TopDolma;
                var yon = Quaternion.Euler(Random.Range(-0.18f, 0.18f), Random.Range(-0.18f, 0.18f), 0f) * AtisYonu;
                var son = namlu.position + yon * Menzil;
                if (EnYakin(namlu.position, yon, out var h))
                {
                    son = h.point;
                    p.Fx.Impact(h.point, h.normal, 5);
                    Vur(h, p);
                }
                if (++atis % 2 == 0) F16Dunya.Izler.At(namlu.position + yon * 6f, son);
                kamera.Sars(0.035f);
            }
            if (Time.time > paketSaati)
            {
                paketSaati = Time.time + 0.2f;
                F16Dunya.Bildir(F16Dunya.Tur.Top, namlu.position, NisanYonu, Vector3.zero);
            }
        }

        bool EnYakin(Vector3 bas, Vector3 yon, out RaycastHit en)
        {
            en = default;
            var bulundu = false;
            var n = Physics.SphereCastNonAlloc(bas, 0.25f, yon, vurus, Menzil, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++)
            {
                if (vurus[i].distance <= 0f || vurus[i].rigidbody == rb || bulundu && vurus[i].distance >= en.distance) continue;
                en = vurus[i];
                bulundu = true;
            }
            return bulundu;
        }

        void Vur(RaycastHit h, KaosPlayer p)
        {
            var can = h.collider.GetComponentInParent<Health>();
            if (can == null)
            {
                // Uzakta duran park etmiş araçlar yalnızca çizimdir: vurulunca gerçeğe dönsün
                if (atis % 3 != 0) return;
                can = AracDunya.Instance.ParktakiniYap(h.point, 2.4f)?.Can;
            }
            if (can == null || can.IsDead || can == p.Health) return;
            can.TakeDamage(TopHasari, p.gameObject);
            p.Weapons.ReportHit(can.IsDead);
        }

        void HedefAra()
        {
            if (Time.time > adaySaati) { adaySaati = Time.time + 1.2f; adaylar = FindObjectsByType<Health>(FindObjectsSortMode.None); }
            if (Time.time > hedefSaati)
            {
                hedefSaati = Time.time + 0.1f;
                var eski = HedefVar ? HedefYeri : Vector3.zero;
                var vardi = HedefVar;
                hedef = null;
                var bas = transform.position;
                var yon = ucus.Nisan;
                var enIyi = Mathf.Cos(KilitAcisi * Mathf.Deg2Rad);
                foreach (var c in adaylar)
                {
                    if (c == null || c.IsDead || c == ucus.Arac.Can || c == KaosPlayer.Local.Health || !c.gameObject.activeInHierarchy) continue;
                    var fark = c.transform.position - bas;
                    var u = fark.magnitude;
                    if (u > KilitMenzili || u < 15f) continue;
                    var puan = Vector3.Dot(yon, fark / u);
                    if (puan < Mathf.Cos(KilitAcisi * Mathf.Deg2Rad)) continue;
                    if (c.TryGetComponent<Arac>(out _)) puan += 0.004f;   // yan yana duruyorlarsa araca kilitlenir
                    if (puan > enIyi && Gorunur(c.transform.position + Vector3.up)) { enIyi = puan; hedef = c; }
                }
                HedefVar = hedef != null;
                if (AracDunya.Instance.ParkBul(bas, yon, enIyi, KilitMenzili, out var park) && Gorunur(park + Vector3.up * 0.7f)) { hedef = null; parkYeri = park + Vector3.up * 0.7f; HedefVar = true; }
                if (HedefVar && (!vardi || (HedefYeri - eski).sqrMagnitude > 400f)) bipSaati = 0f;
            }
            if (!HedefVar || Time.time < bipSaati) return;
            bipSaati = Time.time + 0.55f;
            tekSes.PlayOneShot(kilitSesi, 0.22f);
        }

        /// <summary>Uçakla hedef arasında bina ya da tepe yok.</summary>
        bool Gorunur(Vector3 yer)
        {
            var fark = yer - transform.position;
            var u = fark.magnitude;
            var n = Physics.RaycastNonAlloc(transform.position, fark / u, vurus, u - 4f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++) if (vurus[i].rigidbody != rb) return false;
            return true;
        }

        void At(bool bombaMi, KaosPlayer p)
        {
            if (!ucus.Havada && bombaMi) return;
            Aski sec = null;
            foreach (var a in askilar) if (a.bomba == bombaMi && a.gorsel.activeSelf) { sec = a; break; }
            if (sec == null) return;
            sec.gorsel.SetActive(false);
            sec.dolar = Time.time + (bombaMi ? BombaDolma : FuzeDolma);
            var t = sec.gorsel.transform;
            var hiz = rb.linearVelocity + (bombaMi ? -transform.up * 3f : transform.forward * 45f);
            var nereye = !bombaMi && HedefVar ? HedefYeri : t.position + ucus.Nisan * 900f;
            var f = Instantiate(bombaMi ? bomba : fuze, t.position, t.rotation);
            f.Firlat(p, rb, hiz, nereye, !bombaMi && HedefVar && hedef != null ? hedef.transform : null);
            if (!bombaMi) tekSes.PlayOneShot(fuzeSesi, 0.9f);
            kamera.Sars(0.25f);
            F16Dunya.Bildir(bombaMi ? F16Dunya.Tur.Bomba : F16Dunya.Tur.Fuze, t.position, hiz, nereye);
        }

        /// <summary>Bomba şimdi bırakılsa düşeceği yer (düz zemine göre).</summary>
        public Vector3 BombaYeri
        {
            get
            {
                var v = rb.linearVelocity - transform.up * 3f;
                var h = Mathf.Max(0f, ucus.Yukseklik);
                var t = (v.y + Mathf.Sqrt(v.y * v.y + 2f * F16Muhimmat.YerCekimi * h)) / F16Muhimmat.YerCekimi;
                return transform.position + new Vector3(v.x * t, -h, v.z * t);
            }
        }
    }
}
