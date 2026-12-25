using UnityEngine;

namespace Kaos.F16
{
    /// <summary>Uçak topunun iz mermileri: uzaktan da görünen, hedefe doğru uçan parlak çizgiler. Yalnızca görüntüdür.</summary>
    public class F16IzMermisi : MonoBehaviour
    {
        const int Adet = 24;
        const float Hiz = 650f, Boy = 26f;

        struct Mermi { public LineRenderer cizgi; public Vector3 bas, yon; public float boy, yol; }

        readonly Mermi[] mermiler = new Mermi[Adet];
        int sira;

        public void Kur(Material malzeme)
        {
            for (var i = 0; i < Adet; i++)
            {
                var g = new GameObject("Iz mermisi");
                g.transform.SetParent(transform, false);
                var c = g.AddComponent<LineRenderer>();
                c.sharedMaterial = malzeme;
                c.startWidth = 0.26f;
                c.endWidth = 0.55f;
                c.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                c.enabled = false;
                mermiler[i].cizgi = c;
            }
        }

        public void At(Vector3 bas, Vector3 son)
        {
            ref var m = ref mermiler[sira];
            sira = (sira + 1) % Adet;
            var fark = son - bas;
            (m.bas, m.boy, m.yol) = (bas, fark.magnitude, 0f);
            m.yon = fark / Mathf.Max(m.boy, 0.01f);
            Ciz(ref m);
            m.cizgi.enabled = true;
        }

        void LateUpdate()
        {
            for (var i = 0; i < Adet; i++)
            {
                ref var m = ref mermiler[i];
                if (m.cizgi == null || !m.cizgi.enabled) continue;
                m.yol += Hiz * Time.deltaTime;
                if (m.yol >= m.boy) m.cizgi.enabled = false;
                else Ciz(ref m);
            }
        }

        static void Ciz(ref Mermi m)
        {
            m.cizgi.SetPosition(0, m.bas + m.yon * m.yol);
            m.cizgi.SetPosition(1, m.bas + m.yon * Mathf.Min(m.yol + Boy, m.boy));
        }
    }
}
