using System.Collections.Generic;
using Kaos.Kumarhane;
using UnityEngine;

namespace Kaos.Soygun
{
    /// <summary>Soygunun ekrandaki yazıları: iş panosu, aranma, fark edilme, kelepçe, kameralar, mesajlar.</summary>
    public partial class Soygun
    {
        readonly List<(string yazi, Color renk, float bitis)> mesajlar = new();

        void Mesaj(string yazi, Color renk)
        {
            mesajlar.RemoveAll(m => m.yazi == yazi);
            mesajlar.Add((yazi, renk, Time.time + 5.5f));
            if (mesajlar.Count > 4) mesajlar.RemoveAt(0);
        }

        static string OlayYazisi(GeceOlayi o) => o switch
        {
            GeceOlayi.EkDevriye => "Bu gece fazladan bir güvenlik var",
            GeceOlayi.KameraBozuk => "Kameralardan ikisi bozuk, tamirci yarın gelecek",
            GeceOlayi.KartMasada => "Rektör kasa kartını masasında unutmuş",
            GeceOlayi.SergiGecesi => "Sergiye yeni tablolar gelmiş, değerleri yüksek",
            _ => "Sakin bir gece",
        };

        void OnGUI()
        {
            var p = KaosPlayer.Local;
            GUI.depth = panoAcik ? -20 : 0;   // pano açıkken ötekilerin balonları altta kalır
            if (p == null || BenKisi == null || p.MenuOpen || !Ekran.Basla()) return;
            mesajlar.RemoveAll(m => Time.time > m.bitis);
            var en = Ekran.En;
            for (var i = 0; i < mesajlar.Count; i++)
            {
                var (yazi, renk, bitis) = mesajlar[i];
                var w = Ekran.Genislik(yazi, 17, true) + 32f;
                var son = Mathf.Clamp01((bitis - Time.time) * 2f);
                Ekran.Boya(new Rect(en / 2f - w / 2f, 128f + i * 34f, w, 30f), new Color(0.05f, 0.04f, 0.05f, 0.78f * son), 8f);
                renk.a *= son;
                Ekran.Yaz(new Rect(en / 2f - w / 2f, 128f + i * 34f, w, 30f), yazi, 17, renk, TextAnchor.MiddleCenter, true);
            }
            if (kameradayim) { KameraEkrani(en); Ekran.Bitir(); return; }
            if (p.Health.IsDead)
            {
                if (bekciyim && Time.time < bekciDonus) Ekran.Yaz(new Rect(0f, 420f, en, 30f), $"Göreve dönüş: {Mathf.CeilToInt(bekciDonus - Time.time)}", 18, Color.white, TextAnchor.MiddleCenter);
                Ekran.Bitir();
                return;
            }
            if (BenKisi.Hal == KisiHali.Baygin) YerdeEkrani(en);
            else if (BenKisi.Hal == KisiHali.Hucrede)
            {
                Ekran.Yaz(new Rect(0f, 560f, en, 34f), $"NEZARETTESİN   {Mathf.CeilToInt(BenKisi.Sure)}", 26, Color.white, TextAnchor.MiddleCenter, true);
                Ekran.Yaz(new Rect(0f, 592f, en, 26f), "Süre dolunca bırakılırsın. Arkadaşın kapıyı kırarsa hemen kaçarsın", 15, Ekran.Soluk, TextAnchor.MiddleCenter);
            }
            else
            {
                if (is_ != null) Cubuk(en, 416f, is_.yazi, is_.sure > 50f ? HedefKelepce : is_.gecen / is_.sure, Ekran.Altin);
                DurumPaneli(en);
                FarkEdilme(en);
                TeklifEkrani(en);
            }
            if (panoAcik) PanoEkrani(en);
            Ekran.Bitir();
        }

        float HedefKelepce { get { var o = 0f; foreach (var k in kisiler) if (k.Hal == KisiHali.Baygin) o = Mathf.Max(o, k.Kelepce); return o; } }

        static void Cubuk(float en, float y, string yazi, float oran, Color renk)
        {
            Ekran.Yaz(new Rect(0f, y - 28f, en, 24f), yazi, 16, Color.white, TextAnchor.MiddleCenter, true);
            Ekran.Boya(new Rect(en / 2f - 111f, y - 1f, 222f, 12f), new Color(0f, 0f, 0f, 0.65f), 6f);
            if (oran > 0.01f) Ekran.Boya(new Rect(en / 2f - 110f, y, Mathf.Max(10f, 220f * Mathf.Clamp01(oran)), 10f), renk, 5f);
        }

        void YerdeEkrani(float en)
        {
            if (BenKisi.Kelepce <= 0.01f)
            {
                Ekran.Yaz(new Rect(0f, 500f, en, 36f), "ŞOK YEDİN", 30, new Color(0.6f, 0.85f, 1f), TextAnchor.MiddleCenter, true);
                Ekran.Yaz(new Rect(0f, 536f, en, 26f), $"Kalkmana {Mathf.CeilToInt(BenKisi.Sure)} saniye", 16, Color.white, TextAnchor.MiddleCenter);
                return;
            }
            var acik = Mathf.Repeat(Time.time * 6f, 1f) < 0.5f;
            Cubuk(en, 500f, "Kelepçe takılıyor", BenKisi.Kelepce, Ekran.Kirmizi);
            Cubuk(en, 552f, "Kurtuluyorsun", BenKisi.Kurtulma, Ekran.Yesil);
            Ekran.Tuslar(en / 2f, 578f, ("SPACE", "Durmadan bas, elinden kurtul!", acik));
        }

        void FarkEdilme(float en)
        {
            if (BenBekci || BenKisi.Aranma > 0f || !Suclu(BenKisi)) return;
            var f = 0f;
            foreach (var g in guvenlikler) if ((g.transform.position - BenKisi.Yer).sqrMagnitude < 20f * 20f) f = Mathf.Max(f, g.Fark);
            if (f > 0.03f) Cubuk(en, 300f, "Fark ediliyorsun", f, Color.Lerp(Ekran.Altin, Ekran.Kirmizi, f));
        }

        void DurumPaneli(float en)
        {
            if (!BenBekci && !BenKisi.Ekip && !(GeceAcik && Icerde(BenKisi.Yer))) return;
            satirlar.Clear();
            var baslik = BenBekci ? "BEKÇİ" : "SOYGUN";
            if (BenBekci)
            {
                var kalan = 0;
                foreach (var m in mallar) if (m.Hal == MalHali.Yerinde) kalan++;
                satirlar.Add(GeceAcik ? ($"Yerinde duran mal: {kalan}/{mallar.Count}", Color.white) : ("Mesai 20.00'de başlıyor", Color.white));
                if (Satilan > 0) satirlar.Add(($"Satılan: {Ekran.Sayi(Satilan)}", Ekran.Kirmizi));
                satirlar.Add(($"T şok tabancası   Z çivi ({EnCokCivi - civiler.Count})   K kilit", Ekran.Soluk));
                foreach (var k in kisiler) if (k.Aranma > 0f) satirlar.Add(($"{k.Ad} aranıyor{(k.Odul > 0 ? $", başında {Ekran.Sayi(k.Odul)}" : "")}", Ekran.Altin));
            }
            else
            {
                var disari = 0;
                foreach (var m in mallar) if (m.Hal is MalHali.Tasinan or MalHali.Bagajda || m.Hal == MalHali.Yerde && !Icerde(m.Konum)) disari += m.Deger;
                if (disari > 0) satirlar.Add(($"Dışarı çıkan mal: {Ekran.Sayi(disari)}", Color.white));
                if (Satilan > 0) satirlar.Add(($"Satılan: {Ekran.Sayi(Satilan)}", Ekran.Yesil));
                if (disari > 0) satirlar.Add(($"Alıcı: {plan.aliciAdlari[AliciNo]} (haritada yıldız)", Ekran.Soluk));
                if (BenKisi.Kart) satirlar.Add(("Kasa kartı sende", Ekran.Yesil));
                if (Matkap >= 0f) satirlar.Add((MatkapSikisti ? "Matkap sıkıştı!" : $"Matkap: %{Mathf.RoundToInt(Matkap * 100f)}", MatkapSikisti ? Ekran.Kirmizi : Ekran.Altin));
                if (BenKisi.Aranma > 0f) satirlar.Add(($"ARANIYORSUN: {Mathf.CeilToInt(BenKisi.Aranma)} sn görünme", Ekran.Kirmizi));
                if (BenKisi.Odul > 0) satirlar.Add(($"Başına konan ödül: {Ekran.Sayi(BenKisi.Odul)}", Ekran.Altin));
            }
            if (AlarmCaliyor) satirlar.Add(("ALARM ÇALIYOR", Mathf.Repeat(Time.time * 2f, 1f) < 0.5f ? Ekran.Kirmizi : Color.white));
            if (satirlar.Count == 0) return;
            var w = 150f;
            foreach (var (s, _) in satirlar) w = Mathf.Max(w, Ekran.Genislik(s, 15) + 28f);
            var r = new Rect(16f, 250f, w, 36f + satirlar.Count * 22f);
            Ekran.Kutu(r);
            Ekran.Yaz(new Rect(r.x + 14f, r.y + 6f, w, 22f), baslik, 14, Ekran.Altin, TextAnchor.MiddleLeft, true);
            for (var i = 0; i < satirlar.Count; i++) Ekran.Yaz(new Rect(r.x + 14f, r.y + 28f + i * 22f, w, 22f), satirlar[i].Item1, 15, satirlar[i].Item2);
        }
        readonly List<(string, Color)> satirlar = new();

        void TeklifEkrani(float en)
        {
            if (gelenTeklif.miktar <= 0 || Time.time > gelenTeklif.bitis) return;
            var r = new Rect(en / 2f - 230f, 452f, 460f, 78f);
            Ekran.Kutu(r);
            Ekran.Yaz(new Rect(r.x, r.y + 6f, r.width, 28f), $"{Isim(gelenTeklif.kim)}: \"{Ekran.Sayi(gelenTeklif.miktar)} vereyim, beni görmedin.\"", 17, Color.white, TextAnchor.MiddleCenter, true);
            Ekran.Tuslar(en / 2f, r.y + 42f, ("Y", "Parayı al", true), ("N", "Reddet", true));
        }

        void PanoEkrani(float en)
        {
            var satir = 0;
            foreach (var m in mallar) if (m.Hal != MalHali.Gitti) satir++;
            var boy = 216f + Mathf.Max(1, satir) * 24f;
            var r = new Rect(en / 2f - 290f, 360f - boy / 2f, 580f, boy);
            Ekran.Boya(r, new Color(0.05f, 0.035f, 0.04f, 0.97f), 8f);
            Ekran.Kutu(r);
            var y = r.y + 12f;
            Ekran.Yaz(new Rect(r.x + 22f, y, 536f, 30f), "GECE İŞLERİ: REKTÖRLÜK", 22, Ekran.Altin, TextAnchor.MiddleLeft, true);
            y += 34f;
            Ekran.Yaz(new Rect(r.x + 22f, y, 536f, 24f), GeceAcik ? OlayYazisi(Olay) : "Yeni işler her akşam 20.00'de gelir", 16, Color.white);
            y += 24f;
            var say = 0;
            foreach (var g in guvenlikler) if (g.Hal != GuvenlikHali.Yok) say++;
            if (GeceAcik) Ekran.Yaz(new Rect(r.x + 22f, y, 536f, 24f), $"Güvenlik: {say} kişi, {kameralar.Length - BitSay(KirikKamera)} kamera{(Bekci != Kimse ? $", bekçi {Isim(Bekci)}" : "")}   ·   Alıcı: {plan.aliciAdlari[AliciNo]}", 15, Ekran.Soluk);
            y += 30f;
            if (satir == 0) { Ekran.Yaz(new Rect(r.x + 22f, y, 536f, 24f), "Şu an çalınacak bir şey yok", 16, Ekran.Soluk); y += 24f; }
            foreach (var m in mallar)
            {
                if (m.Hal == MalHali.Gitti) continue;
                var b = m.Bilgi;
                Ekran.Yaz(new Rect(r.x + 22f, y, 130f, 24f), b.Ad, 16, Color.white, TextAnchor.MiddleLeft, true);
                Ekran.Yaz(new Rect(r.x + 150f, y, 90f, 24f), Ekran.Sayi(m.Deger), 16, Ekran.Yesil, TextAnchor.MiddleRight, true);
                Ekran.Yaz(new Rect(r.x + 262f, y, 300f, 24f), $"{OdaAdi(m)}{(b.IkiKisilik ? ", iki kişilik" : b.Hiz < 0.75f ? ", ağır" : "")}{(b.Kirilgan > 0.45f ? ", kırılgan" : "")}{(m.Hal != MalHali.Yerinde ? " (yerinde değil)" : "")}", 15, Ekran.Soluk);
                y += 24f;
            }
            y += 14f;
            Ekran.Yaz(new Rect(r.x + 22f, y, 536f, 24f), BenBekci ? "Bu gecenin bekçisi sensin" : $"Bekçilik: {Ekran.Sayi(Maas)} maaş, geri konan malın %40'ı, yakalanan başına {Ekran.Sayi(YakalamaOdulu)}", 15, Color.white);
            Ekran.Tuslar(en / 2f, r.yMax - 42f, ("Y", BenBekci ? "Bekçiliği bırak" : "Bu gece bekçi ol", BenBekci || Bekci == Kimse && kisiler.Count > 1), ("E", "Kapat", true));
        }

        string OdaAdi(Mal m)
        {
            var y = plan.mallar[m.Yeri].yer;
            return y.x < 14f ? "Lobi" : y.z < -11f ? "Muhasebe" : y.z < -1f ? "Sergi salonu" : y.z < 7.2f ? "Rektörün odası" : "Kasa dairesi";
        }

        void KameraEkrani(float en)
        {
            var kirik = (KirikKamera >> bakilanKamera & 1) != 0;
            if (kirik)
            {
                Ekran.Boya(new Rect(0f, 0f, en, 720f), new Color(0.03f, 0.035f, 0.05f, 1f));
                Ekran.Yaz(new Rect(0f, 320f, en, 60f), "SİNYAL YOK", 42, new Color(1f, 1f, 1f, 0.5f + 0.4f * Mathf.PerlinNoise(Time.time * 9f, 0f)), TextAnchor.MiddleCenter, true);
            }
            else
            {
                Ekran.Boya(new Rect(0f, 0f, en, 720f), new Color(0.05f, 0.2f, 0.12f, 0.16f));
                for (var y = 0f; y < 720f; y += 6f) Ekran.Boya(new Rect(0f, y, en, 1.5f), new Color(0f, 0f, 0f, 0.16f));
            }
            var s = GeceGunduz.Zaman.Saat;
            Ekran.Yaz(new Rect(30f, 24f, 600f, 32f), $"KAMERA {bakilanKamera + 1}   {plan.kameralar[bakilanKamera].ad.ToUpper(new System.Globalization.CultureInfo("tr-TR"))}   {(int)s:00}:{(int)(s % 1f * 60f):00}", 22, Color.white, TextAnchor.MiddleLeft, true);
            var k = KameradakiKapi;
            if (k != null && !kirik)
            {
                var kam = Camera.main;
                if (kam != null) Ekran.Balon(kam, k.Yeri + Vector3.up * 1.3f, $"{k.Ad}: {(k.Kilitli ? "kilitli" : "kilitsiz")}", 40f);
            }
            Ekran.Tuslar(en / 2f, 668f, ("A / D", "Kamera değiştir", true), ("K", k == null ? "Kapı yok" : k.Kilitli ? "Kilidi aç" : "Kilitle", k != null), ("SPACE", AlarmCaliyor ? "Alarm çalıyor" : "Alarma bas", !AlarmCaliyor && GeceAcik), ("E", "Kalk", true));
        }
    }
}
