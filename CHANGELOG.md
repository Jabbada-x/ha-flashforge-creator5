# Changelog

## 0.1.4b1

- Gesamtdruckzeit in Minuten und gesamter Filamentverbrauch in Metern als Sensoren mit Langzeitstatistiken.
- Vergangene Druckzeit des aktuellen Auftrags als eigener Sensor in Sekunden.

## 0.1.3

- Live-Kamera über den lokalen MJPEG-Stream des Druckers.
- Schalter für das Bauraumlicht mit Rückmeldung vom Drucker.
- Solltemperatur-Sensoren für T1 bis T4 und das Druckbett.

## 0.1.2

- T1 bis T4 lassen sich am Druckergerät einzeln vorheizen und ausschalten. Der Drucker muss dafür frei sein.
- Die gemeinsame Vorheiztemperatur lässt sich zwischen 150 und 300 °C einstellen. Standard sind 200 °C. Home Assistant speichert den Wert und sendet ihn erst beim Drücken einer Vorheiz-Schaltfläche.
- Die README beschreibt, wie man bei Bedarf eine eigene Home-Assistant-Automation zum zeitgesteuerten Ausschalten einrichtet.
