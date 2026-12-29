using System.Collections.Generic;
using Kaos.GeceGunduz;
using Kaos.Kampus;
using UnityEngine;
using UnityEngine.Rendering;

namespace Kaos.Yasam
{
    /// <summary>
    /// Kampüsün kuşları: gökte dönen karga sürüleri ve meydanda yem arayan güvercinler. Yaklaşınca ya da silah patlayınca
    /// güvercinler havalanır, bir tur atıp başka yere konar. Hepsi birkaç toplu çizimdir, nesne ve çarpışma yoktur.
    /// </summary>
    public class Kuslar : MonoBehaviour
    {
        [SerializeField] Mesh guvercinUcan, guvercinDuran, kargaUcan;
        [SerializeField] Material malzeme;
        [SerializeField] int guvercinSayisi = 34, kargaSayisi = 26;

        enum Hal { Yerde, Havada, Konuyor }
        class Kus { public Vector3 yer, hiz, hedef; public Hal hal; public float biter, faz, ton, boy, yon, bekle; public int obek; }
        class Suru { public Vector3 merkez; public float yaricap, yuk, yon, aci; }

        readonly List<Kus> guvercin = new(), karga = new();
        readonly Suru[] suruler = { new(), new(), new() };
        readonly Vector3[] obekler = new Vector3[4];
        readonly Matrix4x4[] m = new Matrix4x4[128];
        readonly Vector4[] h = new Vector4[128];
        static readonly int HalId = Shader.PropertyToID("_Hal");
        MaterialPropertyBlock blok;
        Camera kam;
        float obekSaati;

        void Start()
        {
            if (!guvercinUcan || !malzeme) { enabled = false; return; }
            blok = new MaterialPropertyBlock();
            for (var i = 0; i < obekler.Length; i++) obekler[i] = Vector3.one * 1e5f;
            for (var i = 0; i < guvercinSayisi; i++) guvercin.Add(new Kus { obek = i % obekler.Length, faz = Random.value * 60f, ton = Random.Range(0.75f, 1.15f), boy = Random.Range(0.92f, 1.08f), hal = Hal.Yerde, yer = Vector3.one * 1e5f });
            for (var i = 0; i < kargaSayisi; i++) karga.Add(new Kus { obek = i % suruler.Length, faz = Random.value * 60f, ton = Random.Range(0.8f, 1.1f), boy = Random.Range(0.9f, 1.15f), bekle = Random.value });
            foreach (var s in suruler) (s.yaricap, s.yuk, s.yon, s.aci) = (Random.Range(22f, 48f), Random.Range(24f, 55f), Random.value < 0.5f ? 1f : -1f, Random.value * 6f);
            CombatFx.Isabet += Ates;
        }

        void OnDestroy() => CombatFx.Isabet -= Ates;

        void Ates(Vector3 yer, Vector3 normal, Vector3 yon, Collider c)
        {
            foreach (var k in guvercin) if (k.hal != Hal.Havada && (k.yer - yer).sqrMagnitude < 45f * 45f) Havalan(k, yer);
        }

        static void Havalan(Kus k, Vector3 nereden)
        {
            var d = k.yer - nereden;
            d.y = 0f;
            k.hal = Hal.Havada;
            k.hiz = (d.normalized + Random.insideUnitSphere * 0.5f).normalized * 4f + Vector3.up * Random.Range(4.5f, 7f);
            k.biter = Time.time + Random.Range(7f, 13f);
        }

        void Update()
        {
            if (!kam || !kam.isActiveAndEnabled) kam = Camera.main;
            if (!kam) return;
            var goz = kam.transform.position;
            var dt = Mathf.Min(Time.deltaTime, 0.05f);
            var gun = Zaman.Gece < 0.55f && !KaosSettings.LightGraphics;
            Guvercinler(goz, dt, gun);
            if (gun) Kargalar(goz, dt);
        }

        void Guvercinler(Vector3 goz, float dt, bool gun)
        {
            if (Time.time > obekSaati)
            {
                obekSaati = Time.time + 1.2f;
                for (var i = 0; i < obekler.Length; i++)
                {
                    if ((obekler[i] - goz).sqrMagnitude < 95f * 95f || !YayaYolu.Nokta(goz, 24f, 75f, out var p)) continue;
                    obekler[i] = p;
                    foreach (var k in guvercin)
                    {
                        if (k.obek != i || k.hal == Hal.Havada) continue;
                        k.hal = Hal.Yerde;
                        k.yer = Yerde(p + new Vector3(Random.Range(-3f, 3f), 0f, Random.Range(-3f, 3f)));
                        k.yon = Random.value * 360f;
                    }
                    break;
                }
            }
            if (!gun) return;
            var p0 = KaosPlayer.Local ? KaosPlayer.Local.transform.position : Vector3.one * 1e5f;
            int ucan = 0, duran = 64;
            foreach (var k in guvercin)
            {
                if ((k.yer - goz).sqrMagnitude > 140f * 140f && k.hal != Hal.Havada) continue;
                switch (k.hal)
                {
                    case Hal.Yerde:
                        if ((k.yer - p0).sqrMagnitude < 4.6f * 4.6f) { Havalan(k, p0); break; }
                        if (Time.time > k.bekle)
                        {
                            // birkaç adım, sonra yem
                            k.bekle = Time.time + Random.Range(0.6f, 3.5f);
                            if (Random.value < 0.5f) { k.yon += Random.Range(-70f, 70f); k.hedef = Yerde(k.yer + Quaternion.Euler(0f, k.yon, 0f) * Vector3.forward * Random.Range(0.2f, 0.7f)); }
                        }
                        if (k.hedef != default && (k.hedef - k.yer).sqrMagnitude < 2f) k.yer = Vector3.MoveTowards(k.yer, k.hedef, 0.55f * dt);
                        break;
                    case Hal.Havada:
                        var merkez = obekler[k.obek] + Vector3.up * 11f;
                        if (Time.time > k.biter) { k.hal = Hal.Konuyor; k.hedef = Yerde(obekler[k.obek] + new Vector3(Random.Range(-3.5f, 3.5f), 0f, Random.Range(-3.5f, 3.5f))); }
                        Ucur(k, merkez + Quaternion.Euler(0f, (Time.time * 38f + k.obek * 90f) % 360f, 0f) * Vector3.forward * 15f + new Vector3(Mathf.Sin(k.faz), Mathf.Cos(k.faz * 1.7f), Mathf.Cos(k.faz)) * 2.4f, 9f, dt);
                        break;
                    case Hal.Konuyor:
                        Ucur(k, k.hedef, Mathf.Clamp((k.hedef - k.yer).magnitude * 1.3f, 1.2f, 8f), dt);
                        if ((k.hedef - k.yer).sqrMagnitude < 0.12f) { k.yer = k.hedef; k.hal = Hal.Yerde; k.bekle = Time.time + 1f; }
                        break;
                }
                var yerde = k.hal == Hal.Yerde;
                var i = yerde ? duran++ : ucan++;
                m[i] = Matrix4x4.TRS(k.yer, yerde ? Quaternion.Euler(0f, k.yon, 0f) : Quaternion.LookRotation(k.hiz.sqrMagnitude > 0.01f ? k.hiz : Vector3.forward), Vector3.one * k.boy);
                h[i] = new Vector4(yerde ? 0f : k.hiz.y > -1.5f || k.hal == Hal.Konuyor ? 34f : 0f, k.faz, yerde && Time.time < k.bekle - 0.4f ? 1f : 0f, k.ton);
            }
            Ciz(guvercinUcan, 0, ucan, true);
            Ciz(guvercinDuran, 64, duran - 64, true);
        }

        static Vector3 Yerde(Vector3 p)
        {
            var y = KampusKotu.Yukseklik(p);
            p.y = Physics.Raycast(new Vector3(p.x, y + 1.2f, p.z), Vector3.down, out var h, 1.6f, ~0, QueryTriggerInteraction.Ignore) ? h.point.y : y;
            return p;
        }

        static void Ucur(Kus k, Vector3 hedef, float hiz, float dt)
        {
            var istenen = (hedef - k.yer).normalized * hiz;
            k.hiz = Vector3.Lerp(k.hiz, istenen, 1f - Mathf.Exp(-1.9f * dt));
            k.yer += k.hiz * dt;
        }

        void Kargalar(Vector3 goz, float dt)
        {
            for (var i = 0; i < suruler.Length; i++)
            {
                var s = suruler[i];
                if ((new Vector2(s.merkez.x - goz.x, s.merkez.z - goz.z)).sqrMagnitude > 230f * 230f)
                {
                    var d = Random.insideUnitCircle.normalized * Random.Range(60f, 170f);
                    s.merkez = new Vector3(goz.x + d.x, 0f, goz.z + d.y);
                    s.merkez.y = KampusKotu.Yukseklik(s.merkez) + s.yuk;
                }
                s.merkez += Quaternion.Euler(0f, i * 120f + Time.time * 0.7f, 0f) * Vector3.forward * (1.6f * dt);
                s.aci += s.yon * dt * 7.5f / s.yaricap;
            }
            var n = 0;
            foreach (var k in karga)
            {
                var s = suruler[k.obek];
                var a = s.aci + k.bekle * 1.9f;
                var r = s.yaricap * (0.72f + 0.5f * k.bekle) + Mathf.Sin(Time.time * 0.3f + k.faz) * 4f;
                var p = s.merkez + new Vector3(Mathf.Cos(a) * r, Mathf.Sin(Time.time * 0.45f + k.faz) * 3.2f + k.bekle * 6f, Mathf.Sin(a) * r);
                var ileri = new Vector3(-Mathf.Sin(a), Mathf.Cos(Time.time * 0.45f + k.faz) * 0.12f, Mathf.Cos(a)) * s.yon;
                m[n] = Matrix4x4.TRS(p, Quaternion.LookRotation(ileri) * Quaternion.Euler(0f, 0f, -s.yon * 16f), Vector3.one * k.boy);
                h[n++] = new Vector4(Mathf.Repeat(Time.time * 0.23f + k.faz, 1f) < 0.55f ? 15f : 0f, k.faz, 0f, k.ton);
            }
            Ciz(kargaUcan ? kargaUcan : guvercinUcan, 0, n, false);
        }

        readonly Matrix4x4[] gm = new Matrix4x4[64];
        readonly Vector4[] gh = new Vector4[64];
        void Ciz(Mesh ag, int bas, int n, bool golge)
        {
            if (n <= 0 || !ag) return;
            System.Array.Copy(m, bas, gm, 0, n);
            System.Array.Copy(h, bas, gh, 0, n);
            blok.SetVectorArray(HalId, gh);
            Graphics.RenderMeshInstanced(new RenderParams(malzeme) { matProps = blok, worldBounds = new Bounds(Vector3.zero, Vector3.one * 6000f), shadowCastingMode = golge ? ShadowCastingMode.On : ShadowCastingMode.Off, receiveShadows = true, layer = gameObject.layer }, ag, 0, gm, n);
        }
    }
}
