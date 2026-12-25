using System;
using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// Sazcının söylediği şarkılar, sırayla ve durmadan çalar. Sesler ve ağız hareketleri: ArtSource/sazci/sarkilar.py.
    /// Yeni şarkı eklemek için 120 vuruşluk ve uzunluğu 8 saniyenin katı bir ses gerekir, yoksa dans vuruştan kayar.
    /// </summary>
    [RequireComponent(typeof(AudioSource))]
    public class SahneMuzigi : MonoBehaviour
    {
        const float AgizHizi = 25f;     // ağız dosyasında saniyedeki değer sayısı

        [SerializeField] AudioClip[] sarkilar;
        [SerializeField, Tooltip("Her şarkının ağız açıklığı: ilk satır adı, ikinci satır 0-9 arası değerler.")] TextAsset[] agizlar;

        AudioSource ses;
        string[] acikliklar;
        double[] uzunluklar;
        double toplam;
        int calan = -1;
        float sonDuzeltme;

        /// <summary>Şu an ağzın ne kadar açık olduğu, 0-1.</summary>
        public float Agiz { get; private set; }

        void Awake()
        {
            ses = GetComponent<AudioSource>();
            acikliklar = Array.ConvertAll(agizlar, a => a.text.Split('\n')[1].Trim());
            uzunluklar = Array.ConvertAll(sarkilar, s => Math.Round(s.length / 8.0) * 8.0);
            foreach (var u in uzunluklar) toplam += u;
        }

        // kumarhaneye her inişte şarkının o anki yerinden girer
        void OnEnable() => calan = -1;

        void Update()
        {
            var yer = SahneSaati.Simdi % toplam;
            var sira = 0;
            while (sira < uzunluklar.Length - 1 && yer >= uzunluklar[sira]) yer -= uzunluklar[sira++];

            var kaydi = ses.isPlaying && Mathf.Abs(ses.time - (float)yer) > 0.12f && Time.unscaledTime - sonDuzeltme > 2f;
            if (sira != calan || kaydi)
            {
                calan = sira;
                sonDuzeltme = Time.unscaledTime;
                ses.Stop();     // çalarken Play denirse verilen yeri unutup başa sarar
                ses.clip = sarkilar[sira];
                ses.time = Mathf.Min((float)yer, sarkilar[sira].length - 0.05f);
                ses.Play();
            }

            var s = acikliklar[sira];
            var k = (float)yer * AgizHizi;
            var i = Mathf.Min((int)k, s.Length - 1);
            Agiz = Mathf.Lerp(s[i] - '0', s[Mathf.Min(i + 1, s.Length - 1)] - '0', k - i) / 9f;
        }
    }
}
