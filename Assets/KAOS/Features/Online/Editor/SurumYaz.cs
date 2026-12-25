using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEngine;

namespace Kaos.Online.EditorTools
{
    /// <summary>Yapı alınırken kodun parmak izini oyunun yanına yazar (projeye dosya eklemez).</summary>
    public class SurumYaz : BuildPlayerProcessor
    {
        public override void PrepareForBuild(BuildPlayerContext baglam)
        {
            var yol = Path.GetFullPath(Path.Combine("Temp", OyunSurumu.Dosya));
            File.WriteAllText(yol, OyunSurumu.Hesapla(Path.Combine(Application.dataPath, "KAOS")));
            baglam.AddAdditionalPathToStreamingAssets(yol, OyunSurumu.Dosya);
        }
    }
}
