using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.Fakulte
{
    /// <summary>
    /// Bir oda veya bir katın koridoru. Eşyaları ilk gerektiğinde tek mesh'te birleştirir;
    /// yalnızca içinde biri varken veya kapısı aralıkken çizilir.
    /// </summary>
    public class Bolge : MonoBehaviour, IInteractable
    {
        const float OturmaMenzili = 3.2f;

        [SerializeField] MeshRenderer kabuk;
        [SerializeField] string kod;

        readonly List<Koltuk> koltuklar = new();
        readonly List<Kapi> kapilar = new();
        MeshRenderer esya;
        Vector2[][] cizgiler;
        Rect sinir;
        bool hazir;

        public string Kod => kod;
        public string Tip { get; private set; }
        public int Kat { get; private set; }
        public bool Koridor => Tip == "koridor";
        public bool Gorunur { get; private set; } = true;
        public IReadOnlyList<Koltuk> Koltuklar => koltuklar;
        public Fakulte Fakulte { get; private set; }

        public void Kur(Fakulte fakulte, Veri.Bolge veri)
        {
            Fakulte = fakulte;
            Tip = veri.tip;
            Kat = veri.kat;
            cizgiler = new Vector2[veri.cizgi.Length][];
            Vector2 en = Vector2.positiveInfinity, ust = Vector2.negativeInfinity;
            for (var i = 0; i < cizgiler.Length; i++)
            {
                var n = veri.cizgi[i].n;
                cizgiler[i] = new Vector2[n.Length / 2];
                for (var j = 0; j < cizgiler[i].Length; j++)
                {
                    var p = cizgiler[i][j] = new Vector2(n[2 * j], n[2 * j + 1]);
                    en = Vector2.Min(en, p);
                    ust = Vector2.Max(ust, p);
                }
            }
            sinir = Rect.MinMaxRect(en.x - 0.3f, en.y - 0.3f, ust.x + 0.3f, ust.y + 0.3f);
        }

        public void KapiEkle(Kapi kapi) => kapilar.Add(kapi);

        public bool KapisiAralik
        {
            get
            {
                foreach (var k in kapilar) if (k.Aralik) return true;
                return false;
            }
        }

        /// <summary>Nokta (bina ekseninde) bu bölgenin içinde mi? pay: duvar kalınlığı kadar taşma.</summary>
        public bool Icinde(Vector2 p, bool pay = true)
        {
            if (!sinir.Contains(p)) return false;
            if (pay && !Koridor) return true;
            var ic = false;
            foreach (var c in cizgiler)
                for (int i = 0, j = c.Length - 1; i < c.Length; j = i++)
                    if (c[i].y > p.y != c[j].y > p.y && p.x < (c[j].x - c[i].x) * (p.y - c[i].y) / (c[j].y - c[i].y) + c[i].x) ic = !ic;
            return ic;
        }

        public void Goster(bool acik)
        {
            if (acik) Hazirla();
            if (Gorunur == acik) return;
            Gorunur = acik;
            kabuk.enabled = acik;
            if (esya != null) esya.enabled = acik;
        }

        public void Hazirla()
        {
            if (hazir) return;
            hazir = true;
            var parcalar = new List<CombineInstance>();
            var nesne = new GameObject("Esya");
            nesne.transform.SetParent(transform, false);
            foreach (var y in Fakulte.Veri.yer)
            {
                if (y.b != kod) continue;
                var yer = new Vector3(y.p[0], y.p[2], y.p[1]);
                var don = Quaternion.Euler(0f, y.a, 0f);
                parcalar.Add(new CombineInstance { mesh = Fakulte.Model(y.e), transform = Matrix4x4.TRS(yer, don, Vector3.one) });
                var bilgi = Fakulte.Esya(y.e);
                KutuEkle(nesne, bilgi.kati, yer, y.a, don);
                Koltuk son = null;
                Vector3? ekran = null;
                var ekranAci = 0f;
                foreach (var o in bilgi.otur)
                {
                    var p = yer + don * new Vector3(o.p[0], o.p[1], o.p[2]);
                    if (o.tip == "ekran") (ekran, ekranAci) = (ekran ?? p, y.a);
                    else
                    {
                        var aci = y.a + o.p[3];
                        koltuklar.Add(son = new Koltuk { Yer = p + Quaternion.Euler(0f, aci, 0f) * new Vector3(0f, 0.015f, 0.2f), Aci = aci, Bilgisayar = o.tip == "pc" });
                    }
                }
                if (son != null && ekran != null) (son.Ekran, son.EkranAci) = (ekran.Value, ekranAci);
            }
            if (parcalar.Count == 0) return;
            var mesh = new Mesh { name = kod, indexFormat = IndexFormat.UInt32 };
            mesh.CombineMeshes(parcalar.ToArray(), true, true, false);
            mesh.UploadMeshData(true);
            nesne.AddComponent<MeshFilter>().sharedMesh = mesh;
            esya = nesne.AddComponent<MeshRenderer>();
            esya.sharedMaterial = kabuk.sharedMaterial;
            esya.shadowCastingMode = ShadowCastingMode.Off;
            esya.receiveShadows = false;
            esya.lightProbeUsage = LightProbeUsage.Off;
            esya.reflectionProbeUsage = ReflectionProbeUsage.Off;
            esya.enabled = Gorunur;
        }

        static void KutuEkle(GameObject nesne, float[] kati, Vector3 yer, float aci, Quaternion don)
        {
            var ceyrek = Mathf.Abs(Mathf.DeltaAngle(aci, Mathf.Round(aci / 90f) * 90f)) < 0.6f;
            var yan = ceyrek && Mathf.RoundToInt(aci / 90f) % 2 != 0;
            var hedef = nesne;
            for (var i = 0; i + 5 < kati.Length; i += 6)
            {
                var c = new Vector3(kati[i], kati[i + 1], kati[i + 2]);
                var s = new Vector3(kati[i + 3], kati[i + 4], kati[i + 5]);
                if (!ceyrek && hedef == nesne)   // eğik duran eşya kendi kutusunu döndürerek taşır
                {
                    hedef = new GameObject("Egik");
                    hedef.transform.SetParent(nesne.transform, false);
                    hedef.transform.SetLocalPositionAndRotation(yer, don);
                }
                var kutu = hedef.AddComponent<BoxCollider>();
                kutu.center = ceyrek ? yer + don * c : c;
                kutu.size = yan ? new Vector3(s.z, s.y, s.x) : s;
            }
        }

        // ------------------------------------------------ oturma
        /// <summary>Bakış çizgisine en yakın boş koltuk; bilgisayarlıda ekrana bakmak da sayılır.</summary>
        Koltuk Yakin()
        {
            var goz = KaosPlayer.Local.View.transform;
            var p = transform.InverseTransformPoint(goz.position);
            var yon = transform.InverseTransformDirection(goz.forward);
            var engel = Physics.Raycast(goz.position, goz.forward, out var vuran, OturmaMenzili) ? vuran.distance + 0.7f : OturmaMenzili;
            Koltuk en = null;
            var enYakin = 0.45f;
            foreach (var k in koltuklar)
            {
                if (k.Dolu) continue;
                var u = Uzaklik(k.Yer + Vector3.up * 0.5f);
                if (k.Bilgisayar) u = Mathf.Min(u, Uzaklik(k.Ekran));
                if (u < enYakin) (en, enYakin) = (k, u);
            }
            return en;

            float Uzaklik(Vector3 nokta)
            {
                var v = nokta - p;
                var t = Vector3.Dot(v, yon);
                return t < 0.2f || t > engel ? float.MaxValue : (v - yon * t).magnitude + t * 0.03f;
            }
        }

        public string Prompt
        {
            get
            {
                if (KaosPlayer.Local.IsSeated) return Fakulte.Bilgisayar.Prompt;
                var k = Yakin();
                return k == null ? null : k.Bilgisayar ? "Bilgisayarın başına otur" : "Otur";
            }
        }

        public void Interact(KaosPlayer player)
        {
            if (player.IsSeated)
            {
                Fakulte.Bilgisayar.Kullan();
                return;
            }
            var k = Yakin();
            if (k != null) Fakulte.Otur(player, this, k);
        }
    }
}
