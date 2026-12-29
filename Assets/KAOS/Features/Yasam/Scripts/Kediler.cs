using System.Collections.Generic;
using Kaos.Kampus;
using Kaos.Ses;
using UnityEngine;

namespace Kaos.Yasam
{
    /// <summary>
    /// Kampüs kedileri: oyuncunun çevresinde birkaç kedi oturur, yalanır, uzanır, dolaşır. Üstüne koşulunca, yakınından araç geçince
    /// ya da silah patlayınca kaçar. Çarpışmaları yoktur, uzaklaşan kedi başka bir kaldırımda yeniden belirir.
    /// </summary>
    public class Kediler : MonoBehaviour
    {
        [SerializeField] GameObject kedi;
        [SerializeField] Material[] kurkler;
        [SerializeField] int sayi = 7;
        [SerializeField] float enUzak = 85f;

        static readonly int Yuru = Animator.StringToHash("Yuru"), Kos = Animator.StringToHash("Kos");
        static readonly int[] Durus = { Animator.StringToHash("Otur"), Animator.StringToHash("Yalan"), Animator.StringToHash("Uzan"), Animator.StringToHash("Bakin") };

        class Kedi { public Transform t; public Animator a; public Vector3 hedef; public float biter, hiz; public int klip; public bool var, yolda; }
        readonly List<Kedi> hepsi = new();
        float yerSaati;

        void Start()
        {
            if (!kedi || kurkler.Length == 0) { enabled = false; return; }
            for (var i = 0; i < sayi; i++)
            {
                var o = Instantiate(kedi, transform);
                o.name = "Kedi " + (i + 1);
                foreach (var r in o.GetComponentsInChildren<Renderer>(true)) r.sharedMaterial = kurkler[i % kurkler.Length];
                o.transform.localScale = Vector3.one * Random.Range(0.92f, 1.08f);
                o.SetActive(false);
                hepsi.Add(new Kedi { t = o.transform, a = o.GetComponent<Animator>() });
            }
            CombatFx.Isabet += Ates;
        }

        void OnDestroy() => CombatFx.Isabet -= Ates;

        void Ates(Vector3 yer, Vector3 normal, Vector3 yon, Collider c)
        {
            foreach (var k in hepsi) if (k.var && (k.t.position - yer).sqrMagnitude < 30f * 30f) Kac(k, yer);
        }

        void Update()
        {
            var p = KaosPlayer.Local;
            if (!p) return;
            var oyuncu = p.transform.position;
            var arac = Araclar.Arac.Surulen;
            if (arac) oyuncu = arac.transform.position;
            var urkut = arac ? 9f : p.Motor.Speed > 4.5f ? 5f : p.Motor.Speed > 0.5f ? 1.6f : 0f;
            var dt = Mathf.Min(Time.deltaTime, 0.05f);

            if (Time.time > yerSaati)
            {
                yerSaati = Time.time + 0.7f;
                foreach (var k in hepsi)
                {
                    if (k.var && (k.t.position - oyuncu).sqrMagnitude < enUzak * enUzak) continue;
                    if (!YayaYolu.Nokta(oyuncu, k.var ? 40f : 14f, enUzak - 10f, out var yer)) continue;
                    k.t.SetPositionAndRotation(Yerde(yer), Quaternion.Euler(0f, Random.value * 360f, 0f));
                    k.var = true;
                    k.t.gameObject.SetActive(true);
                    k.klip = 0;
                    Dur(k);
                    break;
                }
            }

            foreach (var k in hepsi)
            {
                if (!k.var) continue;
                if (urkut > 0f && k.hiz < 1f && (k.t.position - oyuncu).sqrMagnitude < urkut * urkut) Kac(k, oyuncu);
                if (!k.yolda)
                {
                    if (Time.time > k.biter) { if (Random.value < 0.45f && Hedef(k, k.t.eulerAngles.y + Random.Range(-110f, 110f), Random.Range(2f, 7f))) Git(k, 0.55f, Yuru, 2.1f); else Dur(k); }
                    continue;
                }
                var d = k.hedef - k.t.position;
                d.y = 0f;
                if (d.sqrMagnitude < 0.04f) { Dur(k); continue; }
                k.t.rotation = Quaternion.RotateTowards(k.t.rotation, Quaternion.LookRotation(d), (k.hiz > 1f ? 420f : 150f) * dt);
                var yeni = k.t.position + k.t.forward * (k.hiz * dt * Mathf.Clamp01(1.2f - Vector3.Angle(k.t.forward, d) / 90f));
                yeni.y = Mathf.MoveTowards(k.t.position.y, Yerde(yeni).y, 2.5f * dt);
                k.t.position = yeni;
            }
        }

        static void Dur(Kedi k)
        {
            k.yolda = false;
            k.hiz = 0f;
            k.biter = Time.time + Random.Range(5f, 16f);
            Oynat(k, Durus[Random.Range(0, Durus.Length)], 1f);
        }

        static void Git(Kedi k, float hiz, int klip, float tempo) { k.yolda = true; k.hiz = hiz; Oynat(k, klip, tempo); }

        static void Kac(Kedi k, Vector3 nereden)
        {
            var d = k.t.position - nereden;
            var yon = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
            for (var i = 0; i < 6; i++)
                if (Hedef(k, yon + (i % 2 == 0 ? 1f : -1f) * i * 24f, Random.Range(8f, 14f))) { Git(k, 2.9f, Kos, 2.6f); return; }
        }

        static void Oynat(Kedi k, int klip, float tempo)
        {
            k.a.speed = tempo;
            if (k.klip == klip) return;
            k.klip = klip;
            k.a.CrossFadeInFixedTime(klip, 0.28f * tempo, 0, klip == Yuru || klip == Kos ? 0f : Random.value);
        }

        // Önü açık, asfalt olmayan bir yer
        static bool Hedef(Kedi k, float yon, float uzak)
        {
            var b = k.t.position + Vector3.up * 0.22f;
            var i = Quaternion.Euler(0f, yon, 0f) * Vector3.forward;
            var s = b + i * uzak;
            if (Physics.SphereCast(b, 0.14f, i, out var h, uzak, ~0, QueryTriggerInteraction.Ignore)) { if (h.distance < 1.2f) return false; s = b + i * (h.distance - 0.5f); }
            if (SesZemini.Arazi(s.x, s.z) == Yuzey.Asfalt) return false;
            k.hedef = Yerde(s);
            return Mathf.Abs(k.hedef.y - k.t.position.y) < 0.9f;
        }

        static Vector3 Yerde(Vector3 p)
        {
            var y = KampusKotu.Yukseklik(p);
            p.y = Physics.Raycast(new Vector3(p.x, y + 1f, p.z), Vector3.down, out var h, 1.5f, ~0, QueryTriggerInteraction.Ignore) ? h.point.y : y;
            return p;
        }
    }
}
