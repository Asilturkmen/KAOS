using System;
using UnityEngine;

namespace Kaos
{
    /// <summary>Ortak can sistemi. Hasar veren herkes TakeDamage çağırır, ölen herkes Died yayınlar.</summary>
    public class Health : MonoBehaviour
    {
        [SerializeField] float max = 100f;

        public float Max => max;
        public float Current { get; private set; }
        public bool IsDead => Current <= 0f;

        public event Action<float, GameObject> Damaged;
        public event Action Died;

        void Awake() => Current = max;

        /// <summary>Hasarı can azalmadan değiştirir (savuşturma, zırh). Gelen miktarı ve kaynağı alır, uygulanacak miktarı döner.</summary>
        public Func<float, GameObject, float> Filter { get; set; }

        public void TakeDamage(float amount, GameObject source = null)
        {
            if (!IsDead && Filter != null) amount = Filter(amount, source);
            if (IsDead || amount <= 0f) return;
            Current = Mathf.Max(0f, Current - amount);
            Damaged?.Invoke(amount, source);
            if (IsDead) Died?.Invoke();
        }

        public void ResetHealth() => Current = max;
    }
}
