using System;
using System.Collections.Generic;
using Kaos.Araclar;
using Kaos.E93;
using Kaos.F1;
using Kaos.F16;
using Kaos.Online;
using UnityEngine;
using UnityEngine.InputSystem;

namespace Kaos.Garaj
{
    /// <summary>
    /// F1 tuşu: araçların resimli listesi. Seçilen araç oyuncunun önündeki ilk boş yere gelir.
    /// Sıradan araçlar haritadaki uzak park yerlerinden alınır; F1, BMW 335i ve F-16'dan her oyuncuya bir tane vardır (KisiselAraclar).
    /// </summary>
    [DefaultExecutionOrder(-50)]   // tıklamayı KaosPlayer fareyi kilitlemeden önce okur
    public class Garaj : MonoBehaviour
    {
        [Serializable]
        public class Secenek
        {
            public string tip, ad;
            public Texture2D resim;
            public Vector3 boyut;
        }

        const byte Paket = 151;
        const int Sutun = 5, EnCokCagrilan = 4;
        const float KartEn = 204f, KartBoy = 150f, Ara = 12f, Kenar = 24f, Ust = 72f;

        [SerializeField] Secenek[] secenekler;

        readonly Collider[] temas = new Collider[16];
        readonly List<Arac> cagrilan = new();
        OnlineSistemi dinlenen;
        GUIStyle kartYazisi, uyariYazisi;
        bool acik, escKapatti;
        int secili;
        Vector2 sonFare;
        string uyari;
        float uyariBitis;

        static int Satir(int n) => (n + Sutun - 1) / Sutun;

        void OnDestroy()
        {
            if (dinlenen != null) dinlenen.OzelGeldi -= Geldi;
        }

        void Update()
        {
            var ag = OnlineSistemi.Ornek;
            if (ag != dinlenen)
            {
                if (dinlenen != null) dinlenen.OzelGeldi -= Geldi;
                dinlenen = ag;
                if (ag != null) ag.OzelGeldi += Geldi;
            }

            var p = KaosPlayer.Local;
            var k = Keyboard.current;
            var m = Mouse.current;
            if (p == null || k == null || m == null) return;
            var olur = !p.MenuOpen && !p.Health.IsDead && (p.ControlEnabled || Arac.Surulen != null);
            if (!acik)
            {
                if (olur && k.f1Key.wasPressedThisFrame) Ac(true);
                return;
            }
            if (!olur) { acik = false; return; }   // öldü ya da menü açıldı
            if (k.escapeKey.wasPressedThisFrame) { Ac(false); escKapatti = true; return; }
            if (k.f1Key.wasPressedThisFrame) { Ac(false); return; }

            var n = secenekler.Length;
            if (k.rightArrowKey.wasPressedThisFrame) secili = (secili + 1) % n;
            if (k.leftArrowKey.wasPressedThisFrame) secili = (secili + n - 1) % n;
            if (k.downArrowKey.wasPressedThisFrame && secili + Sutun < n) secili += Sutun;
            if (k.upArrowKey.wasPressedThisFrame && secili >= Sutun) secili -= Sutun;

            var olcek = Screen.height / 720f;
            var ham = m.position.ReadValue();
            var fare = new Vector2(ham.x, Screen.height - ham.y) / olcek;
            var ustunde = -1;
            for (var i = 0; i < n; i++) if (Kart(i, Screen.width / olcek).Contains(fare)) ustunde = i;
            if (ustunde >= 0 && (fare - sonFare).sqrMagnitude > 0.01f) secili = ustunde;
            sonFare = fare;

            if (m.leftButton.wasPressedThisFrame)
            {
                if (ustunde >= 0) { Ac(false); Cagir(secenekler[ustunde]); }
                else if (!Kutu(Screen.width / olcek).Contains(fare)) Ac(false);
                else tiklandi = true;
            }
            else if (k.enterKey.wasPressedThisFrame || k.numpadEnterKey.wasPressedThisFrame) { Ac(false); Cagir(secenekler[secili]); }
        }

        bool tiklandi;

        void LateUpdate()
        {
            // Esc yalnızca listeyi kapatsın, oyun menüsü açılmasın
            if (escKapatti && KaosPlayer.Local != null) KaosPlayer.Local.SetMenu(false);
            // kartların arasına tıklayınca KaosPlayer fareyi kilitlemiştir
            if (tiklandi && acik) Fare(true);
            escKapatti = tiklandi = false;
        }

        void Ac(bool ac)
        {
            acik = ac;
            Fare(ac);
        }

        static void Fare(bool serbest)
        {
            Cursor.lockState = serbest ? CursorLockMode.None : CursorLockMode.Locked;
            Cursor.visible = serbest;
        }

        // ------------------------------------------------------------ çağırma
        void Cagir(Secenek s)
        {
            var ozel = s.tip == "F1" ? F1Dunya.Sec() : s.tip == "E93" ? E93Dunya.Sec() : s.tip == "F16" ? F16Dunya.Sec() : null;
            if (ozel != null && ozel == Arac.Surulen) { Uyar("Zaten içindesin"); return; }
            if (ozel != null && ozel.Mesgul) { Uyar($"{s.ad} şu an başkasında"); return; }
            if (!YerBul(s.boyut, ozel != null ? ozel.Fizik.Govde : null, out var yer, out var yon)) { Uyar("Burada yer yok, açığa çık"); return; }
            if (ozel != null)
            {
                Ustlen(ozel);
                ozel.Kur(null, yer, yon);
                ozel.Cagrildi();
                var uzak = Vector3.Distance(yer, KaosPlayer.Local.transform.position);
                if (s.boyut.x > 5f && uzak > 20f) Uyar($"{s.ad} {Mathf.RoundToInt(uzak)} m ötede, haritadaki yıldıza bak");
                return;
            }
            var a = AracDunya.Instance.Cagir(s.tip, yer, yon, Ustlen);
            if (a == null) { Uyar($"Boşta {s.ad} kalmadı"); return; }
            // Çağırdıkların birikip oyunu yavaşlatmasın: en eskisi park yerine döner
            cagrilan.Remove(a);
            cagrilan.Add(a);
            for (var i = 0; i < cagrilan.Count && cagrilan.Count > EnCokCagrilan; i++)
            {
                var eski = cagrilan[i];
                if (eski == Arac.Surulen) continue;
                if (!eski.Mesgul && !AracDunya.Instance.Uzaktan.Contains(eski)) AracDunya.Instance.ParkaDondur(eski);
                cagrilan.RemoveAt(i--);
            }
        }

        /// <summary>Online oyunda aracın eski sahibine haber verir ve onu bu bilgisayar yönetmeye başlar.</summary>
        void Ustlen(Arac a)
        {
            if (dinlenen == null || !dinlenen.Bagli) return;
            var veri = new byte[3];
            veri[0] = Paket;
            BitConverter.GetBytes((short)a.ParkYeri).CopyTo(veri, 1);
            dinlenen.OzelGonder(OnlineSistemi.Hepsi, veri);
            dinlenen.AracAl(a);
        }

        void Geldi(ulong kimden, byte[] b)
        {
            if (b.Length == 3 && b[0] == Paket) dinlenen.AracDevret(BitConverter.ToInt16(b, 1), kimden);
        }

        bool YerBul(Vector3 boyut, Rigidbody kendi, out Vector3 yer, out Quaternion yon)
        {
            var surulen = Arac.Surulen;
            var t = surulen != null ? surulen.transform : KaosPlayer.Local.transform;
            var bakis = Quaternion.Euler(0f, t.eulerAngles.y, 0f);
            var pay = surulen == null ? 0f : surulen.YolcuKapisi ? 6.2f : 2.6f;
            var bas = t.position + bakis * new Vector3(0f, 0f, pay);
            var on = boyut.z * 0.5f + 2.1f;
            var yan = boyut.x * 0.5f + 1.6f;
            yon = bakis;
            foreach (var a in new[] { new Vector3(0f, 0f, on), new(0f, 0f, on + 2f), new(0f, 0f, on + 4f), new(yan, 0f, on), new(-yan, 0f, on), new(yan, 0f, 1.5f), new(-yan, 0f, 1.5f) })
                if (Uygun(bas, yer = bas + bakis * a, yon, boyut, kendi, out yer.y)) return true;
            yon = bakis * Quaternion.Euler(0f, 90f, 0f);
            foreach (var z in new[] { yan + 0.6f, yan + 2.6f, yan + 5f })
                if (Uygun(bas, yer = bas + bakis * new Vector3(0f, 0f, z), yon, boyut, kendi, out yer.y)) return true;
            if (boyut.x > 5f)   // uçak dar yere sığmaz: çevredeki en yakın açıklığa konur, burnu boşluğa bakar
                for (var uzak = 12f; uzak <= 90f; uzak += 6f)
                    for (var i = 0; i < 12; i++)
                    {
                        var d = Quaternion.Euler(0f, bakis.eulerAngles.y + (i % 2 == 0 ? 15f : -15f) * i, 0f);
                        for (var j = 0; j < 4; j++)
                            if (Uygun(bas, yer = bas + d * new Vector3(0f, 0f, uzak), yon = d * Quaternion.Euler(0f, 45f * j, 0f), boyut, kendi, out yer.y, false)) return true;
                    }
            yer = default;
            return false;
        }

        /// <summary>Zemin düz mü, araç sığıyor mu, arada duvar var mı?</summary>
        bool Uygun(Vector3 bas, Vector3 yer, Quaternion yon, Vector3 boyut, Rigidbody kendi, out float y, bool gorunsun = true)
        {
            y = 0f;
            if (!Zemin(yer, kendi, out var orta) || Mathf.Abs(orta - bas.y) > 1.2f) return false;
            y = orta;
            foreach (var z in new[] { -0.32f, 0.32f })   // iki dingil
            {
                if (!Zemin(yer + yon * new Vector3(0f, 0f, z * boyut.z), kendi, out var uc) || Mathf.Abs(uc - orta) > 0.3f) return false;
                y = Mathf.Max(y, uc);
            }
            yer.y = y;
            var ust = Mathf.Max(boyut.y, 1.1f);
            var n = Physics.OverlapBoxNonAlloc(yer + Vector3.up * (ust * 0.5f + 0.17f), new Vector3(boyut.x * 0.5f + 0.05f, ust * 0.5f - 0.17f, boyut.z * 0.5f + 0.05f), temas, yon, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            for (var i = 0; i < n; i++) if (kendi == null || temas[i].attachedRigidbody != kendi) return false;
            return !gorunsun || !Physics.Linecast(bas + Vector3.up * 1.2f, yer + Vector3.up * 0.9f, out var h, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)
                || h.rigidbody != null && (h.rigidbody == kendi || Arac.Surulen != null && h.rigidbody == Arac.Surulen.Fizik.Govde);
        }

        static bool Zemin(Vector3 p, Rigidbody kendi, out float y)
        {
            y = 0f;
            var bas = p + Vector3.up * 1.6f;
            for (var i = 0; i < 3; i++)   // araç zaten oradaysa altına bakılır
            {
                if (!Physics.Raycast(bas, Vector3.down, out var h, 3.2f, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore)) return false;
                if (kendi != null && h.rigidbody == kendi) { bas = h.point + Vector3.down * 0.02f; continue; }
                y = h.point.y;
                return h.rigidbody == null && h.normal.y > 0.85f;
            }
            return false;
        }

        // ------------------------------------------------------------ görünüm
        void Uyar(string metin)
        {
            uyari = metin;
            uyariBitis = Time.time + 2.5f;
        }

        Rect Kutu(float en)
        {
            var w = Sutun * KartEn + (Sutun - 1) * Ara + Kenar * 2f;
            var h = Ust + Satir(secenekler.Length) * (KartBoy + Ara) - Ara + 44f;
            return new Rect((en - w) * 0.5f, (720f - h) * 0.5f, w, h);
        }

        Rect Kart(int i, float en)
        {
            var k = Kutu(en);
            return new Rect(k.x + Kenar + i % Sutun * (KartEn + Ara), k.y + Ust + i / Sutun * (KartBoy + Ara), KartEn, KartBoy);
        }

        void OnGUI()
        {
            if (Event.current.type != EventType.Repaint || !acik && Time.time > uyariBitis) return;
            Arayuz.Kur();
            GUI.depth = -50;
            var olcek = Screen.height / 720f;
            var en = Screen.width / olcek;
            GUI.matrix = Matrix4x4.Scale(new Vector3(olcek, olcek, 1f));
            kartYazisi ??= new GUIStyle(GUI.skin.label) { fontSize = 15, fontStyle = FontStyle.Bold, alignment = TextAnchor.MiddleCenter, wordWrap = false };
            uyariYazisi ??= new GUIStyle(GUI.skin.label) { fontSize = 16, alignment = TextAnchor.MiddleCenter, wordWrap = false };
            if (!acik)
            {
                var r = new Rect(en * 0.5f - 180f, 600f, 360f, 32f);
                Arayuz.Doldur(r, Arayuz.Zemin, 8f);
                GUI.Label(r, uyari, uyariYazisi);
                return;
            }

            Arayuz.Doldur(new Rect(0f, 0f, en, 720f), new Color(0.02f, 0.03f, 0.05f, 0.5f));
            var k = Kutu(en);
            Arayuz.Doldur(k, Arayuz.Zemin, 14f);
            Arayuz.Golgeli(new Rect(k.x + Kenar, k.y + 16f, 400f, 38f), "Garaj", Arayuz.AltBaslik, Color.white);
            Arayuz.Doldur(new Rect(k.x + Kenar, k.y + 56f, 52f, 4f), Arayuz.Vurgu, 2f);
            for (var i = 0; i < secenekler.Length; i++)
            {
                var r = Kart(i, en);
                if (i == secili) Arayuz.Doldur(new Rect(r.x - 3f, r.y - 3f, r.width + 6f, r.height + 6f), Arayuz.Vurgu, 11f);
                Arayuz.Doldur(r, new Color(0.13f, 0.15f, 0.2f), 9f);
                if (secenekler[i].resim != null)
                    GUI.DrawTexture(new Rect(r.x, r.y, r.width, r.width * 9f / 16f), secenekler[i].resim, ScaleMode.StretchToFill, false, 0f, Color.white, Vector4.zero, new Vector4(9f, 9f, 0f, 0f));
                GUI.Label(new Rect(r.x, r.yMax - 33f, r.width, 30f), secenekler[i].ad, kartYazisi);
            }
            GUI.Label(new Rect(k.x + Kenar, k.yMax - 36f, k.width - Kenar * 2f, 24f), "Tıkla ya da oklarla seçip Enter'a bas  ·  F1 / Esc kapatır", Arayuz.Kucuk);
        }
    }
}
