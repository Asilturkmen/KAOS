using System.Text;
using UnityEngine;

namespace Kaos.Fakulte
{
    /// <summary>Oyuncunun başına oturduğu bilgisayar: her E'de birkaç satır kod yazılır, sonunda program derlenir.</summary>
    public class Bilgisayar : MonoBehaviour
    {
        const float HarfHizi = 34f;
        const int Satir = 13, Blok = 4;

        static readonly string[][] Programlar =
        {
            new[] { "#include \"kaos.h\"", "int main(void) {", "  Dunya d = yukle(\"DAU\");", "  int kahve = 0;", "  while (!uyku) {", "    kahve++;", "    ekle(d, araba);", "    ekle(d, uzayli);", "    if (hata) hata = 0;", "  }", "  return KAOS;", "}", "$ gcc main.c -o kaos", "main.c: 0 hata, 41 uyari", "$ ./kaos", "Calisiyor! (sebebi bilinmiyor)" },
            new[] { "from kampus import otobus", "", "def ders_kac(gun):", "  if gun == 'cuma':", "    return 0", "  return max(1, gun.ders - 2)", "", "o = otobus.cal(hat='ring')", "o.surucu = 'ben'", "while o.yakit > 0:", "  o.korna()", "$ python kacis.py", "o.yakit: 87 %", "guvenlik: 0 gorevli", "Iyi yolculuklar!" },
            new[] { "// odev3: ikili arama agaci", "Dugum ekle(Dugum k, int v) {", "  if (k == null)", "    return new Dugum(v);", "  if (v < k.deger)", "    k.sol = ekle(k.sol, v);", "  else", "    k.sag = ekle(k.sag, v);", "  return k;", "}", "$ javac Odev3.java", "$ java Odev3", "Test 1..9: gecti", "Test 10: gecti (nasil?)", "Not: AA" },
        };

        [SerializeField] TextMesh yazi;
        [SerializeField] Renderer zemin;
        [SerializeField] AudioSource klavye;

        readonly StringBuilder metin = new();
        Koltuk koltuk;
        string[] program;
        int satir;
        float harf;

        bool Yaziyor => program != null && satir < program.Length && harf >= 0f;
        public string Prompt => koltuk == null || !koltuk.Bilgisayar ? null : program == null ? "Kod yaz" : Yaziyor ? "Yazıyor..." : satir >= program.Length ? "Yeni proje aç" : "Yazmaya devam et";

        void Awake()
        {
            var font = Font.CreateDynamicFontFromOSFont(new[] { "Consolas", "Courier New" }, 44);
            yazi.font = font;
            font.material.shader = yazi.GetComponent<MeshRenderer>().sharedMaterial.shader;
            yazi.GetComponent<MeshRenderer>().sharedMaterial = font.material;
            gameObject.SetActive(false);
        }

        public void Otur(Koltuk k)
        {
            koltuk = k;
            program = null;
            if (!k.Bilgisayar) return;
            transform.SetLocalPositionAndRotation(k.Ekran, Quaternion.Euler(0f, k.EkranAci, 0f));
        }

        public void Kalk()
        {
            koltuk = null;
            program = null;
            klavye.Stop();
            gameObject.SetActive(false);
        }

        public void Kullan()
        {
            if (koltuk == null || !koltuk.Bilgisayar || Yaziyor) return;
            if (program == null || satir >= program.Length)
            {
                program = Programlar[Random.Range(0, Programlar.Length)];
                satir = 0;
                gameObject.SetActive(true);
            }
            harf = 0f;
            klavye.time = Random.Range(0f, klavye.clip.length * 0.5f);
            klavye.Play();
            Yaz();
        }

        void Update()
        {
            if (Yaziyor)
            {
                harf += Time.deltaTime * HarfHizi;
                if (harf >= program[satir].Length)
                {
                    satir++;
                    // her E birkaç satır yazar; derleme sonrası çıktı kendi akar
                    var derleme = System.Array.FindIndex(program, s => s.StartsWith("$"));
                    var cikti = satir < program.Length && satir != derleme && (satir > derleme || satir % Blok != 0);
                    harf = cikti ? 0f : -1f;
                    if (!cikti) klavye.Stop();
                }
            }
            Yaz();
        }

        void Yaz()
        {
            metin.Clear();
            var son = Mathf.Min(satir, program.Length - 1);
            for (var i = Mathf.Max(0, son - Satir + 1); i <= son; i++)
            {
                var s = program[i];
                if (i == satir) s = harf > 0f ? s[..Mathf.Min(s.Length, (int)harf)] : "";
                else if (i > satir) continue;
                var renk = s.StartsWith("$") ? "#ffffff" : s.StartsWith("//") || s.StartsWith("#") ? "#7fd08a" : i > System.Array.FindIndex(program, q => q.StartsWith("$")) ? "#f0c860" : "#c6d6f0";
                metin.Append("<color=").Append(renk).Append('>').Append(s).Append("</color>");
                if (i == son && Time.time % 1f < 0.55f) metin.Append('_');
                metin.Append('\n');
            }
            yazi.text = metin.ToString();
        }
    }
}
