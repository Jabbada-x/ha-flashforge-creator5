<a href="https://www.buymeacoffee.com/Jabbada" target="_blank"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" style="height: 60px !important;width: 217px !important;" ></a>

# FlashForge Creator 5 für Home Assistant

Die Integration liest den Druckstatus eines FlashForge Creator 5 oder Creator 5 Pro über die lokale HTTP-Schnittstelle. Sie fragt alle Sensoren gemeinsam alle 15 Sekunden ab.

- Druckstatus, Dateiname, Druckfortschritt sowie vergangene und verbleibende Druckzeit
- Gesamtdruckzeit und gesamter Filamentverbrauch in Metern mit Home-Assistant-Langzeitstatistiken
- Ist- und Solltemperatur des Druckbetts und der vier Druckköpfe
- Live-Kamera und Bauraumlicht als Schalter
- Bauraumtemperatur beim Creator 5 Pro
- Manuelles Vorheizen und Ausschalten der Heizungen T1 bis T4

Der Fortschritt entspricht der vom Drucker gemeldeten Position in der Druckdatei. Die Restzeit hängt von Firmware und Auftragsdaten ab.

## Einrichtung

Am Drucker unter **Einstellungen → Netzwerk** den LAN-Modus aktivieren. Home Assistant muss den Drucker über TCP-Port 8898 erreichen können.

1. Ab Home Assistant 2026.11 unter **Einstellungen → Marketplace → Über einen GitHub-Link hinzufügen** die URL dieses Repositorys eingeben. Bei einer separaten HACS-Installation unter **⋮ → Benutzerdefinierte Repositorys** den Typ **Integration** wählen.
2. **FlashForge Creator 5** installieren und Home Assistant neu starten.
3. Unter **Einstellungen → Geräte & Dienste → Integration hinzufügen** nach **FlashForge Creator 5** suchen.
4. Die IP-Adresse, die Seriennummer einschließlich des angezeigten Präfixes und den Check Code eingeben.

Bei manueller Installation den Ordner `custom_components/flashforge_creator5` nach `custom_components/` im Home-Assistant-Konfigurationsordner kopieren. Danach Home Assistant neu starten und die Integration über die Oberfläche hinzufügen. Eine früher eingerichtete REST-Abfrage kann anschließend entfernt werden, damit keine doppelten Sensoren und Anfragen entstehen.

Bei neuer IP-Adresse oder geändertem Check Code in der Integrationskachel **⋮ → Neu konfigurieren** wählen. Die Seriennummer bleibt die Gerätekennung.

Die LAN-Schnittstelle basiert auf der öffentlich dokumentierten [Creator-5-API](https://github.com/Parallel-7/flashforge-api-docs/wiki/Creator-5-Series).

## Druckstatistiken

Die **Gesamtdruckzeit** (Minuten) und der **gesamte Filamentverbrauch** (Meter über alle Druckköpfe) übernehmen die Gesamtzähler des Druckers. Die **vergangene Druckzeit** (Sekunden) bezieht sich auf den aktuellen Auftrag. Fehlende Messwerte werden als **Unbekannt** angezeigt.

## Live-Kamera, Bauraumlicht und Solltemperaturen

Öffne in Home Assistant das FlashForge-Gerät, um das Livebild zu sehen oder das Bauraumlicht zu schalten. Der Schalter zeigt den vom Drucker gemeldeten Zustand auch dann an, wenn du das Licht am Bedienfeld änderst. Für das Livebild muss Home Assistant den Drucker zusätzlich über TCP-Port 8080 erreichen können. Die fünf Solltemperatur-Sensoren zeigen die vom Drucker gemeldeten Werte für T1 bis T4 und das Druckbett, einschließlich Änderungen am Bedienfeld.

## Druckköpfe manuell vorheizen

Am Druckergerät in Home Assistant gibt es für T1 bis T4 je eine Schaltfläche zum Vorheizen und zum Ausschalten der Heizung. Über **Vorheiztemperatur** wählst du einen gemeinsamen Sollwert von 150 bis 300 °C. Standard sind 200 °C. Home Assistant speichert den Wert und überträgt ihn erst, wenn du eine Vorheiz-Schaltfläche drückst. Jeder Befehl betrifft nur den ausgewählten Druckkopf und setzt voraus, dass der Drucker frei ist.

Beim Vorheizen am Drucker bleiben und am Bedienfeld prüfen, ob der gewählte Druckkopf nach dem Ausschalten wieder einen Sollwert von 0 °C meldet. Bei einem Verbindungsabbruch die Heizung direkt am Drucker ausschalten.

### Optionaler Abschalttimer

Die Integration startet keinen Timer. Wer einen benötigt, kann in Home Assistant eine eigene Automation mit der Aktion `button.press` zum Vorheizen, einer Verzögerung und `button.press` für die Ausschalt-Schaltfläche desselben Druckkopfs einrichten. Bei einem Ausfall von Home Assistant oder der LAN-Verbindung kann der Ausschaltbefehl ausbleiben.

Die LAN-Schnittstelle der Original-Firmware bietet keinen Befehl zum automatischen Zurückziehen oder Entladen des Filaments.
