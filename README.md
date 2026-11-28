<a href="https://www.buymeacoffee.com/Jabbada" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" style="height: 60px !important;width: 217px !important;" ></a>

# FlashForge Creator 5 für Home Assistant

Die Integration liest den Druckstatus eines FlashForge Creator 5 oder Creator 5 Pro über die lokale HTTP-Schnittstelle. Sie fragt alle Sensoren gemeinsam alle 15 Sekunden ab.

- Druckstatus, Dateiname, Druckfortschritt und verbleibende Druckzeit
- Isttemperatur des Druckbetts und der vier Druckköpfe
- Bauraumtemperatur beim Creator 5 Pro

Version 0.1.0 ist für die Überwachung ausgelegt. Der Fortschritt entspricht der vom Drucker gemeldeten Position in der Druckdatei. Die Restzeit hängt von Firmware und Auftragsdaten ab.

## Einrichtung

Am Drucker unter **Einstellungen → Netzwerk** den LAN-Modus aktivieren. Home Assistant muss den Drucker über TCP-Port 8898 erreichen können.

1. Ab Home Assistant 2026.11 unter **Einstellungen → Marketplace → Über einen GitHub-Link hinzufügen** die URL dieses Repositorys eingeben. Bei einer separaten HACS-Installation unter **⋮ → Benutzerdefinierte Repositorys** den Typ **Integration** wählen.
2. **FlashForge Creator 5** installieren und Home Assistant neu starten.
3. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **FlashForge Creator 5** suchen.
4. Die IP-Adresse, die Seriennummer einschließlich des angezeigten Präfixes und den Check Code eingeben.

Bei manueller Installation den Ordner `custom_components/flashforge_creator5` nach `custom_components/` im Home-Assistant-Konfigurationsordner kopieren. Danach Home Assistant neu starten und die Integration über die Oberfläche hinzufügen. Eine früher eingerichtete REST-Abfrage kann anschließend entfernt werden, damit keine doppelten Sensoren und Anfragen entstehen.

Bei neuer IP-Adresse oder geändertem Check Code in der Integrationskachel **⋮ → Neu konfigurieren** wählen. Die Seriennummer bleibt die Gerätekennung.

## GitHub und Veröffentlichung

Das Projekt liegt im öffentlichen Repository [Jabbada-x/ha-flashforge-creator5](https://github.com/Jabbada-x/ha-flashforge-creator5).

1. Die GitHub-Validierungen ausführen und die Installation über den Repository-Link auf einem Creator 5 prüfen. Für den Marketplace ein vollständiges GitHub-Release mit einem zur Manifestversion passenden Tag erstellen, etwa `v0.1.0`.
2. Für die öffentliche Aufnahme die Integration bei Home Assistant Brands einreichen, die vorläufige Brands-Ausnahme aus dem Validierungsworkflow entfernen und das Repository zur Aufnahme vorschlagen. Der eingebaute Marketplace nutzt denselben Katalog wie HACS.

[HACS-Anforderungen](https://www.hacs.dev/docs/publish/integration/) · [Aufnahme in den HACS-Katalog](https://www.hacs.dev/docs/publish/include/) · [Marketplace-Veröffentlichung](https://contributors.home-assistant.io/marketplace/guides/catalog/)

Die LAN-Schnittstelle basiert auf der öffentlich dokumentierten [Creator-5-API](https://github.com/Parallel-7/flashforge-api-docs/wiki/Creator-5-Series).
