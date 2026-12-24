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

        protected override void Shoot(Ray aim)
        {
            for (var i = 0; i < pellets; i++)
            {
                var spread = Random.insideUnitCircle * (IsAiming ? aimSpread : hipSpread);
                var direction = Quaternion.LookRotation(aim.direction) * Quaternion.Euler(spread.y, spread.x, 0f) * Vector3.forward;

                // Işın oyuncunun kendi collider'ının içinden başladığı için kendini vurmaz
                if (!Physics.Raycast(aim.origin, direction, out var hit, range, ~0, QueryTriggerInteraction.Ignore))
                {
                    Owner.Fx.Tracer(muzzle.position, aim.origin + direction * range);
                    continue;
                }

                Owner.Fx.Tracer(muzzle.position, hit.point);
                Owner.Fx.Impact(hit.point, hit.normal);
                if (hit.rigidbody != null) hit.rigidbody.AddForceAtPosition(direction * hitForce, hit.point, ForceMode.Impulse);

                var health = hit.collider.GetComponentInParent<Health>();
                if (health == null || health.IsDead) continue;
                health.TakeDamage(damage, Owner.gameObject);
                Owner.Weapons.ReportHit(health.IsDead);
            }
        }
    }
}
