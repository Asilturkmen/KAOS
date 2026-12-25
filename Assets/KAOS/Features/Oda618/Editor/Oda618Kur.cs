using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Kaos.Oda618
{
    /// <summary>Prefabı kurar. Ses: ArtSource/oda618, model: Features/Insanlar.</summary>
    public static class Oda618Kur
    {
        const string K = "Assets/KAOS/Features/Oda618/";

        [MenuItem("KAOS/Oda 618 kur")]
        public static string Kur()
        {
            var kok = new GameObject("Oda618");
            var kadin = new GameObject("Kadin");
            kadin.transform.SetParent(kok.transform, false);
            // Model Features/Insanlar'dan gelir; burada kendi oynatıcısı olduğu için KaosCharacter'ı çıkarılır
            var model = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/KAOS/Features/Insanlar/Prefabs/Female_Adult_11.prefab"), kadin.transform);
            model.name = "Model";
            Object.DestroyImmediate(model.GetComponent<KaosCharacter>());
            var an = model.GetComponent<Animator>();
            an.applyRootMotion = false;
            an.cullingMode = AnimatorCullingMode.CullUpdateTransforms;
            var govde = kadin.AddComponent<CapsuleCollider>();
            govde.center = new Vector3(0f, 0.85f, 0f);
            govde.radius = 0.22f;
            govde.height = 1.7f;
            var agiz = new GameObject("Ses");
            agiz.transform.SetParent(kadin.transform, false);
            agiz.transform.localPosition = new Vector3(0f, 1.55f, 0.1f);
            var ses = agiz.AddComponent<AudioSource>();
            ses.clip = AssetDatabase.LoadAssetAtPath<AudioClip>(K + "Audio/Mertim.wav");
            ses.playOnAwake = false;
            ses.spatialBlend = 0.7f;
            ses.minDistance = 3f;
            ses.maxDistance = 14f;
            ses.rolloffMode = AudioRolloffMode.Linear;

            var so = new SerializedObject(kok.AddComponent<Oda618>());
            so.FindProperty("kadin").objectReferenceValue = kadin;
            so.FindProperty("bekleme").objectReferenceValue = Klip("Idle_Loop");
            so.FindProperty("konusma").objectReferenceValue = Klip("Idle_Talking_Loop");
            so.FindProperty("ses").objectReferenceValue = ses;
            so.ApplyModifiedPropertiesWithoutUndo();
            var sonuc = $"avatar {(an.avatar && an.avatar.isValid && an.avatar.isHuman)}, kemik {model.GetComponentsInChildren<SkinnedMeshRenderer>().Sum(r => r.bones.Length)}";
            PrefabUtility.SaveAsPrefabAsset(kok, K + "Resources/KaosFeatures/Oda618.prefab");
            Object.DestroyImmediate(kok);
            AssetDatabase.SaveAssets();
            return sonuc;
        }

        static AnimationClip Klip(string ad) => AssetDatabase.LoadAssetAtPath<AnimationClip>("Assets/KAOS/Core/Animations/" + ad + ".anim");
    }
}
