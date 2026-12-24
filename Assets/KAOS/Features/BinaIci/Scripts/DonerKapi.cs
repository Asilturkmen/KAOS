using UnityEngine;

namespace Kaos.BinaIci
{
    /// <summary>Döner kapı: içine giren oyuncu yürüdükçe kanatlar onun önünde ve arkasında kalacak biçimde döner, boşken ağır ağır yavaşlar.</summary>
    public class DonerKapi : MonoBehaviour
    {
        [SerializeField] Transform kanatlar;
        [SerializeField] float yaricap = 1.25f;

        float aci, hiz;

        void LateUpdate()
        {
            var o = KaosPlayer.Local;
            if (!o) return;
            var p = transform.InverseTransformPoint(o.transform.position);
            float r = new Vector2(p.x, p.z).magnitude, once = aci;
            if (r < yaricap + .25f && Mathf.Abs(p.y) < 1.5f)
            {
                // oyuncu dört gözden en yakınının ortasında kalsın
                float yer = Mathf.Atan2(p.x, p.z) * Mathf.Rad2Deg, fark = Mathf.DeltaAngle(0f, (yer - aci - 45f) * 4f) / 4f;
                aci += fark * (1f - Mathf.Exp(-(r < yaricap ? 30f : 6f) * Time.deltaTime));
                if (Time.deltaTime > 0f) hiz = Mathf.Clamp((aci - once) / Time.deltaTime, -160f, 160f);
            }
            else
            {
                hiz *= Mathf.Exp(-1.1f * Time.deltaTime);
                aci += hiz * Time.deltaTime;
            }
            if (aci != once) kanatlar.localRotation = Quaternion.Euler(0f, aci = Mathf.Repeat(aci, 360f), 0f);
        }
    }
}
