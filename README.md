<a href="https://www.buymeacoffee.com/Jabbada" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" style="height: 60px !important;width: 217px !important;" ></a>

# FlashForge Creator 5 für Home Assistant

Die Integration liest den Druckstatus eines FlashForge Creator 5 oder Creator 5 Pro über die lokale HTTP-Schnittstelle. Sie fragt alle Sensoren gemeinsam alle 15 Sekunden ab.

- Druckstatus, Dateiname, Druckfortschritt und verbleibende Druckzeit
- Isttemperatur des Druckbetts und der vier Druckköpfe
- Bauraumtemperatur beim Creator 5 Pro

Die Integration ist für die Überwachung ausgelegt. Der Fortschritt entspricht der vom Drucker gemeldeten Position in der Druckdatei. Die Restzeit hängt von Firmware und Auftragsdaten ab.

## Einrichtung

Am Drucker unter **Einstellungen → Netzwerk** den LAN-Modus aktivieren. Home Assistant muss den Drucker über TCP-Port 8898 erreichen können.

1. Ab Home Assistant 2026.11 unter **Einstellungen → Marketplace → Über einen GitHub-Link hinzufügen** die URL dieses Repositorys eingeben. Bei einer separaten HACS-Installation unter **⋮ → Benutzerdefinierte Repositorys** den Typ **Integration** wählen.
2. **FlashForge Creator 5** installieren und Home Assistant neu starten.
3. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **FlashForge Creator 5** suchen.
4. Die IP-Adresse, die Seriennummer einschließlich des angezeigten Präfixes und den Check Code eingeben.

Bei manueller Installation den Ordner `custom_components/flashforge_creator5` nach `custom_components/` im Home-Assistant-Konfigurationsordner kopieren. Danach Home Assistant neu starten und die Integration über die Oberfläche hinzufügen. Eine früher eingerichtete REST-Abfrage kann anschließend entfernt werden, damit keine doppelten Sensoren und Anfragen entstehen.

Bei neuer IP-Adresse oder geändertem Check Code in der Integrationskachel **⋮ → Neu konfigurieren** wählen. Die Seriennummer bleibt die Gerätekennung.

Die LAN-Schnittstelle basiert auf der öffentlich dokumentierten [Creator-5-API](https://github.com/Parallel-7/flashforge-api-docs/wiki/Creator-5-Series).

## Entwicklungstest für Druckkopf T1

Kopiere den Ordner `custom_components/flashforge_creator5` aus diesem Branch in die Konfiguration einer separaten Home-Assistant-Testinstanz und starte sie neu. Die Schaltflächen erscheinen am Druckergerät.

1. Stelle sicher, dass der Drucker frei ist, T1 für 200 °C geeignet ist und du am Drucker bleibst. Starte während des Tests keinen Druck.
2. Drücke **T1 auf 200 °C vorheizen**. Prüfe am Druckerdisplay, ob T1 als Ziel 200 °C meldet und die anderen Sollwerte unverändert bleiben.
3. Drücke **T1-Heizung ausschalten** und prüfe am Druckerdisplay, ob der T1-Sollwert auf 0 °C zurückgeht.

Dieser Teststand hat keinen Timer. Wenn Home Assistant den Befehl nicht bestätigt, der Drucker nicht mehr bereit ist oder die Verbindung abbricht, prüfe T1 direkt am Druckerdisplay und schalte die Heizung dort aus.
