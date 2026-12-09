# GameVault v1.0 Preview

## Dateien
- `index.html`: GameVault Web-App
- `manifest.webmanifest` und PNG-Icons: Home-Bildschirm-Metadaten
- `gamevault_deck_server.py`: optionaler Steam-Deck-LAN-Server

## iPhone
1. Stelle die Dateien auf einem Webserver bereit, den dein iPhone erreichen kann.
2. Öffne `index.html` in Safari.
3. Tippe auf Teilen → Zum Home-Bildschirm.
4. Exportiere regelmäßig deine Bibliothek über die Export-Funktion.

## Steam Deck
Der Begleitserver scannt `~/Emulation/roms` lesend auf unterstützte Switch-Dateien. Starte ihn mit:
`python3 gamevault_deck_server.py`
Standard-Port: 8765. Standard-PIN: 2468. Ändere die PIN vor dem Einsatz mit `GAMEVAULT_PIN=deinePIN python3 gamevault_deck_server.py`.

## Wichtige Einschränkungen
Dies ist eine Preview, keine geprüfte App-Store-Veröffentlichung. WLAN-Import und RAWG-Cover-Suche müssen auf den tatsächlichen Geräten getestet werden. Die App speichert die Bibliothek im lokalen Browser-Speicher; sie wird nicht automatisch zwischen Browsern oder Geräten synchronisiert. Die Deck-Verbindung verwendet lokales HTTP und ist nur für ein vertrauenswürdiges Heimnetz gedacht. Der PIN ist ein einfacher Zugriffsschutz, keine Verschlüsselung.
