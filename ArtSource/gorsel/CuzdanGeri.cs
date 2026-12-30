using UnityEngine;
// Deneme sonrası editördeki kayıtlı parayı ve günlük rekoru eski hâline alır.
public static class CuzdanGeri { public static string Yap(int para) { PlayerPrefs.SetInt("kaos.kumarhane.para", para); PlayerPrefs.SetString("kaos.kumarhane.rekor", $"{System.DateTime.Now:yyyyMMdd}|0|"); PlayerPrefs.Save(); return "para " + PlayerPrefs.GetInt("kaos.kumarhane.para") + ", rekor " + PlayerPrefs.GetString("kaos.kumarhane.rekor"); } }
