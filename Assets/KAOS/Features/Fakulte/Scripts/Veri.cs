using System;
using UnityEngine;

namespace Kaos.Fakulte
{
    /// <summary>ArtSource/fakulte/ic.py'nin yazdığı Data/Fakulte.json. Koordinatlar binanın kendi ekseninde (x, z), metre.</summary>
    [Serializable]
    public class Veri
    {
        [Serializable] public class Kat { public float alt, ust; }
        [Serializable] public class Cizgi { public float[] n; }
        [Serializable] public class Bolge { public string kod, ad, tip; public int kat; public Cizgi[] cizgi; }
        [Serializable] public class Yer { public string b, e; public float[] p; public float a; }
        [Serializable] public class Kapi { public string oda, tur, dis; public int kat; public float[] p, ac; public float don, en, boy; public bool cift; }
        [Serializable] public class Otur { public string tip; public float[] p; }
        [Serializable] public class Esya { public string ad; public float[] kati; public Otur[] otur; }

        public Kat[] kat;
        public float[] alan;
        public Bolge[] bolge;
        public Yer[] yer;
        public Kapi[] kapi;
        public Esya[] esya;
    }

    /// <summary>Oturulabilen nokta. Ekran doluysa önünde bilgisayar vardır.</summary>
    public class Koltuk
    {
        public Vector3 Yer;
        public float Aci;
        public bool Bilgisayar;
        public Vector3 Ekran;
        public float EkranAci;
        public bool Dolu;
    }
}
