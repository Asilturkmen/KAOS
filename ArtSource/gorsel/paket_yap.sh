#!/bin/sh
# Geliştirme paketi alır ve derlemenin değiştirdiği ayar dosyalarını geri koyar.
U="sh ArtSource/gorsel/u.sh"; timeout 20 $U editor.playmode stop >/dev/null 2>&1; sleep 2; timeout 60 $U asset refresh >/dev/null 2>&1; timeout 30 $U script recompile >/dev/null 2>&1; sleep 14
git status --short -- Assets/Settings ProjectSettings > Logs/paket-once.txt
timeout 1500 $U script run --file ArtSource/gorsel/Paket.cs --entry Paket.Yap --args '["Builds/Test/KAOS.exe"]' --timeout 1490 2>&1 | grep -E "result|rror" | head -8
git status --short -- Assets/Settings ProjectSettings > Logs/paket-sonra.txt; diff Logs/paket-once.txt Logs/paket-sonra.txt | grep "^>" | sed 's/^> ...//' | tee Logs/paket-degisen.txt
