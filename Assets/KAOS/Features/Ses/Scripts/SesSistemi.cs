using System.Collections.Generic;
using Kaos.GeceGunduz;
using Kaos.Kampus;
using UnityEngine;
using UnityEngine.Audio;

namespace Kaos.Ses
{
    /// <summary>
    /// Oyunun ortak sesi: yüzeye göre adım, saate ve yere göre ortam, kapalı yerde yankı, menü tıkları ve bütün kaynakların
    /// mikserde doğru gruba bağlanması. Özellikler kendi AudioSource'unu eskisi gibi çalar, burası yalnızca yönlendirir.
    /// </summary>
    public class SesSistemi : MonoBehaviour
    {
        class Yatak { public AudioSource s; public float hedef; }

        SesKutuphanesi k;
        readonly List<Yatak> yataklar = new();
        Yatak gunduz, agaclik, ruzgar, yuksek, gece, sehir, ic, muzik;
        readonly AudioSource[] tekler = new AudioSource[14];
        readonly Dictionary<KaosCharacter, int> adimlar = new();
        readonly List<KaosCharacter> insanlar = new();
        readonly Dictionary<string, AudioClip> son = new();
        AudioReverbZone yanki;
        AudioSource arayuz;
        float yonlendirme, insanSaati, kapali, olcum, kapaliHedef, agac, sonrakiKus;
        int siradaki, sonKontrol;
        bool menuAcik;

        void Awake()
        {
            k = SesKutuphanesi.Ornek;
            if (!k) { enabled = false; return; }
            transform.SetPositionAndRotation(Vector3.zero, Quaternion.identity);
            gunduz = Kur(k.gunduz, k.ortam); agaclik = Kur(k.agaclik, k.ortam); ruzgar = Kur(k.ruzgar, k.ortam); yuksek = Kur(k.yuksek, k.ortam);
            gece = Kur(k.gece, k.ortam); sehir = Kur(k.sehir, k.ortam); ic = Kur(k.icMekan, k.ortam); muzik = Kur(k.menuMuzigi, k.muzik);
            for (var i = 0; i < tekler.Length; i++)
            {
                var s = tekler[i] = new GameObject("Tek ses").AddComponent<AudioSource>();
                s.transform.SetParent(transform, false);
                (s.playOnAwake, s.spatialBlend, s.dopplerLevel, s.rolloffMode, s.minDistance, s.maxDistance, s.spread) = (false, 1f, 0f, AudioRolloffMode.Logarithmic, 2f, 60f, 20f);
            }
            arayuz = gameObject.AddComponent<AudioSource>();
            (arayuz.playOnAwake, arayuz.spatialBlend, arayuz.outputAudioMixerGroup, arayuz.ignoreListenerPause) = (false, 0f, k.arayuz, true);
            yanki = new GameObject("Yankı").AddComponent<AudioReverbZone>();
            yanki.transform.SetParent(transform, false);
            (yanki.minDistance, yanki.maxDistance, yanki.reverbPreset) = (40f, 60f, AudioReverbPreset.Off);
            PlayerSounds.AdimSec = Adim;
            PlayerSounds.GrupSec = Grup;
            CombatFx.Isabet += Isabet;
        }

        void OnDestroy()
        {
            PlayerSounds.AdimSec = null;
            PlayerSounds.GrupSec = null;
            CombatFx.Isabet -= Isabet;
        }

        Yatak Kur(AudioClip klip, AudioMixerGroup grup)
        {
            var y = new Yatak();
            if (!klip) return y;
            var s = y.s = new GameObject("Yatak " + klip.name).AddComponent<AudioSource>();
            s.transform.SetParent(transform, false);
            (s.clip, s.loop, s.playOnAwake, s.volume, s.spatialBlend, s.outputAudioMixerGroup, s.priority) = (klip, true, false, 0f, 0f, grup, 40);
            s.time = Random.value * klip.length * 0.9f;
            yataklar.Add(y);
            return y;
        }

        // ------------------------------------------------------------ seçim
        AudioClip Sec(string ad, AudioClip[] l)
        {
            if (l == null || l.Length == 0) return null;
            son.TryGetValue(ad, out var onceki);
            var c = l[Random.Range(0, l.Length)];
            if (c == onceki && l.Length > 1) c = l[(System.Array.IndexOf(l, c) + 1) % l.Length];   // aynı kayıt art arda gelmez
            return son[ad] = c;
        }

        AudioClip Adim(Vector3 ayak, AdimTuru tur)
        {
            if (tur == AdimTuru.Kay) return Sec("kay", k.kayma);
            return Adim(SesZemini.Bul(ayak), tur);
        }

        AudioClip Adim(Yuzey y, AdimTuru tur)
        {
            if (k.adimlar == null || (int)y >= k.adimlar.Length) return null;
            var a = k.adimlar[(int)y];
            var l = tur == AdimTuru.Inis ? a.inis : tur == AdimTuru.Kos ? a.kos : a.yuru;
            if (l == null || l.Length == 0) l = a.yuru;
            return Sec(a.ad + (int)tur, l);
        }

        static bool Icerir(string s, params string[] p) { foreach (var q in p) if (s.IndexOf(q, System.StringComparison.OrdinalIgnoreCase) >= 0) return true; return false; }

        AudioMixerGroup Grup(AudioClip c) => c && Icerir(c.name, "Tufek", "Tabanca", "Cifte", "Nisanci", "Bomba", "Patla", "Mekanizma", "Sarjor", "Katana", "Balyoz") ? k.silah : k.oyuncu;

        /// <summary>Bir noktada tek ses çalar.</summary>
        public void Cal(AudioClip c, Vector3 yer, float siddet, float perde = 1f, float yakin = 2f, float uzak = 60f, AudioMixerGroup grup = null)
        {
            if (!c) return;
            var s = tekler[siradaki];
            siradaki = (siradaki + 1) % tekler.Length;
            s.Stop();
            s.transform.position = yer;
            (s.clip, s.volume, s.pitch, s.minDistance, s.maxDistance, s.outputAudioMixerGroup) = (c, siddet, perde, yakin, uzak, grup ? grup : k.dunya);
            s.Play();
        }

        // ------------------------------------------------------------ olaylar
        void Isabet(Vector3 yer, Vector3 normal, Vector3 yon, Collider c)
        {
            if (k.isabetler == null || k.isabetler.Length == 0) return;
            var m = Madde.Beton;
            if (c)
            {
                if (c.GetComponentInParent<Araclar.Arac>()) m = Madde.Metal;
                else if (c.GetComponentInParent<KaosCharacter>() || c.GetComponentInParent<Kopekler.Kopek>()) m = Madde.Et;
                else if (yer.y - KampusKotu.Yukseklik(yer) < 0.12f) m = SesZemini.Arazi(yer.x, yer.z) is Yuzey.Cim or Yuzey.Toprak or Yuzey.Kum ? Madde.Toprak : Madde.Beton;
                else if (c is CapsuleCollider && c.transform.parent && c.transform.parent.name == "Carpismalar") m = Madde.Ahsap;   // ağaç gövdesi
                else if (c.transform.root.name.StartsWith("Kafe")) m = Madde.Ahsap;
            }
            var set = k.isabetler[(int)m];
            Cal(Sec("isabet" + (int)m, set.klipler), yer, 0.75f, Random.Range(0.93f, 1.07f), 2.5f, 70f);
        }

        void Update()
        {
            Yonlendir();
            Arayuzler();
        }

        void LateUpdate()
        {
            var kulak = Kulak();
            if (!kulak) return;
            Ortam(kulak.position);
            Insanlar(kulak.position);
        }

        static Transform kulakYeri;
        static Transform Kulak()
        {
            if (kulakYeri && kulakYeri.gameObject.activeInHierarchy) return kulakYeri;
            foreach (var l in FindObjectsByType<AudioListener>()) if (l.enabled && l.gameObject.activeInHierarchy) return kulakYeri = l.transform;
            return Camera.main ? Camera.main.transform : null;
        }

        // Yeni doğan kaynaklar yarım saniyede bir gruplarına bağlanır; kendi grubu olanlara dokunulmaz.
        void Yonlendir()
        {
            if (Time.unscaledTime < yonlendirme) return;
            yonlendirme = Time.unscaledTime + 0.5f;
            foreach (var s in FindObjectsByType<AudioSource>())
            {
                if (s.outputAudioMixerGroup) continue;
                var ad = s.clip ? s.clip.name : "";
                AudioMixerGroup g;
                if (s.GetComponent<Online.SesOynatici>()) continue;   // arkadaşının sesi olduğu gibi kalır
                if (Icerir(ad, "Muzik", "Sarki") || s.GetComponent<Kumarhane.SahneMuzigi>()) g = k.muzik;
                else if (s.GetComponentInParent<Araclar.Arac>() || Icerir(ad, "Motor", "Kukreme", "Yakici", "Rolanti")) g = k.arac;
                else if (Icerir(ad, "Patla", "Tufek", "Tabanca", "Cifte", "Nisanci", "Top", "Fuze")) g = k.silah;
                else if (s.GetComponentInParent<KaosPlayer>()) g = k.oyuncu;
                else g = k.dunya;
                s.outputAudioMixerGroup = g;
            }
        }

        // ------------------------------------------------------------ ortam
        void Ortam(Vector3 yer)
        {
            var kot = KampusKotu.Yukseklik(yer);
            var boy = yer.y - kot;
            if (Time.time > olcum)
            {
                olcum = Time.time + 0.25f;
                // tavan: üç ışından en az ikisi yakında bir şeye çarpıyorsa kapalı yerdeyiz
                var n = 0; var top = 0f;
                for (var i = 0; i < 3; i++)
                    if (Physics.Raycast(yer, Quaternion.Euler(0f, i * 120f, 0f) * new Vector3(0.35f, 1f, 0f), out var h, 14f, ~0, QueryTriggerInteraction.Ignore)) { n++; top += h.distance; }
                var altta = boy < -3f;
                kapaliHedef = n >= 2 || altta ? 1f : 0f;
                var preset = kapaliHedef < 0.5f ? AudioReverbPreset.Off : altta ? AudioReverbPreset.Auditorium : n > 0 && top / n > 5f ? AudioReverbPreset.StoneCorridor : AudioReverbPreset.Room;
                if (yanki.reverbPreset != preset) yanki.reverbPreset = preset;
                agac = SesZemini.Arazi(yer.x, yer.z) is Yuzey.Cim or Yuzey.Toprak ? 1f : 0.45f;
            }
            yanki.transform.position = yer;
            kapali = Mathf.MoveTowards(kapali, kapaliHedef, Time.deltaTime * 1.6f);

            var g = Zaman.Gece;
            var acik = 1f - 0.82f * kapali;
            var alcak = Mathf.Clamp01(1f - boy / 70f);
            var yukari = Mathf.Clamp01((boy - 12f) / 120f);
            var cadde = Mathf.Clamp01(1f - Mathf.Abs(new Vector2(yer.x - 790f, (yer.z + 160f) * 0.45f).magnitude - 0f) / 230f);
            var menu = KaosMenu.AnaMenu;
            gunduz.hedef = 0.62f * (1f - g) * acik * alcak * (1f - 0.35f * cadde);
            agaclik.hedef = 0.40f * acik * alcak * agac;
            ruzgar.hedef = 0.26f * acik * (0.55f + 0.45f * alcak);
            yuksek.hedef = 0.85f * yukari;
            gece.hedef = 0.60f * g * acik * alcak;
            sehir.hedef = (0.10f + 0.42f * cadde) * acik * Mathf.Lerp(1f, 0.6f, g);
            ic.hedef = 0.38f * kapali;
            muzik.hedef = menu ? 0.6f : 0f;
            foreach (var y in yataklar)
            {
                y.s.volume = Mathf.MoveTowards(y.s.volume, y.hedef, Time.unscaledDeltaTime * (y == muzik ? 0.35f : 0.5f));
                if (y.s.volume > 0.002f) { if (!y.s.isPlaying) y.s.Play(); }
                else if (y.s.isPlaying && y.hedef <= 0f) y.s.Pause();
            }

            if (Time.time < sonrakiKus || kapali > 0.5f || boy > 45f) return;
            sonrakiKus = Time.time + Random.Range(2.2f, 7.5f);
            var yon = Random.insideUnitCircle.normalized * Random.Range(9f, 32f);
            var p = new Vector3(yer.x + yon.x, 0f, yer.z + yon.y);
            p.y = KampusKotu.Yukseklik(p) + Random.Range(3f, 7f);
            var zar = Random.value;
            if (g > 0.6f) { if (zar < 0.55f) Cal(Sec("geceleyin", k.geceleyin), p, 0.5f, Random.Range(0.94f, 1.06f), 6f, 80f, k.ortam); else if (zar > 0.9f) Cal(Sec("kopek", k.kopekler), p + (p - yer) * 3f, 0.45f, 1f, 14f, 220f, k.ortam); }
            else if (zar < 0.62f) Cal(Sec("kus", k.kuslar), p, Random.Range(0.35f, 0.6f), Random.Range(0.95f, 1.07f), 5f, 70f, k.ortam);
            else if (zar < 0.80f) Cal(Sec("yaprak", k.yapraklar), p, 0.4f, Random.Range(0.9f, 1.1f), 4f, 45f, k.ortam);
            else if (Zaman.Saat is > 10f and < 18.5f) Cal(Sec("bocek", k.bocekler), p, 0.32f, 1f, 6f, 60f, k.ortam);
        }

        // ------------------------------------------------------------ başkalarının adımları
        void Insanlar(Vector3 kulak)
        {
            if (Time.time > insanSaati)
            {
                insanSaati = Time.time + 0.5f;
                insanlar.Clear();
                var ben = KaosPlayer.Local ? KaosPlayer.Local.transform : null;
                foreach (var c in FindObjectsByType<KaosCharacter>())
                    if ((c.transform.position - kulak).sqrMagnitude < 18f * 18f && (!ben || !c.transform.IsChildOf(ben))) insanlar.Add(c);
                if (adimlar.Count > 60) adimlar.Clear();
            }
            foreach (var c in insanlar)
            {
                if (!c || c.MoveSpeed < 0.5f || c.Acting) continue;
                var n = Mathf.FloorToInt(c.StridePhase);
                if (adimlar.TryGetValue(c, out var o) && o == n) continue;
                adimlar[c] = n;
                var kos = c.MoveSpeed > 5.5f;
                Cal(Adim(SesZemini.Bul(c.transform.position), kos ? AdimTuru.Kos : AdimTuru.Yuru), c.transform.position, kos ? 0.42f : 0.26f, Random.Range(0.93f, 1.07f), 1.6f, 22f);
            }
        }

        // ------------------------------------------------------------ arayüz
        // Bütün menüler IMGUI: bir denetime basılınca hotControl dolar. Tek yerden dinlemek her özelliğin düğmesine ses verir.
        void Arayuzler()
        {
            var p = KaosPlayer.Local;
            var acikMi = p && p.MenuOpen;
            if (acikMi != menuAcik) { menuAcik = acikMi; if (Time.timeSinceLevelLoad > 1.5f) Oynat(acikMi ? k.ac : k.geri, 0.5f); }
            var c = GUIUtility.hotControl;
            if (c != 0 && sonKontrol == 0 && Cursor.lockState != CursorLockMode.Locked) Oynat(k.tik, 0.6f);
            sonKontrol = c;
            if (Arayuz.UstuneGelindi) { Arayuz.UstuneGelindi = false; Oynat(k.ustune, 0.28f); }
        }

        void Oynat(AudioClip c, float s) { if (c) { arayuz.pitch = Random.Range(0.98f, 1.02f); arayuz.PlayOneShot(c, s); } }
    }
}
