using System;
using Kaos.Online;
using UnityEngine;

namespace Kaos.GeceGunduz
{
    /// <summary>Odada herkes aynı saati yaşasın: odayı kuran saatini birkaç saniyede bir yollar, ötekiler ona uyar.</summary>
    public class OnlineSaat : MonoBehaviour
    {
        const byte Tur = 140, Bizim = 71;   // Kumarhane 0-5, Kopekler 100-102 kullanıyor
        const float Aralik = 5f;

        OnlineSistemi ag;
        float sonraki;
        int surum = -1;
        bool uydu;

        void Update()
        {
            if (ag == null)
            {
                ag = OnlineSistemi.Ornek;
                if (ag == null) return;
                ag.OzelGeldi += Geldi;
            }
            if (!ag.Bagli) { uydu = false; return; }
            if (!ag.OdaSahibi || Time.unscaledTime < sonraki && surum == Zaman.Surum) return;
            sonraki = Time.unscaledTime + Aralik;
            surum = Zaman.Surum;
            var veri = new byte[6];
            veri[0] = Tur;
            veri[1] = Bizim;
            BitConverter.GetBytes(Zaman.Saat).CopyTo(veri, 2);
            ag.OzelGonder(OnlineSistemi.Hepsi, veri);
        }

        void OnDestroy() { if (ag != null) ag.OzelGeldi -= Geldi; }

        void Geldi(ulong kimden, byte[] veri)
        {
            if (veri.Length != 6 || veri[0] != Tur || veri[1] != Bizim || ag.OdaSahibi || kimden != Unity.Netcode.NetworkManager.ServerClientId) return;
            var saat = BitConverter.ToSingle(veri, 2);
            if (!(saat >= 0f && saat <= 24f)) return;
            if (uydu) Zaman.Uy(saat);
            else Zaman.Ayarla(saat);
            uydu = true;
        }
    }
}
