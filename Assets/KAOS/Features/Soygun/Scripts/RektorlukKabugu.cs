using System.Collections;
using UnityEngine;

namespace Kaos.Soygun
{
    /// <summary>Kampüsün rektörlük modelini, odaları ve kapıları oyulmuş kopyasıyla değiştirir. Kampüsün dosyalarına dokunulmaz.</summary>
    public class RektorlukKabugu : MonoBehaviour
    {
        [SerializeField] string bina;
        [SerializeField] Mesh asilGorunus, asilCarpisma, gorunus, carpisma;
        [SerializeField, Tooltip("Kopya alındığında asıl modelin nokta sayısı")] int nokta;

        IEnumerator Start()
        {
            // özelliklerin yüklenme sırası belli değil: kampüs gelene kadar beklenir
            for (var bitis = Time.time + 20f; Time.time < bitis;)
            {
                var kampus = GameObject.Find("Kampus");
                if (kampus != null) { Degistir(kampus.transform); yield break; }
                yield return null;
            }
            Debug.LogWarning("[Soygun] Kampüs bulunamadı.");
        }

        void Degistir(Transform kampus)
        {
            var oldu = 0;
            if (asilGorunus != null && asilGorunus.vertexCount == nokta)
                foreach (var t in kampus.GetComponentsInChildren<Transform>(true))
                {
                    if (t.name != bina) continue;
                    foreach (var m in t.GetComponentsInChildren<MeshFilter>(true)) if (m.sharedMesh == asilGorunus) { m.sharedMesh = gorunus; oldu++; }
                    foreach (var c in t.GetComponentsInChildren<MeshCollider>(true)) if (c.sharedMesh == asilCarpisma) { c.sharedMesh = carpisma; oldu++; }
                }
            if (oldu < 2) Debug.LogWarning("[Soygun] Kampüsün rektörlük modeli değişmiş, kapılar açılamadı. Play kapalıyken KAOS > Soygunu Kur'a bas.");
        }
    }
}
