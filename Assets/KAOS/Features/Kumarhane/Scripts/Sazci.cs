using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// Sahnede bağlama çalan adam. Duruş modelin kendisindedir; burada sağ el tezeneyi vurur, sol el sap üzerinde perde değiştirir,
    /// gövde, baş ve ayak ritme uyar, ağız şarkının sözleriyle açılır (SahneMuzigi).
    /// </summary>
    public class Sazci : MonoBehaviour
    {
        [SerializeField, Tooltip("Dakikadaki vuruş. Dansın 8 saniyelik döngüsü 16 vuruştur, şarkılar da 120'dir.")] float tempo = 120f;

        class Kemik { public Transform t; public Quaternion ilk, kok; }

        class Kol
        {
            public Kemik ust, alt, el;
            public Vector3 elYeri;          // bilek, sazın kendi ekseninde
            public Quaternion elYonu;       // elin saza göre dönüşü
            public float ustBoy, altBoy;
        }

        // sekiz yarım vuruşluk tezene kalıbı: +1 aşağı, -1 yukarı, 0 es
        static readonly float[] Tezene = { 1f, 0f, 1f, -0.8f, 1f, -0.7f, 0.8f, -0.8f };
        // sol elin sap boyunca yerleri (m); artı değer burguya doğru
        static readonly float[] Perdeler = { 0f, 0.045f, 0.02f, -0.05f, -0.09f, -0.03f, 0.06f, 0f, -0.12f, -0.07f, 0.03f };

        readonly Dictionary<string, Kemik> kemikler = new();
        readonly Kemik[] parmaklar = new Kemik[4];
        Kol sag, sol;
        Transform saz;
        Vector3 sapYonu;                    // sazın kendi ekseninde
        Vector3 yukari, on;                 // kapağın düzleminde yukarı ve kapağın baktığı yön, sazın kendi ekseninde
        float eskiPerde, perde, perdeZamani = -9f;
        int sonVurus = -1;
        Vector2 bakis, bakisHedef;
        SahneMuzigi muzik;
        float agiz;

        void Awake()
        {
            foreach (var t in GetComponentsInChildren<Transform>(true))
                if (t != transform) kemikler[t.name] = new Kemik { t = t, ilk = t.localRotation, kok = Quaternion.Inverse(transform.rotation) * t.rotation };
            saz = kemikler["Saz"].t;
            for (var i = 0; i < 4; i++) parmaklar[i] = kemikler["Parmak" + (i + 1)];
            var u = transform.TransformDirection(new Vector3(-0.9f, 0.43f, 0.06f).normalized);   // sazci.py'deki AU ve AF
            var o = Vector3.ProjectOnPlane(transform.TransformDirection(new Vector3(0f, 0.24f, 0.97f)), u).normalized;
            sapYonu = saz.InverseTransformDirection(u);
            on = saz.InverseTransformDirection(o);
            yukari = saz.InverseTransformDirection(Vector3.Cross(o, u));
            muzik = GetComponent<SahneMuzigi>();
            sag = KolKur("_r");
            sol = KolKur("_l");
        }

        Kol KolKur(string yan)
        {
            var k = new Kol { ust = kemikler["UstKol" + yan], alt = kemikler["AltKol" + yan], el = kemikler["El" + yan] };
            k.elYeri = Quaternion.Inverse(saz.rotation) * (k.el.t.position - saz.position);
            k.elYonu = Quaternion.Inverse(saz.rotation) * k.el.t.rotation;
            k.ustBoy = Vector3.Distance(k.ust.t.position, k.alt.t.position);
            k.altBoy = Vector3.Distance(k.alt.t.position, k.el.t.position);
            return k;
        }

        /// <summary>Kemiği adamın kendi eksenlerinde döndürür: x öne eğme, y yana çevirme, z yatırma.</summary>
        static void Dondur(Kemik k, float x, float y = 0f, float z = 0f) => k.t.localRotation = k.ilk * Quaternion.Inverse(k.kok) * Quaternion.Euler(x, y, z) * k.kok;

        /// <summary>Bileği hedefe götürür; dirsek modeldeki tarafta kalır.</summary>
        static void Uzan(Kol k, Vector3 hedef, Quaternion yon)
        {
            k.ust.t.localRotation = k.ust.ilk;
            k.alt.t.localRotation = k.alt.ilk;
            var omuz = k.ust.t.position;
            var dirsek = k.alt.t.position;
            var d = hedef - omuz;
            var uzak = Mathf.Clamp(d.magnitude, Mathf.Abs(k.ustBoy - k.altBoy) + 0.01f, k.ustBoy + k.altBoy - 0.002f);
            d.Normalize();
            var yan = Vector3.ProjectOnPlane(dirsek - omuz, d).normalized;
            var boyuna = (uzak * uzak + k.ustBoy * k.ustBoy - k.altBoy * k.altBoy) / (2f * uzak);
            var yeni = omuz + d * boyuna + yan * Mathf.Sqrt(Mathf.Max(0f, k.ustBoy * k.ustBoy - boyuna * boyuna));
            k.ust.t.rotation = Quaternion.FromToRotation(dirsek - omuz, yeni - omuz) * k.ust.t.rotation;
            k.alt.t.rotation = Quaternion.FromToRotation(k.el.t.position - k.alt.t.position, omuz + d * uzak - k.alt.t.position) * k.alt.t.rotation;
            k.el.t.rotation = yon;
        }

        void LateUpdate()
        {
            var vurus = (float)(SahneSaati.Simdi % 3600.0) * tempo / 60f;
            var dt = Time.deltaTime;

            // sol elin perdesi: bir ya da iki vuruşta bir kayar
            var n = Mathf.FloorToInt(vurus);
            if (n != sonVurus)
            {
                sonVurus = n;
                if (n % 2 == 0 || Random.value < 0.45f)
                {
                    eskiPerde = Perde(vurus);
                    perde = Perdeler[Random.Range(0, Perdeler.Length)];
                    perdeZamani = vurus;
                }
                // söylediği için ağzı mikrofondan uzaklaşmaz: gözü bazen sapa, bazen öndeki dansöze kayar
                if (n % 6 == 0)
                {
                    var r = Random.value;
                    bakisHedef = r < 0.3f ? new Vector2(-9f, 5f) : r < 0.75f ? new Vector2(9f, -1f) : new Vector2(Random.Range(-3f, 5f), -3f);
                }
            }
            bakis = Vector2.Lerp(bakis, bakisHedef, 1f - Mathf.Exp(-3.2f * dt));

            // gövde ve baş
            var dalga = Mathf.Sin(vurus * Mathf.PI);
            var vur = Mathf.Pow(Mathf.Abs(Mathf.Cos(vurus * Mathf.PI)), 3f);
            Dondur(kemikler["Govde"], -0.5f + vur * 0.7f, dalga * 1.2f, dalga * 0.9f);
            Dondur(kemikler["Boyun"], bakis.y * 0.35f + vur * 0.8f, bakis.x * 0.35f, -dalga * 0.9f);
            Dondur(kemikler["Kafa"], bakis.y * 0.65f + vur * 2.6f, bakis.x * 0.65f, -dalga * 2.4f + bakis.x * 0.08f);

            // ağız: söz varken heceyle açılıp kapanır
            agiz = Mathf.Lerp(agiz, muzik.Agiz, 1f - Mathf.Exp(-28f * dt));
            Dondur(kemikler["Cene"], agiz * 8.5f);

            // sağ el: tezene tellerin üstünden iner, geri çıkarken kapaktan hafif uzaklaşır
            var s = vurus * 2f;
            var i = Mathf.FloorToInt(s);
            var f = s - i;
            float simdi = Tezene[i & 7], onceki = Tezene[(i + 7) & 7];
            float Yer(float t) => t > 0f ? -0.020f : t < 0f ? 0.016f : 0.010f;
            var iner = Mathf.SmoothStep(0f, 1f, Mathf.Clamp01(f / 0.42f));
            var yer = Mathf.Lerp(Yer(onceki), Yer(simdi), iner);
            var kalk = simdi > 0f && onceki > 0f ? 0f : Mathf.Sin(Mathf.Clamp01(f / 0.42f) * Mathf.PI) * (simdi < 0f ? 0.004f : 0f);
            // iki aşağı vuruş arasında el yukarı döner
            if (simdi >= 0f && Tezene[(i + 1) & 7] > 0f && f > 0.5f)
            {
                var g = Mathf.SmoothStep(0f, 1f, (f - 0.5f) / 0.5f);
                yer = Mathf.Lerp(yer, 0.016f, g);
                kalk = Mathf.Sin(g * Mathf.PI) * 0.010f + g * 0.002f;
            }
            else if (onceki >= 0f && simdi > 0f) yer = Mathf.Lerp(0.016f, Yer(simdi), iner);
            var elYeri = sag.elYeri + yukari * (yer * 0.55f) + on * kalk;
            Uzan(sag, saz.position + saz.rotation * elYeri, saz.rotation * Quaternion.AngleAxis(-yer * 520f, on) * sag.elYonu);

            // sol el: sap boyunca kayar, parmaklar sırayla basar
            var p = Perde(vurus);
            Uzan(sol, saz.position + saz.rotation * (sol.elYeri + sapYonu * p), saz.rotation * Quaternion.AngleAxis(p * 60f, on) * sol.elYonu);
            var eksen = saz.rotation * sapYonu;
            for (var k = 0; k < 4; k++)
            {
                var acik = Mathf.PerlinNoise(k * 7.3f + 0.5f, s * 0.9f);
                acik = Mathf.SmoothStep(0f, 1f, Mathf.InverseLerp(0.42f, 0.62f, acik)) * (k == 0 ? 0.35f : 1f);
                parmaklar[k].t.localRotation = parmaklar[k].ilk;
                parmaklar[k].t.rotation = Quaternion.AngleAxis(acik * 20f, eksen) * parmaklar[k].t.rotation;
            }

            // ayak ritmi: sol ayağın burnu her vuruşta kalkar
            Dondur(kemikler["Ayak_l"], -Mathf.Pow(Mathf.Max(0f, Mathf.Sin(vurus * Mathf.PI * 2f)), 0.8f) * 11f);
        }

        float Perde(float vurus) => Mathf.Lerp(eskiPerde, perde, Mathf.SmoothStep(0f, 1f, (vurus - perdeZamani) / 0.35f));
    }
}
