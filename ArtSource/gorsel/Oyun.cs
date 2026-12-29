using UnityEditor; using UnityEditor.SceneManagement;
public static class Oyun { public static string Ac() { if (EditorApplication.isPlaying) return "zaten"; EditorSceneManager.OpenScene("Assets/KAOS/Map/KaosMap.unity"); return "acildi"; } }
