using System;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Online
{
    /// <summary>
    /// Odadakilerle mikrofondan konuşma: V basılıyken (ya da ayara göre konuşunca) ses yakındakilere gider, uzaklaştıkça kısılır.
    /// Mikrofon yalnızca odadayken ya da denerken açıktır. Ayarları Esc menüsünün solundaki panelde.
    /// </summary>
    public partial class OnlineSistemi
    {
        enum KonusmaModu { BasKonus, SurekliAcik, Kapali }

        const string SesOn = "kaos.konusma.";
        /// <summary>Kelime arasında kesilmesin diye susunca bu kadar daha gönderilir.</summary>
        const float SusmaPayi = 0.45f;

        readonly Mikrofon mikrofon = new();
        readonly byte[] sesPaketi = new byte[SesKodlayici.Boy];
        KonusmaModu konusmaModu;
        string mikrofonAdi;
        string[] mikrofonlar = Array.Empty<string>();
        float digerleriSesi, esik, konusmaBiter, konusmaYazisi, listeSaati;
        int sesAdimi;
        ushort sesSirasi;
        bool sesDeneme, sesOdada;
        SesOynatici yanki;

        bool Konusuyorum => Time.unscaledTime < konusmaYazisi;

        void SesBasla()
        {
            konusmaModu = (KonusmaModu)Mathf.Clamp(PlayerPrefs.GetInt(SesOn + "mod", 0), 0, 2);
            mikrofonAdi = PlayerPrefs.GetString(SesOn + "mikrofon", "");
            digerleriSesi = PlayerPrefs.GetFloat(SesOn + "ses", 1f);
            esik = PlayerPrefs.GetFloat(SesOn + "esik", 0.015f);
            mikrofon.Hazir += ParcaHazir;
        }

        void SesGuncelle()
        {
            var oyuncu = KaosPlayer.Local;
            var odada = Bagli;
            if (odada != sesOdada)
            {
                sesOdada = odada;
                if (odada && konusmaModu == KonusmaModu.BasKonus) Duyur("V'ye basılı tutup konuşabilirsin");
            }
            if (sesDeneme && (oyuncu == null || !oyuncu.MenuOpen)) sesDeneme = false;
            if (!sesDeneme && yanki != null) { Destroy(yanki.gameObject); yanki = null; }
            foreach (var u in uzaklar.Values) if (u != null) u.Konusma.Seviye = u.Susturuldu ? 0f : digerleriSesi;

            if (odada && konusmaModu != KonusmaModu.Kapali || sesDeneme) mikrofon.Guncelle(SeciliMikrofon());
            else mikrofon.Kapat();
        }

        /// <summary>Seçilen mikrofon takılı değilse Windows'un varsayılanı (null).</summary>
        string SeciliMikrofon()
        {
            if (Time.unscaledTime >= listeSaati)
            {
                listeSaati = Time.unscaledTime + 2f;
                mikrofonlar = Microphone.devices;
            }
            return Array.IndexOf(mikrofonlar, mikrofonAdi) >= 0 ? mikrofonAdi : null;
        }

        void ParcaHazir(float[] ses)
        {
            var simdi = Time.unscaledTime;
            if (konusmaModu == KonusmaModu.SurekliAcik ? mikrofon.Guc > esik : Keyboard.current != null && Keyboard.current.vKey.isPressed)
                konusmaBiter = simdi + (konusmaModu == KonusmaModu.SurekliAcik ? SusmaPayi : 0.1f);
            var konus = konusmaModu != KonusmaModu.Kapali && simdi < konusmaBiter;
            if (!konus && !sesDeneme) return;

            SesKodlayici.Sikistir(ses, sesPaketi, ref sesAdimi);
            var sira = sesSirasi++;
            if (sesDeneme)
            {
                if (yanki == null) yanki = SesOynatici.Olustur(transform, false);
                yanki.Geldi(sira, sesPaketi);
                return;   // kendini denerken odaya gitmez
            }
            konusmaYazisi = simdi + 0.15f;
            if (!BiriYakin()) return;
            Gonder(Tur.Ses, Herkes, y =>
            {
                y.WriteValueSafe(sira);
                y.WriteBytesSafe(sesPaketi, sesPaketi.Length);
            }, false);
        }

        /// <summary>Duyacak kimse yoksa boşuna gönderme.</summary>
        bool BiriYakin()
        {
            var yer = KaosPlayer.Local != null ? KaosPlayer.Local.transform.position : Vector3.zero;
            const float r = SesOynatici.Menzil + 10f;
            foreach (var u in uzaklar.Values) if (u != null && (u.transform.position - yer).sqrMagnitude < r * r) return true;
            return false;
        }

        void SesOku(ulong kimden, FastBufferReader o)
        {
            if (o.Length - o.Position < 2 + SesKodlayici.Boy) return;
            if (!uzaklar.TryGetValue(kimden, out var u) || u == null || u.Susturuldu) return;
            o.ReadValueSafe(out ushort sira);
            var paket = gelenSes;
            o.ReadBytesSafe(ref paket, SesKodlayici.Boy);
            u.Konusma.Geldi(sira, paket);
        }

        readonly byte[] gelenSes = new byte[SesKodlayici.Boy];

        // ------------------------------------------------------------ ekran
        static readonly Color SesRengi = new(0.35f, 0.9f, 0.4f);

        /// <summary>Konuşanın adının yanında oynayan üç çubuk.</summary>
        static void SesCubuklari(float x, float y)
        {
            for (var i = 0; i < 3; i++)
            {
                var h = 5f + 9f * Mathf.Abs(Mathf.Sin(Time.unscaledTime * 9f + i * 1.3f));
                Boya(new Rect(x + i * 5f, y - h / 2f, 3f, h), SesRengi);
            }
        }

        void KonusmaGostergesi()
        {
            if (!Konusuyorum) return;
            Boya(new Rect(24f, 520f, 130f, 28f), new Color(0f, 0f, 0f, 0.6f));
            SesCubuklari(34f, 534f);
            Golgeli(new Rect(54f, 520f, 96f, 28f), "Konuşuyorsun", etiketKucuk ??= new GUIStyle(etiket) { fontSize = 13, alignment = TextAnchor.MiddleLeft }, Color.white);
        }

        GUIStyle etiketKucuk;

        void SesPaneli(float en)
        {
            GUILayout.BeginArea(new Rect(en / 2f - 455f, 150f, 270f, 400f), "SESLİ SOHBET", GUI.skin.window);
            if (GUILayout.Button(konusmaModu switch { KonusmaModu.BasKonus => "Mikrofon: V basılıyken", KonusmaModu.SurekliAcik => "Mikrofon: konuşunca açılır", _ => "Mikrofon: kapalı" }, GUILayout.Height(30f)))
            {
                konusmaModu = (KonusmaModu)(((int)konusmaModu + 1) % 3);
                PlayerPrefs.SetInt(SesOn + "mod", (int)konusmaModu);
            }
            var secili = SeciliMikrofon();
            if (mikrofonlar.Length == 0) GUILayout.Label("Takılı mikrofon yok.", bilgiYazisi);
            else if (GUILayout.Button(secili ?? "Windows'un varsayılanı"))
            {
                var i = Array.IndexOf(mikrofonlar, mikrofonAdi) + 1;
                mikrofonAdi = i < mikrofonlar.Length ? mikrofonlar[i] : "";
                PlayerPrefs.SetString(SesOn + "mikrofon", mikrofonAdi);
            }
            sesDeneme = GUILayout.Toggle(sesDeneme, " Kendimi duyayım (deneme)");

            var r = GUILayoutUtility.GetRect(10f, 12f);
            Boya(r, new Color(0f, 0f, 0f, 0.6f));
            Boya(new Rect(r.x, r.y, r.width * Olcu(mikrofon.Guc), r.height), konusmaModu != KonusmaModu.SurekliAcik || mikrofon.Guc > esik ? SesRengi : new Color(0.6f, 0.6f, 0.6f));
            if (konusmaModu == KonusmaModu.SurekliAcik)
            {
                Boya(new Rect(r.x + r.width * Olcu(esik) - 1f, r.y - 2f, 2f, r.height + 4f), Color.white);
                GUILayout.Label("Bundan sessizi gitmesin");
                var yeni = GUILayout.HorizontalSlider(esik, 0.002f, 0.1f);
                if (yeni != esik) PlayerPrefs.SetFloat(SesOn + "esik", esik = yeni);
            }
            GUILayout.Space(6f);
            GUILayout.Label($"Diğerlerinin sesi: %{digerleriSesi * 100f:F0}");
            var ses = Mathf.Round(GUILayout.HorizontalSlider(digerleriSesi, 0f, 1f) * 20f) / 20f;
            if (ses != digerleriSesi) PlayerPrefs.SetFloat(SesOn + "ses", digerleriSesi = ses);
            foreach (var u in uzaklar.Values) if (u != null) u.Susturuldu = GUILayout.Toggle(u.Susturuldu, $" {u.Ad} sussun");
            GUILayout.FlexibleSpace();
            GUILayout.Label(oda == null ? "Bir odaya girince çalışır." : $"Ses {SesOynatici.Menzil:F0} metreye kadar gider.", bilgiYazisi);
            GUILayout.EndArea();

            static float Olcu(float guc) => Mathf.Clamp01(Mathf.Sqrt(guc / 0.25f));
        }
    }
}
