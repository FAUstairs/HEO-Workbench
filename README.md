# HEO-Workbench

HEO-Workbench verarbeitet Daten der FAU-APIs und erzeugt daraus lokale
JSON-Daten für die weitere Verwendung im Projekt.

## Voraussetzungen

- Python 3
- `requests`
- gültige API-Schlüssel für die FAU APIs

Falls noch nicht vorhanden, kann `requests` installiert werden:

```bash
python3 -m pip install requests
```

## API-Schlüssel konfigurieren

Lege im Projektstamm eine Datei `.env.local` an:

```env
API_KEY_EDU=dein-edu-api-key
API_KEY_FAUDIR=dein-faudir-api-key
```

Die Datei wird beim Start von
[`backend/utils/fauapiReader.py`](backend/utils/fauapiReader.py) automatisch
geladen.

## FAU-Daten abrufen

Vom Projektstamm aus:

```bash
python3 backend/utils/fauapiReader.py
```

Die Ergebnisse werden unter `backend/data/` beziehungsweise im aktuellen
Arbeitsverzeichnis in den API-spezifischen `data/`-Ordnern abgelegt. Das Skript
ruft Daten aus folgenden Bereichen ab:

- `edu`
- `opendir`

## Backend starten

Die Backend-Anwendung kann je nach Einstiegspunkt beispielsweise so gestartet
werden:

```bash
python3 backend/main.py
```

Prüfe bei Änderungen am Backend den jeweiligen Einstiegspunkt und die
verwendeten Python-Abhängigkeiten.

## Verzeichnisstruktur

```text
backend/    Python-Backend und Datenverarbeitung
frontend/   Web-Frontend
data/       lokale Daten und Exporte
.env.local  lokale, nicht versionierte Zugangsdaten
```
