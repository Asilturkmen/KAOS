using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Kaos.Araclar.Editor
{
    /// <summary>
    /// Motor katmanlarını (Audio/Katman_*.asset) katmanlar.txt'den kurar ve araç prefab'larına bağlar. Prefab'ları baştan
    /// kurmaz, yalnızca sesini değiştirir (KAOS > Araç Seslerini Kur). Sesleri ArtSource/arac/motor_kayit.py üretir.
    /// </summary>
    public static class SesKur
    {
        const string A = "Assets/KAOS/Features/Araclar/Audio/", F = "Assets/KAOS/Features/F1/Audio/";

        // aracın tek klibi (motorSesi): katman takımı, klasör, rölanti, azami devir, egzoz patlaması
        static readonly Dictionary<string, (string takim, string klasor, float rolanti, float azami, float siddet, bool patlak)> Takimlar = new()
        {
            ["Motor"] = ("Motor", A, 850f, 6200f, 1f, false),
            ["MotorSpor"] = ("Spor", A, 850f, 6500f, 1.1f, true),
            ["Dizel"] = ("Dizel", A, 600f, 2300f, 1.05f, false),
            ["MotorF1"] = ("F1", F, 4300f, 18000f, 1.15f, true),
        };

        [MenuItem("KAOS/Araç Seslerini Kur")]
        public static void Menu() => Debug.Log(SesleriKur());

        public static string SesleriKur()
        {
            AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);
            IceAktar();
            foreach (var klip in Takimlar.Keys) Kur(klip);
            var araclar = AssetDatabase.FindAssets("t:Prefab", new[] { "Assets/KAOS/Features" }).Select(AssetDatabase.GUIDToAssetPath)
                .Select(AssetDatabase.LoadAssetAtPath<GameObject>).Where(g => g != null && g.GetComponent<Arac>() != null)
                .OrderBy(g => PrefabUtility.GetPrefabAssetType(g) == PrefabAssetType.Variant).ToList();   // önce asıllar: çeşitleme sesi ondan alır
            var satirlar = new List<string>();
            foreach (var g in araclar)
            {
                var a = g.GetComponent<Arac>();
                var takim = a.MotorSesi != null ? Takim(a.MotorSesi.name) : null;
                satirlar.Add(g.name + ": " + (takim != null ? takim.name : "tek klip"));
                if (a.MotorKatmanlari == takim) continue;
                var so = new SerializedObject(a);
                so.FindProperty("motorKatmanlari").objectReferenceValue = takim;
                so.ApplyModifiedPropertiesWithoutUndo();
                PrefabUtility.SavePrefabAsset(g);
            }
            AssetDatabase.SaveAssets();
            return "Araç sesleri kuruldu. " + string.Join(", ", satirlar);
        }

        /// <summary>Aracın tek klibine karşılık gelen katman takımı. Yoksa (elektrikli) null.</summary>
        public static MotorKatmanlari Takim(string klip)
        {
            if (!Takimlar.TryGetValue(klip, out var t)) return null;
            var takim = AssetDatabase.LoadAssetAtPath<MotorKatmanlari>(Yol(t.klasor, t.takim));
            return takim != null ? takim : Kur(klip);
        }

        static string Yol(string klasor, string takim) => klasor + "Katman_" + takim + ".asset";

        static MotorKatmanlari Kur(string klip)
        {
            var t = Takimlar[klip];
            var m = AssetDatabase.LoadAssetAtPath<MotorKatmanlari>(Yol(t.klasor, t.takim));
            var yeni = m == null;
            if (yeni) m = ScriptableObject.CreateInstance<MotorKatmanlari>();
            // satır: takım katman dosya devir devirdeki_ateşleme
            var satirlar = File.ReadAllLines(A + "katmanlar.txt").Select(s => s.Split(' ')).Where(s => s.Length >= 4 && s[0] == t.takim).ToList();
            MotorKatmanlari.Katman[] Al(char harf) => satirlar.Where(s => s[1][0] == harf).Select(s => new MotorKatmanlari.Katman { klip = Ses(t.klasor + s[2] + ".wav"), devir = float.Parse(s[3], CultureInfo.InvariantCulture) }).OrderBy(k => k.devir).ToArray();
            m.rolanti = Al('R').Single();
            m.gazli = Al('G');
            m.bosta = Al('B');
            m.rolantiDevri = t.rolanti;
            m.azamiDevir = t.azami;
            m.siddet = t.siddet;
            m.patlaklar = t.patlak ? Enumerable.Range(1, 5).Select(i => Ses(A + "Patlak" + i + ".wav")).ToArray() : new AudioClip[0];
            if (yeni) AssetDatabase.CreateAsset(m, Yol(t.klasor, t.takim));
            EditorUtility.SetDirty(m);
            return m;
        }

        static AudioClip Ses(string yol)
        {
            var s = AssetDatabase.LoadAssetAtPath<AudioClip>(yol);
            if (s == null) throw new FileNotFoundException(yol + " yok, ArtSource/arac/motor_kayit.py çalıştırılmalı");
            return s;
        }

        /// <summary>Döngüler ADPCM ile sıkışır ve araca binince takılmasın diye önden açılır.</summary>
        static void IceAktar()
        {
            foreach (var y in new[] { A, F }.SelectMany(k => Directory.GetFiles(k, "*.wav")).Select(p => p.Replace('\\', '/')))
            {
                var i = (AudioImporter)AssetImporter.GetAtPath(y);
                var s = i.defaultSampleSettings;
                if (s.loadType == AudioClipLoadType.DecompressOnLoad && s.compressionFormat == AudioCompressionFormat.ADPCM && s.preloadAudioData) continue;
                s.loadType = AudioClipLoadType.DecompressOnLoad;
                s.compressionFormat = AudioCompressionFormat.ADPCM;
                s.preloadAudioData = true;
                i.defaultSampleSettings = s;
                i.SaveAndReimport();
            }
        }
    }
}
