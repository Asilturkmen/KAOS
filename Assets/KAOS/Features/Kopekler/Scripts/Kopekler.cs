using System;
using System.Collections.Generic;
using System.IO;
using Kaos.Araclar;
using Kaos.Online;
using UnityEngine;

namespace Kaos.Kopekler
{
    /// <summary>
    /// Haritadaki bütün köpekler. Tek başınayken akıl burada çalışır; odadayken yalnızca kuranda çalışır, o da herkese yerlerini
    /// bildirir. Ölen köpek yarım saat sonra yuvasında yeniden doğar.
    /// </summary>
    [DefaultExecutionOrder(60)]
    public class Kopekler : MonoBehaviour, IKillerName
    {
        /// <summary>Paketin ikinci baytı: aynı kapıyı kullanan kumarhane bu numarada masa bulamayıp geçer.</summary>
        const byte Bizim = 255;
        enum Tur : byte { Durum = 100, Hasar, Isirik, Firlatma }

        const float DogmaSuresi = 30f * 60f, LesSuresi = 90f, DogmaUzakligi = 45f;
        const float IsirikHasari = 9f, KaraIsirik = 22f, AracHasari = 3f;
        string IKillerName.KillerName => "Köpekler";
        const float FirlatmaHizi = 21.9f;   // m/s yukarı: yaklaşık on sekiz metre
        const float Aralik = 0.1f, TamAralik = 1.5f;
        const int Boy = 14;

        [SerializeField] Kopek prefab;
        [SerializeField, Tooltip("Tek başına gezen kara köpek ve yuvası.")] Kopek karaPrefab;
        [SerializeField] Vector3 karaYuva;
        [SerializeField, Tooltip("Yuvalar: x, y, z ve oradaki köpek sayısı")] Vector4[] yuvalar;

        readonly List<Kopek> kopekler = new();
        readonly HashSet<Collider> govdeler = new();
        readonly Dictionary<ulong, Av> avlar = new();
        readonly List<ulong> silinecek = new();
        readonly KopekTamponu tampon = new();
        OnlineSistemi ag;
        float taramaSaati, gondermeSaati, tamSaati;
        int sira;
        bool dinliyor;
        GUIStyle yazi;

        public static Kopekler Ornek { get; private set; }
        /// <summary>Köpeklerin aklı bu bilgisayarda mı?</summary>
        public bool Patron { get; private set; } = true;
        public IReadOnlyList<Kopek> Hepsi => kopekler;
        public IReadOnlyDictionary<ulong, Av> Avlar => avlar;
        public Av BenimAvim => avlar.TryGetValue(Ben, out var a) ? a : null;
        ulong Ben => ag != null && ag.Bagli ? ag.Kimligim : 0;

        public bool KopekMi(Collider c) => govdeler.Contains(c);
        /// <summary>Tünel ve kumarhane: silah yasak olduğu için köpekler de inmez.</summary>
        public static bool YerAlti(Vector3 p) => p.y < Kampus.KampusKotu.Yukseklik(p) - 1.2f;

        void Awake() => Ornek = this;

        void OnDestroy()
        {
            if (dinliyor && ag != null) ag.OzelGeldi -= Geldi;
        }

        void Baslat()
        {
            foreach (var y in yuvalar)
                for (var i = 0; i < Mathf.RoundToInt(y.w); i++)
                {
                    var yer = new Vector3(y.x, y.y, y.z) + Quaternion.Euler(0f, i * 137f, 0f) * Vector3.forward * (i == 0 ? 0f : 2.2f + i * 0.5f);
                    Dogur(prefab, yer + Vector3.up * Kampus.KampusKotu.Yukseklik(yer));
                }
            if (karaPrefab != null) Dogur(karaPrefab, karaYuva + Vector3.up * Kampus.KampusKotu.Yukseklik(karaYuva));
        }

        void Dogur(Kopek tur, Vector3 yer)
        {
            if (Physics.Raycast(yer + Vector3.up * 1.5f, Vector3.down, out var h, 5f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) yer = h.point;
            var k = Instantiate(tur, yer, Quaternion.identity, transform);
            k.name = $"Kopek {kopekler.Count}";
            k.Kur(this, (byte)kopekler.Count, yer);
            foreach (var c in k.Carpisma) govdeler.Add(c);
            kopekler.Add(k);
        }

        void Update()
        {
            var oyuncu = KaosPlayer.Local;
            if (oyuncu == null || Time.timeSinceLevelLoad < 1f) return;   // bina ve zeminler yerleşsin
            if (kopekler.Count == 0) Baslat();
            AgaBak();

            var dt = Time.deltaTime;
            if (Patron) Yonet(oyuncu, dt);
            else foreach (var k in kopekler) k.AgdaTasi(dt);

            var kam = Camera.main != null ? Camera.main.transform.position : oyuncu.transform.position;
            foreach (var k in kopekler) k.Goster(Vector3.Distance(kam, k.transform.position), kam, dt);
        }

        void FixedUpdate()
        {
            tampon.Isle(kopekler, Time.fixedDeltaTime);
            var a = Arac.Surulen;
            if (a == null || a.Fizik == null) return;
            var hiz = a.Fizik.Govde.linearVelocity;
            foreach (var k in kopekler) k.AracaBak(a, hiz);
        }

        void Yonet(KaosPlayer oyuncu, float dt)
        {
            if (Time.time >= taramaSaati)
            {
                taramaSaati = Time.time + 0.1f;
                AvlariTazele(oyuncu);
                // her köpek saniyede yaklaşık üç kez bakar
                for (var i = 0; i < kopekler.Count; i++) if ((i + sira) % 3 == 0 || kopekler[i].Durum is Kopek.Hal.Kovaliyor or Kopek.Hal.Asili) kopekler[i].Dusun();
                sira++;
            }
            foreach (var k in kopekler)
            {
                if (k.Canli)
                {
                    // sakin köpek yalnızca yakında biri varken gezinir
                    if (k.Durum is Kopek.Hal.Kovaliyor or Kopek.Hal.Asili || Yakin(k.transform.position, 160f)) k.Yurut(dt);
                    continue;
                }
                var gecen = Time.time - k.OlumSaati;
                if (k.Durum == Kopek.Hal.Olu && gecen > LesSuresi) k.Kaldir();
                if (gecen > DogmaSuresi && !Yakin(k.Yuva, DogmaUzakligi)) k.Dogur();
            }
            if (ag != null && ag.Bagli && ag.Digerleri.Count > 0 && Time.time >= gondermeSaati)
            {
                gondermeSaati = Time.time + Aralik;
                Gonder();
            }
        }

        /// <summary>Tamponda kimsenin tutmadığı, köpeğe en yakın yer. Yoksa -1.</summary>
        public int BosKanca(Arac arac, Vector3 yer)
        {
            var en = -1;
            var uzak = float.MaxValue;
            for (var i = 0; i < KopekTamponu.KancaSayisi; i++)
            {
                var dolu = false;
                foreach (var k in kopekler) dolu |= k.Canli && k.Tampon == arac && k.Kanca == i;
                var u = (KopekTamponu.Yer(arac, i) - yer).sqrMagnitude;
                if (dolu || u >= uzak) continue;
                uzak = u;
                en = i;
            }
            return en;
        }

        void OnGUI()
        {
            if (Event.current.type != EventType.Repaint || Arac.Surulen == null || !tampon.Cekiliyor(Arac.Surulen)) return;
            yazi ??= new GUIStyle(GUI.skin.label) { fontSize = 18, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
            var olcek = Screen.height / 720f;
            GUI.matrix = Matrix4x4.Scale(new Vector3(olcek, olcek, 1f));
            var yer = new Rect(Screen.width / olcek / 2f - 210f, 92f, 420f, 36f);
            GUI.DrawTexture(yer, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, new Color(0.55f, 0.08f, 0.05f, 0.8f), 0f, 8f);
            GUI.Label(yer, "Köpekler tampona asıldı! İn ve onları vur", yazi);
        }

        void AvlariTazele(KaosPlayer oyuncu)
        {
            silinecek.Clear();
            foreach (var id in avlar.Keys) silinecek.Add(id);
            Yaz(Ben, Arac.Surulen != null ? Arac.Surulen.transform.position : oyuncu.transform.position, Arac.Surulen);
            if (ag != null && ag.Bagli)
                foreach (var (id, u) in ag.Digerleri)
                {
                    if (u == null) continue;
                    var arac = u.transform.parent != null ? u.GetComponentInParent<Arac>() : null;
                    Yaz(id, arac != null ? arac.transform.position : u.transform.position, arac);
                }
            foreach (var id in silinecek) avlar.Remove(id);
        }

        void Yaz(ulong id, Vector3 yer, Arac arac)
        {
            silinecek.Remove(id);
            if (!avlar.TryGetValue(id, out var a)) avlar[id] = a = new Av(id);
            a.Guncelle(yer, arac);
        }

        public bool Yakin(Vector3 yer, float uzak)
        {
            foreach (var a in avlar.Values) if ((a.Yer - yer).sqrMagnitude < uzak * uzak) return true;
            return false;
        }

        /// <summary>Bu noktayı gören bir oyuncu var mı? Ötekilerin nereye baktığı bilinmediği için onlarda yalnızca araya bakılır.</summary>
        public bool Goren(Vector3 yer)
        {
            var ust = yer + Vector3.up * 0.7f;
            foreach (var a in avlar.Values)
            {
                if ((a.Yer - yer).sqrMagnitude > 140f * 140f) continue;
                if (a.Kimlik == Ben && Camera.main != null)
                {
                    var p = Camera.main.WorldToViewportPoint(ust);
                    if (p.z < 0f || p.x < -0.15f || p.x > 1.15f || p.y < -0.3f || p.y > 1.3f) continue;
                }
                if (!Physics.Linecast(a.Goz + Vector3.up * 0.3f, ust, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) return true;
            }
            return false;
        }

        // ------------------------------------------------------------ ısırık
        /// <summary>Patronda: köpek avını ısırdı. Hasarı avın kendi bilgisayarı uygular.</summary>
        public void Isirdi(Kopek k, Av av, bool araba)
        {
            var tur = (byte)(araba ? 1 : k.Kara ? 2 : 0);
            if (av.Kimlik == Ben) Isiril(tur);
            else ag.OzelGonder(av.Kimlik, new[] { (byte)Tur.Isirik, Bizim, tur });
        }

        /// <summary>Patronda: kara köpek tuttuğu aracı savurdu. Herkes ezilmeyi gösterir, kuvveti aracın sahibi uygular.</summary>
        public void Firlat(Kopek k, Arac arac)
        {
            var yan = UnityEngine.Random.value < 0.5f ? -1 : 1;
            Savrul(k, arac, yan);
            if (ag == null || !ag.Bagli || ag.Digerleri.Count == 0) return;
            var veri = new byte[6];
            veri[0] = (byte)Tur.Firlatma;
            veri[1] = Bizim;
            veri[2] = k.No;
            veri[3] = (byte)(yan > 0 ? 1 : 0);
            BitConverter.GetBytes((short)arac.ParkYeri).CopyTo(veri, 4);
            ag.OzelGonder(OnlineSistemi.Hepsi, veri);
        }

        void Savrul(Kopek k, Arac arac, int yan)
        {
            k.SavurGoster();
            var t = arac.transform;
            // dişin geçtiği arka taraf içine çöker; can azalmaz
            var hasar = arac.GetComponent<AracHasar>();
            if (hasar != null)
            {
                var arka = t.InverseTransformPoint(k.transform.position + Vector3.up * 0.7f);
                hasar.Vur(arka, Vector3.forward, 0.8f, new Vector3(0.55f, 0f, 0f));
                hasar.Vur(new Vector3(yan * 3f, 1f, arka.z * 0.45f), new Vector3(-yan, -0.15f, 0.1f).normalized, 0.6f);
            }
            AracDunya.Instance.Ses.Carpma(t.position, 1f);
            if (arac.Fizik.Govde.isKinematic) return;
            // havada yaklaşık bir tam yan takla (ölçüldü)
            var ileri = Vector3.ProjectOnPlane(t.forward, Vector3.up).normalized;
            var sag = Vector3.Cross(Vector3.up, ileri);
            arac.Firlat(Vector3.up * FirlatmaHizi + sag * (yan * 4.5f) + ileri * 2f, ileri * (-yan * 3.6f) + sag * 0.25f, 7f);
        }

        void Isiril(byte tur)
        {
            var oyuncu = KaosPlayer.Local;
            if (oyuncu == null) return;
            if (tur == 1)
            {
                // araba yalnızca hasarlanır, köpek onu patlatamaz
                var c = Arac.Surulen != null ? Arac.Surulen.Can : null;
                if (c != null && c.Current > AracHasari + 1f) c.TakeDamage(AracHasari, gameObject);
            }
            else if (Arac.Surulen == null) oyuncu.Health.TakeDamage(tur == 2 ? KaraIsirik : IsirikHasari, gameObject);
        }

        // ------------------------------------------------------------ ağ
        void AgaBak()
        {
            if (ag == null)
            {
                ag = OnlineSistemi.Ornek;
                if (ag == null) return;
                ag.OzelGeldi += Geldi;
                dinliyor = true;
            }
            var patron = !ag.Bagli || ag.OdaSahibi;
            if (patron == Patron) return;
            Patron = patron;
            avlar.Clear();
            // odadan ayrıldım: köpekler kaldıkları yerden, sakin devam eder
            if (patron) foreach (var k in kopekler) k.Birak();
        }

        void Gonder()
        {
            var tam = Time.time >= tamSaati;
            if (tam) tamSaati = Time.time + TamAralik;
            var veri = new List<Kopek>();
            foreach (var k in kopekler) if (tam || k.Durum is Kopek.Hal.Kovaliyor or Kopek.Hal.Asili) veri.Add(k);
            for (var bas = 0; bas < veri.Count; bas += 60)
            {
                var n = Mathf.Min(60, veri.Count - bas);
                var s = new MemoryStream(3 + n * Boy);
                using var y = new BinaryWriter(s);
                y.Write((byte)Tur.Durum);
                y.Write(Bizim);
                y.Write((byte)n);
                for (var i = 0; i < n; i++)
                {
                    var k = veri[bas + i];
                    var p = k.transform.position;
                    y.Write(k.No);
                    y.Write((byte)k.Durum);
                    // tampondakinin yeri araca bağlıdır: yer yerine aracın numarası ve tampondaki sırası gider
                    var asili = k.Durum == Kopek.Hal.Asili && k.Tampon != null;
                    y.Write(asili ? (short)k.Tampon.ParkYeri : (short)Mathf.Clamp(Mathf.RoundToInt(p.x * 25f), short.MinValue, short.MaxValue));
                    y.Write(asili ? (short)k.Kanca : (short)Mathf.Clamp(Mathf.RoundToInt(p.y * 100f), short.MinValue, short.MaxValue));
                    y.Write((short)Mathf.Clamp(Mathf.RoundToInt(p.z * 25f), short.MinValue, short.MaxValue));
                    y.Write((ushort)(Mathf.Repeat(k.transform.eulerAngles.y, 360f) / 360f * 65535f));
                    y.Write((byte)Mathf.Clamp(Mathf.RoundToInt(k.Hiz * 16f), 0, 255));
                    y.Write(k.IsirikSayisi);
                    y.Write((ushort)(Mathf.Clamp01(k.Can.Current / k.Can.Max) * 65535f));
                }
                ag.OzelGonder(OnlineSistemi.Hepsi, s.ToArray());
            }
        }

        public void HasarBildir(Kopek k, float miktar)
        {
            var veri = new byte[7];
            veri[0] = (byte)Tur.Hasar;
            veri[1] = Bizim;
            veri[2] = k.No;
            BitConverter.GetBytes(miktar).CopyTo(veri, 3);
            ag.OzelGonder(Unity.Netcode.NetworkManager.ServerClientId, veri);
        }

        void Geldi(ulong kimden, byte[] b)
        {
            if (b.Length < 3 || b[1] != Bizim || kopekler.Count == 0) return;
            var patrondan = !Patron && kimden == Unity.Netcode.NetworkManager.ServerClientId;
            switch ((Tur)b[0])
            {
                case Tur.Durum when patrondan && b.Length == 3 + b[2] * Boy:
                    for (var i = 3; i < b.Length; i += Boy)
                    {
                        if (b[i] >= kopekler.Count || b[i + 1] > (byte)Kopek.Hal.Asili) continue;
                        if (b[i + 1] == (byte)Kopek.Hal.Asili)
                        {
                            var arac = ag.AracBul(BitConverter.ToInt16(b, i + 2));
                            var kanca = BitConverter.ToInt16(b, i + 4);
                            if (arac != null && kanca >= 0 && kanca < KopekTamponu.KancaSayisi) kopekler[b[i]].AgdanAsildi(arac, kanca, b[i + 11], BitConverter.ToUInt16(b, i + 12) / 65535f);
                            continue;
                        }
                        var yer = new Vector3(BitConverter.ToInt16(b, i + 2) / 25f, BitConverter.ToInt16(b, i + 4) / 100f, BitConverter.ToInt16(b, i + 6) / 25f);
                        kopekler[b[i]].AgdanGeldi(yer, BitConverter.ToUInt16(b, i + 8) / 65535f * 360f, b[i + 10] / 16f, (Kopek.Hal)b[i + 1], b[i + 11], BitConverter.ToUInt16(b, i + 12) / 65535f);
                    }
                    break;
                case Tur.Hasar when Patron && b.Length == 7 && b[2] < kopekler.Count:
                    var miktar = BitConverter.ToSingle(b, 3);
                    if (miktar > 0f && miktar < 1000f) kopekler[b[2]].UzaktanVuruldu(avlar.TryGetValue(kimden, out var a) ? a : null, miktar);
                    break;
                case Tur.Isirik when patrondan:
                    Isiril(b[2]);
                    break;
                case Tur.Firlatma when patrondan && b.Length == 6 && b[2] < kopekler.Count:
                    var no = BitConverter.ToInt16(b, 4);
                    var savrulan = Arac.Surulen != null && Arac.Surulen.ParkYeri == no ? Arac.Surulen : ag.AracBul(no);
                    if (savrulan != null) Savrul(kopekler[b[2]], savrulan, b[3] == 1 ? 1 : -1);
                    break;
            }
        }
    }
}
