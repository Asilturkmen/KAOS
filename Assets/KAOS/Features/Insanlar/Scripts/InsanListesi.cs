using System;
using UnityEngine;

namespace Kaos.Insanlar
{
    public enum Grup { Sivil, Koruma, Krupiye }

    /// <summary>Oyundaki gerçekçi insan modelleri. InsanKur doldurur.</summary>
    public class InsanListesi : ScriptableObject
    {
        [Serializable]
        public struct Kisi
        {
            public KaosCharacter prefab;
            public Grup grup;
        }

        public Kisi[] kisiler;
    }
}
