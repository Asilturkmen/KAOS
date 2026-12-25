using System.Collections.Generic;
using Unity.Services.Multiplayer;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Online
{
    /// <summary>Online ekranı: Esc menüsünün yanındaki lobi, kafa üstü adlar, vuruş yazıları, geri sayım ve Tab ile skor.</summary>
    public partial class OnlineSistemi
    {
        const float DuyuruSuresi = 6f;

        readonly List<ISessionInfo> odalar = new();
        readonly List<(string yazi, float biter)> duyurular = new();
        GUIStyle etiket, kodYazisi, bilgiYazisi, sagYazi, buyuk;

        void Duyur(string yazi)
        {
            duyurular.Add((yazi, Time.time + DuyuruSuresi));
            if (duyurular.Count > 5) duyurular.RemoveAt(0);
        }

        void OnGUI()
        {
            var oyuncu = KaosPlayer.Local;
            if (oyuncu == null) return;
            etiket ??= new GUIStyle(GUI.skin.label) { fontSize = 15, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, richText = false };
            kodYazisi ??= new GUIStyle(GUI.skin.label) { fontSize = 28, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
            bilgiYazisi ??= new GUIStyle(GUI.skin.label) { wordWrap = true, richText = false };
            sagYazi ??= new GUIStyle(GUI.skin.label) { fontSize = 15, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleRight, richText = false };
            buyuk ??= new GUIStyle(GUI.skin.label) { fontSize = 90, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };

            var eski = GUI.matrix;
            var olcek = Screen.height / 720f;
            GUI.matrix = Matrix4x4.Scale(new Vector3(olcek, olcek, 1f));
            var en = Screen.width / olcek;
            if (oda != null && Event.current.type == EventType.Repaint)
            {
                Adlar(olcek);
                Duyurular(en);
                KonusmaGostergesi();
                if (baslamaSaati > 0f) Golgeli(new Rect(0f, 240f, en, 120f), Mathf.CeilToInt(Mathf.Max(0.01f, baslamaSaati - Time.time)).ToString(), buyuk, Color.white);
                if (!oyuncu.MenuOpen && Keyboard.current != null && Keyboard.current.tabKey.isPressed) Skorlar(en);
            }
            GUI.matrix = eski;
        }

        static void Golgeli(Rect yer, string yazi, GUIStyle stil, Color renk)
        {
            stil.normal.textColor = new Color(0f, 0f, 0f, 0.8f);
            GUI.Label(new Rect(yer.x + 1f, yer.y + 1f, yer.width, yer.height), yazi, stil);
            stil.normal.textColor = renk;
            GUI.Label(yer, yazi, stil);
        }

        static void Boya(Rect yer, Color renk) => GUI.DrawTexture(yer, Texture2D.whiteTexture, ScaleMode.StretchToFill, true, 0f, renk, 0f, 4f);

        void Adlar(float olcek)
        {
            var kamera = Camera.main;
            if (kamera == null) return;
            foreach (var u in uzaklar.Values)
            {
                if (u == null) continue;
                var p = kamera.WorldToScreenPoint(u.BasUstu);
                if (p.z < 0.3f || p.z > 150f) continue;
                var x = p.x / olcek;
                var y = (Screen.height - p.y) / olcek;
                Golgeli(new Rect(x - 100f, y - 28f, 200f, 22f), u.Ad, etiket, Color.white);
                if (u.Konusma.Konusuyor) SesCubuklari(x - 7f, y - 38f);
                Boya(new Rect(x - 25f, y - 5f, 50f, 5f), new Color(0f, 0f, 0f, 0.6f));
                Boya(new Rect(x - 24f, y - 4f, 48f * u.CanOrani, 3f), Color.Lerp(new Color(0.9f, 0.15f, 0.1f), new Color(0.35f, 0.85f, 0.3f), u.CanOrani));
            }
        }

        void Duyurular(float en)
        {
            duyurular.RemoveAll(d => Time.time > d.biter);
            // Sağ üstteki minimap'in altından başlar
            for (var i = 0; i < duyurular.Count; i++) Golgeli(new Rect(en - 420f, 210f + i * 22f, 400f, 22f), duyurular[i].yazi, sagYazi, new Color(1f, 1f, 1f, Mathf.Clamp01(duyurular[i].biter - Time.time)));
        }

        void Skorlar(float en)
        {
            var kutu = new Rect(en / 2f - 180f, 180f, 360f, 60f + (uzaklar.Count + 1) * 26f);
            Boya(kutu, new Color(0.07f, 0.09f, 0.1f, 0.8f));
            Golgeli(new Rect(kutu.x, kutu.y + 8f, kutu.width, 24f), "Vurdu / Öldü", etiket, new Color(1f, 1f, 1f, 0.7f));
            var y = kutu.y + 38f;
            Satir(Ben, ad);
            foreach (var (id, u) in uzaklar) if (u != null) Satir(id, u.Ad);

            void Satir(ulong id, string isim)
            {
                var s = skor.GetValueOrDefault(id);
                Golgeli(new Rect(kutu.x + 16f, y, 200f, 24f), isim, etiket, id == Ben ? new Color(1f, 0.8f, 0.3f) : Color.white);
                Golgeli(new Rect(kutu.x + 200f, y, 140f, 24f), $"{s.vurdu} / {s.oldu}", sagYazi, Color.white);
                y += 26f;
            }
        }

        // ------------------------------------------------------------ lobi paneli
        void Panel()
        {
            etiket ??= new GUIStyle(GUI.skin.label) { fontSize = 15, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, richText = false };
            kodYazisi ??= new GUIStyle(GUI.skin.label) { fontSize = 28, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter };
            bilgiYazisi ??= new GUIStyle(GUI.skin.label) { wordWrap = true, richText = false };
            GUILayout.BeginHorizontal();
            GUILayout.BeginVertical(GUILayout.Width(285f));
            GUI.enabled = !mesgul;
            if (oda == null) Giris();
            else Lobi();
            GUI.enabled = true;
            if (bilgi.Length > 0) GUILayout.Label(bilgi, bilgiYazisi);
            GUILayout.EndVertical();
            GUILayout.Space(16f);
            GUILayout.BeginVertical(GUILayout.Width(270f));
            SesPaneli();
            GUILayout.EndVertical();
            GUILayout.EndHorizontal();
        }

        void Giris()
        {
            GUILayout.Label($"Oyun sürümü: {OyunSurumu.Kod}");
            GUILayout.Label("Adın");
            ad = GUILayout.TextField(ad, OyuncuDurumu.EnUzunAd);
            GUILayout.Space(8f);
            listede = GUILayout.Toggle(listede, " Oda listede görünsün");
            if (GUILayout.Button("Oda kur", GUILayout.Height(30f))) OdaKur();
            GUILayout.Space(8f);
            GUILayout.Label("Oda kodu");
            GUILayout.BeginHorizontal();
            kod = GUILayout.TextField(kod, 12);
            if (GUILayout.Button("Yapıştır", GUILayout.Width(70f))) kod = GUIUtility.systemCopyBuffer.Trim();
            GUILayout.EndHorizontal();
            if (GUILayout.Button("Kodla gir", GUILayout.Height(30f))) KodlaGir();
            GUILayout.Space(8f);
            if (GUILayout.Button("Açık odaları ara")) OdalariAra();
            foreach (var o in odalar)
            {
                GUILayout.BeginHorizontal();
                GUILayout.Label($"{OyuncuDurumu.AdDuzelt(o.Name, 22)}  {o.MaxPlayers - o.AvailableSlots}/{o.MaxPlayers}", bilgiYazisi);
                var gir = GUILayout.Button("Gir", GUILayout.Width(50f));
                GUILayout.EndHorizontal();
                if (!gir) continue;
                ListedenGir(o.Id);
                break;
            }
        }

        void Lobi()
        {
            GUILayout.Label("Oda kodu");
            GUILayout.Label(oda.Code, kodYazisi);
            if (GUILayout.Button("Kodu kopyala")) GUIUtility.systemCopyBuffer = oda.Code;
            GUILayout.Space(8f);

            var hazirSayisi = hazir ? 1 : 0;
            GUILayout.Label($"Oyuncular: {uzaklar.Count + 1} / {EnCokOyuncu}");
            GUILayout.Label($"{(hazir ? "[Hazır]" : "[Bekliyor]")}  {ad} (sen)", bilgiYazisi);
            foreach (var u in uzaklar.Values)
            {
                if (u == null) continue;
                if (u.Hazir) hazirSayisi++;
                GUILayout.Label($"{(u.Hazir ? "[Hazır]" : "[Bekliyor]")}  {u.Ad}", bilgiYazisi);
            }
            GUILayout.Space(8f);
            if (GUILayout.Button(hazir ? "Hazır değilim" : "Hazırım", GUILayout.Height(30f))) hazir = !hazir;
            if (oda.IsHost)
            {
                var hepsi = hazirSayisi == uzaklar.Count + 1;
                if (GUILayout.Button(hepsi ? "Oyunu başlat" : "Beklemeden başlat", GUILayout.Height(30f))) OyunuBaslat();
                GUILayout.Label("Odayı sen kurdun, çıkarsan herkes düşer.", bilgiYazisi);
            }
            else GUILayout.Label("Oyunu odayı kuran başlatır.", bilgiYazisi);
            if (GUILayout.Button("Odadan çık")) Ayril();
        }
    }
}
