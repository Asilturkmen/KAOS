using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Insanlar
{
    /// <summary>
    /// NPC'lere gerçekçi insan verir. Yeni bir NPC için: Insanlar.Yarat(yedek, ust, tohum).
    /// Dönen KaosCharacter ortak karakter gibi kullanılır: yürür, oturur, eşya tutar.
    /// </summary>
    public static class Insanlar
    {
        static readonly Dictionary<Grup, List<KaosCharacter>> gruplar = new();
        static int sira;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Sifirla()
        {
            gruplar.Clear();
            sira = Random.Range(0, 1000);
        }

        static KaosCharacter Sec(Grup grup, int tohum)
        {
            if (gruplar.Count == 0)
            {
                foreach (Grup g in System.Enum.GetValues(typeof(Grup))) gruplar[g] = new List<KaosCharacter>();
                var liste = Resources.Load<InsanListesi>("InsanListesi");
                if (liste != null) foreach (var k in liste.kisiler) if (k.prefab != null) gruplar[k.grup].Add(k.prefab);
            }
            var secenek = gruplar[grup];
            return secenek.Count == 0 ? null : secenek[(int)((uint)tohum % secenek.Count)];
        }

        /// <summary>Art arda isteyenlere farklı kişiler düşsün diye sıradaki numara.</summary>
        public static int Siradaki() => sira++;

        /// <param name="yedek">Liste boşsa kullanılacak karakter.</param>
        public static KaosCharacter Yarat(KaosCharacter yedek, Transform ust, int tohum, Grup grup = Grup.Sivil)
        {
            var k = Object.Instantiate(Sec(grup, tohum) ?? yedek, ust);
            k.transform.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
            return k;
        }

        /// <summary>Prefab içinde duran ortak karakterin yerine bir insan koyar.</summary>
        public static KaosCharacter Degistir(KaosCharacter eski, int tohum, Grup grup = Grup.Sivil)
        {
            if (Sec(grup, tohum) == null) return eski;
            var yeni = Yarat(eski, eski.transform.parent, tohum, grup);
            yeni.transform.SetLocalPositionAndRotation(eski.transform.localPosition, eski.transform.localRotation);
            eski.gameObject.SetActive(false);
            Object.Destroy(eski.gameObject);
            return yeni;
        }
    }
}
