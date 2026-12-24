using UnityEngine;

namespace Kaos
{
    /// <summary>Yaylı hareket: geri tepme, iniş, savrulma. Kare hızı düşse de aynı hisseder.</summary>
    public struct Spring
    {
        const float MaxStep = 0.008f;

        public Vector3 Value;
        Vector3 velocity;

        public void Push(Vector3 impulse) => velocity += impulse;

        public Vector3 Step(Vector3 target, float stiffness, float damping, float dt)
        {
            var steps = Mathf.Max(1, Mathf.CeilToInt(dt / MaxStep));
            var h = dt / steps;
            for (var i = 0; i < steps; i++)
            {
                velocity += ((target - Value) * (stiffness * stiffness) - velocity * (2f * damping * stiffness)) * h;
                Value += velocity * h;
            }
            return Value;
        }
    }
}
