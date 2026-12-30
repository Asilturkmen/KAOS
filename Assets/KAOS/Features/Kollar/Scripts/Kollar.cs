using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Kollar
{
    /// <summary>
    /// Birinci şahıs kolları. Elde ne varsa onun el noktalarına (mesh'i _SagEl / _SolEl ile biten çizimler) gerçek, bükülen kollarla uzanır.
    /// Tutuşlar KavramaListesi'nden gelir; "KAOS/Kolları kur" parmakları eşyanın yüzeyine kendiliğinden kapatır.
    /// Kendi silahından geçici tutuş vermek için Tick içinde Kavra çağır.
    /// </summary>
    [DefaultExecutionOrder(900)]
    public class Kollar : MonoBehaviour
    {
        class Yan
        {
            public Kol Kol;
            public Transform Nokta;
            public Kavrama Tutus;
            public Kavrama Gecici;
            public Transform GeciciNokta;
            public float GeciciOran;
            public float Gorunur;
            public Vector3 SonBilek, SonDirsek;
            public Quaternion SonYon = Quaternion.identity;
        }

        static readonly int BaseColor = Shader.PropertyToID("_BaseColor");
        public static Kollar Ornek { get; private set; }

        [SerializeField] GameObject model;
        [SerializeField] KavramaListesi kavramalar;
        [Tooltip("Omzun kameraya göre yeri (sağ).")]
        [SerializeField] Vector3 omuz = new(0.19f, -0.25f, -0.15f);

        readonly Yan[] yanlar = new Yan[2];
        KaosPlayer oyuncu;
        Transform kok;
        SkinnedMeshRenderer cizim;
        MaterialPropertyBlock blok;
        HandItem eldeki;
        Renderer isaret;
        Weapon silah;
        int mermi;
        float tetik;
        Spring salinim;
        Transform sarjor;

        void Awake() => Ornek = this;

        void Start()
        {
            oyuncu = KaosPlayer.Local;
            if (oyuncu == null) { enabled = false; return; }
            kok = Instantiate(model).transform;
            kok.name = "Kollar";
            for (var i = 0; i < 2; i++) yanlar[i] = new Yan { Kol = new Kol(kok, i == 1) };
            cizim = kok.GetComponentInChildren<SkinnedMeshRenderer>();
            blok = new MaterialPropertyBlock();
            kok.SetParent(oyuncu.View.transform, false);
            cizim.enabled = false;
        }

        void OnDestroy()
        {
            if (kok != null) Destroy(kok.gameObject);
        }

        /// <summary>Bu karede bir eli başka bir yere götürür (0 kendi tutuşu, 1 tam orada). kavrama listedeki ad, nokta onun sıfır noktasıdır.</summary>
        public static void Kavra(bool sol, string kavrama, Transform nokta, float oran)
        {
            if (Ornek == null || Ornek.kok == null || oran <= 0.001f) return;
            var y = Ornek.yanlar[sol ? 1 : 0];
            (y.Gecici, y.GeciciNokta, y.GeciciOran) = (Ornek.kavramalar.Bul("", kavrama), nokta, oran);
        }

        void LateUpdate()
        {
            if (oyuncu == null || kok == null) return;
            var e = oyuncu.Weapons.InHand;
            if (e != eldeki) Degis(e);
            var acik = eldeki != null && oyuncu.View.isActiveAndEnabled && (isaret == null || !isaret.forceRenderingOff);
            if (cizim.enabled != acik) cizim.enabled = acik;
            if (!acik) return;

            var dt = Time.deltaTime;
            var kam = oyuncu.View.transform;
            Tetik(dt);
            if (sarjor != null) SarjorDegistir();

            // Dirsekler bakış ve yürüyüşle ellerden biraz geç gelir
            var bakis = Vector2.ClampMagnitude(oyuncu.CameraRig.LookVelocity, 400f);
            var adim = oyuncu.Motor.StridePhase * Mathf.PI;
            var hedef = new Vector3(-bakis.x * 0.00035f + Mathf.Sin(adim) * 0.02f * oyuncu.CameraRig.BobWeight, -bakis.y * 0.0003f + Mathf.Cos(adim * 2f) * 0.012f * oyuncu.CameraRig.BobWeight, 0f);
            salinim.Step(hedef, 9f, 0.55f, dt);

            foreach (var y in yanlar) Yerlestir(y, kam, dt);
        }

        void Yerlestir(Yan y, Transform kam, float dt)
        {
            var sag = y.Kol.Sol ? -1f : 1f;
            var t = y.Tutus;
            var g = y.GeciciOran > 0f ? y.Gecici : null;
            if (t == null && g == null)
            {
                // Boştaki el ekranın altında bekler
                y.Kol.Uzan(kam.TransformPoint(new Vector3(omuz.x * sag, omuz.y - 0.4f, omuz.z - 0.3f)), kam.TransformPoint(new Vector3(0.25f * sag, -1f, 0f)), kam.rotation, -kam.up);
                y.GeciciOran = 0f;
                return;
            }
            var ana = t ?? g;
            var nokta = t != null ? y.Nokta : y.GeciciNokta;
            var bilek = nokta.TransformPoint(ana.bilek);
            var yon = nokta.rotation * ana.yon;
            var dirsek = nokta.rotation * ana.dirsek;
            if (g != null && t != null)
            {
                var o = y.GeciciOran;
                bilek = Vector3.Lerp(bilek, y.GeciciNokta.TransformPoint(g.bilek), o);
                yon = Quaternion.Slerp(yon, y.GeciciNokta.rotation * g.yon, o);
                dirsek = Vector3.Slerp(dirsek, y.GeciciNokta.rotation * g.dirsek, o);
            }
            // Dirsek silahla dönse de aşağı ve dışarı düşer
            var yercekimi = kam.rotation * new Vector3(0.55f * sag, -1f, -0.1f).normalized;
            var omuzYeri = kam.TransformPoint(new Vector3(omuz.x * sag, omuz.y, omuz.z) + salinim.Value * 0.6f);
            y.Kol.Uzan(omuzYeri, bilek, yon, dirsek.normalized * 0.6f + yercekimi + kam.rotation * salinim.Value * 6f);
            y.Kol.Buk(g != null && y.GeciciOran > 0.35f ? g.parmak : ana.parmak, 1f - Mathf.Exp(-22f * dt));
            if (!y.Kol.Sol && silah != null && silah.FiresBullets && y.GeciciOran < 0.3f)
                for (var i = 0; i < 3; i++) y.Kol.BukTek(i, Quaternion.SlerpUnclamped(Quaternion.identity, y.Kol.Simdi(i), 1f + tetik * (i == 0 ? 0.12f : 0.3f)));
            y.GeciciOran = 0f;
        }

        void Tetik(float dt)
        {
            if (silah == null) return;
            if (silah.Ammo < mermi) tetik = 1f;
            mermi = silah.Ammo;
            tetik = Mathf.MoveTowards(tetik, 0f, dt * 7f);
        }

        /// <summary>Sol el şarjöre gider, onunla iner, yenisini getirip yerine oturtur.</summary>
        void SarjorDegistir()
        {
            var t = silah.ReloadProgress;
            if (t <= 0f) return;
            var o = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0f, 0.09f, t)) - Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.74f, 0.92f, t));
            Kavra(true, sarjor.name + "_SolEl", sarjor, o);
        }

        void Degis(HandItem e)
        {
            eldeki = e;
            silah = e as Weapon;
            isaret = null;
            sarjor = null;
            foreach (var y in yanlar) (y.Nokta, y.Tutus, y.GeciciOran) = (null, null, 0f);
            if (e == null) return;
            if (silah != null) mermi = silah.Ammo;
            var esya = e.name.Replace("(Clone)", "");
            foreach (var r in e.GetComponentsInChildren<Renderer>(true))
            {
                var ad = r.TryGetComponent<MeshFilter>(out var f) && f.sharedMesh != null ? f.sharedMesh.name : "";
                var sol = ad.EndsWith("_SolEl");
                if (!sol && !ad.EndsWith("_SagEl"))
                {
                    if (isaret == null && r is MeshRenderer) isaret = r;
                    if (r.name.EndsWith("_Sarjor") && kavramalar.Bul("", r.name + "_SolEl") != null) sarjor = r.transform;
                    continue;
                }
                r.enabled = false;
                var y = yanlar[sol ? 1 : 0];
                (y.Nokta, y.Tutus) = (r.transform, kavramalar.Bul(esya, ad));
                if (y.Tutus == null) r.enabled = true;   // tanınmayan eşya eski eliyle görünür
                else y.Kol.Buk(y.Tutus.parmak, 1f);
            }
            Boya(oyuncu, cizim, blok);
        }

        static Material asilKumas, ciplak;
        // Ten dokusu zaten açık tenlidir, karakterin rengi ona göre çarpan olur
        static Color Ten(Color c) => new(Mathf.Min(1.1f, c.r / 0.80f), Mathf.Min(1.1f, c.g / 0.56f), Mathf.Min(1.1f, c.b / 0.43f), 1f);

        /// <summary>Kumaş, karakterin montuyla aynı renkte olur (kıyafet değişince de).</summary>
        internal static void Boya(KaosPlayer oyuncu, Renderer cizim, MaterialPropertyBlock blok)
        {
            // Seçilen karakterin kolu ve teni (Kaos.Karakter). 0 kumaş, 1 ten.
            var k = Karakter.Karakterler.Ornek ? Karakter.Karakterler.Ornek.Secili : null;
            if (k != null)
            {
                if (cizim.sharedMaterials.Length > 1)
                {
                    asilKumas = asilKumas ? asilKumas : cizim.sharedMaterials[0];
                    var m2 = cizim.sharedMaterials;
                    if (k.kisaKol && !ciplak)
                    {
                        // Ten dokusunda kolun yeri boyalı değil: düz renk, hafif gözenek
                        ciplak = new Material(m2[1]) { name = "KolCiplak" };
                        ciplak.SetTexture("_BaseMap", null);
                        ciplak.SetFloat("_BumpScale", 0.12f);
                        ciplak.SetFloat("_Smoothness", 0.30f);
                    }
                    var yeni = k.kisaKol ? ciplak : asilKumas;
                    if (m2[0] != yeni) { m2[0] = yeni; cizim.sharedMaterials = m2; }
                    blok.Clear();
                    blok.SetColor(BaseColor, Ten(k.ten));
                    cizim.SetPropertyBlock(blok, 1);
                }
                blok.Clear();
                blok.SetColor(BaseColor, k.kisaKol ? k.ten : k.kol);
                cizim.SetPropertyBlock(blok, 0);
                return;
            }
            foreach (var r in oyuncu.Character.GetComponentsInChildren<Renderer>(true))
            {
                var m = r.sharedMaterials;
                for (var i = 0; i < m.Length; i++)
                {
                    if (m[i] == null || m[i].name != "Mont") continue;
                    var renk = m[i].GetColor(BaseColor);
                    if (r.HasPropertyBlock())
                    {
                        r.GetPropertyBlock(blok, i);
                        if (blok.HasColor(BaseColor)) renk = blok.GetColor(BaseColor);
                    }
                    blok.Clear();
                    blok.SetColor(BaseColor, renk);
                    cizim.SetPropertyBlock(blok, 0);
                    return;
                }
            }
        }
    }
}
