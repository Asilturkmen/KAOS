using System;
using UnityEngine;

namespace Kaos.Kollar
{
    /// <summary>Bir elin bir şeyi tutuşu: bileğin tutma noktasına göre yeri ve on beş parmak ekleminin bükülmesi.</summary>
    [Serializable]
    public class Kavrama
    {
        [Tooltip("Elde tutulan prefab / el noktasının adı. Yalnız el adı yazılırsa her eşyada geçerlidir.")]
        public string ad;
        public bool sol;
        public Vector3 bilek;
        public Quaternion yon = Quaternion.identity;
        [Tooltip("Bilekten dirseğe doğru yön.")]
        public Vector3 dirsek;
        [Tooltip("İşaret, orta, yüzük, serçe, baş parmak x 3: durağan duruşa göre dönme.")]
        public Quaternion[] parmak;
    }
}
