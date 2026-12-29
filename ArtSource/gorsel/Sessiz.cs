public static class Sessiz { public static string Yap() { UnityEditor.EditorUtility.audioMasterMute = true; return "sessiz: " + UnityEditor.EditorUtility.audioMasterMute; } }
