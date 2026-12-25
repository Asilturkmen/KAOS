using System;
using System.Collections.Generic;
using Kaos.Online;
using Kaos.Silahlar;
using UnityEngine;

namespace Kaos.Kasnak
{
    /// <summary>Takımı online oyunda gösterir: sırt takımı, palalar, halatlar ve vuruşlar. Hasar Health üzerinden zaten gider.</summary>
    [RequireComponent(typeof(KasnakTakimi))]
    public class KasnakAg : MonoBehaviour
    {
        const byte Paket = 153, VurusBiti = 128;

        class Uzak
        {
            public Transform takim;
            public Kanca[] kanca;
            public byte bit;
            public bool palaVerildi;
            public Savurus vurus;
            public float basladi, ucus, kos;
        }

        static KasnakAg ornek;

        readonly Dictionary<ulong, Uzak> uzaklar = new();
        readonly List<ulong> gidenler = new();
        KasnakTakimi takim;
        OnlineSistemi ag;
        byte sonBit;
        float saat;

        void Awake() => (ornek, takim) = (this, GetComponent<KasnakTakimi>());

        void OnDestroy()
        {
            if (ag != null) ag.OzelGeldi -= Geldi;
        }

        public static void VurusBildir(int no)
        {
            if (ornek != null && ornek.ag != null && ornek.ag.Bagli) ornek.ag.OzelGonder(OnlineSistemi.Hepsi, new[] { Paket, (byte)(VurusBiti | no) });
        }

        void Update()
        {
            if (ag == null)
            {
                if (OnlineSistemi.Ornek == null) return;
                ag = OnlineSistemi.Ornek;
                ag.OzelGeldi += Geldi;
            }
            if (!ag.Bagli) return;
            var bit = (byte)((KasnakTakimi.Giyili ? 1 : 0) | (takim.PalaElde ? 2 : 0) | (takim.Sol.Bos ? 0 : 4) | (takim.Sag.Bos ? 0 : 8) | (KasnakTakimi.Ucuyor ? 16 : 0));
            if (bit == sonBit && Time.time < saat) return;
            sonBit = bit;
            saat = Time.time + ((bit & 12) != 0 ? 0.15f : 2f);   // sonradan giren de görsün diye arada bir yinelenir
            var b = new byte[26];
            (b[0], b[1]) = (Paket, bit);
            for (var i = 0; i < 6; i++) BitConverter.GetBytes((i < 3 ? takim.Sol.Yer : takim.Sag.Yer)[i % 3]).CopyTo(b, 2 + i * 4);
            ag.OzelGonder(OnlineSistemi.Hepsi, b);
        }

        static bool Oku(byte[] b, int i, out Vector3 v)
        {
            v = new Vector3(BitConverter.ToSingle(b, i), BitConverter.ToSingle(b, i + 4), BitConverter.ToSingle(b, i + 8));
            return float.IsFinite(v.x) && float.IsFinite(v.y) && float.IsFinite(v.z) && v.sqrMagnitude < 4e7f;
        }

        void Geldi(ulong kim, byte[] b)
        {
            if (b.Length < 2 || b[0] != Paket) return;
            if (!uzaklar.TryGetValue(kim, out var u)) uzaklar[kim] = u = new Uzak();
            if (b.Length == 2 && (b[1] & VurusBiti) != 0)
            {
                (u.vurus, u.basladi) = (PalaHareket.Al(b[1] & 3), Time.time);
                return;
            }
            if (b.Length != 26 || !Oku(b, 2, out var sol) || !Oku(b, 14, out var sag)) return;
            u.bit = b[1];
            if ((u.bit & 12) != 0) u.kanca ??= new[] { Yeni(), Yeni() };
            if (u.kanca == null) return;
            for (var i = 0; i < 2; i++)
            {
                var yer = i == 0 ? sol : sag;
                var acik = (u.bit & (4 << i)) != 0;
                if (!acik) u.kanca[i].Birak();
                else if (u.kanca[i].Bos || (u.kanca[i].Yer - yer).sqrMagnitude > 1f)
                    if (ag.Digerleri.TryGetValue(kim, out var o) && o != null) u.kanca[i].At(Agiz(u, o, i), yer, Vector3.zero, null);
            }
        }

        Kanca Yeni() => new(transform, takim.KancaUcu, takim.Halat);

        static Vector3 Agiz(Uzak u, UzakOyuncu o, int yan) =>
            u.takim != null ? u.takim.TransformPoint(new Vector3(yan == 0 ? -0.255f : 0.255f, -0.335f, 0.06f)) : o.transform.position + Vector3.up;

        // UzakOyuncu pozunu LateUpdate'te kurar; palalar ondan önce yerini alsın
        void LateUpdate()
        {
            if (ag == null || uzaklar.Count == 0) return;
            var dt = Time.deltaTime;
            gidenler.Clear();
            foreach (var (kim, u) in uzaklar)
            {
                if (!ag.Digerleri.TryGetValue(kim, out var o) || o == null) { gidenler.Add(kim); continue; }
                var k = o.Karakter;
                var giyili = (u.bit & 1) != 0;
                if (giyili && u.takim == null)
                {
                    u.takim = Instantiate(takim.TakimModeli).transform;
                    k.Attach(u.takim, Vector3.zero, Quaternion.identity);
                }
                else if (!giyili && u.takim != null) Destroy(u.takim.gameObject);

                var pala = (u.bit & 2) != 0;
                if (pala && k.Held == null) { k.Hold(takim.Pala.BodyModel); u.palaVerildi = true; }
                else if (!pala && u.palaVerildi)
                {
                    u.palaVerildi = false;
                    if (k.Held != null && k.Held.name.StartsWith(takim.Pala.BodyModel.name)) k.Hold(null);
                }
                u.ucus = PlayerView.Damp(u.ucus, (u.bit & 16) != 0 ? 1f : 0f, 7f, dt);
                u.kos = PlayerView.Damp(u.kos, Mathf.InverseLerp(4.8f, 7f, k.MoveSpeed), 8f, dt);
                if (pala) PalaHareket.GovdeyeUygula(k, u.kos * (1f - u.ucus), u.ucus, u.vurus, Time.time - u.basladi);
                if (u.kanca == null) continue;
                for (var i = 0; i < 2; i++)
                {
                    var agiz = Agiz(u, o, i);
                    u.kanca[i].Ilerle(agiz, dt);
                    u.kanca[i].Ciz(agiz, dt);
                }
            }
            foreach (var kim in gidenler)
            {
                var u = uzaklar[kim];
                if (u.takim != null) Destroy(u.takim.gameObject);
                if (u.kanca != null) foreach (var h in u.kanca) h.Sil();
                uzaklar.Remove(kim);
            }
        }
    }
}
