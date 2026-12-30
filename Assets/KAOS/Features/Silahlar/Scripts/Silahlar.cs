using System;
using System.Collections.Generic;
using Kaos.Online;
using UnityEngine;

namespace Kaos.Silahlar
{
    /// <summary>Beş yeni silahı oyuncuya verir; savurma ve bombaları online oyunda ötekilere gösterir.</summary>
    public class Silahlar : MonoBehaviour
    {
        enum Tur : byte { Savurma = 140, Bomba, Patlama }

        class Hareket
        {
            public bool balyoz;
            public Savurus savurus;
            public float basladi, tempo = 1f;
        }

        [SerializeField] Weapon[] silahlar;
        [SerializeField] AudioClip[] atisSesleri;
        [SerializeField] AudioClip katanaSavurma, balyozSavurma;
        [SerializeField] Bomba bombaPrefab;

        static Silahlar ornek;
        readonly Dictionary<ulong, Hareket> hareketler = new();
        readonly Dictionary<ulong, Queue<Bomba>> bombalar = new();
        KaosPlayer verilen;
        OnlineSistemi ag;

        void Awake()
        {
            ornek = this;
            for (var i = 0; i < silahlar.Length; i++)
            {
                UzakOyuncu.EkSilahlar[silahlar[i].DisplayName] = silahlar[i].BodyModel;
                if (atisSesleri[i] != null) UzakOyuncu.EkSesler[silahlar[i].DisplayName] = atisSesleri[i];
            }
        }

        void OnDestroy()
        {
            if (ag != null) ag.OzelGeldi -= Geldi;
        }

        void Update()
        {
            var p = KaosPlayer.Local;
            if (p != null && p != verilen && p.Weapons.All.Count > 0)   // başlangıç silahları önce gelsin
            {
                verilen = p;
                foreach (var s in silahlar) p.Weapons.Add(s, false);
            }
            if (ag == null && OnlineSistemi.Ornek != null)
            {
                ag = OnlineSistemi.Ornek;
                ag.OzelGeldi += Geldi;
            }
        }

        // UzakOyuncu pozunu LateUpdate'te kurar; model ondan önce yerini alsın
        void LateUpdate()
        {
            if (ag == null) return;
            foreach (var (kim, u) in ag.Digerleri)
            {
                if (u == null || u.Karakter.Held == null) continue;
                var ad = u.Karakter.Held.name;
                var balyoz = ad.StartsWith("Balyoz");
                if (!balyoz && !ad.StartsWith("Katana")) continue;
                if (hareketler.TryGetValue(kim, out var h) && h.balyoz == balyoz) Savurus.GovdeyeUygula(u.Karakter.Held, balyoz, h.savurus, (Time.time - h.basladi) * h.tempo);
                else Savurus.GovdeyeUygula(u.Karakter.Held, balyoz, null, 0f);
            }
        }

        // ------------------------------------------------------------ gönderme
        static void Gonder(byte[] veri)
        {
            if (ornek != null && ornek.ag != null && ornek.ag.Bagli) ornek.ag.OzelGonder(OnlineSistemi.Hepsi, veri);
        }

        public static void SavurusBildir(bool balyoz, int no, float tempo = 1f) => Gonder(new[] { (byte)Tur.Savurma, (byte)(balyoz ? 1 : 0), (byte)no, (byte)Mathf.Clamp(tempo * 50f, 1f, 255f) });
        public static void BombaBildir(Vector3 yer, Vector3 hiz) => Gonder(Paket(Tur.Bomba, yer, hiz));
        public static void PatlamaBildir(Vector3 yer) => Gonder(Paket(Tur.Patlama, yer));

        static byte[] Paket(Tur tur, params Vector3[] v)
        {
            var b = new byte[1 + v.Length * 12];
            b[0] = (byte)tur;
            for (var i = 0; i < v.Length * 3; i++) BitConverter.GetBytes(v[i / 3][i % 3]).CopyTo(b, 1 + i * 4);
            return b;
        }

        // ------------------------------------------------------------ alma
        static bool Oku(byte[] b, int i, out Vector3 v)
        {
            v = new Vector3(BitConverter.ToSingle(b, i), BitConverter.ToSingle(b, i + 4), BitConverter.ToSingle(b, i + 8));
            return float.IsFinite(v.x) && float.IsFinite(v.y) && float.IsFinite(v.z) && v.sqrMagnitude < 4e6f;
        }

        void Geldi(ulong kim, byte[] b)
        {
            if (b.Length == 0) return;
            switch ((Tur)b[0])
            {
                case Tur.Savurma when b.Length == 4:
                    hareketler[kim] = new Hareket { balyoz = b[1] == 1, savurus = Savurus.Al(b[1] == 1, b[2]), basladi = Time.time, tempo = Mathf.Max(0.5f, b[3] / 50f) };
                    if (ag.Digerleri.TryGetValue(kim, out var u) && u != null) AudioSource.PlayClipAtPoint(b[1] == 1 ? balyozSavurma : katanaSavurma, u.transform.position + Vector3.up * 1.3f, 0.8f);
                    break;
                case Tur.Bomba when b.Length == 25 && Oku(b, 1, out var yer) && Oku(b, 13, out var hiz):
                    if (!bombalar.TryGetValue(kim, out var sira)) bombalar[kim] = sira = new Queue<Bomba>();
                    if (sira.Count >= 12) break;
                    var bomba = Instantiate(bombaPrefab, yer, UnityEngine.Random.rotation);
                    bomba.Firlat(null, Vector3.ClampMagnitude(hiz, 60f), UnityEngine.Random.insideUnitSphere * 10f);
                    sira.Enqueue(bomba);
                    break;
                case Tur.Patlama when b.Length == 13 && Oku(b, 1, out var nokta) && bombalar.TryGetValue(kim, out var atilanlar):
                    while (atilanlar.Count > 0)
                    {
                        var ilk = atilanlar.Dequeue();
                        if (ilk == null) continue;
                        ilk.Patla(nokta);
                        break;
                    }
                    break;
            }
        }
    }
}
