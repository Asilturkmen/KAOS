using UnityEngine;

namespace Kaos.Kasnak
{
    /// <summary>Tek kanca: ucu, halatı ve saplandığı yer. Hareket eden şeye saplanırsa onunla gider.</summary>
    public class Kanca
    {
        public enum Hal { Bos, Ucuyor, Takili, Donuyor }

        const float FirlatmaHizi = 210f, DonusHizi = 150f;
        const int Nokta = 30;

        readonly Transform uc;
        readonly LineRenderer halat;
        Transform tutunan;
        Vector3 yerel, normal;
        float dalga, basladi;

        public Hal Durum { get; private set; }
        /// <summary>Halatın izin verdiği boy.</summary>
        public float Boy;
        public Vector3 Yer { get; private set; }
        public bool Takili => Durum == Hal.Takili;
        public bool Bos => Durum is Hal.Bos or Hal.Donuyor;
        /// <summary>Son bırakılıştan beri geçen süre.</summary>
        public float BosSure => Bos ? Time.time - basladi : 0f;

        public Kanca(Transform ust, GameObject ucPrefab, Material halatMalzemesi)
        {
            uc = Object.Instantiate(ucPrefab, ust).transform;
            uc.gameObject.SetActive(false);
            halat = new GameObject("Halat").AddComponent<LineRenderer>();
            halat.transform.SetParent(ust, false);
            halat.sharedMaterial = halatMalzemesi;
            halat.positionCount = Nokta;
            halat.startWidth = 0.014f;
            halat.endWidth = 0.034f;
            halat.numCapVertices = 1;
            halat.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            halat.enabled = false;
        }

        public void Sil()
        {
            if (uc != null) Object.Destroy(uc.gameObject);
            if (halat != null) Object.Destroy(halat.gameObject);
        }

        public void At(Vector3 bas, RaycastHit h) => At(bas, h.point, h.normal, h.collider.transform);

        public void At(Vector3 bas, Vector3 hedef, Vector3 yuzey, Transform neye)
        {
            (tutunan, normal, Durum, dalga, basladi) = (neye, yuzey, Hal.Ucuyor, 1f, Time.time);
            yerel = neye != null ? neye.InverseTransformPoint(hedef) : hedef;
            Yer = hedef;
            uc.position = bas;
            uc.rotation = Quaternion.LookRotation(hedef - bas);
            uc.gameObject.SetActive(true);
            halat.enabled = true;
        }

        public void Birak()
        {
            if (Bos) return;
            Durum = Hal.Donuyor;
            basladi = Time.time;
            dalga = 0.6f;
        }

        /// <returns>Bu karede saplandıysa true.</returns>
        public bool Ilerle(Vector3 bas, float dt)
        {
            if (Durum == Hal.Bos) return false;
            var saplandi = false;
            if (Durum is Hal.Ucuyor or Hal.Takili)
            {
                if (tutunan != null && tutunan.gameObject.activeInHierarchy) Yer = tutunan.TransformPoint(yerel);
                else if (!ReferenceEquals(tutunan, null)) Birak();
            }
            switch (Durum)
            {
                case Hal.Ucuyor:
                    uc.position = Vector3.MoveTowards(uc.position, Yer, FirlatmaHizi * dt);
                    if ((uc.position - Yer).sqrMagnitude > 0.01f) break;
                    Durum = Hal.Takili;
                    Boy = Vector3.Distance(bas, Yer);
                    dalga = 0.45f;
                    saplandi = true;
                    break;
                case Hal.Takili:
                    uc.position = Yer;
                    if (normal != Vector3.zero) uc.rotation = Quaternion.Slerp(uc.rotation, Quaternion.LookRotation(-normal, uc.up), 1f - Mathf.Exp(-20f * dt));
                    break;
                case Hal.Donuyor:
                    uc.position = Vector3.MoveTowards(uc.position, bas, (DonusHizi + 60f) * dt);
                    if ((uc.position - bas).sqrMagnitude > 0.6f && Time.time < basladi + 1f) break;
                    Durum = Hal.Bos;
                    uc.gameObject.SetActive(false);
                    halat.enabled = false;
                    break;
            }
            return saplandi;
        }

        /// <summary>Halat: uçarken dalgalanır, gerilince düzelir.</summary>
        public void Ciz(Vector3 bas, float dt)
        {
            if (!halat.enabled) return;
            dalga = Mathf.MoveTowards(dalga, 0f, dt * (Durum == Hal.Takili ? 2.6f : 1.2f));
            var son = uc.position - uc.forward * 0.06f;
            var fark = son - bas;
            var boy = fark.magnitude;
            var yan = Vector3.Cross(fark, Vector3.up).normalized;
            var ust = Vector3.Cross(yan, fark).normalized;
            var genlik = dalga * Mathf.Min(1.1f, boy * 0.035f);
            for (var i = 0; i < Nokta; i++)
            {
                var t = i / (Nokta - 1f);
                var g = genlik * Mathf.Sin(t * Mathf.PI);
                halat.SetPosition(i, bas + fark * t + (yan * Mathf.Sin(t * 13f - Time.time * 42f) + ust * Mathf.Cos(t * 10f - Time.time * 36f)) * g - Vector3.up * (Mathf.Sin(t * Mathf.PI) * boy * 0.006f));
            }
        }
    }
}
