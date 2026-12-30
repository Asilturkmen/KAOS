using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Kollar
{
    /// <summary>Kol modelinin görünen yüzü: ortak ten ve seçilen karakterin kıyafeti (Riza, Deniz, Baran, Halil, Kaoscu).</summary>
    public class KolGorunus
    {
        static readonly int BaseColor = Shader.PropertyToID("_BaseColor"), Yag = Shader.PropertyToID("_Yag");
        // Ten dokusunun nötr rengi; karakterin teni buna göre çarpan olur
        static readonly Color Notr = new Color32(0xC5, 0x8E, 0x70, 255);

        readonly SkinnedMeshRenderer ten;
        readonly Dictionary<string, SkinnedMeshRenderer> kiyafetler = new();
        readonly MaterialPropertyBlock blok = new();
        readonly Material deri, eldiven;
        SkinnedMeshRenderer kiyafet;
        bool acik;

        public KolGorunus(Transform kok, Material eldiven)
        {
            foreach (var r in kok.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                r.updateWhenOffscreen = true;
                r.enabled = false;
                if (r.name == "TenV2") ten = r;
                else kiyafetler[r.name] = r;
            }
            (deri, this.eldiven) = (ten.sharedMaterial, eldiven);
        }

        public bool Acik
        {
            set
            {
                if (acik == value) return;
                acik = value;
                ten.enabled = value;
                if (kiyafet) kiyafet.enabled = value;
            }
        }

        /// <summary>Seçili karakterin kolunu giydirir.</summary>
        public void Giydir()
        {
            var k = Karakter.Karakterler.Ornek ? Karakter.Karakterler.Ornek.Secili : null;
            var ad = k != null && k.prefab ? k.prefab.transform.root.name.Replace("Oyuncu_", "") : "Kaoscu";
            if (!kiyafetler.TryGetValue(ad, out var yeni)) kiyafetler.TryGetValue(ad = "Kaoscu", out yeni);
            if (kiyafet && kiyafet != yeni) kiyafet.enabled = false;
            kiyafet = yeni;
            if (kiyafet) kiyafet.enabled = acik;

            var eldivenli = ad == "Kaoscu";
            ten.sharedMaterial = eldivenli ? eldiven : deri;
            blok.Clear();
            if (!eldivenli)
            {
                Color t = k.ten.linear, n = Notr.linear;
                blok.SetColor(BaseColor, new Color(t.r / n.r, t.g / n.g, t.b / n.b).gamma);
                blok.SetFloat(Yag, ad == "Halil" ? 1f : 0f);
            }
            ten.SetPropertyBlock(blok);
        }
    }
}
