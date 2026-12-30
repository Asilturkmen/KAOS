using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.Universal;

namespace Kaos
{
    /// <summary>Açılıştaki ana menü ve Esc menüsü. Özellikler kendi sayfasını SayfaEkle, ayar satırını AyarEkle ile koyar.</summary>
    public static class KaosMenu
    {
        const string Ayarlar = "Ayarlar", Kontroller = "Kontroller";

        static readonly List<(string ad, Action ciz)> sayfalar = new();
        static readonly List<(string ad, Action ciz)> ayarlar = new();
        static string sayfa;
        static Camera kamera;
        // Ana menünün arkasında dönen çekimler: başlangıç ve bitiş yeri (x, araziden yükseklik, z), bakılan yer, saat
        static readonly (Vector3 a, Vector3 b, Vector3 bakA, Vector3 bakB, float saat, float fov)[] Cekimler =
        {
            (new(566f, 1.5f, -146f), new(559f, 2.3f, -156f), new(500f, 7f, -196f), new(494f, 8f, -204f), 18.75f, 52f),
            (new(792f, 1.5f, -158f), new(787f, 1.9f, -143f), new(752f, 5f, -60f), new(746f, 6f, -52f), 19.05f, 50f),
            (new(400f, 58f, -330f), new(425f, 46f, -300f), new(520f, 6f, -190f), new(545f, 6f, -180f), 18.35f, 48f),
            (new(30f, 1.4f, -33f), new(24f, 1.9f, -26f), new(0f, 3f, 0f), new(0f, 2.6f, 2f), 18.55f, 46f),
            (new(-20f, 26f, 20f), new(-34f, 20f, 40f), new(-90f, 2f, 130f), new(-96f, 2f, 136f), 18.9f, 52f),
        };
        const float CekimSuresi = 15f, Karartma = 0.9f;
        static int cekim;
        static float cekimSaati;
        static bool ilkMenu = true;   // oyun ilk açıldığında: saat henüz kimsenin değil, menü istediği ışığı seçer
        static Texture2D gecis;
        static Vector2 kaydirma;

        /// <summary>Oyun açıldığında doğru; ilk kez oyuna girilince kapanır.</summary>
        public static bool AnaMenu { get; private set; } = true;

        /// <summary>Açık olan sayfanın adı, kök menüdeyken null.</summary>
        public static string Sayfa => sayfa;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            sayfalar.Clear();
            ayarlar.Clear();
            sayfa = null;
            kamera = null;
            AnaMenu = ilkMenu = true;
            cekim = 0;
            cekimSaati = 0f;
        }

        public static void SayfaEkle(string ad, Action ciz) => Ekle(sayfalar, ad, ciz);
        public static void AyarEkle(string ad, Action ciz) => Ekle(ayarlar, ad, ciz);

        static void Ekle(List<(string ad, Action ciz)> liste, string ad, Action ciz)
        {
            liste.RemoveAll(x => x.ad == ad);
            liste.Add((ad, ciz));
        }

        /// <summary>Menü kapanırken KaosPlayer çağırır.</summary>
        public static void Kapandi()
        {
            if (ilkMenu && AnaMenu && !(Online.OnlineSistemi.Ornek != null && Online.OnlineSistemi.Ornek.Bagli)) GeceGunduz.Zaman.Ayarla(GeceGunduz.Zaman.Baslangic);
            ilkMenu = false;
            AnaMenu = false;
            sayfa = null;
        }

        /// <summary>Esc: açık sayfadan köke döner. Menünün kapanmaması gerekiyorsa true.</summary>
        public static bool Geri()
        {
            if (sayfa == null) return AnaMenu;
            sayfa = null;
            return true;
        }

        /// <summary>Ana menüde kamera kampüsün köşelerinden ağır ağır geçer.</summary>
        public static void Guncelle(KaosPlayer oyuncu)
        {
            if (!AnaMenu)
            {
                if (!kamera) return;
                UnityEngine.Object.Destroy(kamera.gameObject);
                kamera = null;
                oyuncu.View.enabled = oyuncu.ControlEnabled;
                return;
            }
            if (!kamera)
            {
                kamera = new GameObject("MenuKamerasi").AddComponent<Camera>();
                kamera.CopyFrom(oyuncu.View);
                kamera.GetUniversalAdditionalCameraData().renderPostProcessing = oyuncu.View.GetUniversalAdditionalCameraData().renderPostProcessing;
                kamera.tag = "MainCamera";
                cekimSaati = 0f;
            }
            oyuncu.View.enabled = false;
            cekimSaati += Time.unscaledDeltaTime;
            if (cekimSaati > CekimSuresi) { cekimSaati = 0f; cekim = (cekim + 1) % Cekimler.Length; }
            var c = Cekimler[cekim];
            var t = cekimSaati / CekimSuresi;
            Vector3 Yer(Vector3 p) => new(p.x, p.y + Kampus.KampusKotu.Yukseklik(p.x, p.z), p.z);
            kamera.fieldOfView = c.fov;
            kamera.transform.position = Vector3.Lerp(Yer(c.a), Yer(c.b), t);
            // bakılan yer biraz sola kayar: konu menü yazılarının altında değil, ekranın sağında kalsın
            kamera.transform.rotation = Quaternion.LookRotation(Vector3.Lerp(Yer(c.bakA), Yer(c.bakB), t) - kamera.transform.position) * Quaternion.Euler(0f, -9f, 0f);
            var odada = Online.OnlineSistemi.Ornek != null && Online.OnlineSistemi.Ornek.Bagli;   // odadaysa saat odanındır
            if (ilkMenu && !odada && Mathf.Abs(GeceGunduz.Zaman.Saat - c.saat) > 0.12f) GeceGunduz.Zaman.Ayarla(c.saat);
        }

        public static void Ciz(KaosPlayer oyuncu)
        {
            var olcek = Screen.height / 720f;
            var eski = GUI.matrix;
            GUI.matrix = Matrix4x4.Scale(new Vector3(olcek, olcek, 1f));
            var en = Screen.width / olcek;

            if (!gecis)
            {
                gecis = new Texture2D(64, 1, TextureFormat.RGBA32, false) { hideFlags = HideFlags.HideAndDontSave, wrapMode = TextureWrapMode.Clamp };
                for (var x = 0; x < 64; x++) gecis.SetPixel(x, 0, new Color(0.03f, 0.04f, 0.06f, Mathf.SmoothStep(0.96f, 0f, x / 63f)));
                gecis.Apply();
            }
            if (!AnaMenu) Arayuz.Doldur(new Rect(0f, 0f, en, 720f), new Color(0.02f, 0.03f, 0.05f, 0.55f));
            else
            {
                var k = Mathf.Max(1f - cekimSaati / Karartma, 1f - (CekimSuresi - cekimSaati) / Karartma);
                if (k > 0f) Arayuz.Doldur(new Rect(0f, 0f, en, 720f), new Color(0f, 0f, 0f, Mathf.SmoothStep(0f, 1f, k)));
            }
            GUI.DrawTexture(new Rect(0f, 0f, Mathf.Min(en, 780f), 720f), gecis);

            Arayuz.Golgeli(new Rect(64f, 62f, 340f, 120f), "KAOS", Arayuz.Baslik, Color.white);
            Arayuz.Doldur(new Rect(70f, 184f, 76f, 6f), Arayuz.Vurgu, 3f);
            Arayuz.Golgeli(new Rect(70f, 198f, 330f, 24f), AnaMenu ? "Dört arkadaş, tek dünya, sıfır plan." : "Duraklatma yok, dünya akıyor.", Arayuz.Kucuk, new Color(0.90f, 0.92f, 0.95f));

            GUILayout.BeginArea(new Rect(70f, 248f, 290f, 420f));
            if (GUILayout.Button(AnaMenu ? "Oyna" : "Devam et", Arayuz.MenuDugmesi)) oyuncu.SetMenu(false);
            foreach (var (ad, _) in sayfalar) SayfaDugmesi(ad);
            SayfaDugmesi(Ayarlar);
            SayfaDugmesi(Kontroller);
            if (!AnaMenu && GUILayout.Button("Ana menü", Arayuz.MenuDugmesi)) { AnaMenu = true; sayfa = null; }
            if (GUILayout.Button("Oyundan çık", Arayuz.MenuDugmesi)) Cik();
            GUILayout.EndArea();

            if (sayfa != null) SayfaCiz(en);
            GUI.matrix = eski;
        }

        static void SayfaDugmesi(string ad)
        {
            var r = GUILayoutUtility.GetRect(new GUIContent(ad), Arayuz.MenuDugmesi);
            Arayuz.Izle(r, ad);
            if (GUI.Button(r, ad, Arayuz.MenuDugmesi)) { sayfa = sayfa == ad ? null : ad; kaydirma = default; }
            if (sayfa == ad) Arayuz.Doldur(new Rect(r.x, r.y + 8f, 5f, r.height - 16f), Arayuz.Vurgu, 2f);
        }

        static void SayfaCiz(float en)
        {
            var kutu = new Rect(392f, 72f, Mathf.Min(en - 420f, sayfa == Ayarlar || sayfa == Kontroller ? 470f : 640f), 576f);
            GUI.Box(kutu, GUIContent.none);
            Arayuz.Golgeli(new Rect(kutu.x + 24f, kutu.y + 16f, kutu.width - 48f, 36f), sayfa, Arayuz.AltBaslik, Color.white);
            Arayuz.Doldur(new Rect(kutu.x + 24f, kutu.y + 56f, kutu.width - 48f, 1f), new Color(1f, 1f, 1f, 0.12f));
            GUILayout.BeginArea(new Rect(kutu.x + 20f, kutu.y + 68f, kutu.width - 40f, kutu.height - 84f));
            kaydirma = GUILayout.BeginScrollView(kaydirma);
            if (sayfa == Ayarlar) AyarSayfasi();
            else if (sayfa == Kontroller) KontrolSayfasi();
            else sayfalar.Find(x => x.ad == sayfa).ciz?.Invoke();
            GUILayout.EndScrollView();
            GUILayout.EndArea();
        }

        static void AyarSayfasi()
        {
            KaosSettings.Sensitivity = Surgu("Fare hassasiyeti", $"{KaosSettings.Sensitivity:F2}", KaosSettings.Sensitivity, 0.1f, 4f);
            KaosSettings.Fov = Mathf.Round(Surgu("Görüş açısı", $"{KaosSettings.Fov:F0}°", KaosSettings.Fov, 60f, 110f));
            KaosSettings.Volume = Mathf.Round(Surgu("Ses", KaosSettings.Volume > 0f ? $"%{KaosSettings.Volume * 100f:F0}" : "kapalı", KaosSettings.Volume, 0f, 1f) * 20f) / 20f;
            GUILayout.Space(10f);
            if (GUILayout.Button(KaosSettings.LightGraphics ? "Görüntü: Hafif (hızlı)" : "Görüntü: Yüksek", GUILayout.Height(36f))) KaosSettings.LightGraphics = !KaosSettings.LightGraphics;
            foreach (var (_, ciz) in ayarlar) ciz();
        }

        static float Surgu(string ad, string deger, float v, float alt, float ust)
        {
            GUILayout.BeginHorizontal();
            GUILayout.Label(ad);
            GUILayout.FlexibleSpace();
            GUILayout.Label(deger);
            GUILayout.EndHorizontal();
            v = GUILayout.HorizontalSlider(v, alt, ust);
            GUILayout.Space(8f);
            return v;
        }

        static readonly (string tus, string is_)[] Yaya =
        {
            ("W A S D", "Koş"), ("Ctrl", "Yürü"), ("Shift", "Kay"), ("C", "Eğil"), ("Space", "Zıpla"), ("Sol / sağ tık", "Ateş / nişan"), ("R", "Şarjör"), ("1-9", "Silah seç"),
            ("H", "Silahı sırta as"), ("E", "Kullan, araca bin"), ("B", "Üçüncü şahıs kamera"), ("M", "Büyük harita"), ("F1", "Garaj: araç çağır"), ("G / F2", "Kasnak Takımı giy, çıkar"), ("V", "Bas konuş (online)"), ("Tab", "Skor (online)"),
        };
        static readonly (string tus, string is_)[] Aracta =
        {
            ("W S", "Gaz, fren"), ("A D", "Direksiyon"), ("Space", "El freni"), ("C", "Kamera"), ("H", "Korna"), ("L", "Far"), ("F", "Otobüs kapıları"), ("R", "Aracı düzelt"),
        };

        static void KontrolSayfasi()
        {
            Liste("Yayan", Yaya);
            GUILayout.Space(10f);
            Liste("Araçta", Aracta);

            static void Liste(string ad, (string tus, string is_)[] satirlar)
            {
                GUILayout.Label(ad, Arayuz.Kucuk);
                foreach (var (tus, is_) in satirlar)
                {
                    GUILayout.BeginHorizontal();
                    GUILayout.Box(tus, GUILayout.Width(110f));
                    GUILayout.Label(is_);
                    GUILayout.EndHorizontal();
                }
            }
        }

        static void Cik()
        {
#if UNITY_EDITOR
            UnityEditor.EditorApplication.isPlaying = false;
#else
            Application.Quit();
#endif
        }
    }
}
