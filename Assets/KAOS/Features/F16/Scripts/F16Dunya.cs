using System;
using Kaos.Araclar;
using Kaos.Online;
using UnityEngine;

namespace Kaos.F16
{
    /// <summary>Haritadaki tek F-16'yı park yerine koyar, haritada gösterir, yanarsa yenisini getirir ve silah atışlarını odadakilere bildirir.</summary>
    public class F16Dunya : MonoBehaviour
    {
        public enum Tur : byte { Top, Fuze, Bomba }

        const short Numara = -3;
        const byte Paket = 152;

        [SerializeField] Arac prefab;
        [SerializeField] F16Muhimmat fuze, bomba;
        [SerializeField] AudioClip topSesi, fuzeSesi;
        [SerializeField] Material parasut, izMermisi;
        [SerializeField] Vector3 parkYeri;
        [SerializeField, Tooltip("Burnun baktığı yön, derece.")] float parkYonu;

        float yanma = -1f;
        OnlineSistemi ag;

        public static Arac Araba { get; private set; }
        public static F16IzMermisi Izler { get; private set; }

        void Start()
        {
            Parasut.MalzemeVer(parasut);
            Izler = gameObject.AddComponent<F16IzMermisi>();
            Izler.Kur(izMermisi);
            Araba = Instantiate(prefab, transform);
            Araba.name = prefab.name;
            Araba.ParkYeri = Numara;
            Koy();
            OzelAraclar.Sabit[Numara] = Araba;
            Minimap.Minimap.Ekle(Araba.transform, Minimap.Simge.Yildiz, Araba.Ad, new Color(0.55f, 0.75f, 1f));
        }

        void OnDestroy()
        {
            if (ag != null) ag.OzelGeldi -= Geldi;
            OzelAraclar.Sabit.Remove(Numara);
            Araba = null;
            Izler = null;
        }

        void Koy()
        {
            var yer = parkYeri;
            if (Physics.Raycast(yer + Vector3.up * 3f, Vector3.down, out var h, 6f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore) && h.rigidbody == null) yer.y = h.point.y;
            Araba.Kur(null, yer, Quaternion.Euler(0f, parkYonu, 0f));
        }

        void Update()
        {
            if (ag == null && OnlineSistemi.Ornek != null)
            {
                ag = OnlineSistemi.Ornek;
                ag.OzelGeldi += Geldi;
            }
            if (!Araba.Yandi) { yanma = -1f; return; }
            if (yanma < 0f) yanma = Time.time;
            if (KaosPlayer.Local == null) return;
            var uzak = (KaosPlayer.Local.transform.position - Araba.transform.position).sqrMagnitude > 900f;
            if (Time.time > yanma + (uzak ? 15f : 60f)) Koy();
        }

        // ------------------------------------------------------------ online: yalnızca görüntü
        public static void Bildir(Tur tur, Vector3 yer, Vector3 yon, Vector3 nereye)
        {
            var o = OnlineSistemi.Ornek;
            if (o == null || !o.Bagli) return;
            var b = new byte[38];
            b[0] = Paket;
            b[1] = (byte)tur;
            for (var i = 0; i < 9; i++) BitConverter.GetBytes((i < 3 ? yer : i < 6 ? yon : nereye)[i % 3]).CopyTo(b, 2 + i * 4);
            o.OzelGonder(OnlineSistemi.Hepsi, b);
        }

        static bool Oku(byte[] b, int i, out Vector3 v)
        {
            v = new Vector3(BitConverter.ToSingle(b, i), BitConverter.ToSingle(b, i + 4), BitConverter.ToSingle(b, i + 8));
            return float.IsFinite(v.x) && float.IsFinite(v.y) && float.IsFinite(v.z) && v.sqrMagnitude < 2.5e7f;
        }

        void Geldi(ulong kimden, byte[] b)
        {
            if (b.Length != 38 || b[0] != Paket || !Oku(b, 2, out var yer) || !Oku(b, 14, out var yon) || !Oku(b, 26, out var nereye)) return;
            if (b[1] == (byte)Tur.Top)
            {
                var p = KaosPlayer.Local;
                if (p == null || yon.sqrMagnitude < 0.01f) return;
                yon.Normalize();
                for (var i = 0; i < 2; i++)
                {
                    var d = Quaternion.Euler(UnityEngine.Random.Range(-0.3f, 0.3f), UnityEngine.Random.Range(-0.3f, 0.3f), 0f) * yon;
                    var degdi = Physics.Raycast(yer + d * 9f, d, out var h, 1600f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
                    Izler.At(yer + d * 9f, degdi ? h.point : yer + d * 1600f);
                    if (degdi) p.Fx.Impact(h.point, h.normal, 5);
                }
                Cal(topSesi, yer, 0.25f);
                return;
            }
            if (b[1] > (byte)Tur.Bomba) return;
            var f = Instantiate(b[1] == (byte)Tur.Fuze ? fuze : bomba, yer, yon.sqrMagnitude > 0.01f ? Quaternion.LookRotation(yon) : Quaternion.identity);
            f.Firlat(null, Araba.Fizik.Govde, Vector3.ClampMagnitude(yon, 300f), nereye, null);
            if (b[1] == (byte)Tur.Fuze) Cal(fuzeSesi, yer, fuzeSesi.length);
        }

        static void Cal(AudioClip klip, Vector3 yer, float sure)
        {
            var g = new GameObject("F16 Ses");
            g.transform.position = yer;
            var s = g.AddComponent<AudioSource>();
            (s.clip, s.spatialBlend, s.minDistance, s.maxDistance) = (klip, 1f, 30f, 900f);
            s.Play();
            Destroy(g, sure);
        }
    }
}
