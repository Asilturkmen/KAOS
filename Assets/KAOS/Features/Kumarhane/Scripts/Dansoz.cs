using UnityEngine;

namespace Kaos.Kumarhane
{
    /// <summary>
    /// Sahnede dans eden dansöz. Dans, etek ve takılar hazır animasyondur; burada yalnızca müziğin vuruşuna oturtulur (SahneSaati).
    /// </summary>
    public class Dansoz : MonoBehaviour
    {
        Animator animator;
        float boy;      // durum bilgisindeki süre hıza göre değişir, o yüzden klibin kendi süresi

        void OnEnable()
        {
            if (animator == null) animator = GetComponentInChildren<Animator>();
            boy = animator.runtimeAnimatorController.animationClips[0].length;
            animator.Update(0f);
            Sar();
        }

        void Update()
        {
            // takılma olunca animasyon müzikten geri kalır: az kaldıysa hızlanıp yetişir, çok kaldıysa atlar
            var fark = (Mathf.Repeat(Yer() - animator.GetCurrentAnimatorStateInfo(0).normalizedTime + 0.5f, 1f) - 0.5f) * boy;
            if (Mathf.Abs(fark) > 0.5f) Sar();
            else animator.speed = 1f + Mathf.Clamp(fark, -0.15f, 0.15f);
        }

        void Sar() => animator.Play(0, 0, Yer());

        float Yer() => (float)(SahneSaati.Simdi / boy % 1.0);
    }
}
