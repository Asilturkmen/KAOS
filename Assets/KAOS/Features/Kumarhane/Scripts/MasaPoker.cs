using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Kumarhane
{
    public class MasaPoker : MasaYeri
    {
        const float H = 0.765f;
        // kumar_masa.py: YERPOKER
        static readonly Vector2[] Koltuk = { new(0.98f, 0.92f), new(0.12f, 1.88f), new(-1.2f, 0.66f), new(-1.2f, -0.66f), new(0.12f, -1.88f), new(0.98f, -0.92f) };
        static readonly int[] Girisler = { 400, 1000, 2000, 4000 };

        [SerializeField] Transform dagitan;

        readonly KaosCharacter[] botlar = new KaosCharacter[6];
        readonly long[] botKim = new long[6];
        int artir, sonSira = -1;
        float girisBekle;

        Poker G => (Poker)Gorunum;
        public override bool VipMi => true;
        protected override Masa Yeni() => new Poker();
        protected override Vector3 Deste => new(0.55f, 0.8f, 0f);
        protected override float Yukseklik => H;
        protected override string Baslik => "Pokere otur";

        /// <summary>Koltuğun önünde, masanın kenarına oranla k uzaklıktaki nokta.</summary>
        static Vector3 On(int i, float k)
        {
            var s = Koltuk[i];
            var e = Mathf.Sqrt(s.x * s.x / (0.78f * 0.78f) + s.y * s.y / (1.42f * 1.42f));
            return new Vector3(s.x / e * k, H, s.y / e * k);
        }

        protected override void Diz()
        {
            gosterge.Basla();
            for (var i = 0; i < 6; i++)
            {
                var o = G.Oyuncular[i];
                Vector3 yer = On(i, 0.66f), ic = -new Vector3(yer.x, 0f, yer.z).normalized, yan = new(ic.z, 0f, -ic.x);
                if (o.Dolu && o.Elde)
                    for (var k = 0; k < 2; k++) gosterge.KartKoy(i * 10 + k, o.El[k], yer + yan * (k == 0 ? -0.05f : 0.05f) + Vector3.up * 0.0012f * (k + 1), ic);
                if (!o.Dolu) continue;
                gosterge.PulKoy(i * 10, o.Yigin, On(i, 0.86f) + yan * 0.2f);
                gosterge.PulKoy(i * 10 + 1, G.Durum == Poker.Bolum.Sonuc ? o.Kazanc : o.Onunde, On(i, 0.44f));
            }
            for (var k = 0; k < G.Yer5.Count; k++) gosterge.KartKoy(100 + k, G.Yer5[k], new Vector3(0f, H + 0.001f, 0.264f - 0.132f * k), Vector3.right, 1.1f);
            var ortada = G.Pot;
            foreach (var o in G.Oyuncular) ortada -= o.Onunde;
            if (G.Durum != Poker.Bolum.Sonuc) gosterge.PulKoy(1000, ortada, new Vector3(0.24f, H, 0.03f));
            gosterge.Bitir();
            var d = G.Dagitici;
            dagitan.gameObject.SetActive(d >= 0 && G.Durum != Poker.Bolum.Bekle);
            if (d >= 0) { var y = On(d, 0.7f); dagitan.localPosition = y + new Vector3(-y.z, 0f, y.x).normalized * 0.17f; }
        }

        protected override void Degisti()
        {
            var yer = Yerim;
            // masadaki çip oyun kapanırsa geri gelsin diye her değişimde yazılır; sonuçta ortadaki pay yığına geçmiştir
            if (yer >= 0) { var o = G.Oyuncular[yer]; Cuzdan.MasadakiniYaz(No, o.Yigin + (G.Durum == Poker.Bolum.Sonuc ? 0 : o.Toplam)); }
            else Cuzdan.MasadakiniYaz(No, 0);
            if (yer >= 0 && G.Oyuncular[yer].Yigin > 0) girisBekle = 0f;
            if (G.Sira == yer && sonSira != yer && yer >= 0) artir = G.EnAzArtir(G.Oyuncular[yer]);
            if (G.Sira != sonSira && G.Durum == Poker.Bolum.Flopsuz && krupiye != null) krupiye.Isaret();
            sonSira = G.Sira;
        }

        /// <summary>Kasanın oyuncuları koltuklarda görünür.</summary>
        protected override void Oynat(float dt)
        {
            for (var i = 0; i < 6; i++)
            {
                var kim = G.Oyuncular[i].BotMu ? G.Oyuncular[i].Kim : 0;
                if (botKim[i] == kim) continue;
                botKim[i] = kim;
                if (kim == 0) { botlar[i].gameObject.SetActive(false); continue; }
                if (botlar[i] != null) Object.Destroy(botlar[i].gameObject);
                botlar[i] = K.Kisi(koltuklar[i], K.OturmaKlibi, tohum: (int)-kim - 1);   // aynı isim hep aynı kişi
                botlar[i].gameObject.SetActive(true);
                Kiyafet.Yabanci((int)-kim - 1).Giydir(botlar[i]);
            }
        }

        protected override void Oturdum() => girisBekle = 0f;

        protected override void Gizle()
        {
            for (var i = 0; i < 6; i++)
            {
                if (botKim[i] != 0) botlar[i].gameObject.SetActive(false);
                botKim[i] = 0;
            }
        }

        protected override void Girdi(Keyboard k, Mouse m)
        {
            var yer = Yerim;
            if (yer < 0) return;
            var o = G.Oyuncular[yer];
            var r = Rakam(k);
            if (o.Yigin == 0 && !o.KartVar)
            {
                if (r is >= 1 and <= 4 && Time.unscaledTime > girisBekle)
                {
                    if (Koy(Poker.Giris, Girisler[r - 1])) girisBekle = Time.unscaledTime + 2f;
                }
                return;
            }
            if (G.Sira != yer) return;
            if (Teker(m) is var t and not 0) artir += t * (k.leftShiftKey.isPressed ? 100 : Poker.Buyuk);
            artir = Mathf.Clamp(artir, G.EnAzArtir(o), G.EnCokArtir(o));
            if (Kilitli) return;
            var artirir = G.Artirabilir(o);
            switch (r)
            {
                case 1 when G.EnYuksek > o.Onunde: Hamle(Poker.Cekil); break;
                case 2: Hamle(Poker.Gor); break;
                case 3 when artirir: Hamle(Poker.Artir, artir); break;
                case 4 when artirir: Hamle(Poker.Artir, G.EnCokArtir(o)); break;
                case 4 when G.EnYuksek > o.Onunde: Hamle(Poker.Gor); break;
            }
        }

        public override void Ciz()
        {
            var yer = Yerim;
            if (yer < 0) return;
            var o = G.Oyuncular[yer];
            for (var i = 0; i < 6; i++)
            {
                var x = G.Oyuncular[i];
                if (i == yer || !x.Dolu || x.Ad.Length == 0) continue;
                var s = $"{x.Ad}  {Ekran.Sayi(x.Yigin)}" + (x.Hareket.Length > 0 ? $"  ·  {x.Hareket}" : "");
                Etiket(On(i, 0.95f) + Vector3.up * (0.62f + i % 2 * 0.1f), G.Sira == i ? $"> {s} <" : s);
            }
            if (G.Pot > 0 && G.Yer5.Count == 0 && G.Durum != Poker.Bolum.Sonuc) Etiket(new Vector3(0.3f, H + 0.12f, 0f), $"Ortada {Ekran.Sayi(G.Pot)}");

            if (o.Yigin == 0 && !o.KartVar)
            {
                if (Time.unscaledTime < girisBekle) { Pano("Çiplerin geliyor", "", Color.white); return; }
                Pano("Masaya kaç çip getiriyorsun?", "Körler 10 / 20. Kalkınca kalanı geri alırsın.", Color.white);
                Ekran.Tuslar(Ekran.En / 2f, 638f, ("1", "400", Cuzdan.Cip >= 400), ("2", "1.000", Cuzdan.Cip >= 1000), ("3", "2.000", Cuzdan.Cip >= 2000), ("4", "4.000", Cuzdan.Cip >= 4000));
                return;
            }

            if (G.Yer5.Count > 0) Ekran.KartSirasi(Ekran.En / 2f, 40f, G.Yer5, $"Ortada {Ekran.Sayi(G.Pot)}", false, 54f);
            if (o.KartVar && o.El[0] != Kart.Kapali)
            {
                var x = Ekran.En / 2f + 210f;
                for (var k = 0; k < 2; k++) Ekran.KartCiz(new Rect(x + k * 74f, 540f, 70f, 98f), o.El[k]);
                Ekran.Tuslar(x + 74f, 644f, (PokerEli.Ad(o.El, G.Yer5), $"Çip {Ekran.Sayi(o.Yigin)}", true));
            }
            if (G.Durum == Poker.Bolum.Sonuc) { Sonuc(yer, o); return; }
            if (!G.ElVar) { Pano("Yeni el birazdan", "", Color.white); return; }
            if (!o.Elde) { Pano(o.KartVar ? "Çekildin" : "Sonraki elde oyundasın", G.Sira >= 0 ? $"Sıra: {G.Oyuncular[G.Sira].Ad}" : "", Ekran.Soluk); return; }
            if (G.Sira != yer) { Pano(G.Sira >= 0 ? $"Sıra: {G.Oyuncular[G.Sira].Ad}" : "Kartlar açılıyor", o.Yigin == 0 ? "Bütün çiplerin ortada" : "", Color.white); return; }

            var gor = G.GormekIcin(o);
            var artirir = G.Artirabilir(o);
            Pano("Sıra sende", $"{(gor > 0 ? $"Görmek için {Ekran.Sayi(gor)}" : "Bahis yok")}  ·  {Sn(G.Kalan)}", Ekran.Altin);
            Ekran.Tuslar(Ekran.En / 2f - 60f, 676f, ("1", "Çekil", gor > 0), ("2", gor > 0 ? $"Gör ({Ekran.Sayi(gor)})" : "Pas", true), ("3", $"{(G.EnYuksek > 0 ? "Artır" : "Bahis")}: {Ekran.Sayi(artir)} (tekerlek)", artirir), ("4", "Hepsi", artirir || gor > 0));
        }

        void Sonuc(int yer, Poker.Oyuncu o)
        {
            var en = -1;
            for (var i = 0; i < 6; i++) if (G.Oyuncular[i].Kazanc > 0 && (en < 0 || G.Oyuncular[i].Kazanc > G.Oyuncular[en].Kazanc)) en = i;
            if (en < 0) return;
            var k = G.Oyuncular[en];
            var el = k.Elde && k.El[0] != Kart.Kapali && G.Yer5.Count == 5 ? PokerEli.Ad(k.El, G.Yer5) : "Herkes çekildi";
            if (o.Kazanc > o.Toplam) Pano($"KAZANDIN  +{Ekran.Sayi(o.Kazanc - o.Toplam)}", o.Elde && G.Yer5.Count == 5 ? PokerEli.Ad(o.El, G.Yer5) : "Herkes çekildi", Ekran.Yesil);
            else Pano($"{k.Ad} kazandı  +{Ekran.Sayi(k.Kazanc)}", el, o.Toplam > 0 ? Ekran.Kirmizi : Color.white);
        }
    }
}
