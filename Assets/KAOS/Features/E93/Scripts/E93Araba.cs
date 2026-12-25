using Kaos.Araclar;
using Kaos.GeceGunduz;
using Kaos.Online;
using UnityEngine;

namespace Kaos.E93
{
    /// <summary>E93'ün çalışan ayrıntıları: kadran ibreleri, gece aydınlatması, yansıtan aynalar, E ile açılan kaput ve bagaj.</summary>
    [RequireComponent(typeof(Arac))]
    public class E93Araba : MonoBehaviour
    {
        const byte Paket = 150;
        const float Bas = 220f, Son = -40f, AzamiHiz = 260f, AzamiDevir = 8000f;   // ArtSource/e93/doku.py'deki kadranla aynı
        const float RolantiDevri = 750f, KirmiziDevir = 7000f;
        const string AynaAyari = "Kaos.E93.Ayna";

        [System.Serializable]
        public class Ayna { public Renderer cizen; public Camera kamera; [System.NonSerialized] public RenderTexture doku; [System.NonSerialized] public Material malzeme; }

        [SerializeField] Transform hizIbresi, devirIbresi;
        [SerializeField] E93Kapak kaput, bagaj;
        [SerializeField] Ayna[] aynalar;
        [SerializeField, Tooltip("Aynanın kamera görüntüsünü gösteren hâli.")] Material aynaGoruntusu;
        [SerializeField] Material kadran;
        [SerializeField] Renderer[] kadranli;
        [SerializeField, Tooltip("Motor ve bagaj içi: kapaklar kapalıyken çizilmez.")] Renderer motor;
        [SerializeField] Light tavanLambasi;

        Arac arac;
        AracHasar hasar;
        E93Tavan tavan;
        OnlineSistemi dinlenen;
        Material kadranKopya, aynaAsil;
        Quaternion ibreDuz;
        Color kadranRengi;
        float hiz, devir;
        bool iceride;
        static bool aynaAcik = true;
        float aynaSaati;
        int aynaSirasi;

        /// <summary>Ezilmiş araçta kaputu ve bagajı hasar sistemi oynatır, elle açılmaz.</summary>
        public bool KapakOynar => !arac.Yandi && !hasar.Hasarli && arac != Arac.Surulen && !tavan.Oynuyor;

        void Awake()
        {
            arac = GetComponent<Arac>();
            hasar = GetComponent<AracHasar>();
            tavan = GetComponent<E93Tavan>();
            ibreDuz = hizIbresi.localRotation;
            kadranRengi = kadran.GetColor("_EmissionColor");
            kadranKopya = new Material(kadran);
            foreach (var r in kadranli) Degistir(r, kadran, kadranKopya);
            foreach (var a in aynalar) a.kamera.enabled = false;
            aynaAcik = PlayerPrefs.GetInt(AynaAyari, SystemInfo.graphicsMemorySize >= 3500 && SystemInfo.processorCount >= 8 ? 1 : 0) == 1;   // zayıf bilgisayarda kapalı başlar
            KaosMenu.AyarEkle("E93", () =>
            {
                if (!GUILayout.Button("BMW 335i aynaları: " + (aynaAcik ? "Yansıtıyor" : "Kapalı (daha hızlı)"), GUILayout.Height(36f))) return;
                aynaAcik = !aynaAcik;
                PlayerPrefs.SetInt(AynaAyari, aynaAcik ? 1 : 0);
            });
        }

        void OnDestroy()
        {
            Destroy(kadranKopya);
            if (dinlenen != null) dinlenen.OzelGeldi -= Geldi;
            foreach (var a in aynalar)
            {
                if (a.doku != null) { a.doku.Release(); Destroy(a.doku); }
                if (a.malzeme != null) Destroy(a.malzeme);
            }
        }

        static void Degistir(Renderer r, Material eski, Material yeni)
        {
            if (r == null) return;
            var m = r.sharedMaterials;
            for (var i = 0; i < m.Length; i++) if (m[i] == eski) m[i] = yeni;
            r.sharedMaterials = m;
        }

        void LateUpdate()
        {
            Dinle();
            Ibreler();
            var icerden = arac == Arac.Surulen && AracDunya.Instance.Kamera.Icerden;
            if (iceride != (icerden && aynaAcik)) AynaAc(icerden && aynaAcik);
            if (iceride)
            {
                // dünyayı bir daha çizmek pahalı: sırayla, saniyede toplam 36 ayna
                var ciz = Time.unscaledTime >= aynaSaati;
                if (ciz) { aynaSaati = Time.unscaledTime + 1f / 36f; aynaSirasi = (aynaSirasi + 1) % aynalar.Length; }
                for (var i = 0; i < aynalar.Length; i++) aynalar[i].kamera.enabled = ciz && i == aynaSirasi;
            }
            var gece = Zaman.Gece;
            var yanar = arac == Arac.Surulen || arac.MotorAcik ? Mathf.Lerp(0.55f, 1f, gece) : 0.06f;
            kadranKopya.SetColor("_EmissionColor", kadranRengi * yanar);
            var lamba = icerden && gece > 0.15f;
            if (tavanLambasi.enabled != lamba) tavanLambasi.enabled = lamba;
            var gizli = !kaput.Aralik && !bagaj.Aralik && !hasar.Hasarli && !tavan.Oynuyor;
            if (motor.forceRenderingOff != gizli) motor.forceRenderingOff = gizli;
            if (kaput.Acik || bagaj.Acik)
                if (!KapakOynar || arac.Mesgul) { kaput.Kapat(hasar.Hasarli); bagaj.Kapat(hasar.Hasarli); }
        }

        void Ibreler()
        {
            var acik = arac.MotorAcik;
            var kmh = Mathf.Abs(arac.Fizik.Hiz) * 3.6f;
            hiz = PlayerView.Damp(hiz, acik ? kmh : 0f, 10f, Time.deltaTime);
            devir = PlayerView.Damp(devir, acik ? Mathf.Lerp(RolantiDevri, KirmiziDevir, arac.Fizik.Devir) : 0f, 14f, Time.deltaTime);
            Cevir(hizIbresi, hiz / AzamiHiz);
            Cevir(devirIbresi, devir / AzamiDevir);
        }

        void Cevir(Transform ibre, float oran) => ibre.localRotation = ibreDuz * Quaternion.Euler(0f, 0f, Mathf.Lerp(Bas, Son, Mathf.Clamp01(oran)) - 90f);

        void AynaAc(bool ac)
        {
            iceride = ac;
            foreach (var a in aynalar)
            {
                if (a.cizen == null) continue;
                if (a.doku == null)
                {
                    a.doku = new RenderTexture(384, Mathf.RoundToInt(384f / a.kamera.aspect), 16) { name = "E93Ayna" };
                    a.kamera.targetTexture = a.doku;
                    a.malzeme = new Material(aynaGoruntusu);
                    a.malzeme.SetTexture("_BaseMap", a.doku);
                    aynaAsil = System.Array.Find(a.cizen.sharedMaterials, m => m.name == "E93_Ayna");
                }
                a.kamera.enabled = false;
                Degistir(a.cizen, ac ? aynaAsil : a.malzeme, ac ? a.malzeme : aynaAsil);
            }
        }

        // ------------------------------------------------------------ kapaklar odadaki herkeste aynı
        void Dinle()
        {
            var ag = OnlineSistemi.Ornek;
            if (ag == dinlenen) return;
            if (dinlenen != null) dinlenen.OzelGeldi -= Geldi;
            dinlenen = ag;
            if (ag != null) ag.OzelGeldi += Geldi;
        }

        public void Bildir()
        {
            if (dinlenen == null || !dinlenen.Bagli) return;
            var no = (short)arac.ParkYeri;
            dinlenen.OzelGonder(OnlineSistemi.Hepsi, new[] { Paket, (byte)(kaput.Acik ? 1 : 0), (byte)(bagaj.Acik ? 1 : 0), (byte)(tavan.Acik ? 1 : 0), (byte)no, (byte)(no >> 8) });
        }

        void Geldi(ulong kimden, byte[] veri)
        {
            if (veri.Length != 6 || veri[0] != Paket || (short)(veri[4] | veri[5] << 8) != arac.ParkYeri || hasar.Hasarli) return;
            tavan.Ayarla(veri[3] == 1);
            if (!KapakOynar) return;
            kaput.Ayarla(veri[1] == 1);
            bagaj.Ayarla(veri[2] == 1);
        }
    }
}
