using System.Collections.Generic;
using Kaos.Araclar;
using UnityEngine;

namespace Kaos.Kopekler
{
    /// <summary>Köpeklerin kovalayabileceği bir oyuncu: yeri, bindiği araç ve ardında bıraktığı iz.</summary>
    public sealed class Av
    {
        const float IzAraligi = 1.6f;
        const int EnUzunIz = 700;

        public readonly ulong Kimlik;
        /// <summary>Yürürken ayak hizası, araçtayken aracın yeri.</summary>
        public Vector3 Yer;
        public Vector3 Hiz;
        public Arac Arac;
        public bool Goruldu;
        /// <summary>İzin ilk noktasının numarası. Eski noktalar silinince artar.</summary>
        public int IzBasi { get; private set; }
        public int IzSonu => IzBasi + iz.Count - 1;
        /// <summary>Bir anda uzağa gitti (öldü, ışınlandı): peşindekiler izini kaybeder.</summary>
        public bool Isinlandi { get; private set; }

        readonly List<Vector3> iz = new();
        float saat;
        Arac olculen;
        Bounds kutu;

        public Av(ulong kimlik) => Kimlik = kimlik;

        public Vector3 Goz => Yer + Vector3.up * (Arac != null ? 0.9f : 1.2f);
        public Vector3 Iz(int no) => iz[Mathf.Clamp(no - IzBasi, 0, iz.Count - 1)];

        /// <summary>Aracın görünen parçalarının kendi eksenlerindeki kutusu.</summary>
        public static Bounds Olc(Arac arac)
        {
            var kutu = new Bounds();
            var ilk = true;
            foreach (var m in arac.GetComponentsInChildren<MeshFilter>())
            {
                if (m.sharedMesh == null || m.GetComponentInParent<KaosCharacter>() != null) continue;
                var b = m.sharedMesh.bounds;
                for (var i = 0; i < 8; i++)
                {
                    var k = b.center + Vector3.Scale(b.extents, new Vector3((i & 1) * 2 - 1, (i & 2) - 1, (i & 4) / 2 - 1));
                    k = arac.transform.InverseTransformPoint(m.transform.TransformPoint(k));
                    if (ilk) kutu = new Bounds(k, Vector3.zero);
                    ilk = false;
                    kutu.Encapsulate(k);
                }
            }
            return kutu;
        }

        /// <summary>Aracın dış yüzünde, verilen yere en yakın nokta.</summary>
        public Vector3 AracYuzeyi(Vector3 yer)
        {
            if (olculen != Arac)
            {
                olculen = Arac;
                kutu = Olc(Arac);
            }
            var p = Arac.transform.InverseTransformPoint(yer);
            var y = kutu.ClosestPoint(p);
            if (kutu.Contains(p)) y.x = p.x < kutu.center.x ? kutu.min.x : kutu.max.x;
            return Arac.transform.TransformPoint(y);
        }

        public void Guncelle(Vector3 yer, Arac arac)
        {
            var gecen = Time.time - saat;
            Isinlandi = iz.Count > 0 && Arac == arac && (yer - Yer).sqrMagnitude > 22f * 22f;
            if (gecen > 0f && !Isinlandi && iz.Count > 0) Hiz = Vector3.Lerp(Hiz, (yer - Yer) / gecen, 0.35f);
            else Hiz = Vector3.zero;
            saat = Time.time;
            Yer = yer;
            Arac = arac;
            if (Isinlandi)
            {
                IzBasi += iz.Count;
                iz.Clear();
            }
            if (iz.Count > 0 && (iz[^1] - yer).sqrMagnitude < IzAraligi * IzAraligi) return;
            iz.Add(yer);
            if (iz.Count <= EnUzunIz) return;
            iz.RemoveRange(0, 100);
            IzBasi += 100;
        }

        /// <summary>Verilen yere en yakın iz noktası. Eşitlikte yenisi seçilir.</summary>
        public int EnYakinIz(Vector3 yer)
        {
            var en = IzSonu;
            var uzak = float.MaxValue;
            for (var i = iz.Count - 1; i >= 0; i--)
            {
                var u = (iz[i] - yer).sqrMagnitude;
                if (u >= uzak - 0.5f) continue;
                uzak = u;
                en = IzBasi + i;
            }
            return en;
        }
    }
}
