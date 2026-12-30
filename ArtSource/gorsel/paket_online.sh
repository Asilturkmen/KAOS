#!/bin/sh
# İki paket kopyasını aynı odaya sokar (sessiz, mikrofonsuz), araç yanma/patlama eşitlemesini karşılaştırır. Kişisel kayıt sonunda aynen geri yüklenir.
A='HKCU\Software\DefaultCompany\KAOS'; Y="$(cygpath -w "$PWD/Logs/kaos-kayit-deneme.reg")"; D="$(cygpath -m "$PWD")/Logs/Kareler/online"
reg export "$A" "$Y" //y >/dev/null 2>&1 || { echo "kayit yedeklenemedi, deneme yapilmadi"; exit 1; }
mkdir -p "$D/kur" "$D/gir"; rm -f "$D/oda.txt" "$D/oda.txt.arac" "$D"/*/rapor.txt "$D"/*/*.png
for r in kur gir; do timeout ${SURE:-100} ./Builds/Test/KAOS.exe -screen-fullscreen 0 -screen-width 1280 -screen-height 720 -kaosDene "$D/$r" -kaosOnline $r -kaosOda "$D/oda.txt" -logFile "$D/$r/player.log" >/dev/null 2>&1 & done; wait
reg delete "$A" //f >/dev/null 2>&1; reg import "$Y" >/dev/null 2>&1 && echo "kayit geri yuklendi"
rm -f "$D/oda.txt" "$D/oda.txt.arac"; cat "$D/kur/rapor.txt" "$D/gir/rapor.txt" 2>/dev/null | sort | cut -c1-220
