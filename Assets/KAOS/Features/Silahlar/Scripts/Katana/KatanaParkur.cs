using Kaos.Araclar;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Silahlar
{
    /// <summary>Katana eldeyken hareket: duvarda koşma, duvardan sekme, havada ve yerde atılma, yere çakılma.</summary>
    public partial class Katana
    {
        const float DuvarUzakligi = 1.25f, KosmaSuresi = 1.7f;

        Vector3 atilmaHizi, duvarN;
        float atilmaBiter = -9f, duvarSuresi, sonSekme = -9f, sonAtil = -9f, sonDuvar = -9f;
        int atilHakki = 2, ayniDuvar;
        bool havada, duvarda;
        Collider sekilen;

        static readonly Vector3[] Yonler = { Vector3.right, Vector3.left, Vector3.forward, Vector3.back, new(0.7f, 0f, 0.7f), new(-0.7f, 0f, 0.7f), new(0.7f, 0f, -0.7f), new(-0.7f, 0f, -0.7f) };

        void Parkur(float dt)
        {
            var m = Owner.Motor;
            var k = Keyboard.current;
            if (m.IsGrounded) (duvarSuresi, ayniDuvar, sekilen) = (0f, 0, null);
            if (atilHakki < 2 && Time.time > sonAtil + 1.1f) { atilHakki++; sonAtil = Time.time; }

            if (Time.time < atilmaBiter) m.SetVelocity(new Vector3(atilmaHizi.x, havada ? atilmaHizi.y : -2f, atilmaHizi.z));
            else if (atilmaHizi != Vector3.zero)
            {
                // atılma bitince hızın bir kısmı kalır, hareket akar
                m.SetVelocity(new Vector3(atilmaHizi.x, 0f, atilmaHizi.z).normalized * Mathf.Min(7f, atilmaHizi.magnitude * 0.45f));
                atilmaHizi = Vector3.zero;
            }

            if (hal == Hal.Sapla) { SaplamaSur(); return; }
            var acik = k != null && !Owner.MenuOpen && Cursor.lockState == CursorLockMode.Locked;
            Duvar(dt, acik && k.wKey.isPressed, acik && k.spaceKey.wasPressedThisFrame);
            if (acik && k.fKey.wasPressedThisFrame && atilHakki > 0) Atil(k);
        }

        void ParkurBirak()
        {
            var m = Owner.Motor;
            m.GravityScale = 1f;
            Owner.CameraRig.ExtraTilt = Owner.CameraRig.ExtraFov = 0f;
            atilmaHizi = Vector3.zero;
            atilmaBiter = -9f;
            duvarda = false;
        }

        void Atilma(Vector3 hiz, float sure, bool havadaMi)
        {
            atilmaHizi = hiz;
            atilmaBiter = Time.time + sure;
            havada = havadaMi;
        }

        // ------------------------------------------------------------ duvar
        bool DuvarBul(out RaycastHit en)
        {
            en = default;
            var u = DuvarUzakligi;
            var p = Owner.transform.position + Vector3.up * 1.05f;
            foreach (var y in Yonler)
            {
                if (!Owner.RaycastPastSelf(p, Owner.transform.TransformDirection(y), out var h, u) || Mathf.Abs(h.normal.y) > 0.3f) continue;
                if (h.rigidbody && !h.rigidbody.isKinematic || h.collider.GetComponentInParent<Health>() && !h.collider.GetComponentInParent<Arac>()) continue;
                (u, en) = (h.distance, h);
            }
            return en.collider;
        }

        void Duvar(float dt, bool ileri, bool zipla)
        {
            var m = Owner.Motor;
            var rig = Owner.CameraRig;
            var vardi = duvarda;
            duvarda = false;
            if (!m.IsGrounded && Time.time > atilmaBiter && Time.time > sonSekme + 0.12f && DuvarBul(out var h))
            {
                var n = Vector3.ProjectOnPlane(h.normal, Vector3.up).normalized;
                if (zipla) { Sek(n, h); return; }
                var boyunca = Vector3.ProjectOnPlane(Vector3.ProjectOnPlane(m.Velocity, Vector3.up), n);
                if (ileri && duvarSuresi < KosmaSuresi && boyunca.magnitude > 3.2f && Vector3.Dot(boyunca.normalized, Owner.transform.forward) > 0.25f && Yukseklik() > 0.5f)
                {
                    duvarda = true;
                    if (!vardi) { Cal("duvar", 0.6f); rig.AddRecoil(0.3f, 0f); }
                    duvarN = n;
                    duvarSuresi += dt;
                    var yorgun = duvarSuresi / KosmaSuresi;
                    var dikey = Mathf.MoveTowards(m.Velocity.y, Mathf.Lerp(1.6f, -3.2f, yorgun), 26f * dt);
                    m.GravityScale = 0f;
                    m.SetVelocity(boyunca.normalized * Mathf.Max(boyunca.magnitude, 9.6f) - n * 1.2f + Vector3.up * dikey);
                    if (Time.time > sonDuvar + 0.23f) { sonDuvar = Time.time; Cal("duvar", 0.42f, 0.1f); rig.AddRecoil(-0.35f, 0f); }
                }
            }
            if (!duvarda) m.GravityScale = 1f;
            var yan = duvarda ? Vector3.Dot(duvarN, Owner.transform.right) : 0f;   // duvardan uzağa yatar
            rig.ExtraTilt = PlayerView.Damp(rig.ExtraTilt, yan * -13f, 10f, dt);
            rig.ExtraFov = PlayerView.Damp(rig.ExtraFov, duvarda ? 8f : Time.time < atilmaBiter ? 14f : 0f, 12f, dt);
        }

        void Sek(Vector3 n, RaycastHit h)
        {
            var m = Owner.Motor;
            ayniDuvar = h.collider == sekilen ? ayniDuvar + 1 : 0;
            sekilen = h.collider;
            sonSekme = Time.time;
            duvarSuresi = Mathf.Max(0f, duvarSuresi - 0.8f);
            var bakis = Vector3.ProjectOnPlane(Owner.View.transform.forward, Vector3.up).normalized;
            if (Vector3.Dot(bakis, n) < 0f) bakis = Vector3.ProjectOnPlane(bakis, n);   // duvara bakarken de duvardan uzağa
            var boyunca = Vector3.ProjectOnPlane(Vector3.ProjectOnPlane(m.Velocity, Vector3.up), n);
            // hep aynı duvardan tırmanılmasın: her sekmede yükseliş azalır, karşı duvara geçince yenilenir
            m.GravityScale = 1f;
            m.SetVelocity(n * 6.4f + boyunca * 0.75f + bakis * 3.6f + Vector3.up * (8.9f * Mathf.Pow(0.82f, ayniDuvar)));
            Cal("duvar", 0.95f);
            Owner.CameraRig.Shake(0.22f);
            Owner.CameraRig.AddRecoil(0.9f, Vector3.Dot(n, Owner.transform.right) * 1.4f);
            kickPosition.Push(new Vector3(Vector3.Dot(n, Owner.transform.right) * -0.5f, -0.5f, 0f));
            for (var i = 0; i < 5; i++) AracDunya.Instance?.Efekt.Toz(h.point + Random.insideUnitSphere * 0.15f, n * 1.6f + Random.insideUnitSphere, 0.35f);
            atilHakki = Mathf.Min(2, atilHakki + 1);
        }

        // ------------------------------------------------------------ atılma
        void Atil(Keyboard k)
        {
            var g = new Vector3((k.dKey.isPressed ? 1f : 0f) - (k.aKey.isPressed ? 1f : 0f), 0f, (k.wKey.isPressed ? 1f : 0f) - (k.sKey.isPressed ? 1f : 0f));
            var yon = Owner.transform.TransformDirection(g.sqrMagnitude > 0.1f ? g.normalized : Vector3.forward);
            atilHakki--;
            sonAtil = Time.time;
            var m = Owner.Motor;
            var yerde = m.IsGrounded;
            Atilma(yon * 23f + Vector3.up * (yerde ? 0f : 0.6f), 0.17f, !yerde);
            dokunulmaz = Time.time + 0.22f;
            Cal("atil", 0.8f, 0.05f, savurma);
            Owner.CameraRig.AddRecoil(0f, g.x * -1.2f);
            kickPosition.Push(new Vector3(g.x * -0.5f, -0.1f, -0.5f));
        }

        // ------------------------------------------------------------ saplama
        void SaplamaYap()
        {
            hal = Hal.Sapla;
            savurus = Savurus.Al(false, Saplama);
            gecen = 0f;
            vurdu = true;
            saplamaSaati = Time.time;
            Cal("agir", 0.9f, 0.05f, savurma);
            Silahlar.SavurusBildir(false, Saplama, 1f);
        }

        float saplamaSaati;

        void SaplamaSur()
        {
            var m = Owner.Motor;
            var on = Vector3.ProjectOnPlane(Owner.View.transform.forward, Vector3.up).normalized;
            if (!m.IsGrounded && Time.time < saplamaSaati + 2.5f)
            {
                // bir an havada asılır, sonra taş gibi iner
                var t = Time.time - saplamaSaati;
                m.SetVelocity(t < 0.10f ? on * 2f + Vector3.up * 1.5f : on * 5f + Vector3.down * 34f);
                Owner.CameraRig.ExtraFov = PlayerView.Damp(Owner.CameraRig.ExtraFov, 16f, 9f, Time.deltaTime);
                return;
            }
            hal = Hal.Bos;
            savurus = null;
            gecen = 10f;
            if (Time.time >= saplamaSaati + 2.5f) return;
            m.SetVelocity(Vector3.down * 2f);
            var yer = Owner.transform.position + on * 0.9f;
            Topla(yer + Vector3.up * 0.6f, 3.6f);
            var kopar = 0;
            var canli = false;
            savurus = Savurus.Al(false, 4);
            foreach (var h in hedefler)
            {
                if (Arada(Owner.View.transform.position, h)) continue;
                var u = Vector3.Distance(h.yer, yer);
                canli |= Isabet(h, Quaternion.Euler(0f, Random.Range(-40f, 40f), 0f) * (on + Vector3.up * 0.5f).normalized, u < 1.9f ? 3.4f : 1.3f, u < 1.9f, ref kopar);
            }
            savurus = null;
            for (var i = 0; i < 16; i++) { var d = Quaternion.Euler(0f, i * 22.5f, 0f) * Vector3.forward; AracDunya.Instance?.Efekt.Toz(yer + d * 0.6f, d * 4.5f, 0.9f); }
            if (Physics.Raycast(yer + Vector3.up, Vector3.down, out var z, 2f, ~0, QueryTriggerInteraction.Ignore)) Owner.Fx.Impact(z.point, z.normal, 22);
            Cal("sapla", 1f, 0.03f, vurus);
            Carpti(canli, true, kopar);
            Owner.CameraRig.Shake(1.05f);
            Owner.CameraRig.AddRecoil(3.2f, Random.Range(-1f, 1f));
            dur = 0.16f;
        }
    }
}
