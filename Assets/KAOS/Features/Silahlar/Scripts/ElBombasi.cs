using UnityEngine;

namespace Kaos.Silahlar
{
    /// <summary>Saplı el bombası. Sol tık uzağa atar, sağ tık basılıyken yakına yuvarlar.</summary>
    public class ElBombasi : Weapon
    {
        const float BirakmaAni = 0.17f;

        [SerializeField] Bomba bombaPrefab;
        [SerializeField] GameObject gorsel;

        float at = -1f;
        bool yakin, elde = true;

        public override bool FiresBullets => false;
        public override float AimFov => 0f;

        protected override void Shoot(Ray aim)
        {
            at = Time.time + BirakmaAni;
            yakin = IsAiming;
        }

        public override void Equip()
        {
            base.Equip();
            at = -1f;
            elde = Ammo > 0;
        }

        public override void Unequip()
        {
            if (at > 0f) Birak();   // atarken silah değişirse bomba elde kalmasın
            base.Unequip();
        }

        public override void Tick(HandInput input)
        {
            base.Tick(input);
            if (at > 0f && Time.time >= at) Birak();
            if (at < 0f && Ammo == 0 && Reserve > 0) StartReload();
            if (ReloadProgress > 0.45f || Ammo > 0 && at < 0f) elde = true;
            if (gorsel.activeSelf != elde) gorsel.SetActive(elde);
        }

        void Birak()
        {
            at = -1f;
            elde = false;
            var goz = Owner.View.transform;
            var uzak = Owner.RaycastPastSelf(goz.position, goz.forward, out var h, 0.8f) ? Mathf.Max(0f, h.distance - 0.2f) : 0.6f;
            var yer = goz.position + goz.forward * uzak + goz.right * Mathf.Min(0.15f, uzak * 0.3f);
            var hiz = Owner.Motor.Velocity * 0.8f + (yakin ? goz.forward * 6f + Vector3.up * 1.5f : goz.forward * 19f + Vector3.up * 3.5f);
            var b = Instantiate(bombaPrefab, yer, goz.rotation * Quaternion.Euler(-60f, 0f, 0f));
            b.Firlat(Owner, hiz, goz.right * (yakin ? 6f : 13f));
            Silahlar.BombaBildir(yer, hiz);
        }
    }
}
