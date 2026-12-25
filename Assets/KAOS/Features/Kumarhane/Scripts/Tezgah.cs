using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Kumarhane
{
    /// <summary>Girişteki kasa ve vestiyer. E ile açılır, rakamlarla kullanılır, uzaklaşınca kapanır.</summary>
    public class Tezgah : MonoBehaviour, IInteractable
    {
        public enum Tur { Kasa, Dukkan }

        const float Uzak = 4.2f;
        static readonly int[] Alim = { 500, 2000 };

        [SerializeField] Tur tur;
        [SerializeField] Gorevli gorevli;
        bool acik;

        static Kumarhane K => Kumarhane.Ornek;
        public string Prompt => acik ? null : tur == Tur.Kasa ? "Çip al, bozdur, kredi çek" : "Silah, kıyafet, araba al";

        public void Interact(KaosPlayer player)
        {
            acik = true;
            gorevli.Soyle(tur == Tur.Kasa ? "Buyurun, ne kadarlık çip olsun?" : "Çipin varsa her şey var.");
        }

        public void Guncelle()
        {
            if (!acik) return;
            var p = KaosPlayer.Local;
            if (p.IsSeated || !p.ControlEnabled || (p.transform.position - transform.position).sqrMagnitude > Uzak * Uzak) { acik = false; return; }
            var k = Keyboard.current;
            if (k == null || p.MenuOpen) return;
            for (var i = 0; i < 6; i++)
                if (k[Key.Digit1 + i].wasPressedThisFrame || k[Key.Numpad1 + i].wasPressedThisFrame)
                {
                    if (tur == Tur.Kasa) Kasa(i + 1);
                    else K.Dukkan.Sec(i, gorevli);
                }
        }

        void Kasa(int n)
        {
            switch (n)
            {
                case 1:
                case 2:
                    gorevli.Soyle(Cuzdan.CipAl(Alim[n - 1]) > 0 ? "Bol şans!" : "Paran kalmamış.");
                    break;
                case 3:
                    gorevli.Soyle(Cuzdan.CipAl(int.MaxValue) > 0 ? "Hepsi çip oldu. Cesursun!" : "Paran kalmamış.");
                    break;
                case 4:
                    gorevli.Soyle(Cuzdan.Bozdur() is var b and > 0 ? $"{Ekran.Sayi(b)} lira, güle güle harca." : "Bozduracak çipin yok.");
                    break;
                case 5 when Cuzdan.Borc > 0:
                    gorevli.Soyle(Cuzdan.BorcOde() ? "Hesap kapandı, teşekkürler." : "Borcu kapatmaya yetmiyor.");
                    break;
                case 5:
                    gorevli.Soyle(Cuzdan.KrediAl() ? $"{Ekran.Sayi(Cuzdan.KrediGeri)} olarak geri ver. 10 dakikan var." : "Paran varken kredi vermiyoruz.");
                    break;
            }
        }

        public void Ciz()
        {
            gorevli.Ciz(KaosPlayer.Local.View);
            if (!acik) return;
            if (tur == Tur.Dukkan) { K.Dukkan.Ciz(); return; }
            var r = new Rect(Ekran.En / 2f - 190f, 400f, 380f, 212f);
            Ekran.Kutu(r);
            Ekran.Yaz(new Rect(r.x, r.y + 6f, r.width, 30f), "KASA", 22, Ekran.Altin, TextAnchor.MiddleCenter, true);
            var para = Cuzdan.Para;
            Satir(r, 0, "1", $"{Alim[0]} liralık çip al", para > 0);
            Satir(r, 1, "2", $"{Ekran.Sayi(Alim[1])} liralık çip al", para > 0);
            Satir(r, 2, "3", "Bütün paramı çip yap", para > 0);
            Satir(r, 3, "4", $"Bütün çipleri bozdur ({Ekran.Sayi(Cuzdan.Cip)})", Cuzdan.Cip > 0);
            if (Cuzdan.Borc > 0) Satir(r, 4, "5", $"Borcu öde ({Ekran.Sayi(Cuzdan.Borc)})", Cuzdan.Cip + para >= Cuzdan.Borc);
            else Satir(r, 4, "5", $"Kredi: {Ekran.Sayi(Cuzdan.Kredi)} al, 10 dakikada {Ekran.Sayi(Cuzdan.KrediGeri)} öde", Cuzdan.KrediVerilir);
        }

        public static void Satir(Rect r, int i, string tus, string yazi, bool acik, string sag = null)
        {
            var y = r.y + 42f + i * 32f;
            Ekran.Boya(new Rect(r.x + 16f, y, 26f, 26f), acik ? Ekran.Altin : new Color(1f, 1f, 1f, 0.15f), 5f);
            Ekran.Yaz(new Rect(r.x + 16f, y, 26f, 26f), tus, 15, acik ? new Color(0.1f, 0.06f, 0.05f) : Ekran.Soluk, TextAnchor.MiddleCenter, true);
            Ekran.Yaz(new Rect(r.x + 54f, y, r.width - 64f, 26f), yazi, 16, acik ? Color.white : new Color(1f, 1f, 1f, 0.4f));
            if (sag != null) Ekran.Yaz(new Rect(r.x + 54f, y, r.width - 70f, 26f), sag, 16, acik ? Ekran.Altin : new Color(1f, 1f, 1f, 0.4f), TextAnchor.MiddleRight, true);
        }
    }
}
