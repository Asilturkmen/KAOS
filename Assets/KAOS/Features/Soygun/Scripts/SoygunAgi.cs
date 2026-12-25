using System.IO;
using UnityEngine;

namespace Kaos.Soygun
{
    /// <summary>Oyuncudan patrona giden istekler.</summary>
    public enum Kom : byte { Kapi, UzaktanKilit, Matkap, Al, Birak, Bagaja, Bagajdan, Darbe, Sat, Kart, KameraVur, AlarmBas, AlarmKapat, BekciOl, BekciBirak, Sok, Kelepce, Cirpin, Omuz, NpcHasar, RusvetNpc, RusvetTeklif, RusvetCevap, Civi, BekciOldurdu }
    /// <summary>Patrondan herkese duyurulan olaylar.</summary>
    public enum Ol : byte { Ses, Goruldu, Kacti, Alarm, AlarmSustu, Bayildi, Yakalandi, Salindi, Kurtarildi, Sok, Hasar, Sersem, Odeme, Hasarlandi, BagajDolu, KartAlindi, KameraGordu, MatkapSikisti, KasaAcildi, Destek, Ihanet, GeceBasladi, BekciOldu, BekciOlmadi, BekciAyrildi, BekciDondu, RusvetTeklif, RusvetSonuc, MaasYandi }
    public enum OdemeTuru : byte { Satis, Maas, Yakalama, Geri, Rusvet }
    public enum SesNo : byte { Telsiz, Kirilma, Birak, KapiKapat, Lastik }

    /// <summary>Paketler. Köpekler gibi ikinci bayt 255'tir: aynı kapıyı kullanan kumarhane bu numarada masa bulamayıp geçer.</summary>
    public partial class Soygun
    {
        const byte Bizim = 255, KomutTuru = 160, OlayTuru = 161, DurumTuru = 162;
        const float Aralik = 0.1f, SakinAralik = 1f;

        readonly MemoryStream tampon = new(900);
        BinaryWriter yazar;
        float gonderSaati;

        bool Kalabalik => ag != null && ag.Bagli && ag.Digerleri.Count > 0;

        void Komut(Kom kom, int a = 0, int b = 0, ulong h = 0, Vector3 v = default)
        {
            if (Patron) { KomutGeldi(Ben, kom, (byte)a, b, h, v); return; }
            using var m = new MemoryStream(28);
            using var y = new BinaryWriter(m);
            y.Write(KomutTuru); y.Write(Bizim); y.Write((byte)kom); y.Write((byte)a); y.Write(b); y.Write(h); Yaz(y, v);
            ag.OzelGonder(Unity.Netcode.NetworkManager.ServerClientId, m.ToArray());
        }

        void Yay(Ol ol, ulong kim, byte a = 0, int b = 0, ulong h = 0, Vector3 v = default, Vector3 w = default)
        {
            if (Kalabalik)
            {
                using var m = new MemoryStream(48);
                using var y = new BinaryWriter(m);
                y.Write(OlayTuru); y.Write(Bizim); y.Write((byte)ol); y.Write(a); y.Write(b); y.Write(kim); y.Write(h); Yaz(y, v); Yaz(y, w);
                ag.OzelGonder(Kaos.Online.OnlineSistemi.Hepsi, m.ToArray());
            }
            OlayGeldi(ol, kim, a, b, h, v, w);
        }

        static void Yaz(BinaryWriter y, Vector3 v) { y.Write(v.x); y.Write(v.y); y.Write(v.z); }
        static Vector3 Oku(BinaryReader o) => new(o.ReadSingle(), o.ReadSingle(), o.ReadSingle());
        static bool Saglam(Vector3 v) => float.IsFinite(v.x) && float.IsFinite(v.y) && float.IsFinite(v.z);

        void Geldi(ulong kimden, byte[] veri)
        {
            if (veri.Length < 3 || veri[1] != Bizim || veri[0] is < KomutTuru or > DurumTuru) return;
            using var o = new BinaryReader(new MemoryStream(veri));
            o.ReadInt16();
            if (veri[0] == KomutTuru)
            {
                if (!Patron || veri.Length != 28) return;
                var kom = (Kom)o.ReadByte();
                var a = o.ReadByte();
                var b = o.ReadInt32();
                var h = o.ReadUInt64();
                var v = Oku(o);
                if (Saglam(v)) KomutGeldi(kimden, kom, a, b, h, v);
                return;
            }
            if (Patron || kimden != Unity.Netcode.NetworkManager.ServerClientId || BenKisi == null) return;
            if (veri[0] == OlayTuru)
            {
                if (veri.Length != 48) return;
                var ol = (Ol)o.ReadByte();
                var a = o.ReadByte();
                var b = o.ReadInt32();
                var kim = o.ReadUInt64();
                var h = o.ReadUInt64();
                OlayGeldi(ol, kim, a, b, h, Oku(o), Oku(o));
                return;
            }
            try { DurumOku(o); }
            catch (EndOfStreamException) { Debug.LogWarning("[Soygun] Yarım durum paketi."); }
        }

        // ------------------------------------------------------------ durum
        void DurumGonder()
        {
            if (!Kalabalik || Time.time < gonderSaati) return;
            var hareketli = false;
            foreach (var k in kisiler) hareketli |= k.Aranma > 0f || k.Hal != KisiHali.Serbest || (k.Yer - transform.position).sqrMagnitude < 150f * 150f;
            foreach (var m in mallar) hareketli |= m.Hal is MalHali.Tasinan or MalHali.Bagajda;
            gonderSaati = Time.time + (hareketli ? Aralik : SakinAralik);
            ag.OzelGonder(Kaos.Online.OnlineSistemi.Hepsi, DurumYaz());
        }

        public byte[] DurumYaz()
        {
            tampon.SetLength(0);
            var y = yazar ??= new BinaryWriter(tampon);
            y.Write(DurumTuru); y.Write(Bizim);
            y.Write(GeceNo);
            y.Write((byte)((GeceAcik ? 1 : 0) | (MatkapSikisti ? 2 : 0) | (byte)Olay << 2 | AliciNo << 5));
            y.Write((byte)Mathf.Clamp(Mathf.CeilToInt(alarmBiter - Time.time), 0, 255));
            y.Write(Bekci);
            y.Write((byte)KirikKamera);
            y.Write((sbyte)KartYeri);
            y.Write((byte)(Matkap < 0f ? 255 : Mathf.Min(200, Mathf.RoundToInt(Matkap * 200f))));
            y.Write(Satilan);
            y.Write((byte)kapilar.Length);
            foreach (var k in kapilar) y.Write((byte)((k.Kilitli ? 4 : 0) | k.Aciklik + 1));

            y.Write((byte)Mathf.Min(kisiler.Count, 12));
            for (var i = 0; i < Mathf.Min(kisiler.Count, 12); i++)
            {
                var k = kisiler[i];
                y.Write(k.Kimlik);
                y.Write((byte)((byte)k.Hal | (k.Ekip ? 4 : 0) | (k.Kart ? 8 : 0)));
                y.Write((byte)Mathf.Clamp(k.Sure * 5f, 0f, 255f));
                y.Write((byte)(Mathf.Clamp01(k.Kelepce) * 255f));
                y.Write((byte)(Mathf.Clamp01(k.Kurtulma) * 255f));
                y.Write((byte)Mathf.Clamp(Mathf.CeilToInt(k.Aranma * 5f), 0, 255));
                y.Write((ushort)Mathf.Min(k.Odul, 60000));
                y.Write((short)Mathf.Clamp(k.SonGorulen.x * 10f, -32000f, 32000f));
                y.Write((short)Mathf.Clamp(k.SonGorulen.z * 10f, -32000f, 32000f));
            }
            var say = 0;
            foreach (var g in guvenlikler) if (g.Hal != GuvenlikHali.Yok) say++;
            y.Write((byte)say);
            foreach (var g in guvenlikler)
            {
                if (g.Hal == GuvenlikHali.Yok) continue;
                var p = transform.InverseTransformPoint(g.transform.position);
                y.Write((byte)(g.No | (byte)g.Hal << 3 | (g.Nisanliyor ? 64 : 0) | (g.Rusvetli ? 128 : 0)));
                y.Write((short)Mathf.Clamp(p.x * 100f, -32000f, 32000f));
                y.Write((short)Mathf.Clamp(p.y * 100f, -32000f, 32000f));
                y.Write((short)Mathf.Clamp(p.z * 100f, -32000f, 32000f));
                y.Write((byte)(Mathf.Repeat(g.transform.eulerAngles.y, 360f) / 360f * 255f));
                y.Write((byte)(Mathf.Clamp01(g.Fark) * 255f));
            }
            y.Write((byte)mallar.Count);
            foreach (var m in mallar)
            {
                y.Write((byte)((byte)m.Tur | (byte)m.Hal << 4));
                y.Write(m.Yeri);
                y.Write(Sira(m.Tasiyan));
                y.Write(Sira(m.Yardimci));
                y.Write((ushort)m.Deger);
                if (m.Hal == MalHali.Bagajda) y.Write(m.Arac);
                if (m.Hal is MalHali.Yerde or MalHali.Bagajda) Yaz(y, m.Konum);
            }
            y.Write((byte)civiler.Count);
            foreach (var (yer, yon) in civiler) { Yaz(y, yer); y.Write(yon); }
            return tampon.ToArray();
        }

        byte Sira(ulong kim)
        {
            for (var i = 0; i < Mathf.Min(kisiler.Count, 12); i++) if (kisiler[i].Kimlik == kim) return (byte)i;
            return 255;
        }

        readonly System.Collections.Generic.List<ulong> gelenler = new();

        public void DurumOku(BinaryReader o)
        {
            var gece = o.ReadByte();
            var b = o.ReadByte();
            GeceAcik = (b & 1) != 0;
            MatkapSikisti = (b & 2) != 0;
            Olay = (GeceOlayi)(b >> 2 & 7);
            AliciNo = Mathf.Min(b >> 5, plan.alicilar.Length - 1);
            var alarm = o.ReadByte();
            alarmBiter = alarm > 0 ? Time.time + alarm : -1f;
            Bekci = o.ReadUInt64();
            KirikKamera = o.ReadByte();
            KartYeri = Mathf.Min(o.ReadSByte(), plan.kartlar.Length - 1);
            var mt = o.ReadByte();
            Matkap = mt == 255 ? -1f : mt / 200f;
            Satilan = o.ReadInt32();
            var n = o.ReadByte();
            for (var i = 0; i < n; i++)
            {
                var d = o.ReadByte();
                if (i >= kapilar.Length || kapilar[i].Tur == KapiTuru.Es) continue;
                var kilit = (d & 4) != 0;
                var acik = (d & 3) - 1;
                if (kapilar[i].Kilitli != kilit || kapilar[i].Aciklik != acik) kapilar[i].Ayarla(kilit, acik, false);
            }

            n = o.ReadByte();
            gelenler.Clear();
            for (var i = 0; i < n; i++)
            {
                var id = o.ReadUInt64();
                gelenler.Add(id);
                var k = Bul(id) ?? new Kisi();
                var d = o.ReadByte();
                k.Hal = (KisiHali)(d & 3);
                k.Ekip = (d & 4) != 0;
                k.Kart = (d & 8) != 0;
                k.Sure = o.ReadByte() / 5f;
                k.Kelepce = o.ReadByte() / 255f;
                k.Kurtulma = o.ReadByte() / 255f;
                k.Aranma = o.ReadByte() / 5f;
                k.Odul = o.ReadUInt16();
                k.SonGorulen = new Vector3(o.ReadInt16() / 10f, 0f, o.ReadInt16() / 10f);
            }

            n = o.ReadByte();
            var var_ = 0;
            for (var i = 0; i < n; i++)
            {
                var d = o.ReadByte();
                var p = new Vector3(o.ReadInt16() / 100f, o.ReadInt16() / 100f, o.ReadInt16() / 100f);
                var yon = o.ReadByte() / 255f * 360f;
                var fark = o.ReadByte() / 255f;
                var no = d & 7;
                if (no >= guvenlikler.Count) continue;
                var_ |= 1 << no;
                guvenlikler[no].AgdanGeldi(transform.TransformPoint(p), yon, (GuvenlikHali)(d >> 3 & 7), fark, (d & 64) != 0, (d & 128) != 0);
            }
            foreach (var g in guvenlikler) if ((var_ >> g.No & 1) == 0) g.Kaldir();

            n = o.ReadByte();
            if (gece != GeceNo || n != mallar.Count) MallariSil();
            GeceNo = gece;
            for (var i = 0; i < n; i++)
            {
                if (i >= mallar.Count) mallar.Add(new Mal { No = (byte)i });
                var m = mallar[i];
                var d = o.ReadByte();
                m.Tur = (MalTuru)Mathf.Min(d & 15, MalBilgisi.Sayi - 1);
                m.Hal = (MalHali)(d >> 4);
                m.Yeri = (byte)Mathf.Min(o.ReadByte(), plan.mallar.Length - 1);
                m.Tasiyan = Kim(o.ReadByte());
                m.Yardimci = Kim(o.ReadByte());
                m.Deger = o.ReadUInt16();
                if (m.Hal == MalHali.Bagajda) m.Arac = o.ReadInt16();
                if (m.Hal is MalHali.Yerde or MalHali.Bagajda) m.Konum = Oku(o);
                else if (m.Hal == MalHali.Yerinde)
                {
                    m.Konum = transform.TransformPoint(plan.mallar[m.Yeri].yer);
                    m.Yon = transform.eulerAngles.y + plan.mallar[m.Yeri].yon;
                }
            }
            n = o.ReadByte();
            civiler.Clear();
            for (var i = 0; i < n; i++) civiler.Add((Oku(o), o.ReadSingle()));
        }

        ulong Kim(byte sira) => sira < gelenler.Count ? gelenler[sira] : Kimse;
        public void NpcHasariGonder(byte no, float miktar) => Komut(Kom.NpcHasar, no, Mathf.RoundToInt(miktar * 10f));
    }
}
