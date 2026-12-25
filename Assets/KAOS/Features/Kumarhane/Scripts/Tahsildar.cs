using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// Süresi geçen borcu almaya gelen koruma. Yalnızca borçlunun bilgisayarında vardır. Koşup yumruk atar; üç yumrukta ya da oyuncu
    /// ölünce ne varsa alır ve borç kapanır. Vurulursa düşer, bir süre sonra yenisi gelir.
    /// </summary>
    public class Tahsildar : MonoBehaviour, IKillerName
    {
        string IKillerName.KillerName => "Tahsildar";
        const float Hiz = 9.1f, Menzil = 1.7f, Darbe = 18f, Ara = 1f, Bekleme = 75f;

        [SerializeField] CharacterController govde;
        [SerializeField] Health can;
        [SerializeField] AnimationClip yumruk;

        KaosCharacter karakter;
        KaosPlayer dinlenen;
        float dusme, vurusSaati, yeniden, takilma, dusenSaat = -1f, mesajSaati;
        int vurus;
        bool aktif;

        public bool Kovaliyor => aktif && dusenSaat < 0f;

        public void Kur()
        {
            karakter = Kumarhane.Ornek.Kisi(transform, null, Insanlar.Grup.Koruma);
            Kiyafet.Koruma.Giydir(karakter);
            can.Died += () => dusenSaat = Time.time;
            gameObject.SetActive(false);
        }

        /// <summary>Kapalıyken de çağrılır, bu yüzden Update değil.</summary>
        public void Guncelle()
        {
            var p = KaosPlayer.Local;
            if (dinlenen != p)
            {
                dinlenen = p;
                p.Health.Died += () => { if (Kovaliyor && Cuzdan.SuresiGecti && vurus > 0) Al(); };
            }
            if (!Cuzdan.SuresiGecti) { if (aktif) Git(); return; }
            if (!aktif)
            {
                if (Time.time < yeniden || !p.ControlEnabled || !Yerles(p, 16f, 26f)) return;
                aktif = true;
                vurus = 0;
                dusenSaat = -1f;
                can.ResetHealth();
                govde.enabled = true;
                Kumarhane.Ornek.Mesaj("Borcunun süresi geçti. Tahsildar peşinde!");
                return;
            }
            if (dusenSaat > 0f)
            {
                govde.enabled = false;
                karakter.transform.localRotation = Quaternion.Slerp(karakter.transform.localRotation, Quaternion.Euler(-88f, 0f, 0f), 8f * Time.deltaTime);
                if (Time.time > dusenSaat + 4f)
                {
                    karakter.transform.localRotation = Quaternion.identity;
                    Kumarhane.Ornek.Mesaj("Onu devirdin ama kasa unutmaz. Yenisi gelecek.");
                    Git();
                    yeniden = Time.time + Bekleme;
                }
                return;
            }
            Kos(p);
        }

        void Git()
        {
            aktif = false;
            gameObject.SetActive(false);
        }

        void Kos(KaosPlayer p)
        {
            var fark = p.transform.position - transform.position;
            var yatay = new Vector3(fark.x, 0f, fark.z);
            var uzak = yatay.magnitude;
            if (!p.ControlEnabled)   // arabada: uzaklaşırsa indiği yerde yeniden bulunur
            {
                if (uzak > 60f) { Git(); yeniden = Time.time + 4f; }
                yatay = uzak > 5f ? yatay : Vector3.zero;
            }
            if (yatay.sqrMagnitude > 0.01f) transform.rotation = Quaternion.Slerp(transform.rotation, Quaternion.LookRotation(yatay), 10f * Time.deltaTime);
            var once = transform.position;
            dusme = govde.isGrounded ? -2f : dusme - 22f * Time.deltaTime;
            govde.Move((uzak > Menzil * 0.8f && yatay != Vector3.zero ? yatay.normalized * Hiz : Vector3.zero) * Time.deltaTime + Vector3.up * dusme * Time.deltaTime);

            // duvara takıldı ya da başka katta kaldı: görünmediği yakın bir yerden devam eder
            var gitti = Vector3.ProjectOnPlane(transform.position - once, Vector3.up).magnitude / Mathf.Max(Time.deltaTime, 0.001f);
            takilma = uzak > Menzil && gitti < Hiz * 0.35f || uzak <= Menzil && Mathf.Abs(fark.y) > 2f || uzak > 55f ? takilma + Time.deltaTime : 0f;
            if (takilma > 2.5f && Yerles(p, 9f, 18f)) takilma = 0f;

            if (p.ControlEnabled && uzak < Menzil && Mathf.Abs(fark.y) < 1.6f && Time.time > vurusSaati)
            {
                vurusSaati = Time.time + Ara;
                vurus++;
                karakter.Act(null);
                karakter.Act(yumruk);
                p.Health.TakeDamage(Darbe, gameObject);
                if (Cuzdan.SuresiGecti && vurus >= 3) Al();
            }
            else if (karakter.Acting != null && Time.time > vurusSaati - Ara + 0.55f) karakter.Act(null);
            if (uzak < 9f && Time.time > mesajSaati) mesajSaati = Time.time + 6f;
        }

        void Al()
        {
            var n = Cuzdan.Haciz();
            Kumarhane.Ornek.Mesaj(n > 0 ? $"Tahsildar {Ekran.Sayi(n)} aldı. Borcun kapandı." : "Tahsildar cebini boş buldu. Bu seferlik borcun silindi.");
            Git();
        }

        /// <summary>Oyuncunun çevresinde, aynı katta, gövdesinin sığdığı bir yer bulur.</summary>
        bool Yerles(KaosPlayer p, float en, float cok)
        {
            var goz = p.transform.position + Vector3.up * 1.4f;
            for (var i = 0; i < 24; i++)
            {
                var yon = Quaternion.Euler(0f, p.transform.eulerAngles.y + 180f + Random.Range(-1f, 1f) * (40f + i * 6f), 0f) * Vector3.forward;
                // dar yerde (tünel, salon) duvara kadar olan boşluk kullanılır
                var yol = Random.Range(en, cok);
                if (Physics.SphereCast(goz, 0.4f, yon, out var duvar, yol, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) yol = duvar.distance - 0.6f;
                if (yol < 5f) continue;
                if (!Physics.Raycast(goz + yon * yol, Vector3.down, out var h, 5f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) continue;
                if (Physics.CheckCapsule(h.point + Vector3.up * 0.55f, h.point + Vector3.up * 1.5f, 0.35f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) continue;
                govde.enabled = false;
                transform.SetPositionAndRotation(h.point + Vector3.up * 0.06f, Quaternion.LookRotation(-yon));
                gameObject.SetActive(true);
                govde.enabled = true;
                dusme = 0f;
                return true;
            }
            return false;
        }

        public void Ciz(Camera k)
        {
            if (Kovaliyor) Ekran.Balon(k, karakter.Head.position + Vector3.up * 0.4f, vurus == 0 ? "Borcunu öde!" : "Çipleri çıkar!", 30f);
        }
    }
}
