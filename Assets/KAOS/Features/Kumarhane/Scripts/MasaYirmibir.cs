using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Kumarhane
{
    public class MasaYirmibir : MasaYeri
    {
        const float H = 0.925f, Mx = 0.35f;
        static readonly float[] Aci = { 118f, 160f, 200f, 242f };
        int sonBahis;

        Yirmibir G => (Yirmibir)Gorunum;
        protected override Masa Yeni() => new Yirmibir();
        protected override Vector3 Deste => new(0.36f, 1.0f, 0.74f);
        protected override float Yukseklik => H;
        protected override string Baslik => "21 oyna";

        static Vector3 El(int koltuk, int el, int eller)
        {
            var d = Yon(Aci[koltuk]);
            return new Vector3(Mx, H, 0f) + d * 0.5f + new Vector3(-d.z, 0f, d.x) * ((el - (eller - 1) / 2f) * 0.17f);
        }

        protected override void Diz()
        {
            gosterge.Basla();
            for (var i = 0; i < G.Oyuncular.Length; i++)
            {
                var o = G.Oyuncular[i];
                var d = Yon(Aci[i]);
                var yan = new Vector3(-d.z, 0f, d.x);
                gosterge.PulKoy(i * 10, o.Bahis, new Vector3(Mx, H, 0f) + d * 0.74f);
                for (var e = 0; e < o.Eller.Count; e++)
                {
                    var el = o.Eller[e];
                    var yer = El(i, e, o.Eller.Count);
                    // kartlar oyuncudan masanın ortasına doğru basamak basamak dizilir, köşeleri açıkta kalır
                    for (var k = 0; k < el.Kartlar.Count; k++) gosterge.KartKoy(i * 100 + e * 20 + k, el.Kartlar[k], yer + yan * (0.026f * (k - 0.5f)) - d * (0.022f * k) + Vector3.up * (0.0012f * (k + 1)), -d);
                    gosterge.PulKoy(i * 10 + e, G.Durum == Yirmibir.Bolum.Sonuc ? el.Odenen : el.Bahis, yer + d * 0.24f);
                }
            }
            for (var k = 0; k < G.Krupiye.Count; k++) gosterge.KartKoy(1000 + k, G.Krupiye[k], new Vector3(0.24f, H + 0.0012f * (k + 1), 0.1f - 0.105f * k), Vector3.right);
            gosterge.Bitir();
        }

        protected override void Degisti()
        {
            if (G.Durum == Yirmibir.Bolum.Dagitim && krupiye != null) krupiye.Isaret();
        }

        protected override void Girdi(Keyboard k, Mouse m)
        {
            var yer = Yerim;
            if (yer < 0) return;
            var o = G.Oyuncular[yer];
            if (G.Durum == Yirmibir.Bolum.Bahis)
            {
                CipSec(k, m);
                if (o.Hazir) { if (m.rightButton.wasPressedThisFrame) Komut(Yirmibir.Geri); return; }
                if (m.leftButton.wasPressedThisFrame) BahisKoy(SeciliCip, o);
                else if (m.rightButton.wasPressedThisFrame) Komut(Yirmibir.Geri);
                else if (k.rKey.wasPressedThisFrame && o.Bahis == 0 && sonBahis > 0) BahisKoy(Mathf.Min(sonBahis, Cuzdan.Cip), o);
                else if (k.fKey.wasPressedThisFrame && o.Bahis > 0) { sonBahis = o.Bahis; Hamle(Yirmibir.Hazir); }
                return;
            }
            var e = G.Sira == yer ? G.Oynayan : null;
            if (e == null || Kilitli) return;
            switch (Rakam(k))
            {
                case 1: Hamle(Yirmibir.Cek); break;
                case 2: Hamle(Yirmibir.Dur); break;
                case 3 when Yirmibir.Katlanir(o, e): if (Cuzdan.MasayaKoy(No, e.Bahis)) Hamle(Yirmibir.Katla, e.Bahis); else K.Mesaj("Katlamaya çipin yetmiyor."); break;
                case 4 when Yirmibir.Bolunur(o, e): if (Cuzdan.MasayaKoy(No, e.Bahis)) Hamle(Yirmibir.Bol, e.Bahis); else K.Mesaj("Bölmeye çipin yetmiyor."); break;
            }
        }

        void BahisKoy(int n, Yirmibir.Oyuncu o)
        {
            if (o.Bahis + n > Yirmibir.EnCok) { K.Mesaj($"Bu masada en çok {Ekran.Sayi(Yirmibir.EnCok)} konur."); return; }
            if (n > 0 && n < Yirmibir.EnAz) { K.Mesaj($"En az bahis {Yirmibir.EnAz}."); return; }
            Koy(Yirmibir.Bahis, n);
        }

        static string Toplam(System.Collections.Generic.IReadOnlyList<byte> el)
        {
            var t = Yirmibir.Topla(el, out var yumusak);
            return yumusak && t < 21 ? $"{t - 10}/{t}" : t.ToString();
        }

        public override void Ciz()
        {
            var yer = Yerim;
            if (yer < 0) return;
            var o = G.Oyuncular[yer];
            // kartlar masada küçük kalır: kendi ellerim sağda, krupiyeninki solda büyük görünür
            if (G.Krupiye.Count > 0) Ekran.KartSirasi(Ekran.En / 2f - 270f, 520f, G.Krupiye, $"Krupiye: {Toplam(G.Krupiye)}", false);
            for (var e = 0; e < o.Eller.Count; e++)
            {
                var cok = o.Eller.Count > 1;
                var sirada = G.Durum == Yirmibir.Bolum.Oyun && G.Sira == yer && G.SiradakiEl == e;
                Ekran.KartSirasi(Ekran.En / 2f + (cok ? 215f + e * 118f : 270f), 520f, o.Eller[e].Kartlar, cok ? $"{Toplam(o.Eller[e].Kartlar)}  ({Ekran.Sayi(o.Eller[e].Bahis)})" : $"Sen: {Toplam(o.Eller[e].Kartlar)}", sirada, cok ? 42f : 58f);
            }
            for (var i = 0; i < G.Oyuncular.Length; i++)
                for (var e = 0; e < G.Oyuncular[i].Eller.Count; e++)
                {
                    if (i == yer) continue;
                    var el = G.Oyuncular[i].Eller[e];
                    var s = Toplam(el.Kartlar);
                    if (G.Durum == Yirmibir.Bolum.Oyun && G.Sira == i && G.SiradakiEl == e) s = $"> {s} <";
                    Etiket(El(i, e, G.Oyuncular[i].Eller.Count) - Yon(Aci[i]) * 0.1f + Vector3.up * 0.07f, $"{G.Oyuncular[i].Ad}: {s}");
                }

            switch (G.Durum)
            {
                case Yirmibir.Bolum.Bahis:
                    var kalan = G.Bitis > G.Saat ? $"  ·  {Sn(G.Kalan)}" : "";
                    Pano(o.Bahis == 0 ? "Bahsini koy" : $"Bahsin: {Ekran.Sayi(o.Bahis)}", (o.Hazir ? "Diğerleri bekleniyor" : $"En az {Yirmibir.EnAz}, en çok {Ekran.Sayi(Yirmibir.EnCok)}") + kalan, Color.white);
                    CipSecimi(628f);
                    if (o.Hazir) Ekran.Tuslar(Ekran.En / 2f, 662f, ("Sağ tık", "Geri al", true));
                    else Ekran.Tuslar(Ekran.En / 2f, 662f, ("Sol tık", "Çip koy", true), ("Sağ tık", "Geri al", o.Bahis > 0), ("R", sonBahis > 0 ? $"Aynısı ({sonBahis})" : "Aynısı", o.Bahis == 0 && sonBahis > 0), ("F", "Dağıt", o.Bahis > 0));
                    break;
                case Yirmibir.Bolum.Oyun when G.Sira == yer && G.Oynayan is { } e:
                    Pano($"Elin: {Toplam(e.Kartlar)}", $"Bahis {Ekran.Sayi(e.Bahis)}  ·  {Sn(G.Kalan)}", Ekran.Altin);
                    var yeter = Cuzdan.Cip >= e.Bahis;
                    Ekran.Tuslar(Ekran.En / 2f, 638f, ("1", "Çek", true), ("2", "Dur", true), ("3", "Katla", yeter && Yirmibir.Katlanir(o, e)), ("4", "Böl", yeter && Yirmibir.Bolunur(o, e)));
                    break;
                case Yirmibir.Bolum.Oyun when G.Sira >= 0:
                    Pano($"Sıra: {G.Oyuncular[G.Sira].Ad}", Sn(G.Kalan), Color.white);
                    break;
                case Yirmibir.Bolum.Krupiye:
                    Pano("Krupiye oynuyor", "", Color.white);
                    break;
                case Yirmibir.Bolum.Sonuc when o.Eller.Count > 0:
                    Sonuc(o);
                    break;
            }
        }

        void Sonuc(Yirmibir.Oyuncu o)
        {
            int fark = 0, k = Yirmibir.Topla(G.Krupiye);
            foreach (var e in o.Eller) fark += e.Odenen - e.Bahis;
            var t = Yirmibir.Topla(o.Eller[0].Kartlar);
            var neden = o.Eller.Count > 1 ? $"Krupiye {(k > 21 ? "battı" : k.ToString())}"
                : t > 21 ? "21'i geçtin"
                : Yirmibir.Dogal(o.Eller[0].Kartlar) && fark > 0 ? "21! Üçe iki öder"
                : k > 21 ? "Krupiye battı"
                : Yirmibir.Dogal(G.Krupiye) && fark < 0 ? "Krupiyede 21 var"
                : $"Sen {t}, krupiye {k}";
            Pano(fark > 0 ? $"KAZANDIN  +{Ekran.Sayi(fark)}" : fark == 0 ? "BERABERE" : $"KAYBETTİN  {Ekran.Fark(fark)}", neden, fark > 0 ? Ekran.Yesil : fark == 0 ? Color.white : Ekran.Kirmizi);
        }
    }
}
