using System;
using System.Collections.Generic;
using System.Security.Cryptography;
using System.Text;
using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// VIP listesi: Data/VipListesi.txt, her satırda "KOD İsim". Kod isme değil bilgisayara bağlıdır, başkasının adını yazan giremez.
    /// Listede olmayana kapıdaki koruma kendi kodunu söyler.
    /// </summary>
    public class Vip
    {
        readonly Dictionary<string, string> liste = new();

        public string Kodum { get; }
        public bool Benim => Listede(Kodum);

        public Vip(TextAsset dosya)
        {
            using var sha = SHA256.Create();
            var h = sha.ComputeHash(Encoding.UTF8.GetBytes("kaos-vip:" + SystemInfo.deviceUniqueIdentifier));
            Kodum = $"{h[0]:X2}{h[1]:X2}-{h[2]:X2}{h[3]:X2}";
            foreach (var satir in (dosya != null ? dosya.text : "").Split('\n'))
            {
                var s = satir.Trim();
                if (s.Length == 0 || s[0] == '#') continue;
                var i = s.IndexOf(' ');
                liste[(i < 0 ? s : s.Substring(0, i)).ToUpperInvariant()] = i < 0 ? "" : s.Substring(i + 1).Trim();
            }
        }

        public bool Listede(string kod) => kod != null && liste.ContainsKey(kod);
        public string Isim(string kod) => kod != null && liste.TryGetValue(kod, out var ad) ? ad : "";
    }
}
