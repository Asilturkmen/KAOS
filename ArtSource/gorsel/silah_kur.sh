#!/bin/sh
# Silah modellerini, tutuşları kurar, oyunu açar: sh ArtSource/gorsel/silah_kur.sh
U="sh ArtSource/gorsel/u.sh"
timeout 20 $U editor.playmode stop >/dev/null 2>&1; sleep 2; timeout 60 $U asset refresh >/dev/null 2>&1; timeout 30 $U script recompile >/dev/null 2>&1; sleep 16; timeout 20 $U script recompile_status 2>&1 | grep -E "failed: true|error CS"
timeout 280 $U script run --file ArtSource/gorsel/SilahModelCalistir.cs --entry SilahModelCalistir.Yap --timeout 270 2>&1 | grep -E "result|üçgen|yok|rapor|rror"
timeout 90 sh ArtSource/gorsel/dongu.sh - "" kurma 2>&1 | tail -2
timeout 15 $U console get --level error --tail 4 2>&1 | grep -E "entries|counts" | cut -c1-500
