using System.Collections.Generic;
using Kaos.Online;
using UnityEngine;

namespace Kaos.Soygun
{
    /// <summary>Malların, kartın, matkabın, kameraların, alıcının ve bina ışıklarının görünüşü. Her bilgisayarda aynı çalışır.</summary>
    public partial class Soygun
    {
        const float CizimUzakligi = 130f;
        static readonly Color SicakIsik = new(1f, 0.9f, 0.74f);

        class KameraGorunusu { public Transform bas; public Health can; public Light isik; public Quaternion yon; }

        readonly List<KameraGorunusu> kameraGorunusleri = new();
        readonly List<GameObject> civiGorunusleri = new();
        readonly Light[] isiklar = new Light[4];
        readonly AudioSource[] kaynaklar = new AudioSource[8];
        readonly Dictionary<ulong, HeldModel> tutuslar = new();
        GameObject kart, matkap, aliciObje;
        KaosCharacter alici;
        AudioSource alarmSesi, matkapSesi;
        Light alarmIsigi;
        LineRenderer sokCizgi;
        float sokBiter;
        int aliciYeri = -1, siradakiKaynak;
        Minimap.Minimap.Isaret binaIsareti, aliciIsareti;
        bool icAcik = true;

        /// <summary>Binadan uzakken iç ve ışıklar çizilmez.</summary>
        public bool Yakinda { get; private set; }

        void GorunusKur()
        {
            for (var i = 0; i < kaynaklar.Length; i++) kaynaklar[i] = Kaynak($"Ses {i}", 3f, 45f);
            alarmSesi = Kaynak("Alarm", 14f, 170f);
            alarmSesi.clip = sesler.alarm;
            alarmSesi.loop = true;
            alarmSesi.volume = 0.42f;
            alarmSesi.transform.localPosition = new Vector3(0f, 3f, -12f);
            matkapSesi = Kaynak("Matkap", 3f, 40f);
            matkapSesi.clip = sesler.matkap;
            matkapSesi.loop = true;
            matkapSesi.volume = 0.7f;

            for (var i = 0; i < isiklar.Length; i++)
            {
                var l = new GameObject($"Lamba {i}").AddComponent<Light>();
                l.transform.SetParent(transform, false);
                l.type = LightType.Point;
                l.range = 9f;
                l.intensity = 0f;
                l.color = SicakIsik;
                l.shadows = LightShadows.None;
                isiklar[i] = l;
            }
            alarmIsigi = new GameObject("Alarm Isigi").AddComponent<Light>();
            alarmIsigi.transform.SetParent(transform, false);
            alarmIsigi.type = LightType.Point;
            alarmIsigi.range = 16f;
            alarmIsigi.color = new Color(1f, 0.12f, 0.08f);
            alarmIsigi.shadows = LightShadows.None;
            alarmIsigi.enabled = false;

            for (var i = 0; i < kameralar.Length; i++)
            {
                var no = i;
                var kok = kameralar[i];
                var g = new KameraGorunusu { bas = kok.GetChild(0), can = kok.GetComponent<Health>(), isik = kok.GetComponentInChildren<Light>(true) };
                g.yon = g.bas.localRotation;
                g.can.Damaged += (_, kaynak) => { if (KaosPlayer.Local != null && kaynak == KaosPlayer.Local.gameObject) Komut(Kom.KameraVur, no); };
                kameraGorunusleri.Add(g);
            }

            kart = Instantiate(kartModeli, transform);
            KutuTak(kart, 0.35f, () => BenBekci || KartYeri < 0 ? null : "Kasa kartını al", () => Komut(Kom.Kart));
            var kapi = kapilar[KasaKapisi];
            matkap = Instantiate(matkapModeli, transform);
            var icYon = kapi.Iceri;
            matkap.transform.SetPositionAndRotation(kapi.Yeri - icYon * 0.42f + Vector3.up * 0.05f - Vector3.up * (kapi.Yeri.y - transform.position.y - 0.95f), Quaternion.LookRotation(icYon));
            matkapSesi.transform.position = matkap.transform.position;
            KutuTak(matkap, 0.6f, () => BenBekci ? "Matkabı sök" : MatkapSikisti ? "Sıkışan matkabı düzelt (basılı tut)" : null, MatkabaDokun);

            aliciObje = new GameObject("Alici");
            aliciObje.transform.SetParent(transform, true);
            alici = Insanlar.Insanlar.Yarat(karakterPrefab, aliciObje.transform, 41);
            var kap = aliciObje.AddComponent<CapsuleCollider>();
            kap.height = 1.8f;
            kap.radius = 0.4f;
            kap.center = Vector3.up * 0.9f;
            Etkilesim.Kur(aliciObje, AliciYazisi, () => { if (!BenBekci) Komut(Kom.Sat); });

            for (var i = 0; i < panolar.Length; i++) Etkilesim.Kur(panolar[i].gameObject, () => panoAcik ? null : "Bu gecenin işlerine bak", () => { if (!panoAcik) PanoyuAc(); });
            Nokta(plan.ekran, new Vector3(1.6f, 1.6f, 4.4f), () => BenBekci ? "Kameralara bak" : null, KameralaraOtur);
            Nokta(plan.alarm, new Vector3(0.6f, 0.6f, 0.6f), () => AlarmCaliyor && !BenBekci ? "Alarmı sustur (basılı tut)" : BenBekci && GeceAcik && !AlarmCaliyor ? "Alarma bas" : null, AlarmDugmesi);

            sokCizgi = new GameObject("Sok").AddComponent<LineRenderer>();
            sokCizgi.transform.SetParent(transform, false);
            sokCizgi.positionCount = 9;
            sokCizgi.widthMultiplier = 0.022f;
            sokCizgi.material = new Material(Shader.Find("Universal Render Pipeline/Unlit")) { color = new Color(0.55f, 0.85f, 1f) };
            sokCizgi.enabled = false;
            binaIsareti = Minimap.Minimap.Ekle(transform.position, Minimap.Simge.Bayrak, "Rektörlük", new Color(1f, 0.72f, 0.3f));
        }

        bool panolarOturdu;
        /// <summary>Panoları bir kez altlarındaki zemine indirir.</summary>
        void PanolariOturt()
        {
            if (panolarOturdu || Time.timeSinceLevelLoad < 2f) return;
            panolarOturdu = true;
            foreach (var p in panolar)
            {
                var c = p.GetComponent<BoxCollider>();
                c.enabled = false;
                if (Physics.Raycast(p.position + Vector3.up * 2.5f, Vector3.down, out var h, 6f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) p.position = h.point;
                c.enabled = true;
            }
        }

        void Nokta(Vector3 yer, Vector3 boy, System.Func<string> yazi, System.Action kullan)
        {
            var o = new GameObject("Etkilesim");
            o.transform.SetParent(transform, false);
            o.transform.localPosition = yer;
            var c = o.AddComponent<BoxCollider>();
            c.isTrigger = true;
            c.size = boy;
            Etkilesim.Kur(o, yazi, kullan);
        }

        static BoxCollider KutuTak(GameObject o, float enAz, System.Func<string> yazi, System.Action kullan)
        {
            var c = o.AddComponent<BoxCollider>();
            c.isTrigger = true;
            var r = o.GetComponentsInChildren<MeshFilter>();
            var b = r[0].sharedMesh.bounds;
            c.center = b.center;
            c.size = Vector3.Max(b.size, Vector3.one * enAz);
            Etkilesim.Kur(o, yazi, kullan);
            return c;
        }

        AudioSource Kaynak(string ad, float yakin, float uzak)
        {
            var s = new GameObject(ad).AddComponent<AudioSource>();
            s.transform.SetParent(transform, false);
            s.playOnAwake = false;
            s.spatialBlend = 1f;
            s.dopplerLevel = 0f;
            s.rolloffMode = AudioRolloffMode.Linear;
            s.minDistance = yakin;
            s.maxDistance = uzak;
            return s;
        }

        public void Cal(AudioClip klip, Vector3 yer, float guc)
        {
            if (klip == null) return;
            var s = kaynaklar[siradakiKaynak++ % kaynaklar.Length];
            s.transform.position = yer;
            s.pitch = Random.Range(0.96f, 1.04f);
            s.PlayOneShot(klip, guc);
        }

        void UzakOyuncuyaTak(Kisi k) => Etkilesim.Kur(k.Uzak.gameObject, () => KisiYazisi(k), () => KisiyiKullan(k));

        // ------------------------------------------------------------ her kare
        void LateUpdate()
        {
            var oyuncu = KaosPlayer.Local;
            if (oyuncu == null || BenKisi == null) return;
            var dt = Time.deltaTime;
            KamerayiTasi(oyuncu);
            var kam = Camera.main;
            var bak = kam != null ? kam.transform.position : oyuncu.transform.position;
            Yakinda = (bak - transform.position).sqrMagnitude < CizimUzakligi * CizimUzakligi;
            if (icAcik != Yakinda) { icAcik = Yakinda; ic.SetActive(Yakinda); foreach (var k in kameralar) k.gameObject.SetActive(Yakinda); }

            PanolariOturt();
            foreach (var g in guvenlikler) g.Goster(dt, (g.transform.position - bak).sqrMagnitude < 170f * 170f);
            foreach (var m in mallar) MaliGoster(m, oyuncu);
            foreach (var k in kisiler) KisiyiGoster(k);

            var kartVar = KartYeri >= 0 && GeceAcik;
            if (kart.activeSelf != kartVar) kart.SetActive(kartVar);
            if (kartVar) kart.transform.localPosition = plan.kartlar[KartYeri].yer;
            if (matkap.activeSelf != Matkap >= 0f) matkap.SetActive(Matkap >= 0f);
            Oynat(matkapSesi, Matkap >= 0f && !MatkapSikisti);
            Oynat(alarmSesi, AlarmCaliyor);
            if (Matkap >= 0f && !MatkapSikisti) matkap.transform.GetChild(0).localPosition = Random.insideUnitSphere * 0.004f;

            IsiklariYonet(bak, dt);
            KameralariGoster();
            AliciyiGoster(bak);
            CivileriGoster();
            if (sokCizgi.enabled && Time.time > sokBiter) sokCizgi.enabled = false;
        }

        static void Oynat(AudioSource s, bool ac)
        {
            if (ac && !s.isPlaying) s.Play();
            else if (!ac && s.isPlaying) s.Stop();
        }

        void IsiklariYonet(Vector3 bak, float dt)
        {
            alarmIsigi.enabled = Yakinda && AlarmCaliyor;
            if (alarmIsigi.enabled)
            {
                alarmIsigi.intensity = 26f * Mathf.Max(0f, Mathf.Sin(Time.time * 6.3f));
                alarmIsigi.transform.position = Icerde(bak) ? new Vector3(bak.x, transform.position.y + 2.9f, bak.z) : transform.TransformPoint(0f, 2.9f, -13f);
            }
            if (!Yakinda) { foreach (var l in isiklar) l.enabled = false; return; }
            sirali.Clear();
            for (var i = 0; i < plan.lambalar.Length; i++) sirali.Add(((transform.TransformPoint(plan.lambalar[i]) - bak).sqrMagnitude, i));
            sirali.Sort((a, b) => a.Item1.CompareTo(b.Item1));
            for (var i = 0; i < isiklar.Length; i++)
            {
                var yer = plan.lambalar[sirali[i].Item2];
                var l = isiklar[i];
                l.enabled = true;
                if ((l.transform.localPosition - yer).sqrMagnitude > 0.01f) { l.transform.localPosition = yer; l.intensity = 0f; }
                l.intensity = Mathf.MoveTowards(l.intensity, 7f, dt * 30f);
            }
        }

        void KameralariGoster()
        {
            if (!Yakinda) return;
            for (var i = 0; i < kameraGorunusleri.Count; i++)
            {
                var g = kameraGorunusleri[i];
                var kirik = (KirikKamera >> i & 1) != 0;
                g.bas.localRotation = kirik ? g.yon * Quaternion.Euler(42f, 18f, 12f) : g.yon;
                if (g.isik != null) g.isik.enabled = !kirik && GeceAcik;
                if (!kirik && g.can.Current < g.can.Max) g.can.ResetHealth();
            }
        }

        // ------------------------------------------------------------ mallar
        static bool TabloMu(MalTuru t) => t is MalTuru.Tablo1 or MalTuru.Tablo2 or MalTuru.Tablo3;

        void MaliGoster(Mal m, KaosPlayer oyuncu)
        {
            if (m.Gorunus == null)
            {
                m.Gorunus = Instantiate(malModelleri[(int)m.Tur], transform);
                m.Gorunus.name = $"Mal {m.Bilgi.Ad}";
                m.Kutu = KutuTak(m.Gorunus, 0.3f, () => MalYazisi(m), () => MaliKullan(m));
            }
            var gorunur = m.Hal is MalHali.Yerinde or MalHali.Yerde or MalHali.Tasinan;
            if (m.Gorunus.activeSelf != gorunur) m.Gorunus.SetActive(gorunur);
            if (!gorunur) return;
            var t = m.Gorunus.transform;
            m.Kutu.enabled = m.Hal != MalHali.Tasinan || m.Bilgi.IkiKisilik && m.Tasiyan != BenKisi.Kimlik && m.Yardimci != BenKisi.Kimlik;
            var b = m.Gorunus.GetComponent<MeshFilter>().sharedMesh.bounds;
            if (m.Hal == MalHali.Yerinde) t.SetPositionAndRotation(m.Konum, Quaternion.Euler(0f, m.Yon, 0f));
            else if (m.Hal == MalHali.Yerde)
            {
                if (TabloMu(m.Tur)) t.SetPositionAndRotation(m.Konum + Vector3.up * 0.03f, Quaternion.Euler(-90f, m.Yon, 0f));
                else t.SetPositionAndRotation(m.Konum, Quaternion.Euler(0f, m.Yon, 0f));
            }
            else
            {
                var k = Bul(m.Tasiyan);
                if (k == null) return;
                var kok = k == BenKisi ? oyuncu.transform : k.Uzak != null ? k.Uzak.transform : null;
                if (kok == null) return;
                m.Konum = kok.position;
                m.Yon = kok.eulerAngles.y;
                var yon = Quaternion.Euler(0f, m.Yon, 0f);
                var ileri = 0.36f + b.extents.z;
                // tablo resmi öne bakarak kalça hizasında, ötekiler göğüs altında tutulur
                var y = TabloMu(m.Tur) ? 0.78f : m.Tur == MalTuru.Kasa ? 0.25f : Mathf.Max(0.3f, 1.02f - b.size.y);
                if (k.Egik) y *= 0.62f;
                var yan = m.Tur == MalTuru.Kasa || k != BenKisi ? 0f : 0.04f;
                var orta = m.Yardimci != Kimse && Bul(m.Yardimci) is { } yd ? Vector3.Lerp(kok.position + yon * Vector3.forward * ileri, (kok.position + yd.Yer) * 0.5f, 0.8f) : kok.position + yon * new Vector3(yan, 0f, ileri);
                t.SetPositionAndRotation(new Vector3(orta.x, kok.position.y + y, orta.z), yon);
            }
        }

        // ------------------------------------------------------------ öteki oyuncular
        void KisiyiGoster(Kisi k)
        {
            if (k.Uzak == null || k.Arabada) return;
            if (k.Hal == KisiHali.Baygin && !k.Olu) k.Uzak.Karakter.transform.SetLocalPositionAndRotation(Vector3.up * 0.12f, Quaternion.Euler(-90f, 0f, k.Kelepce > 0f ? Mathf.Sin(Time.time * 17f) * 5f : 0f));
            // elinde mal olanın kolları öne uzanır
            var tasiyor = TasinanMali(k.Kimlik) != null;
            tutuslar.TryGetValue(k.Kimlik, out var tutus);
            if (tasiyor && tutus == null)
            {
                k.Uzak.Karakter.Hold(tasinanPrefab.BodyModel);
                var hepsi = k.Uzak.Karakter.GetComponentsInChildren<HeldModel>(true);
                foreach (var h in hepsi) if (h.name.StartsWith(tasinanPrefab.BodyModel.name)) tutuslar[k.Kimlik] = h;
            }
            else if (!tasiyor && tutus != null)
            {
                tutuslar.Remove(k.Kimlik);
                k.Uzak.SilahiTazele();
            }
        }

        // ------------------------------------------------------------ alıcı ve çivi
        void AliciyiGoster(Vector3 bak)
        {
            var is_ = BenKisi.Ekip || TasinanMali(BenKisi.Kimlik) != null;
            var olur = !BenBekci && is_ && MalVar();
            if (olur && aliciIsareti == null) aliciIsareti = Minimap.Minimap.Ekle(AliciYeri, Minimap.Simge.Yildiz, "Alıcı", new Color(0.45f, 0.95f, 0.5f), true);
            else if (!olur && aliciIsareti != null) { Minimap.Minimap.Sil(aliciIsareti); aliciIsareti = null; }
            if (aliciIsareti != null) aliciIsareti.Yer = AliciYeri;
            if (aliciYeri != AliciNo)
            {
                aliciYeri = AliciNo;
                var p = plan.alicilar[AliciNo];
                var yer = (Vector3)p;
                if (Physics.Raycast(yer + Vector3.up * 3f, Vector3.down, out var h, 8f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) yer = h.point;
                aliciObje.transform.SetPositionAndRotation(yer, Quaternion.Euler(0f, p.w, 0f));
            }
            var goster = GeceNo > 0 && MalVar() && (AliciYeri - bak).sqrMagnitude < 150f * 150f;
            if (aliciObje.activeSelf != goster) aliciObje.SetActive(goster);
        }

        bool MalVar()
        {
            foreach (var m in mallar) if (m.Hal != MalHali.Gitti) return true;
            return false;
        }

        void CivileriGoster()
        {
            while (civiGorunusleri.Count < civiler.Count) civiGorunusleri.Add(Instantiate(civiModeli, transform));
            for (var i = 0; i < civiGorunusleri.Count; i++)
            {
                var o = civiGorunusleri[i];
                if (o.activeSelf != i < civiler.Count) o.SetActive(i < civiler.Count);
                if (i < civiler.Count) o.transform.SetPositionAndRotation(civiler[i].yer, Quaternion.Euler(0f, civiler[i].yon, 0f));
            }
        }

        void SokCiz(Vector3 a, Vector3 b)
        {
            for (var i = 0; i < 9; i++) sokCizgi.SetPosition(i, Vector3.Lerp(a, b, i / 8f) + (i is 0 or 8 ? Vector3.zero : Random.insideUnitSphere * 0.09f));
            sokCizgi.enabled = true;
            sokBiter = Time.time + 0.18f;
            Cal(sesler.sok, a, 0.9f);
        }
    }
}
