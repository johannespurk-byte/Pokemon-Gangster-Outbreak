#!/bin/bash
# Pokemon Gangster Outbreak: neuesten Stand von GitHub holen, Feuerrot-ROM bauen
# und mit der Doku auf den Windows-Desktop kopieren.  Aufruf in WSL:  ./update_und_bauen.sh
set -e
cd "$(dirname "$0")"

# Remote finden, der auf das Gangster-Outbreak-Repo zeigt (z. B. "myhack")
REMOTE=$(git remote -v | grep -i 'gangster-outbreak' | head -1 | cut -f1)
if [ -z "$REMOTE" ]; then
    echo "Kein Remote fuer Pokemon-Gangster-Outbreak gefunden."
    exit 1
fi

echo ">> Hole neuesten Stand von $REMOTE/master ..."
git pull --ff-only "$REMOTE" master

echo ">> Baue die ROM ..."
make firered -j"$(nproc)"

# Windows-Desktop finden (klappt auch, wenn der Desktop in OneDrive liegt)
WIN_DESKTOP=$(powershell.exe -NoProfile -Command '[Environment]::GetFolderPath("Desktop")' | tr -d '\r')
DESKTOP=$(wslpath "$WIN_DESKTOP")

cp pokefirered.gba "$DESKTOP/Pokemon Gangster Outbreak.gba"
echo ">> Fertig: $WIN_DESKTOP\\Pokemon Gangster Outbreak.gba"

# Patch-Datei (.bps) zum Weitergeben, wenn eine originale FeuerRot-ROM (USA 1.0) da ist:
# FIRERED_ROM=/pfad/zur/rom.gba setzen, oder die ROM als baserom_firered.gba in diesen Ordner legen,
# oder sie liegt auf dem Desktop (Name mit "FireRed" oder "Feuerrot")
ORIG="${FIRERED_ROM:-}"
[ -z "$ORIG" ] && [ -f baserom_firered.gba ] && ORIG=baserom_firered.gba
[ -z "$ORIG" ] && ORIG=$(find "$DESKTOP" -maxdepth 1 -type f \( -iname '*fire*red*.gba' -o -iname '*feuerrot*.gba' \) | head -1)
if [ -n "$ORIG" ]; then
    python3 tools/make_patch.py "$ORIG" pokefirered.gba "$DESKTOP/Pokemon Gangster Outbreak.bps"
else
    echo ">> Kein Patch: keine originale FeuerRot-ROM gefunden (siehe Kommentar im Skript)"
fi

# die Doku-Kopien (Aenderungen & Planung, Trainer) in einen eigenen Ordner auf dem Desktop
mkdir -p "$DESKTOP/Pokemon Gangster Outbreak Doku"
cp doku/*.md doku/*.pdf "$DESKTOP/Pokemon Gangster Outbreak Doku/"
echo ">> Doku: $WIN_DESKTOP\\Pokemon Gangster Outbreak Doku"
