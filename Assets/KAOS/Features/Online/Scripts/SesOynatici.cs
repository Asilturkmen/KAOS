using UnityEngine;

namespace Kaos.Online
{
    /// <summary>Gelen konuşmayı bulunduğu yerden çalar, uzaklaştıkça kısılır. Paketler bir halkaya yazılır, geç gelenlere yetişmek için biraz geriden okunur.</summary>
    public class SesOynatici : MonoBehaviour
    {
        /// <summary>Bu uzaklıktan sonra hiç duyulmaz (metre).</summary>
        public const float Menzil = 35f;
        const int Halka = SesKodlayici.Hiz * 2;
        const int Pay = SesKodlayici.Hiz / 10;
        const int EnCokGecikme = SesKodlayici.Hiz / 2;

        static readonly float[] sessiz = new float[SesKodlayici.Hiz / 2];
        readonly float[] parca = new float[SesKodlayici.Parca];
        AudioSource kaynak;
        AudioClip klip;
        // başından beri yazılan ve çalınan örnek
        long yazilan, calinan;
        int sonYer;
        ushort sonSira;

        public bool Konusuyor => kaynak.isPlaying;
        public AudioSource Kaynak => kaynak;
        public float Seviye { set => kaynak.volume = value; }

        public static SesOynatici Olustur(Transform ust, bool uzamsal)
        {
            var o = new GameObject("Konuşma").AddComponent<SesOynatici>();
            o.transform.SetParent(ust, false);
            o.transform.localPosition = Vector3.up * 1.6f;
            o.kaynak = o.gameObject.AddComponent<AudioSource>();
            var k = o.kaynak;
            o.klip = AudioClip.Create("Konuşma", Halka, 1, SesKodlayici.Hiz, false);
            k.clip = o.klip;
            k.loop = true;
            k.playOnAwake = false;
            k.priority = 0;
            k.dopplerLevel = 0f;
            k.spatialBlend = uzamsal ? 1f : 0f;
            k.rolloffMode = AudioRolloffMode.Custom;
            k.maxDistance = Menzil;
            k.SetCustomCurve(AudioSourceCurveType.CustomRolloff, Azalma());
            return o;
        }

        /// <summary>2 metreye kadar tam, 10 metrede yarıya yakın, menzilin sonunda sıfır.</summary>
        static AnimationCurve Azalma()
        {
            const int n = 24;
            var k = new Keyframe[n + 1];
            for (var i = 0; i <= n; i++)
            {
                var x = (float)i / n;
                k[i] = new Keyframe(x, Mathf.Pow(1f - Mathf.Clamp01((x * Menzil - 2f) / (Menzil - 2f)), 2.4f));
            }
            var c = new AnimationCurve(k);
            for (var i = 0; i <= n; i++) c.SmoothTangents(i, 0f);
            return c;
        }

        public void Geldi(ushort sira, byte[] paket)
        {
            if (!isActiveAndEnabled) return;
            Izle();
            if (!kaynak.isPlaying)
            {
                yazilan = calinan = 0;
                sonYer = 0;
                Yaz(sessiz, Pay);
                kaynak.timeSamples = 0;
                kaynak.Play();
            }
            else
            {
                var fark = (short)(sira - sonSira);
                if (fark <= 0 && fark > -50) return;   // geç kalmış ya da ikinci kez gelmiş
                for (var i = 1; i < fark && fark <= 5; i++) Yaz(sessiz, SesKodlayici.Parca);
            }
            sonSira = sira;
            SesKodlayici.Ac(paket, parca);
            Yaz(parca, SesKodlayici.Parca);
            // okuma yazılanı geçerse eski ses değil sessizlik çalsın
            var bas = yazilan;
            Yaz(sessiz, sessiz.Length);
            yazilan = bas;
            if (yazilan - calinan <= EnCokGecikme) return;
            calinan = yazilan - Pay;
            sonYer = (int)(calinan % Halka);
            kaynak.timeSamples = sonYer;
        }

        void Yaz(float[] veri, int n)
        {
            var yer = (int)(yazilan % Halka);
            var ilk = Mathf.Min(n, Halka - yer);
            klip.SetData(new System.ReadOnlySpan<float>(veri, 0, ilk), yer);
            if (ilk < n) klip.SetData(new System.ReadOnlySpan<float>(veri, ilk, n - ilk), 0);
            yazilan += n;
        }

        void Izle()
        {
            if (!kaynak.isPlaying) return;
            var yer = kaynak.timeSamples;
            calinan += (yer - sonYer + Halka) % Halka;
            sonYer = yer;
            if (calinan >= yazilan) kaynak.Stop();
        }

        void Update() => Izle();
        void OnDisable() => kaynak.Stop();
        void OnDestroy() => Destroy(klip);
    }
}
