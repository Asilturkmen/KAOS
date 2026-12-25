using System;
using UnityEngine;

namespace Kaos.Kollar
{
    public class KavramaListesi : ScriptableObject
    {
        public Kavrama[] liste = Array.Empty<Kavrama>();

        /// <summary>Önce eşyaya özel tutuş, yoksa el noktasının genel tutuşu.</summary>
        public Kavrama Bul(string esya, string el)
        {
            Kavrama genel = null;
            foreach (var k in liste)
            {
                if (k.ad == esya + "/" + el) return k;
                if (k.ad == el) genel = k;
            }
            return genel;
        }
    }
}
