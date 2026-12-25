using System.Linq;
using UnityEditor;
using UnityEngine;

namespace Kaos.Oda618
{
    /// <summary>ArtSource/oda618 çıktılarından prefabı kurar.</summary>
    public static class Oda618Kur
    {
        const string K = "Assets/KAOS/Features/Oda618/";

        [MenuItem("KAOS/Oda 618 kur")]
        public static string Kur()
        {
            var yol = K + "Models/Kadin.fbx";
            var im = (ModelImporter)AssetImporter.GetAtPath(yol);
            im.animationType = ModelImporterAnimationType.Human;
            im.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
            im.importAnimation = false;
            im.materialImportMode = ModelImporterMaterialImportMode.None;
            im.optimizeGameObjects = false;
            im.SaveAndReimport();

            var doku = (TextureImporter)AssetImporter.GetAtPath(K + "Textures/KadinRenk.png");
            doku.filterMode = FilterMode.Point;
            doku.mipmapEnabled = false;
            doku.textureCompression = TextureImporterCompression.Uncompressed;
            doku.SaveAndReimport();
            var renk = AssetDatabase.LoadAssetAtPath<Texture2D>(K + "Textures/KadinRenk.png");

            var mat = AssetDatabase.LoadAssetAtPath<Material>(K + "Materials/Kadin.mat");
            if (!mat) AssetDatabase.CreateAsset(mat = new Material(Shader.Find("Universal Render Pipeline/Lit")), K + "Materials/Kadin.mat");
            mat.SetTexture("_BaseMap", renk);
            mat.SetFloat("_Smoothness", 0.2f);
            mat.EnableKeyword("_EMISSION");   // oda içi loş: yüz okunsun
            mat.SetTexture("_EmissionMap", renk);
            mat.SetColor("_EmissionColor", Color.white * 0.22f);
            mat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.None;
            EditorUtility.SetDirty(mat);

            var kok = new GameObject("Oda618");
            var kadin = new GameObject("Kadin");
            kadin.transform.SetParent(kok.transform, false);
            var model = Object.Instantiate(AssetDatabase.LoadAssetAtPath<GameObject>(yol), kadin.transform);
            model.name = "Model";
            foreach (var r in model.GetComponentsInChildren<SkinnedMeshRenderer>())
            {
                r.sharedMaterial = mat;
                r.quality = SkinQuality.Bone4;
            }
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
