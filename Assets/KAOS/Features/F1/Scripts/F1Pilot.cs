using Kaos.Araclar;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.F1
{
    /// <summary>
    /// Kokpitteki kasklı pilot. Oyuncu binince görünür, inince kokpit boşalır. İçeriden bakarken kask gizlenir.
    /// Ortak sürücü karakteri dar kokpite sığmadığı için prefab'daki "Surucu" noktası onu görünmeyecek kadar küçültür.
    /// </summary>
    [RequireComponent(typeof(Arac))]
    public class F1Pilot : MonoBehaviour
    {
        [SerializeField] MeshRenderer govde;
        [SerializeField] MeshRenderer kask;

        Arac arac;

        void Awake() => arac = GetComponent<Arac>();

        void LateUpdate()
        {
            var icinde = arac.Surucu.childCount > 0;
            govde.enabled = kask.enabled = icinde;
            if (icinde) kask.shadowCastingMode = AracDunya.Instance.Kamera.Icerden ? ShadowCastingMode.ShadowsOnly : ShadowCastingMode.On;
        }
    }
}
