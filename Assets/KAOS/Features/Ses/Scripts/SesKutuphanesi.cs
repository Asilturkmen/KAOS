using System;
using UnityEngine;
using UnityEngine.Audio;

namespace Kaos.Ses
{
    /// <summary>Ayağın altındaki yüzey. Sıra ZeminTuru.bytes ile aynıdır, araya ekleme.</summary>
    public enum Yuzey { Cim, Toprak, Parke, Asfalt, Kort, Kum, Ahsap, Karo, Metal, Hali }

    /// <summary>Çarpılan malzeme (mermi, darbe).</summary>
    public enum Madde { Beton, Metal, Toprak, Ahsap, Cam, Et }

    /// <summary>Ortak sesler ve mikser grupları. SesKur, Audio klasöründeki dosya adlarından doldurur; elle düzenleme.</summary>
    public class SesKutuphanesi : ScriptableObject
    {
        [Serializable] public class AdimSeti { public string ad; public AudioClip[] yuru, kos, inis; }
        [Serializable] public class IsabetSeti { public string ad; public AudioClip[] klipler; }

        public AudioMixer mikser;
        public AudioMixerGroup oyuncu, silah, arac, dunya, muzik, ortam, arayuz;
        public AdimSeti[] adimlar;      // Yuzey sırasıyla
        public IsabetSeti[] isabetler;  // Madde sırasıyla
        public AudioClip[] kayma;

        [Header("Ortam yatakları")]
        public AudioClip gunduz, agaclik, ruzgar, yuksek, gece, sehir, icMekan, su;
        [Header("Tek vuruşlar")]
        public AudioClip[] kuslar, geceleyin, bocekler, yapraklar, kopekler;
        [Header("Arayüz")]
        public AudioClip ustune, tik, geri, ac, bildirim, menuMuzigi;

        static SesKutuphanesi ornek;
        public static SesKutuphanesi Ornek => ornek ? ornek : ornek = Resources.Load<SesKutuphanesi>("KaosSes/Sesler");
    }
}
