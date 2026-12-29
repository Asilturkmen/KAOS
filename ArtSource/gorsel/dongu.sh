#!/bin/sh
# Değişikliği derle, görünümü kur, oyunu aç, kareleri çek: sh ArtSource/gorsel/dongu.sh <klasör> [süzgeç] [kurma]
U="sh ArtSource/gorsel/u.sh"; ses() { timeout 30 $U script run --file ArtSource/gorsel/Sessiz.cs --entry Sessiz.Yap >/dev/null 2>&1; }
oynuyor() { timeout 15 $U editor status 2>/dev/null | grep -q "playMode: playing"; }
hazir() { timeout 15 $U editor status 2>/dev/null | grep -q "status: ready"; }
if oynuyor; then timeout 30 $U editor.playmode stop >/dev/null 2>&1; i=0; while oynuyor && [ $i -lt 20 ]; do sleep 1; i=$((i+1)); done; fi
timeout 60 $U asset refresh >/dev/null 2>&1 || true
timeout 60 $U script recompile >/dev/null 2>&1; i=0; while [ $i -lt 60 ]; do s=$(timeout 15 $U script recompile_status 2>/dev/null); echo "$s" | grep -qE "completed|up_to_date" && break; sleep 1; i=$((i+1)); done
echo "$s" | grep -iE "failed: true|error CS|errors:" | head -20
i=0; until hazir || [ $i -gt 40 ]; do sleep 1; i=$((i+1)); done
[ "$3" = "kurma" ] || { [ -z "$VITRIN" ] || timeout 60 $U script eval "Kaos.Gorunum.EditorTools.GorunumKur.Vitrinler()" 2>&1 | head -3; timeout 60 $U script eval "Kaos.Gorunum.EditorTools.GorunumKur.Kur()" 2>&1 | head -3; }
ses; timeout 40 $U script run --file ArtSource/gorsel/Oyun.cs --entry Oyun.Ac 2>&1 | grep -E "result|rror"; timeout 40 $U editor.playmode start >/dev/null 2>&1; i=0; until oynuyor || [ $i -gt 40 ]; do sleep 1; i=$((i+1)); done; ses; sleep 5
[ "$1" = "-" ] || timeout 90 $U script run --file ArtSource/gorsel/Kare.cs --entry Kare.Cek --args "[\"Logs/Kareler/$1\",\"$2\"]" --timeout 85 2>&1 | head -30
