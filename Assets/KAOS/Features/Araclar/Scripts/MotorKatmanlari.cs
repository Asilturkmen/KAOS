using System;
using UnityEngine;

namespace Kaos.Araclar
{
    /// <summary>
    /// Bir motorun farklı devirlerde kaydedilmiş döngüleri. AracSes o anki devrin iki yanındaki katmanı birbirine karıştırır.
    /// Asset'leri KAOS > Araç Seslerini Kur üretir (kaynak: ArtSource/arac/motor_kayit.py).
    /// </summary>
    public class MotorKatmanlari : ScriptableObject
    {
        [Serializable]
        public struct Katman
        {
            public AudioClip klip;
            [Tooltip("Kaydın kendi devri. Klip bu devirde perde 1 ile çalar.")] public float devir;
        }

        [Tooltip("Araç rölantideyken (AracFizik.Devir 0.12) duyulan devir.")] public float rolantiDevri = 850f;
        [Tooltip("Göstergenin sonunda (AracFizik.Devir 1) duyulan devir.")] public float azamiDevir = 6200f;
        [Range(0f, 1.5f)] public float siddet = 1f;
        public Katman rolanti;
        [Tooltip("Gaza basılıyken, düşük devirden yükseğe.")] public Katman[] gazli = { };
        [Tooltip("Gaz bırakılmışken. Boşsa gazlı katmanlar kısık ve boğuk çalar.")] public Katman[] bosta = { };
        [Tooltip("Gaz kesilince egzozdan gelen patlamalar. Boş olabilir.")] public AudioClip[] patlaklar = { };

        public int Sayi => 1 + gazli.Length + bosta.Length;

        /// <summary>0 rölanti, sonra gazlılar, sonra boştakiler.</summary>
        public Katman this[int i] => i == 0 ? rolanti : i <= gazli.Length ? gazli[i - 1] : bosta[i - 1 - gazli.Length];

        public float DevirBul(float gosterge) => Mathf.Lerp(rolantiDevri, azamiDevir, Mathf.InverseLerp(0.12f, 1f, gosterge));

        /// <summary>Her katmanın sesini yazar. yuk: 0 gaz bırakılmış, 1 tam gaz.</summary>
        public void Agirliklar(float devir, float yuk, float[] agirlik)
        {
            for (var i = 0; i < Sayi; i++) agirlik[i] = 0f;
            var gaz = Mathf.Sin(yuk * Mathf.PI / 2f);
            var bos = Mathf.Cos(yuk * Mathf.PI / 2f) * 0.6f;
            if (bosta.Length == 0) { gaz = Mathf.Sqrt(gaz * gaz + bos * bos); bos = 0f; }
            Dagit(gazli, 1, devir, gaz, agirlik);
            if (bos > 0f) Dagit(bosta, 1 + gazli.Length, devir, bos, agirlik);
        }

        void Dagit(Katman[] dizi, int ilk, float devir, float ses, float[] agirlik)
        {
            var alt = -1;   // -1: rölanti
            while (alt + 1 < dizi.Length && devir > dizi[alt + 1].devir) alt++;
            var a = alt < 0 ? rolanti.devir : dizi[alt].devir;
            var gecis = alt + 1 >= dizi.Length ? 0f : Mathf.Clamp01(Mathf.Log(Mathf.Max(devir, 1f) / a) / Mathf.Log(dizi[alt + 1].devir / a));
            // katmanlar kısmen benzediği için toplam güç bu üsle sabit kalıyor (ölçüldü)
            var ust = ses * Mathf.Pow(gecis, 0.62f);
            var asagi = ses * Mathf.Pow(1f - gecis, 0.62f);
            if (alt < 0) agirlik[0] = Mathf.Sqrt(agirlik[0] * agirlik[0] + asagi * asagi);
            else agirlik[ilk + alt] = asagi;
            if (alt + 1 < dizi.Length) agirlik[ilk + alt + 1] = ust;
        }
    }
}
