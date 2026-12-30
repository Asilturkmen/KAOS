using System.Collections.Generic;
using Kaos.Araclar;
using Kaos.Kampus;
using UnityEngine;

namespace Kaos.Yasam
{
    /// <summary>Kampüste dolaşan tek kişi. Yürür, durur, oturur, sohbet eder; araba ve silahtan kaçar, çarpılınca savrulur.</summary>
    public class Yaya : MonoBehaviour, IKillerName
    {
        public enum Hal { Kapali, Yuru, Dur, Otur, Kac, Dus }

        string IKillerName.KillerName => "Bir öğrenci";

        public Hal Durum { get; private set; }
        public Yaya Es;   // sohbet ettiği kişi
        KaosCharacter govde;
        CapsuleCollider kapsul;
        Rigidbody cisim;
        Health can;
        readonly List<Vector3> yol = new();
        Vector3 hiz, kacis, darbe;
        float biter, yan, yurume, tarama, kot, kotSaati, dusus;
        int sira, no;
        Yayalar u;

        public void Kur(Yayalar yayalar, KaosCharacter yedek, int numara)
        {
            u = yayalar;
            no = numara;
            cisim = gameObject.AddComponent<Rigidbody>();
            (cisim.isKinematic, cisim.mass, cisim.interpolation) = (true, 70f, RigidbodyInterpolation.None);
            kapsul = gameObject.AddComponent<CapsuleCollider>();
            (kapsul.center, kapsul.radius, kapsul.height) = (new Vector3(0f, 0.9f, 0f), 0.28f, 1.78f);
            can = gameObject.AddComponent<Health>();
            can.Died += Dustu;
            can.Damaged += (m, k) =>
            {
                darbe = k ? Vector3.ProjectOnPlane(transform.position - k.transform.position, Vector3.up).normalized * Mathf.Min(5f, 1.2f + m * 0.03f) : Vector3.zero;
                if (!can.IsDead) Kork(k ? k.transform.position : transform.position + transform.forward);
            };
            govde = Insanlar.Insanlar.Yarat(yedek, transform, numara);
            govde.SelfDriven = false;
            yurume = Random.Range(1.25f, 1.75f);
            yan = Random.Range(-0.55f, 0.55f);
            gameObject.SetActive(false);
        }

        public void Kapat() { Durum = Hal.Kapali; if (Es) { var e = Es; Es = null; e.Es = null; } gameObject.SetActive(false); }

        void Ac(Vector3 yer, float yon)
        {
            cisim.isKinematic = true;
            transform.SetPositionAndRotation(yer, Quaternion.Euler(0f, yon, 0f));
            can.ResetHealth();
            if (govde.TryGetComponent<Silahlar.Yigilma>(out var yigilma)) yigilma.Kaldir();
            if (govde.TryGetComponent<Silahlar.Kesme>(out var kesme)) kesme.Butunle();
            kapsul.enabled = true;
            govde.transform.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
            gameObject.SetActive(true);
            govde.enabled = true;
            govde.Act(null);
            hiz = Vector3.zero;
            kot = yer.y;
        }

        public void Gez(Vector3 yer) { Ac(yer, Random.value * 360f); Durum = Hal.Yuru; YeniYol(); }

        public void Otur(Vector3 yer, float yon)
        {
            Ac(yer, yon);
            Durum = Hal.Otur;
            govde.Act(no % 3 == 0 ? u.OturmaKonusma : u.Oturma);
            biter = Time.time + Random.Range(60f, 200f);
        }

        public void Sohbet(Vector3 yer, Yaya es, bool ilk)
        {
            var d = es.transform.position - yer;
            Ac(yer, ilk ? 0f : Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg);
            Es = es;
            Durum = Hal.Dur;
            govde.Act(no % 2 == 0 ? u.Konusma : u.KolBagli);
            biter = Time.time + Random.Range(35f, 110f);
        }

        void YeniYol()
        {
            if (!YayaYolu.Nokta(transform.position, 35f, 120f, out var hedef)) { biter = Time.time + 3f; Durum = Hal.Dur; return; }
            YayaYolu.Bul(transform.position, hedef, yol);
            sira = 1;
            if (yol.Count < 3) { biter = Time.time + Random.Range(2f, 6f); Durum = Hal.Dur; govde.Act(no % 2 == 0 ? u.KolBagli : null); }
        }

        /// <summary>Tehlikeden kaçar. nereden: silahın ya da aracın yeri.</summary>
        public void Kork(Vector3 nereden)
        {
            if (Durum is Hal.Kapali or Hal.Dus) return;
            var d = transform.position - nereden;
            d.y = 0f;
            kacis = d.sqrMagnitude > 0.01f ? d.normalized : transform.right;
            Durum = Hal.Kac;
            govde.Act(null);
            biter = Time.time + Random.Range(4f, 8f);
        }

        void Dustu()
        {
            Durum = Hal.Dus;
            dusus = Time.time;
            govde.Act(null);
            kapsul.enabled = false;
            Silahlar.Yigilma.Baslat(govde, hiz + Vector3.up * 0.3f, transform.position + Vector3.up * 1.2f, darbe);
        }

        void OnCollisionEnter(Collision c)
        {
            if (Durum is Hal.Dus or Hal.Kapali || !c.rigidbody) return;
            var a = c.rigidbody.GetComponentInParent<Arac>();
            if (!a) return;
            var v = c.rigidbody.linearVelocity;
            if (v.magnitude < 3.5f) { Kork(a.transform.position); return; }
            hiz = v * 0.75f + Vector3.up * Mathf.Min(6f, v.magnitude * 0.3f);   // gövde arabanın hızıyla savrulur
            can.TakeDamage(200f, a == Arac.Surulen && KaosPlayer.Local ? KaosPlayer.Local.gameObject : a.gameObject);
        }

        /// <summary>Yayalar her kare çağırır. uzak: göze olan uzaklık, gorunur: kamera bu yöne bakıyor mu.</summary>
        public void Isle(float dt, float uzak, bool gorunur)
        {
            if (Durum == Hal.Dus)
            {
                if (Time.time > dusus + 14f && (!gorunur || uzak > 45f)) Kapat();
                return;
            }
            var hedefHiz = Vector3.zero;
            switch (Durum)
            {
                case Hal.Yuru:
                    if (sira >= yol.Count)
                    {
                        if (Random.value < 0.35f) { Durum = Hal.Dur; biter = Time.time + Random.Range(3f, 12f); if (no % 2 == 0) govde.Act(u.KolBagli); }
                        else YeniYol();
                        break;
                    }
                    var s = (yol[sira] - yol[sira - 1]).normalized;
                    var h = yol[sira] + new Vector3(s.z, 0f, -s.x) * yan - transform.position;
                    h.y = 0f;
                    if (h.sqrMagnitude < 1.4f) { sira++; break; }
                    hedefHiz = h.normalized * yurume;
                    break;
                case Hal.Dur:
                    if (Time.time > biter) { govde.Act(null); if (Es) { var e = Es; Es = null; e.Es = null; e.biter = Time.time + 0.4f; } Durum = Hal.Yuru; YeniYol(); }
                    break;
                case Hal.Otur:
                    if (Time.time > biter && !gorunur) Kapat();
                    return;
                case Hal.Kac:
                    hedefHiz = kacis * 5.6f;
                    if (Physics.Raycast(transform.position + Vector3.up, hiz.sqrMagnitude > 1f ? hiz : kacis, out var d, 1.8f, ~0, QueryTriggerInteraction.Ignore) && d.collider != kapsul) kacis = Quaternion.Euler(0f, no % 2 == 0 ? 55f : -55f, 0f) * Vector3.ProjectOnPlane(kacis, d.normal).normalized;
                    if (Time.time > biter) { Durum = Hal.Yuru; YeniYol(); }
                    break;
            }
            if (Time.time > tarama && uzak < 60f) { tarama = Time.time + 0.25f; Bak(ref hedefHiz); }
            hiz = Vector3.MoveTowards(hiz, hedefHiz, (Durum == Hal.Kac ? 14f : 4.5f) * dt);
            var yeni = transform.position + hiz * dt;
            if (Time.time > kotSaati)
            {
                kotSaati = Time.time + (uzak < 30f ? 0.08f : 0.35f);
                kot = Physics.Raycast(new Vector3(yeni.x, yeni.y + 1f, yeni.z), Vector3.down, out var z, 2.6f, ~0, QueryTriggerInteraction.Ignore) && z.collider != kapsul && !z.rigidbody ? z.point.y : KampusKotu.Yukseklik(yeni);
            }
            yeni.y = Mathf.MoveTowards(yeni.y, kot, (0.6f + hiz.magnitude) * dt * 1.5f);
            var yon = transform.rotation;
            if (hiz.sqrMagnitude > 0.05f) yon = Quaternion.RotateTowards(yon, Quaternion.LookRotation(new Vector3(hiz.x, 0f, hiz.z)), 300f * dt);
            transform.SetPositionAndRotation(yeni, yon);
        }

        // Önündeki oyuncu için yavaşlar, üstüne gelen araçtan yana kaçar.
        void Bak(ref Vector3 hedefHiz)
        {
            var p = KaosPlayer.Local;
            if (p)
            {
                var f = p.transform.position - transform.position;
                if (f.sqrMagnitude < 2.2f && Vector3.Dot(f, transform.forward) > 0f && Durum == Hal.Yuru) yan = Mathf.Clamp(yan + (Vector3.Dot(f, transform.right) > 0f ? -0.8f : 0.8f), -1.3f, 1.3f);
            }
            foreach (var a in u.Hizli)
            {
                if (!a) continue;
                var f = transform.position - a.transform.position;
                var v = a.Fizik.Govde.linearVelocity;
                var t = Vector3.Dot(f, v) / Mathf.Max(1f, v.sqrMagnitude);
                if (t is < 0f or > 1.6f || (f - v * t).sqrMagnitude > 6.5f) continue;
                var yana = Vector3.Cross(Vector3.up, v).normalized;
                Kork(transform.position - yana * (Vector3.Dot(f, yana) >= 0f ? 1f : -1f));
                biter = Time.time + 1.6f;
                return;
            }
        }

        float birikme;

        /// <param name="aralik">Kaç karede bir canlandırılacağı: uzaktaki kişide 2-3, göze çarpmaz.</param>
        public void Poz(bool ciz, int aralik)
        {
            if (govde.gameObject.activeSelf != ciz) govde.gameObject.SetActive(ciz);
            if (!ciz) { birikme = 0f; return; }
            birikme += Time.deltaTime;
            if ((Time.frameCount + no) % aralik != 0) return;
            if (Durum == Hal.Dus) return;   // gövde fizikte
            govde.Pose(new CharacterPose { Velocity = hiz, Grounded = true }, birikme);
            birikme = 0f;
        }
    }
}
