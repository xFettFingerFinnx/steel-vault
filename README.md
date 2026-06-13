# Steel Vault

Steel Vault ist ein lokales Python/Tkinter-Militär-RNG-Sammelspiel.

## Start

Doppelklick auf:

```text
start_steel_vault.bat
```

Der Starter nutzt bevorzugt die gebaute EXE:

```text
dist/SteelVault/SteelVault.exe
```

Falls die EXE fehlt, fällt er auf die Python-Version zurück.

Alternativ in PowerShell:

```powershell
cd "C:\Users\finnr\Documents\Programms\Games\Steel Vault"
py -3 main.py
```

## Features

- Crate-Pulls mit echten Militärfahrzeugen
- Credits, XP und Levelsystem
- Fahrzeugsammlung mit Duplikatverkauf
- Freischaltbare Crates
- SQLite-Fahrzeugdatenbank in `data/vehicles.sqlite3`
- JSON-Spielstand in `saves/savegame.json`
- Vollständig selbstgezeichnete Canvas-UI mit Hauptmenü, Garage, Shop und Crate-Opening-Szene
- Automatisch generierte Pixelart-Fahrzeug-Sprites und Nationenflaggen in `assets/pixelart`
- Partikel, Glow-Effekte, Bildschirm-Shake, Reward-Animationen, WAV-Soundeffekte und Hintergrundmusik
- Integriertes Tutorial unter `HELP` bzw. `TUTORIAL`

## Bedienung

- `OPEN VAULT`: Crate-Szene öffnen.
- `GARAGE`: Sammlung ansehen, tippen zum Suchen, `Backspace` zum Löschen, `Escape` zum Leeren.
- `SHOP`: Supply Drop und Credit-Pakete nutzen.
- `SETTINGS`: Sprache, SFX, Musiklautstärke und Vollbild umschalten.
- `HELP`: Tutorial und Spielablauf anzeigen.

## Struktur

```text
Steel Vault/
  assets/
    pixelart/
    sounds/
  data/
  saves/
  steel_vault/
    config.py
    database.py
    game.py
    models.py
    pixelart.py
    savegame.py
    sound.py
    ui.py
  main.py
  Steel Vault.pyw
  start_steel_vault.bat
```
