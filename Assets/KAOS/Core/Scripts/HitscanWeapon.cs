using UnityEngine;

namespace Kaos
{
    /// <summary>Anında isabet eden silah. Tüfek, tabanca ve (pellets artırılarak) pompalı için yeterli.</summary>
    public class HitscanWeapon : Weapon
    {
        [Header("Mermi")]
        [SerializeField] float damage = 20f;
        [SerializeField] float range = 500f;
        [SerializeField] int pellets = 1;
        [SerializeField] float hitForce = 4f;
        [SerializeField] float hipSpread = 1.2f;
        [SerializeField] float aimSpread = 0.1f;

        [Tooltip("Kafaya gelen merminin çarpanı.")]
        [SerializeField] float headMultiplier = 2.1f;

        public override float SpreadDegrees => Mathf.Lerp(hipSpread * SpreadScale, aimSpread, Aim01 * Aim01);

        static bool Head(Health health, Vector3 origin, Vector3 direction)
        {
            var body = health.GetComponentInChildren<KaosCharacter>();
            if (body == null || body.Head == null) return false;
            var head = body.Head.position + body.transform.up * 0.07f;
            var along = Mathf.Max(0f, Vector3.Dot(head - origin, direction));
            return (origin + direction * along - head).sqrMagnitude < 0.155f * 0.155f;
        }

        protected override void Shoot(Ray aim)
        {
            for (var i = 0; i < pellets; i++)
            {
                var spread = Random.insideUnitCircle * SpreadDegrees;
                var direction = Quaternion.LookRotation(aim.direction) * Quaternion.Euler(spread.y, spread.x, 0f) * Vector3.forward;

                if (!Owner.RaycastPastSelf(aim.origin, direction, out var hit, range))
                {
                    Owner.Fx.Tracer(muzzle.position, aim.origin + direction * range);
                    continue;
                }

                Owner.Fx.Tracer(muzzle.position, hit.point);
                Owner.Fx.Impact(hit.point, hit.normal, 8, hit.collider, direction);
                if (hit.rigidbody != null) hit.rigidbody.AddForceAtPosition(direction * hitForce, hit.point, ForceMode.Impulse);

                var health = hit.collider.GetComponentInParent<Health>();
                if (health == null || health.IsDead || health == Owner.Health) continue;
                var head = Head(health, aim.origin, direction);
                health.TakeDamage(damage * (head ? headMultiplier : 1f), Owner.gameObject);
                if (!health.IsDead && health.GetComponentInChildren<KaosCharacter>() is { } body) body.Flinch(direction, damage / 20f, head);
                Owner.Weapons.ReportHit(health.IsDead, head);
            }
        }
    }
}
