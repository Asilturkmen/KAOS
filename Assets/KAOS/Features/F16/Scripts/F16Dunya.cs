using System;
using Kaos.Araclar;
using Kaos.Garaj;
using Kaos.Online;
using UnityEngine;

namespace Kaos.F16
{
    /// <summary>F-16'ları (odadaki her oyuncuya bir tane) park yerlerine koyar ve silah atışlarını odadakilere bildirir.</summary>
    public class F16Dunya : MonoBehaviour
    {
        public enum Tur : byte { Top, Fuze, Bomba }

        const byte Paket = 152;

        [SerializeField] Arac prefab;
        [SerializeField] F16Muhimmat fuze, bomba;
        [SerializeField] AudioClip topSesi, fuzeSesi;
        [SerializeField] Material parasut, izMermisi;
        [SerializeField] Vector3 parkYeri;
        [SerializeField, Tooltip("Burnun baktığı yön, derece.")] float parkYonu;
        [SerializeField, Tooltip("Öteki oyuncularınkilerin park yerleri: konum ve yön (w).")]
        Vector4[] yedekler = { new(50f, 0f, 38f, 0f), new(26f, 0f, 21.5f, 180f), new(62f, 0f, 66f, 0f) };

        static KisiselAraclar araclar;
        OnlineSistemi ag;

        /// <summary>Garajdan çağrılınca gelecek uçak.</summary>
        public static Arac Sec() => araclar?.Sec();
        public static F16IzMermisi Izler { get; private set; }

        void Start()
        {
            Parasut.MalzemeVer(parasut);
            Izler = gameObject.AddComponent<F16IzMermisi>();
            Izler.Kur(izMermisi);
            araclar = new KisiselAraclar(prefab, transform, -3, parkYeri, parkYonu, yedekler, Minimap.Simge.Yildiz, new Color(0.55f, 0.75f, 1f));
        }

        void OnDestroy()
        {
            if (ag != null) ag.OzelGeldi -= Geldi;
            araclar?.Birak();
            araclar = null;
            Izler = null;
        }

        void Update()
        {
            if (ag == null && OnlineSistemi.Ornek != null)
            {
                ag = OnlineSistemi.Ornek;
                ag.OzelGeldi += Geldi;
            }
            araclar.Guncelle();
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
            // atanın kendi uçağı: füze çıkarken ona çarpıp patlamasın
            var ucak = ag.Digerleri.TryGetValue(kimden, out var u) && u != null ? u.GetComponentInParent<Arac>(true) : null;
            f.Firlat(null, ucak != null ? ucak.Fizik.Govde : null, Vector3.ClampMagnitude(yon, 300f), nereye, null);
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
