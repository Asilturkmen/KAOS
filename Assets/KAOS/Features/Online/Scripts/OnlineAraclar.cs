using System;
using System.Collections.Generic;
using Kaos.Araclar;
using Unity.Netcode;
using UnityEngine;
using Object = UnityEngine.Object;

namespace Kaos.Online
{
    /// <summary>Bir aracın ağdan giden anlık hâli.</summary>
    public struct AracDurumu
    {
        public short No;
        public Vector3 Yer;
        public Vector3 Hiz;
        public Quaternion Yon;
        public float Direksiyon;
        public float Can;
        public bool Suruluyor;
        public bool Korna;
        public bool Yandi;

        public void Yaz(FastBufferWriter y)
        {
            y.WriteValueSafe(No);
            y.WriteValueSafe(Yer);
            y.WriteValueSafe(Hiz);
            y.WriteValueSafe(Yon.eulerAngles);
            y.WriteValueSafe(Direksiyon);
            y.WriteValueSafe(Can);
            y.WriteValueSafe((byte)((Suruluyor ? 1 : 0) | (Korna ? 2 : 0) | (Yandi ? 4 : 0)));
        }

        public static bool Oku(FastBufferReader o, out AracDurumu d)
        {
            d = default;
            o.ReadValueSafe(out d.No);
            o.ReadValueSafe(out d.Yer);
            o.ReadValueSafe(out d.Hiz);
            o.ReadValueSafe(out Vector3 aci);
            o.ReadValueSafe(out d.Direksiyon);
            o.ReadValueSafe(out d.Can);
            o.ReadValueSafe(out byte b);
            d.Suruluyor = (b & 1) != 0;
            d.Korna = (b & 2) != 0;
            d.Yandi = (b & 4) != 0;
            if (!OyuncuDurumu.Saglam(aci)) return false;
            d.Yon = Quaternion.Euler(aci);
            return OyuncuDurumu.Saglam(d.Yer) && OyuncuDurumu.Saglam(d.Hiz) && OyuncuDurumu.Saglam(d.Direksiyon) && OyuncuDurumu.Saglam(d.Can);
        }
    }

    /// <summary>
    /// Araçların eşitlenmesi. Dokunulmamış park araçları gönderilmez, onlar zaten herkeste aynıdır. Bir araca ilk binen, vuran
    /// ya da çarpan onun sahibi olur: fiziği onda hesaplanır, diğerlerinde kopyası gösterilir. Araç numarası park yeridir, F1 -1'dir.
    /// Sahiplik çakışırsa süren kazanır, ikisi de aynıysa küçük kimlik.
    /// </summary>
    public class OnlineAraclar
    {
        class Kayit
        {
            public short no;
            public Arac arac;
            public bool benim;
            public ulong sahip;
            public AracDurumu son;
            public float paket, sonraki, sonVurus = -99f, giden = -99f, gidenCan;
            public bool gidenYandi;
            public Vector3 uygulanan;
            public AudioSource motor, korna;
            public Action<float, GameObject> dinleyici;
        }

        const short F1No = -1;
        const float HareketliAralik = 1f / 20f, DuranAralik = 1f, SahipsizSure = 5f;

        readonly OnlineSistemi sistem;
        readonly Dictionary<short, Kayit> kayitlar = new();
        readonly List<Kayit> gecici = new();
        Arac f1;
        Vector3 f1Yeri;
        float taramaSaati;
        bool bastir, f1Arandi;

        public OnlineAraclar(OnlineSistemi sistem) => this.sistem = sistem;

        static AracDunya Dunya => AracDunya.Instance;

        /// <summary>Başkasının sürdüğü ya da bıraktığı araç, eşitlenmiyorsa null.</summary>
        public Arac Bul(short no) => kayitlar.TryGetValue(no, out var k) && k.arac != null && k.arac.gameObject.activeInHierarchy ? k.arac : null;

        // ------------------------------------------------------------ sahip olduklarım
        public void Guncelle()
        {
            if (Dunya == null) return;
            F1Bul();
            if (Arac.Surulen != null) Sahiplen(Arac.Surulen);
            if (OzelAraclar.Benim != null && !kayitlar.ContainsKey((short)OzelAraclar.Benim.ParkYeri)) Sahiplen(OzelAraclar.Benim);
            // gezen araçlar odayı kuranındır: kopyaları herkes görür
            if (sistem.OdaSahibi && TrafikAraclari.Hepsi != null)
                foreach (var a in TrafikAraclari.Hepsi)
                    if (!kayitlar.ContainsKey((short)a.ParkYeri)) Sahiplen(a);
            if (Time.time >= taramaSaati)
            {
                taramaSaati = Time.time + 0.2f;
                Tara();
            }

            gecici.Clear();
            gecici.AddRange(kayitlar.Values);
            foreach (var k in gecici)
            {
                if (k.benim) Bildir(k);
                else Izle(k);
            }
        }

        void F1Bul()
        {
            if (f1Arandi) return;
            f1Arandi = true;
            foreach (var a in Object.FindObjectsByType<Arac>())
            {
                if (a.ParkYeri != F1No) continue;
                f1 = a;
                f1Yeri = a.transform.position;
                return;
            }
        }

        void Tara()
        {
            foreach (var a in Dunya.Gercekler)
                if (!kayitlar.ContainsKey((short)a.ParkYeri) && Degisti(a)) { Sahiplen(a); break; }   // liste değişebilir, kalanı sonraki taramada
            foreach (var s in OzelAraclar.Sabit)
                if (!kayitlar.ContainsKey(s.Key) && Degisti(s.Value)) { Sahiplen(s.Value); break; }
            if (f1 == null || kayitlar.ContainsKey(F1No)) return;
            if (Degisti(f1) || (f1.transform.position - f1Yeri).sqrMagnitude > 1f) Sahiplen(f1);
        }

        static bool Degisti(Arac a) => a.Calindi || a.Yandi || a.Can.Current < a.Can.Max || a.Fizik.Govde.linearVelocity.sqrMagnitude > 1f;

        public void Al(Arac a) => Sahiplen(a);

        /// <summary>Kimsenin sürmediği aracı başka bir oyuncu yanına çağırdı: artık onundur.</summary>
        public void Devret(short no, ulong kime)
        {
            if (!kayitlar.TryGetValue(no, out var k) || k.arac == null || k.arac == Arac.Surulen) return;
            if (k.benim)
            {
                k.benim = false;
                k.son = new AracDurumu { No = no, Yer = k.arac.transform.position, Yon = k.arac.transform.rotation, Can = k.arac.Can.Current };
                Kopyala(k, k.son);
            }
            k.sahip = kime;
            k.paket = Time.unscaledTime;
        }

        void Sahiplen(Arac a)
        {
            var no = (short)a.ParkYeri;
            if (!kayitlar.TryGetValue(no, out var k)) k = Ekle(no, a);
            if (k.benim) return;
            SerbestBirak(k);
            k.benim = true;
            k.sahip = sistem.Kimligim;
            k.sonraki = 0f;
        }

        Kayit Ekle(short no, Arac a)
        {
            var k = new Kayit { no = no, arac = a };
            k.dinleyici = (miktar, kaynak) => Vuruldu(k, miktar, kaynak);
            a.Can.Damaged += k.dinleyici;
            kayitlar[no] = k;
            return k;
        }

        void Bildir(Kayit k)
        {
            var a = k.arac;
            // Park yerine dönen (havuza giren) araç artık eşitlenmez
            if (k.no >= 0 && (!a.gameObject.activeSelf || a.ParkYeri != k.no))
            {
                Cikar(k);
                sistem.AracBittiGonder(k.no);
                return;
            }
            // canı değişen araç, dursa bile bir saniye beklemeden bildirilir
            var degisti = a.Yandi != k.gidenYandi || !Mathf.Approximately(a.Can.Current, k.gidenCan);
            if (Time.unscaledTime < (degisti ? Mathf.Min(k.sonraki, k.giden + HareketliAralik) : k.sonraki)) return;
            (k.giden, k.gidenCan, k.gidenYandi) = (Time.unscaledTime, a.Can.Current, a.Yandi);
            var hiz = a.Fizik.Govde.linearVelocity;
            var suruluyor = a == Arac.Surulen;
            k.sonraki = Time.unscaledTime + (suruluyor || hiz.sqrMagnitude > 0.01f ? HareketliAralik : DuranAralik);
            sistem.AracGonder(new AracDurumu
            {
                No = k.no,
                Yer = a.transform.position,
                Hiz = hiz,
                Yon = a.transform.rotation,
                Direksiyon = a.Fizik.Direksiyon,
                Can = a.Can.Current,
                Suruluyor = suruluyor,
                Korna = a.KornaCaliyor,
                Yandi = a.Yandi,
            });
        }

        // ------------------------------------------------------------ kopyalar
        void Izle(Kayit k)
        {
            var sessiz = Time.unscaledTime - k.paket;
            Seslendir(k, sessiz < 1f);
            // Garajdan çağrılan boş F1 yerinden zıplar: çağıran yeni sahibidir
            if (k.no == F1No && !k.son.Suruluyor && (k.arac.transform.position - k.uygulanan).sqrMagnitude > 4f)
            {
                Sahiplen(k.arac);
                return;
            }
            if (sessiz < SahipsizSure) return;
            // Sahibi gitti: aracı odayı kuran üstlenir, o da yoksa park yerine döner
            if (sistem.OdaSahibi) Sahiplen(k.arac);
            else if (sessiz > SahipsizSure * 2f) Kaldir(k);
        }

        public void Geldi(ulong kimden, AracDurumu d)
        {
            if (Dunya == null) return;
            F1Bul();
            if (!kayitlar.TryGetValue(d.No, out var k))
            {
                var a = OzelAraclar.Sabit.TryGetValue(d.No, out var sabit) ? sabit : d.No == F1No ? f1 : d.No <= TrafikAraclari.Ilk ? TrafikAraclari.Bul?.Invoke(d.No) : d.No < F1No ? OzelAraclar.Bul?.Invoke(d.No) : Dunya.GercekYap(d.No);
                if (a == null) return;
                k = Ekle(d.No, a);
                k.sahip = kimden;
                Kopyala(k, d);
                if (d.Yandi && sistem.YeniGirdim) k.arac.EnkazOl();   // ben gelmeden patlamış
            }
            else if (k.benim)
            {
                var suruyorum = k.arac == Arac.Surulen;
                if (suruyorum != d.Suruluyor ? suruyorum : sistem.Kimligim < kimden) return;
                if (suruyorum) k.arac.In();
                k.benim = false;
                k.sahip = kimden;
                Kopyala(k, d);
            }
            else if (k.sahip != kimden)
            {
                var taze = Time.unscaledTime - k.paket < 2f;
                if (taze && (k.son.Suruluyor != d.Suruluyor ? k.son.Suruluyor : k.sahip < kimden)) return;
                k.sahip = kimden;
            }

            // az önce ben vurduysam sahibinin vuruştan önce yolladığı paket gelebilir, aracı diriltmesin
            if (k.arac.Yandi && d.Can > 0f && Time.time - k.sonVurus > 1.5f) Yenile(k, d);
            k.son = d;
            k.paket = Time.unscaledTime;
            k.arac.Mesgul = d.Suruluyor;
            CaniEsitle(k, d.Can);
            k.arac.SahibineUy(d.Yandi, d.Can > 0f && Time.time - k.sonVurus > 0.5f);
        }

        void Kopyala(Kayit k, AracDurumu d)
        {
            var g = k.arac.Fizik.Govde;
            Dunya.Uzaktan.Add(k.arac);
            k.arac.Mesgul = d.Suruluyor;
            g.collisionDetectionMode = CollisionDetectionMode.Discrete;
            g.isKinematic = true;
            g.interpolation = RigidbodyInterpolation.Interpolate;
            Isinla(k, d.Yer, d.Yon);
        }

        static void Isinla(Kayit k, Vector3 yer, Quaternion yon)
        {
            var g = k.arac.Fizik.Govde;
            k.arac.transform.SetPositionAndRotation(yer, yon);
            g.position = k.uygulanan = yer;
            g.rotation = yon;
        }

        /// <summary>Yanmış kopyanın yerine sağlamı geldi.</summary>
        void Yenile(Kayit k, AracDurumu d)
        {
            if (k.no == F1No || OzelAraclar.Sabit.ContainsKey(k.no)) k.arac.Kur(null, d.Yer, d.Yon);
            else if (k.no <= TrafikAraclari.Ilk) TrafikAraclari.Kur?.Invoke(k.arac, d.Yer, d.Yon);
            else if (k.no < F1No) OzelAraclar.Kur?.Invoke(k.arac, d.Yer, d.Yon);
            else
            {
                var no = k.no;
                var sahip = k.sahip;
                Kaldir(k);
                var a = Dunya.GercekYap(no);
                k.arac = a;
                k.sahip = sahip;
                a.Can.Damaged += k.dinleyici;
                kayitlar[no] = k;
            }
            Kopyala(k, d);
        }

        public void Fizik()
        {
            foreach (var k in kayitlar.Values)
            {
                if (k.benim || k.arac == null || !k.arac.Fizik.Govde.isKinematic) continue;
                var g = k.arac.Fizik.Govde;
                k.arac.Fizik.Direksiyon = k.son.Direksiyon;
                // Çağrılan F1'i Izle fark etsin diye beklenmedik yer değişimine dokunma
                if (k.no == F1No && !k.son.Suruluyor && (g.position - k.uygulanan).sqrMagnitude > 4f) continue;
                var hedef = k.son.Yer + k.son.Hiz * Mathf.Min(Time.unscaledTime - k.paket, 0.25f);
                if ((hedef - g.position).sqrMagnitude > 144f)
                {
                    Isinla(k, hedef, k.son.Yon);
                    continue;
                }
                var oran = 1f - Mathf.Exp(-14f * Time.fixedDeltaTime);
                // Hızla giden araç geride kalmasın: önce kendi hızıyla ilerlet, sonra farkı kapat
                k.uygulanan = Vector3.Lerp(g.position + k.son.Hiz * Time.fixedDeltaTime, hedef, oran);
                g.MovePosition(k.uygulanan);
                g.MoveRotation(Quaternion.Slerp(g.rotation, k.son.Yon, oran));
            }
        }

        // ------------------------------------------------------------ can
        void CaniEsitle(Kayit k, float yeni)
        {
            var can = k.arac.Can;
            if (Time.time - k.sonVurus < 0.5f || Mathf.Approximately(yeni, can.Current)) return;
            bastir = k.arac.UzaktanHasar = true;
            if (yeni > can.Current) can.ResetHealth();
            can.TakeDamage(can.Current - yeni);
            bastir = k.arac.UzaktanHasar = false;
        }

        void Vuruldu(Kayit k, float miktar, GameObject kaynak)
        {
            if (bastir || k.benim || KaosPlayer.Local == null || kaynak != KaosPlayer.Local.gameObject) return;
            k.sonVurus = Time.time;
            sistem.AracHasariGonder(k.sahip, k.no, miktar);
        }

        public void HasarGeldi(short no, float miktar)
        {
            if (kayitlar.TryGetValue(no, out var k) && k.benim) k.arac.Can.TakeDamage(miktar);
        }

        // ------------------------------------------------------------ ezik
        /// <summary>Bu aracı ben mi yönetiyorum? Henüz kimsenin olmayan park aracı ezilince benim olur.</summary>
        public bool Benimki(Arac a)
        {
            if (kayitlar.TryGetValue((short)a.ParkYeri, out var k)) return k.benim;
            Sahiplen(a);
            return true;
        }

        public void EzikGeldi(short no, in Darbe e)
        {
            Arac a = null;
            if (kayitlar.TryGetValue(no, out var k)) a = k.benim ? null : k.arac;
            else if (Dunya != null && no >= 0) a = Dunya.GercekYap(no);
            if (a == null || a == Arac.Surulen || a.Yandi) return;
            var hasar = a.GetComponent<AracHasar>();
            if (hasar != null) hasar.Vur(e.Yer, e.Yon, e.Siddet, e.Yayilim, e.Savrulma);
        }

        // ------------------------------------------------------------ bırakma
        public void Bitti(ulong kimden, short no)
        {
            if (kayitlar.TryGetValue(no, out var k) && !k.benim && k.sahip == kimden) Kaldir(k);
        }

        /// <summary>Aracı yeniden bu bilgisayarın fiziğine verir.</summary>
        void SerbestBirak(Kayit k)
        {
            SesiKapat(k);
            var a = k.arac;
            if (a == null) return;
            if (Dunya != null) Dunya.Uzaktan.Remove(a);
            a.Mesgul = false;
            a.Fizik.Direksiyon = a == Arac.Surulen ? a.Fizik.Direksiyon : 0f;
            if (!a.Fizik.Govde.isKinematic) return;
            a.Fizik.Govde.isKinematic = false;
            if (a == Arac.Surulen)
            {
                a.Fizik.Govde.collisionDetectionMode = CollisionDetectionMode.ContinuousDynamic;
                a.Fizik.Govde.WakeUp();
            }
            else a.Fizik.Govde.interpolation = RigidbodyInterpolation.None;
        }

        void Cikar(Kayit k)
        {
            SerbestBirak(k);
            if (k.arac != null) k.arac.Can.Damaged -= k.dinleyici;
            kayitlar.Remove(k.no);
            if (k.no == F1No && f1 != null) f1Yeri = f1.transform.position;
        }

        /// <summary>Kopyayı eşitlemeden çıkarır ve park yerine döndürür.</summary>
        void Kaldir(Kayit k)
        {
            Cikar(k);
            if (k.no >= 0 && k.arac != null && k.arac != Arac.Surulen) Dunya.ParkaDondur(k.arac);
        }

        public void Temizle()
        {
            gecici.Clear();
            gecici.AddRange(kayitlar.Values);
            foreach (var k in gecici) if (k.arac != null) Cikar(k);
            kayitlar.Clear();
        }

        // ------------------------------------------------------------ ses
        void Seslendir(Kayit k, bool taze)
        {
            var a = k.arac;
            if (!k.son.Suruluyor || !taze || a.Yandi)
            {
                SesiKapat(k);
                return;
            }
            if (k.motor == null)
            {
                k.motor = Kaynak(a, a.MotorSesi);
                k.korna = Kaynak(a, a.Korna);
                k.motor.Play();
            }
            var oran = Mathf.Clamp01(k.son.Hiz.magnitude / Mathf.Max(1f, a.Fizik.AzamiHiz));
            k.motor.volume = Mathf.Lerp(0.3f, 0.6f, oran);
            k.motor.pitch = Mathf.Lerp(a.MotorPerdesi.x, a.MotorPerdesi.y, Mathf.Sqrt(oran));
            k.korna.volume = 0.75f;
            if (k.son.Korna && !k.korna.isPlaying) k.korna.Play();
            else if (!k.son.Korna && k.korna.isPlaying) k.korna.Stop();
        }

        static AudioSource Kaynak(Arac a, AudioClip klip)
        {
            var s = new GameObject("Online Ses").AddComponent<AudioSource>();
            s.transform.SetParent(a.transform, false);
            s.playOnAwake = false;
            s.loop = true;
            s.clip = klip;
            s.spatialBlend = 1f;
            s.minDistance = 5f;
            s.maxDistance = 120f;
            s.dopplerLevel = 0f;
            return s;
        }

        static void SesiKapat(Kayit k)
        {
            if (k.motor != null) Object.Destroy(k.motor.gameObject);
            if (k.korna != null) Object.Destroy(k.korna.gameObject);
            k.motor = k.korna = null;
        }
    }
}
