#!/bin/sh
# Paketi sessiz dener: paket_dene.sh <çıktı klasörü> [ek Unity parametreleri]. Kişisel kaydı (PlayerPrefs) önce yedekler, sonra aynen geri yükler.
A='HKCU\Software\DefaultCompany\KAOS'; Y="$(cygpath -w "$PWD/Logs/kaos-kayit-deneme.reg")"; D="$(cygpath -m "$PWD")/Logs/Kareler/$1"; shift
reg export "$A" "$Y" //y >/dev/null 2>&1 || { echo "kayit yedeklenemedi, deneme yapilmadi"; exit 1; }
mkdir -p "$D"; rm -f "$D/rapor.txt"; timeout ${SURE:-95} ./Builds/Test/KAOS.exe -screen-fullscreen 0 -screen-width 1920 -screen-height 1080 "$@" -kaosDene "$D" -logFile "$D/player.log" >/dev/null 2>&1; echo "cikis $?"
reg delete "$A" //f >/dev/null 2>&1; reg import "$Y" >/dev/null 2>&1 && echo "kayit geri yuklendi"
cat "$D/rapor.txt" 2>/dev/null | cut -c1-300 | head -40
