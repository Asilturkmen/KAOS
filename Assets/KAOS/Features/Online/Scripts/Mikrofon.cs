using System;
using UnityEngine;

namespace Kaos.Online
{
    /// <summary>Mikrofonu dinler, konuşmayı 16 kHz'lik eşit parçalara böler. Yalnızca Ac ile Kapat arasında kayıt yapar.</summary>
    public class Mikrofon
    {
        const float DenemeArasi = 3f;

        readonly float[] parca = new float[SesKodlayici.Parca];
        float[] ham = Array.Empty<float>();
        AudioClip kayit;
        string cihaz;
        int okunan, dolu;
        float sonrakiDeneme, toplam, kesir;
        int toplanan;
        // hız düşürülürken tizler cızırtıya dönmesin diye iki kez süzülür
        Suzgec s1, s2;

        /// <summary>Son parçanın gücü (RMS).</summary>
        public float Guc { get; private set; }
        public bool Acik => kayit != null;

        /// <summary>Parça hazır. Dizi yeniden kullanılır, saklanmaz.</summary>
        public event Action<float[]> Hazir;

        public void Guncelle(string istenen)
        {
            if (kayit != null && (cihaz != istenen || !Microphone.IsRecording(cihaz))) Kapat();
            if (kayit == null && !Ac(istenen)) return;
            var yer = Microphone.GetPosition(cihaz);
            var n = (yer - okunan + kayit.samples) % kayit.samples;
            if (n == 0) return;
            if (ham.Length < n) ham = new float[Mathf.Max(n, kayit.samples / 4)];
            var ilk = Mathf.Min(n, kayit.samples - okunan);
            kayit.GetData(new Span<float>(ham, 0, ilk), okunan);
            if (ilk < n) kayit.GetData(new Span<float>(ham, ilk, n - ilk), 0);
            okunan = yer;
            Bol(n, kayit.frequency);
        }

        bool Ac(string istenen)
        {
            if (Time.unscaledTime < sonrakiDeneme) return false;
            sonrakiDeneme = Time.unscaledTime + DenemeArasi;
            if (Microphone.devices.Length == 0) return false;
            Microphone.GetDeviceCaps(istenen, out var enAz, out var enCok);
            // 0-0: cihaz her hızı kabul eder
            var hiz = enCok == 0 ? 48000 : Mathf.Clamp(48000, enAz, enCok);
            kayit = Microphone.Start(istenen, true, 1, hiz);
            cihaz = istenen;
            okunan = dolu = toplanan = 0;
            toplam = kesir = 0f;
            s1 = s2 = new Suzgec(Mathf.Min(7000f, hiz * 0.45f), hiz);
            return kayit != null;
        }

        public void Kapat()
        {
            if (kayit == null) return;
            Microphone.End(cihaz);
            UnityEngine.Object.Destroy(kayit);
            kayit = null;
            Guc = 0f;
        }

        void Bol(int n, int hiz)
        {
            for (var i = 0; i < n; i++)
            {
                toplam += s2.Gec(s1.Gec(ham[i]));
                toplanan++;
                kesir += SesKodlayici.Hiz;
                if (kesir < hiz) continue;
                var ornek = toplam / toplanan;
                toplam = 0f;
                toplanan = 0;
                for (; kesir >= hiz; kesir -= hiz) Ekle(ornek);   // 16 kHz'den yavaş mikrofonda örnek yinelenir
            }
        }

        void Ekle(float x)
        {
            parca[dolu++] = x;
            if (dolu < parca.Length) return;
            dolu = 0;
            var t = 0f;
            foreach (var p in parca) t += p * p;
            Guc = Mathf.Sqrt(t / parca.Length);
            Hazir?.Invoke(parca);
        }

        /// <summary>İkinci dereceden alçak geçiren süzgeç.</summary>
        struct Suzgec
        {
            readonly float b0, b1, a1, a2;
            float z1, z2;

            public Suzgec(float kesim, float hiz)
            {
                var w = 2f * Mathf.PI * kesim / hiz;
                float c = Mathf.Cos(w), alfa = Mathf.Sin(w) * 0.7071f, a0 = 1f + alfa;
                b1 = (1f - c) / a0;
                b0 = b1 / 2f;
                a1 = -2f * c / a0;
                a2 = (1f - alfa) / a0;
                z1 = z2 = 0f;
            }

            public float Gec(float x)
            {
                var y = b0 * x + z1;
                z1 = b1 * x - a1 * y + z2;
                z2 = b0 * x - a2 * y;
                return y;
            }
        }
    }
}
