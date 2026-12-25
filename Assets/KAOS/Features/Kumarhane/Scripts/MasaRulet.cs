using System.Collections.Generic;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Kumarhane
{
    public class MasaRulet : MasaYeri
    {
        // kumaşın ölçüleri, kumar_masa.py'deki RK ile aynı
        const float H = 0.925f, A = 0.118f, B = 0.135f, X0 = 0.37f, Y0 = 0.42f, Duz = 0.12f, Dis = 0.17f, CarkY = 0.98f, CarkH = 0.92f;
        const float InisAni = 7.2f, CarkHizi = 26f;
        static readonly Rect[] Yerler = YerleriKur();

        [SerializeField] Transform cark, top;
        [SerializeField] Material vurgu;

        readonly List<(int yer, int miktar)> sonBahisler = new();
        readonly List<Transform> vurgular = new();
        int vurgulanan = -2, gorulenTur = -1;
        bool indi;
        Camera yakin;
        RenderTexture yakinDoku;

        Rulet G => (Rulet)Gorunum;
        protected override Masa Yeni() => new Rulet();
        protected override Vector3 Deste => new(0.45f, 0.95f, -0.35f);
        protected override float Yukseklik => H;
        protected override string Baslik => "Rulet oyna";

        static Rect Kare(float r0, float r1, float k0, float k1) => Rect.MinMaxRect(X0 - B * r1, Y0 - A * k1, X0 - B * r0, Y0 - A * k0);

        /// <summary>Her bahis yerinin kumaştaki dikdörtgeni: x ve z.</summary>
        static Rect[] YerleriKur()
        {
            var y = new Rect[Rulet.YerSayisi];
            y[0] = Kare(0, 3, 0, 1);
            for (var n = 1; n <= 36; n++) { int k = (n - 1) / 3 + 1, r = 2 - (n - 1) % 3; y[n] = Kare(r, r + 1, k, k + 1); }
            float d0 = X0 - B * 3f, d1 = d0 - Duz, e1 = d1 - Dis;
            for (var i = 0; i < 3; i++)
            {
                y[Rulet.Sutun + i] = Kare(2 - i, 3 - i, 13, 14);
                y[Rulet.Duzine + i] = Rect.MinMaxRect(d1, Y0 - A * (5 + 4 * i), d0, Y0 - A * (1 + 4 * i));
            }
            foreach (var (yer, k0, k1) in new[] { (Rulet.Dusuk, 1, 2), (Rulet.Cift, 2, 3), (Rulet.Kirmizi, 3, 7), (Rulet.Siyah, 7, 11), (Rulet.Tek, 11, 12), (Rulet.Yuksek, 12, 13) })
                y[yer] = Rect.MinMaxRect(e1, Y0 - A * k1, d1, Y0 - A * k0);
            return y;
        }

        static int YerBul(Vector2 p)
        {
            for (var i = 0; i < Yerler.Length; i++) if (Yerler[i].Contains(p)) return i;
            return -1;
        }

        protected override void Diz()
        {
            gosterge.Basla();
            foreach (var p in G.Pullar)
            {
                var c = Yerler[p.Yer].center;
                // herkesin çipi karenin kendi köşesinde
                var kay = new Vector3(p.Koltuk % 2 == 0 ? 0.027f : -0.027f, 0f, p.Koltuk < 2 ? 0.024f : -0.024f);
                var tuttu = G.Durum != Rulet.Bolum.Sonuc || Rulet.Carpan(p.Yer, G.Sonuc) > 0;
                if (tuttu) gosterge.PulKoy(p.Koltuk * 100 + p.Yer, p.Miktar, new Vector3(c.x, H, c.y) + kay);
            }
            gosterge.Bitir();
        }

        protected override void Degisti()
        {
            if (G.Durum == Rulet.Bolum.Donus && gorulenTur != G.Tur)
            {
                gorulenTur = G.Tur;
                indi = false;
                if (krupiye != null) krupiye.Isaret();
            }
        }

        // ------------------------------------------------------------ çark ve top
        static float CarkAcisi(double saat) => (float)(saat * CarkHizi % 360.0);

        protected override void Oynat(float dt)
        {
            cark.localRotation = Quaternion.Euler(0f, -CarkAcisi(G.Saat), 0f);
            var gorunsun = G.Durum == Rulet.Bolum.Donus || G.Gecmis.Count > 0;
            if (top.gameObject.activeSelf != gorunsun) top.gameObject.SetActive(gorunsun);
            if (gorunsun)
            {
                var goz = 360f / 37f * System.Array.IndexOf(Rulet.Cark, (int)G.Sonuc);
                float t = G.Durum == Rulet.Bolum.Donus ? Rulet.DonusSuresi - G.Kalan : 99f, aci, r, h;
                if (t < InisAni)
                {
                    // top ters yönde koşar, yavaşlar ve tam indiği anda doğru göze denk gelir
                    var u = 1f - t / InisAni;
                    aci = CarkAcisi(G.Bitis - Rulet.DonusSuresi + InisAni) + goz + 360f * 8f * Mathf.Pow(u, 1.8f);
                    var dus = Mathf.Clamp01((t - 4.9f) / (InisAni - 4.9f));
                    r = Mathf.Lerp(0.405f, 0.268f, dus * dus * (3f - 2f * dus));
                    h = Mathf.Lerp(0.086f, 0.034f, dus) + Mathf.Abs(Mathf.Sin(dus * dus * 14f)) * 0.03f * (1f - dus) * Mathf.Clamp01(dus * 4f);
                }
                else
                {
                    aci = CarkAcisi(G.Saat) + goz;
                    r = 0.268f;
                    h = 0.034f;
                    if (G.Durum == Rulet.Bolum.Donus) indi = true;
                }
                top.localPosition = new Vector3(r * Mathf.Cos(aci * Mathf.Deg2Rad), CarkH + h, CarkY + r * Mathf.Sin(aci * Mathf.Deg2Rad));
            }
            Yakindan(Oturuyor && G.Durum != Rulet.Bolum.Bahis);
            Vurgula(G.Durum == Rulet.Bolum.Sonuc || G.Durum == Rulet.Bolum.Donus && indi ? 100 + G.Sonuc : Oturuyor && G.Durum == Rulet.Bolum.Bahis && Bakilan(out var p) ? YerBul(p) : -1);
        }

        /// <summary>Top dönerken çarkı tepeden gösteren küçük ekran.</summary>
        void Yakindan(bool ac)
        {
            if (yakin == null)
            {
                if (!ac) return;
                yakinDoku = new RenderTexture(384, 384, 16);
                yakin = new GameObject("Çark Kamerası").AddComponent<Camera>();
                yakin.transform.SetParent(transform, false);
                yakin.transform.localPosition = new Vector3(0f, CarkH + 1.15f, CarkY);
                yakin.transform.localRotation = Quaternion.LookRotation(Vector3.down, Vector3.right);
                yakin.fieldOfView = 44f;
                yakin.nearClipPlane = 0.1f;
                yakin.farClipPlane = 3f;
                yakin.targetTexture = yakinDoku;
            }
            if (yakin.enabled != ac) yakin.enabled = ac;
        }

        protected override void Gizle() => Yakindan(false);

        void OnDestroy()
        {
            if (yakinDoku != null) yakinDoku.Release();
        }

        /// <summary>Bakılan bahsin kapsadığı sayıları aydınlatır; 100 ve üstü kazanan sayıdır.</summary>
        void Vurgula(int yer)
        {
            if (yer == vurgulanan) return;
            vurgulanan = yer;
            var n = 0;
            void Ekle(int i)
            {
                if (n == vurgular.Count)
                {
                    var g = GameObject.CreatePrimitive(PrimitiveType.Quad);
                    Destroy(g.GetComponent<Collider>());
                    g.name = "Vurgu";
                    g.transform.SetParent(cark.parent, false);
                    g.transform.localRotation = Quaternion.Euler(90f, 0f, 0f);
                    var r = g.GetComponent<MeshRenderer>();
                    r.sharedMaterial = vurgu;
                    r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    vurgular.Add(g.transform);
                }
                var t = vurgular[n++];
                t.localPosition = new Vector3(Yerler[i].center.x, H + 0.002f, Yerler[i].center.y);
                t.localScale = new Vector3(Yerler[i].width - 0.01f, Yerler[i].height - 0.01f, 1f);
                t.gameObject.SetActive(true);
            }
            if (yer >= 100) Ekle(yer - 100);
            else if (yer >= 0)
            {
                Ekle(yer);
                if (yer >= 37) for (var s = 0; s < 37; s++) if (Rulet.Carpan(yer, s) > 0) Ekle(s);
            }
            for (var i = n; i < vurgular.Count; i++) vurgular[i].gameObject.SetActive(false);
        }

        // ------------------------------------------------------------ oyuncu
        protected override void Girdi(Keyboard k, Mouse m)
        {
            var yer = Yerim;
            if (yer < 0 || G.Durum != Rulet.Bolum.Bahis) return;
            CipSec(k, m);
            var o = G.Oyuncular[yer];
            if (m.rightButton.wasPressedThisFrame) { Komut(Rulet.Geri); return; }
            if (o.Hazir) return;
            if (m.leftButton.wasPressedThisFrame && Bakilan(out var p) && YerBul(p) is var b and >= 0)
            {
                var once = 0;
                foreach (var x in G.Pullar) if (x.Koltuk == yer && x.Yer == b) once = x.Miktar;
                if (once + SeciliCip > Rulet.EnCok(b)) K.Mesaj($"Buraya en çok {Ekran.Sayi(Rulet.EnCok(b))} konur.");
                else Koy(Rulet.Bahis, SeciliCip, b);
            }
            else if (k.rKey.wasPressedThisFrame && G.Konan(yer) == 0) foreach (var (y, n) in sonBahisler) { if (!Koy(Rulet.Bahis, n, y)) break; }
            else if (k.fKey.wasPressedThisFrame && G.Konan(yer) > 0)
            {
                sonBahisler.Clear();
                foreach (var x in G.Pullar) if (x.Koltuk == yer) sonBahisler.Add((x.Yer, x.Miktar));
                Hamle(Rulet.Hazir);
            }
        }

        static Color SayiRengi(int s) => s == 0 ? new Color(0.07f, 0.54f, 0.29f) : Rulet.KirmiziMi(s) ? new Color(0.72f, 0.09f, 0.12f) : new Color(0.09f, 0.09f, 0.11f);
        static string SayiAdi(int s) => s == 0 ? "0" : $"{s} {(Rulet.KirmiziMi(s) ? "Kırmızı" : "Siyah")}";

        public override void Ciz()
        {
            var yer = Yerim;
            if (yer < 0) return;
            var o = G.Oyuncular[yer];
            var konan = G.Konan(yer);
            // son sayılar
            var x = Ekran.En / 2f - G.Gecmis.Count * 17f;
            foreach (var s in G.Gecmis)
            {
                var r = new Rect(x, 24f, 32f, 26f);
                Ekran.Boya(r, SayiRengi(s), 5f);
                Ekran.Yaz(r, s.ToString(), 16, Color.white, TextAnchor.MiddleCenter, true);
                x += 34f;
            }
            if (yakin != null && yakin.enabled)
            {
                var r = new Rect(Ekran.En / 2f - 130f, 60f, 260f, 260f);
                Ekran.Kutu(new Rect(r.x - 6f, r.y - 6f, 272f, 272f));
                GUI.DrawTexture(r, yakinDoku, ScaleMode.ScaleToFit, false);
            }
            switch (G.Durum)
            {
                case Rulet.Bolum.Bahis:
                    var kalan = G.Bitis > G.Saat ? $"  ·  {Sn(G.Kalan)}" : "";
                    if (vurgulanan is >= 0 and < 100)
                    {
                        var kat = vurgulanan < 37 ? 35 : vurgulanan >= Rulet.Duzine ? 2 : 1;
                        Ekran.Tuslar(Ekran.En / 2f, 392f, (Rulet.YerAdi(vurgulanan), $"{kat} katı kazandırır", true));
                    }
                    Pano(konan == 0 ? "Bahsini koy" : $"Masada: {Ekran.Sayi(konan)}", (o.Hazir ? "Diğerleri bekleniyor" : "Kırmızıya, siyaha ya da sayılara bak ve tıkla") + kalan, Color.white);
                    CipSecimi(628f);
                    Ekran.Tuslar(Ekran.En / 2f, 662f, ("Sol tık", "Çip koy", !o.Hazir), ("Sağ tık", "Hepsini geri al", konan > 0), ("R", "Aynısı", konan == 0 && sonBahisler.Count > 0), ("F", "Çevir", konan > 0 && !o.Hazir));
                    break;
                case Rulet.Bolum.Donus:
                    if (indi) Pano(SayiAdi(G.Sonuc), "", Ekran.Altin);
                    else Pano("Top dönüyor", konan > 0 ? $"Masada {Ekran.Sayi(konan)}" : "", Color.white);
                    break;
                case Rulet.Bolum.Sonuc:
                    var fark = o.Odenen - konan;
                    if (konan == 0) Pano(SayiAdi(G.Sonuc), "", Ekran.Altin);
                    else Pano(fark > 0 ? $"KAZANDIN  +{Ekran.Sayi(fark)}" : fark == 0 ? "BAŞA BAŞ" : $"KAYBETTİN  {Ekran.Fark(fark)}", SayiAdi(G.Sonuc), fark > 0 ? Ekran.Yesil : fark == 0 ? Color.white : Ekran.Kirmizi);
                    break;
            }
        }
    }
}
