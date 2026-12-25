using System.Collections.Generic;
using UnityEngine;

namespace Kaos.Kopekler
{
    /// <summary>Köpeğin iskeletine kodla hareket verir: durma, yürüyüş, dörtnala koşu, ısırma, düşüp ölme. Uzakta çalışmaz.</summary>
    public class KopekGovde : MonoBehaviour
    {
        [SerializeField, Tooltip("İskeletin kökü. Ölünce bu yana devrilir.")] Transform iskelet;

        /// <summary>Yerdeki hız (m/s).</summary>
        public float Hiz { get; set; }
        /// <summary>0 sakin, 1 diş göstermiş ve kulakları yatmış.</summary>
        public float Ofke { get; set; }
        /// <summary>Kafanın gövdeye göre dönüşü: yana ve yukarı aşağı (derece).</summary>
        public Vector2 Bakis { get; set; }
        /// <summary>Sakinken başını yere indirip koklar.</summary>
        public bool Kokluyor { get; set; }
        /// <summary>Dişini tampona geçirmiş, geri geri çekiyor.</summary>
        public bool Asiliyor { get; set; }
        public bool Oldu { get; private set; }

        class Kemik { public Transform t; public Quaternion ilk, kok; }

        readonly Dictionary<string, Kemik> kemikler = new();
        readonly string[] yanlar = { "_l", "_r" };
        Vector3 iskeletYeri;
        Quaternion iskeletYonu;
        float asil, faz, ofke, hiz, kosu, kokla, isirik = 9f, savurus = 9f, olum, devrilmeYonu = 1f, kendi;
        Vector2 bakis;

        void Awake() => Hazirla();

        void Hazirla()
        {
            if (kemikler.Count > 0) return;
            iskeletYeri = iskelet.localPosition;
            iskeletYonu = iskelet.localRotation;
            foreach (var t in iskelet.GetComponentsInChildren<Transform>(true))
                if (t != iskelet) kemikler[t.name] = new Kemik { t = t, ilk = t.localRotation, kok = Quaternion.Inverse(transform.rotation) * t.rotation };
            kendi = Random.value * 10f;
        }

        public void Isir() => isirik = 0f;
        /// <summary>Ağzındakini başının üstünden savurur.</summary>
        public void Savur() => savurus = 0f;

        public void Ol(float yon)
        {
            Oldu = true;
            olum = 0f;
            devrilmeYonu = yon < 0f ? -1f : 1f;
        }

        public void Diril()
        {
            Oldu = false;
            olum = 0f;
            isirik = 9f;
            hiz = ofke = kokla = asil = 0f;
            Asiliyor = false;
        }

        /// <summary>Kemiği, köpeğin kendi eksenlerinde döndürür: x öne eğme, y yana çevirme, z yatırma.</summary>
        void Dondur(string ad, float x, float y = 0f, float z = 0f)
        {
            var k = kemikler[ad];
            k.t.localRotation = k.ilk * Quaternion.Inverse(k.kok) * Quaternion.Euler(x, y, z) * k.kok;
        }

        public void Isle(float dt)
        {
            Hazirla();
            hiz = Damp(hiz, Oldu ? 0f : Hiz, 10f, dt);
            ofke = Damp(ofke, Oldu ? 0f : Ofke, 7f, dt);
            bakis = Vector2.Lerp(bakis, Oldu ? Vector2.zero : Bakis, 1f - Mathf.Exp(-8f * dt));
            kosu = Damp(kosu, Mathf.InverseLerp(3f, 6.5f, hiz), 6f, dt);
            kokla = Damp(kokla, Kokluyor && !Oldu ? 1f - ofke : 0f, 3f, dt);
            asil = Damp(asil, Asiliyor && !Oldu ? 1f : 0f, 9f, dt);
            isirik += dt;
            savurus += dt;
            var at = savurus < 0.7f ? Mathf.Sin(Mathf.Sqrt(savurus / 0.7f) * Mathf.PI) : 0f;
            if (Oldu) olum += dt;

            // bir adımda alınan yol: yürüyüşte 0.9 m, dörtnalada 3 m
            var adim = Mathf.Lerp(0.9f, 3f, kosu);
            faz = Mathf.Repeat(faz + hiz / adim * dt, 1f);
            var yuru = Mathf.Clamp01(Mathf.Abs(hiz) / 0.8f);
            var nefes = Mathf.Sin((Time.time + kendi) * Mathf.Lerp(2.2f, 9f, Mathf.Max(ofke, kosu)));
            var duser = Mathf.Clamp01(olum / 0.55f);
            duser *= duser;
            var canli = 1f - duser;

            // gövde
            var dortnal = Mathf.Sin(faz * 2f * Mathf.PI);
            var esne = dortnal * 13f * kosu;
            var isir = isirik < 0.5f ? Mathf.Sin(isirik / 0.5f * Mathf.PI) : 0f;
            var cokme = Mathf.Lerp(0f, 0.045f, ofke * (1f - kosu)) + kokla * 0.02f + asil * 0.025f;
            // çekerken kısa ve sert asılışlar: gövde geriye yaslanır, kafa iki yana savrulur
            var cek = asil * (0.55f + 0.45f * Mathf.Sin((Time.time + kendi) * 7.5f));
            var savur = asil * Mathf.Sin((Time.time + kendi) * 11f);
            var zipla = kosu * 0.075f * Mathf.Sin(faz * 2f * Mathf.PI + 0.9f) + (1f - kosu) * yuru * 0.012f * Mathf.Sin(faz * 4f * Mathf.PI);
            iskelet.localPosition = iskeletYeri + new Vector3(0f, (zipla - cokme) * canli + 0.15f * duser, (isir * 0.22f - cek * 0.07f) * canli);
            var egim = -kosu * 6f * Mathf.Sin(faz * 2f * Mathf.PI + 0.4f) - isir * 3f + cek * 7f - at * 20f;
            iskelet.localRotation = Quaternion.Euler(egim * canli, 0f, devrilmeYonu * 86f * duser) * iskeletYonu;
            Dondur("Kalca", esne * 0.7f * canli, 0f, (1f - kosu) * yuru * 2.5f * dortnal);
            Dondur("Bel", -esne * canli);
            Dondur("Gogus", (-esne * 0.6f + nefes * 0.8f) * canli, 0f, -(1f - kosu) * yuru * 2.5f * dortnal);

            // bacaklar: yürüyüşte çapraz, dörtnalada önler ve arkalar art arda
            for (var i = 0; i < 2; i++)
            {
                var s = yanlar[i];
                var on = Mathf.Lerp(i * 0.5f, 0.02f + i * 0.13f, kosu);
                var arka = Mathf.Lerp(0.5f - i * 0.5f + 0.06f, 0.56f + i * 0.09f, kosu);
                Bacak("On", s, faz + on, Mathf.Lerp(20f, 44f, kosu) * yuru, Mathf.Lerp(34f, 78f, kosu) * yuru, cokme, duser);
                Bacak("Arka", s, faz + arka, Mathf.Lerp(18f, 42f, kosu) * yuru, Mathf.Lerp(26f, 58f, kosu) * yuru, cokme, duser);
            }

            // baş: sinirliyken öne ve aşağı uzanır, koşarken dengelenir
            var boyun = Mathf.Lerp(0f, 20f, ofke) - kosu * 4f + kokla * 58f - isir * 8f + egim * -0.5f + asil * 22f - at * 62f;
            Dondur("Boyun", boyun * canli + duser * 14f, (bakis.x * 0.4f + savur * 7f) * canli);
            var kafa = -Mathf.Lerp(0f, 14f, ofke) + bakis.y - kokla * 12f + isir * 4f + Mathf.Sin((Time.time + kendi) * 21f) * 0.9f * ofke * (1f - kosu) - asil * 16f - at * 25f;
            Dondur("Kafa", kafa * canli, bakis.x * 0.6f * canli, (Mathf.Sin((Time.time + kendi) * 0.7f) * 4f * (1f - ofke) + savur * 9f) * canli);
            // çene: hırlarken aralık, koşarken açık, ısırırken önce ardına kadar açılıp kapanır
            var cene = Mathf.Lerp(1f + 1.5f * nefes * (1f - ofke), 13f + 3f * nefes, ofke) + kosu * 7f;
            if (isirik < 0.5f) cene = isirik < 0.24f ? Mathf.Lerp(cene, 40f, isirik / 0.16f) : Mathf.Lerp(40f, 2f, (isirik - 0.24f) / 0.07f);
            cene = Mathf.Lerp(cene, 9f, asil);
            Dondur("Cene", Mathf.Lerp(cene, 16f, duser));
            var kulak = Mathf.Lerp(4f * Mathf.Sin((Time.time + kendi) * 1.3f), 24f, ofke) + kosu * (14f + 12f * dortnal);   // sarkık kulak koşarken savrulur
            Dondur("Kulak_l", kulak, 0f, -10f * kosu);
            Dondur("Kulak_r", kulak, 0f, 10f * kosu);

            // kuyruk: sırtın üstüne kıvrık durur, koşarken açılıp geriye uzanır
            var salla = Mathf.Sin((Time.time + kendi) * Mathf.Lerp(1.8f, 5f, ofke)) * Mathf.Lerp(9f, 5f, ofke) * canli;
            var kalk = -kosu * 34f * canli - duser * 40f;
            Dondur("Kuyruk1", kalk + esne * 0.5f, salla);
            Dondur("Kuyruk2", kalk * 0.9f, salla);
            Dondur("Kuyruk3", kalk * 1.1f - esne * 0.6f, salla * 1.4f);
        }

        void Bacak(string ad, string yan, float f, float salinim, float bukulme, float cokme, float duser)
        {
            var a = f * 2f * Mathf.PI;
            var oldu = ad == "On" ? -24f : 20f;
            // açı arttıkça bacak geriye gider; öne savrulurken alt parça bükülür
            var ust = -Mathf.Cos(a) * salinim;
            var kalkik = Mathf.Max(0f, Mathf.Sin(a + Mathf.PI));
            if (ad == "On")
            {
                Dondur("OnUst" + yan, Mathf.Lerp(ust + cokme * 300f, oldu, duser));
                Dondur("OnAlt" + yan, Mathf.Lerp(kalkik * bukulme - cokme * 560f, 26f, duser));
                Dondur("OnPati" + yan, Mathf.Lerp(kalkik * bukulme * 0.7f + cokme * 260f, 30f, duser));
            }
            else
            {
                Dondur("ArkaUst" + yan, Mathf.Lerp(ust - kalkik * bukulme * 0.5f - cokme * 260f, oldu, duser));
                Dondur("ArkaAlt" + yan, Mathf.Lerp(kalkik * bukulme + cokme * 520f, -14f, duser));
                Dondur("ArkaPati" + yan, Mathf.Lerp(-kalkik * bukulme * 0.4f - cokme * 260f, 22f, duser));
            }
        }

        static float Damp(float a, float b, float keskin, float dt) => Mathf.Lerp(b, a, Mathf.Exp(-keskin * dt));
    }
}
