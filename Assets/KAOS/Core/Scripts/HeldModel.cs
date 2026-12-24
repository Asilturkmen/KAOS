using System;
using UnityEngine;

namespace Kaos
{
    /// <summary>Bir elin eşyayı nasıl kavradığı. Noktanın +Z'si parmak yönü, +Y'si el sırtıdır.</summary>
    [Serializable]
    public class HandGrip
    {
        [Tooltip("Bileğin yeri ve yönü. Boşsa o el serbest kalır.")]
        public Transform wrist;
        [Tooltip("Bilekten dirseğe doğru yön, eşya uzayında.")]
        public Vector3 elbow = new(0.2f, -0.5f, -0.8f);
        [Tooltip("Parmak eklemlerinin bükülmesi: işaret, orta, yüzük, serçe, baş parmak x 3. Boşsa yumruk değil, rahat el.")]
        public Quaternion[] fingers;
    }

    /// <summary>Karakterin gövdesinin elinde (veya sırtında) görünen eşya modeli. Eller kavrama noktalarına uzanır.</summary>
    public class HeldModel : MonoBehaviour
    {
        public HandGrip rightHand;
        public HandGrip leftHand;
        [Tooltip("Eşyanın göğse göre yeri.")]
        public Vector3 holdPosition = new(0.13f, -0.02f, 0.2f);
        [Tooltip("Gövdenin eşyayı tutarken yana dönüşü (derece).")]
        public float stance = 24f;
        [Tooltip("Kaldırılınca durduğu yer: açıksa sırtta, kapalıysa kalçada.")]
        public bool stowOnBack = true;
        public Vector3 stowPosition;
        public Vector3 stowRotation;
    }
}
