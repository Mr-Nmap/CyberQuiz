# CyberQuiz Changelog

## v4.4.4 (2026-02-11)

### Bugfixes
- 🐛 **Sprung zu Frage repariert**: Fragensprung suchte in der falschen Liste (alle Fragen statt aktuelle Quiz-Fragen) — Sprung blieb auf Frage 1
- 🐛 **UTF-8 BOM Fehler behoben**: JSON-Import schlug fehl bei Dateien mit Byte Order Mark — jetzt wird `utf-8-sig` Encoding verwendet
- 🐛 **Settings-Persistenz in EXE**: Einstellungen (Theme, Schriftgröße) werden jetzt beim Schließen gespeichert und korrekt aus `data/config.json` geladen
- 🐛 **Config-Migration**: Alte `config.json` neben der EXE wird automatisch nach `data/config.json` migriert

### Neue Features
- ✨ **Examen-Modus**: Neuer Tab "📝 EXAMEN" — Fragen in Pakete aufteilen und als Prüfung absolvieren
- ✨ **Exam Options Dialog**: Konfigurierbare Prüfungen mit Slider für Fragenanzahl, Pass Score (0-1000), Prüfungszeit (max 120 Min)
- ✨ **Exam-Pakete**: Automatische Aufteilung aller Fragen in mehrere Exams mit zufälliger Zuordnung
- ✨ **Exam-Countdown-Timer**: Countdown mit Farbwechsel (Cyan → Orange → Rot) und automatischer Beendigung bei Zeitablauf
- ✨ **Exam-Ergebnis**: Bestanden/Nicht bestanden Dialog mit Score, Genauigkeit und Details
- ✨ **Exam-Historie im Analytics-Tab**: Übersicht aller Exam-Ergebnisse (Bestanden/Durchgefallen/Quote) mit farbcodierter Liste
- ✨ **Allow Viewing Answers**: Toggle im Exam-Dialog — bei Deaktivierung werden keine korrekten Antworten angezeigt
- ✨ **Fragen laden (aus Datei)**: Dateiauswahl-Dialog zum Laden einer neuen JSON-Datei — überschreibt bestehende `questions.json`
- ✨ **Alle Fragen löschen**: Neuer Button im MANAGE-Tab zum Entfernen aller Fragen aus der Datenbank

### Verbesserungen
- ⚡ **Löschen ohne Bestätigung**: Einzelfragen werden jetzt direkt gelöscht ohne Bestätigungsdialog
- ⚡ **Gesamtstatistik erweitert**: Kumulative Daten aus question_stats (Richtig/Falsch/Summe/Einzigartige Fragen/Unbeantwortet/Genauigkeit)
- ⚡ **Exam beenden Button**: Manuelles Beenden eines laufenden Exams jederzeit möglich

---

## v4.4.0 (2025-02-09)

### Bugfixes
- 🐛 **Merksatz-Speicherung repariert**: `merksatz`/`Merksatz` Key-Inkonsistenz behoben - Merksätze gingen nach dem Speichern verloren
- 🐛 **Flashcard-Ergebnisse Crash behoben**: `progress['total']` → `progress['total_cards']` - KeyError beim Abschluss aller Flashcards
- 🐛 **Statistik-Filter repariert**: `_on_statistics_filter_applied` setzte `current_mode` vor `switch_mode`, wodurch der Filter nicht funktionierte
- 🐛 **question_type Speicherung korrigiert**: `_save_questions()` speicherte `question_type` statt `type` - Inkonsistenz mit `Question.from_dict()` behoben
- 🐛 **Doppelte Methode entfernt**: `_on_create_clicked` war in `question_manager_view.py` doppelt definiert

### Neue Features
- ✨ **Changelog-Dialog**: Neuer Menüpunkt unter Hilfe → "Changelog / Updates" zeigt alle Änderungen und Bugfixes
- ✨ **Explanation-Bearbeitung im Quiz**: Fragen können direkt im Training-Modus über den Edit-Button bearbeitet werden (inkl. Erklärung)

### Verbesserungen
- ⚡ **Scrollbare Dialoge**: Settings-Dialog hat jetzt eine Scrollbar - Inhalt wird nicht mehr abgeschnitten wenn das Fenster zu klein ist
- ⚡ **Mindestgröße für Dialoge**: Alle Edit-Dialoge haben jetzt eine Mindestgröße, damit wichtige Buttons nicht verschwinden
- ⚡ **Dunkle Titelleiste**: Settings-Dialog hat jetzt auch die dunkle Windows-Titelleiste
- ⚡ **Versionsnummer**: Automatisches Laden aus VERSION.txt im Fenstertitel

---

## v4.3.0

### Features
- ✨ **Edit-Button im Quiz-Modus**: Fragen können direkt während des Trainings bearbeitet werden
- ✨ **Explanation-Feld im Edit-Dialog**: Erklärungen können im QuestionEditDialog bearbeitet werden
- ✨ **Highlight-System**: Textmarkierungen in Fragen mit Kontext-Hash für zuverlässiges Wiederfinden
- ✨ **Keybinding-Einstellungen**: Tastenbelegung kann angepasst werden
- ✨ **Single-Choice-Modus**: Bei Fragen mit nur einer richtigen Antwort wird nur eine Option wählbar

### Verbesserungen
- ⚡ **Live-Vorschau bei Theme-Änderung**: Farbschema und Schriftgröße werden sofort angewendet
- ⚡ **5 Farbschemata**: Cyber (Grün), Blau, Lila, Rot, Hell
- ⚡ **Dunkle Titelleiste**: Windows 10/11 Dark Mode für alle Fenster

---

## v4.0.0

### Features
- ✨ **MVC-Architektur**: Komplette Neustrukturierung mit Model-View-Controller Pattern
- ✨ **Event-Bus System**: Lose Kopplung zwischen Komponenten über Publish-Subscribe Events
- ✨ **4 Modi**: Training, Flashcards, Manage, Analytics
- ✨ **Statistik-System**: Umfangreiche Session-Tracking und Modul-Performance-Analyse
- ✨ **PDF-Import**: Fragen aus PDF-Dateien importieren
- ✨ **JSON-Import**: Fragen aus JSON-Dateien importieren mit Ausschluss-Option
- ✨ **Glossar**: Begriffe können über MD-Dateien oder Manuelle Einträge ergänzt werden
- ✨ **Timer-Funktion**: Lernzeit-Timer mit Bericht

---

## v3.2.0

### Features
- ✨ **Basis-Quiz-Funktionalität**: Fragen beantworten, Navigation, Score-Tracking
- ✨ **Flashcard-Modus**: Lernkarten mit Bekannt/Unbekannt-Markierung
- ✨ **Fragen-Verwaltung**: Erstellen, Bearbeiten, Löschen von Fragen
- ✨ **Screenshot-Support**: Fragen mit Bildern unterstützen
