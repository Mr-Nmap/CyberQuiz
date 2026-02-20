# SimpleQuiz V4 - Vollständige Rebuild-Dokumentation für KI-Agenten

**Version:** 4.1.6  
**Letztes Update:** 06.02.2026  
**Zweck:** Detaillierte Anleitung zum vollständigen Nachbau dieser Quiz-Anwendung

---

## 📋 INHALTSVERZEICHNIS

1. [Projekt-Übersicht](#projekt-übersicht)
2. [Kern-Features](#kern-features)
3. [Technische Architektur](#technische-architektur)
4. [Datenmodelle](#datenmodelle)
5. [UI/UX Design](#uiux-design)
6. [Feature-Details](#feature-details)
7. [Implementierungs-Reihenfolge](#implementierungs-reihenfolge)
8. [Kritische Implementierungs-Details](#kritische-implementierungs-details)

---

## 1. PROJEKT-ÜBERSICHT

### Was ist SimpleQuiz V4?

Eine **Desktop-Quiz-Anwendung** für Windows mit modernem Cyber-Theme, die Multiple-Choice-Fragen verwaltet, Lernfortschritt trackt und verschiedene Lernmodi bietet.

### Hauptzweck
- **Training:** Interaktives Quiz mit sofortigem Feedback
- **Lernkarten:** Flashcard-Modus zum Auswendiglernen
- **Statistiken:** Detaillierte Analyse des Lernfortschritts
- **Verwaltung:** Fragen importieren, bearbeiten, organisieren

### Zielgruppe
Lernende, die sich auf Prüfungen vorbereiten (z.B. IT-Zertifizierungen wie CompTIA Security+)

---

## 2. KERN-FEATURES

### 2.1 TRAINING-MODUS (Hauptfeature)

**Funktionalität:**
- Zeigt Multiple-Choice-Fragen mit 2-4 Antwortoptionen
- Unterstützt Single-Choice und Multiple-Choice
- Sofortiges Feedback nach Antwort-Prüfung
- Farbcodierung: Grün (richtig), Rot (falsch)
- Navigation: Vor/Zurück, Sprung zu Frage
- Favoriten-System zum Markieren wichtiger Fragen

**Zusätzliche Elemente pro Frage:**
- **Screenshots:** Bis zu 10 Bilder pro Frage (Thumbnails mit Klick-Vergrößerung)
- **Merksatz:** Gelber Info-Box mit Eselsbrücken
- **Explanation:** Detaillierte Erklärung (nur nach Antwort-Prüfung sichtbar, togglebar)
- **Text-Highlighting:** Markierungen im Fragetext (persistent gespeichert)

**Filter & Modi:**
- Alle Fragen
- ⭐ Favoriten
- ❌ Falsch beantwortet
- ⚠️ Schwachstellen (mehrfach falsch)
- ❓ Unbeantwortet
- 🎲 Zufällige Reihenfolge
- 🔀 Antworten mischen
- 🎲 + 🔀 Kombiniert

**Fortschritts-Anzeige:**
- Aktuelle Frage / Gesamt
- Score: Richtig / Falsch / Genauigkeit %
- Session-Timer (läuft während Training)
- Unbeantwortet-Zähler

### 2.2 LERNKARTEN-MODUS

**Funktionalität:**
- Zeigt nur Fragetext (Antworten verborgen)
- "Antwort zeigen" Button
- Selbsteinschätzung: "Gewusst" / "Nicht gewusst"
- Automatischer Fortschritt nach Bewertung
- Gleiche Filter wie Training-Modus

**Anzeige:**
- Fragetext
- Screenshots (falls vorhanden)
- Merksatz (falls vorhanden)
- Nach "Antwort zeigen": Alle Optionen + richtige Markierung

### 2.3 STATISTIKEN

**Session-Übersicht:**
- Tabelle aller Lern-Sessions
- Datum, Dauer, Fragen beantwortet, Genauigkeit
- Sortierbar nach Spalten
- Lösch-Funktion für einzelne Sessions

**Fragen-Statistiken:**
- Tabelle aller Fragen mit:
  - Frage-ID und Text (gekürzt)
  - Richtig / Falsch / Gesamt
  - Genauigkeit %
  - Letzter Versuch (Datum)
  - Schwachstelle-Markierung (⚠️)
- Filterbar und sortierbar
- Statistik-Reset pro Frage

**Gesamt-Statistiken:**
- Gesamtanzahl Fragen
- Beantwortete Fragen
- Durchschnittliche Genauigkeit
- Favoriten-Anzahl
- Schwachstellen-Anzahl

### 2.4 FRAGEN-VERWALTUNG

**Import:**
- PDF-Import mit automatischer Fragen-Extraktion
- Regex-basierte Parsing-Logik
- Unterstützt verschiedene Fragen-Formate

**Bearbeitung:**
- Rechtsklick auf Fragetext → "Frage bearbeiten"
- Dialog mit:
  - Fragetext (editierbar)
  - Antwortoptionen (editierbar)
  - Richtig/Falsch-Checkboxen
  - Screenshot-Upload (mehrere Dateien)
  - Screenshot aus Clipboard einfügen
  - Screenshot-Vorschau mit Lösch-Option
  - Merksatz (editierbar)
- **WICHTIG:** Explanation wird NICHT im Dialog angezeigt (nur im JSON)

**Verwaltung:**
- Liste aller Fragen
- Suche nach Text
- Löschen einzelner Fragen
- Bulk-Operationen

### 2.5 EINSTELLUNGEN

**Theme:**
- Cyber (Standard): Dunkel mit grünen Akzenten
- Light: Heller Modus
- Dark: Klassisch dunkel

**Session-Timer:**
- Automatischer Start bei Training
- Pausiert bei Tab-Wechsel
- Wird in Session-Statistik gespeichert

---

## 3. TECHNISCHE ARCHITEKTUR

### 3.1 ARCHITEKTUR-PATTERN

**MVC (Model-View-Controller):**
```
app_mvc.py (Main Application)
    ├── Models (src/models/)
    │   ├── question.py - Question, Option
    │   ├── quiz.py - Quiz, QuizState
    │   └── session.py - Session
    │
    ├── Views (src/views/)
    │   ├── quiz_view.py - Training UI
    │   ├── flashcard_view.py - Lernkarten UI
    │   ├── statistics_view.py - Statistik UI
    │   ├── question_manager_view.py - Verwaltung UI
    │   ├── question_editor.py - Fragen-Editor Dialog
    │   └── question_edit_dialog.py - Schnell-Edit Dialog
    │
    └── Controllers (src/controllers/)
        ├── quiz_controller.py - Quiz-Logik
        ├── flashcard_controller.py - Lernkarten-Logik
        ├── statistics_controller.py - Statistik-Logik
        └── highlight_controller.py - Text-Highlighting
```

### 3.2 EVENT-SY*/*STEM

**Event Bus Pattern:**
```python
# src/events/event_bus.py
class EventBus:
    def subscribe(event_type, callback)
    def publish(event_type, data)
```

**Events:**
- `QUESTION_ANSWERED` - Nach Antwort-Prüfung
- `QUIZ_COMPLETED` - Quiz beendet
- `FILTER_CHANGED` - Filter geändert
- `THEME_CHANGED` - Theme gewechselt

### 3.3 TECHNOLOGIE-STACK

**Sprache:** Python 3.10+

**GUI Framework:** Tkinter + ttk (Standard-Library)

**Abhängigkeiten:**
- `Pillow` (10.0.0) - Bildverarbeitung (Screenshots, Thumbnails)
- `PyPDF2` (3.0.1) - PDF-Import
- `lxml` - XML/HTML Parsing (für PDF)

**Build:**
- `PyInstaller` (6.3.0) - EXE-Erstellung

**Datenspeicherung:**
- JSON-Dateien (keine Datenbank)
- `data/questions.json` - Alle Fragen
- `data/statistics.json` - Statistiken
- `data/highlights.json` - Text-Markierungen
- `screenshots/` - Bilder als PNG

---

## 4. DATENMODELLE

### 4.1 QUESTION MODEL

```python
class Question:
    id: int                      # Eindeutige ID
    question_number: int         # Fragenummer (für Anzeige)
    question_text: str           # Fragetext
    options: List[Option]        # Antwortoptionen
    correct_answers: List[str]   # IDs der richtigen Antworten (z.B. ["A", "C"])
    explanation: str             # Erklärung (optional)
    module: str                  # Modul/Kategorie (deprecated, leer)
    has_screenshot: bool         # Hat Screenshots?
    screenshot_count: int        # Anzahl Screenshots
    merksatz: str               # Merksatz/Eselsbrücke (optional)
    question_type: str          # "multiple_choice" oder "single_choice"
```

### 4.2 OPTION MODEL

```python
class Option:
    id: str          # "A", "B", "C", "D", etc.
    text: str        # Antworttext
```

**WICHTIG:** `Option` hat KEIN `is_correct` Attribut!  
Richtige Antworten werden in `Question.correct_answers` Liste gespeichert.

### 4.3 QUIZ STATE

```python
class Quiz:
    questions: List[Question]     # Alle Fragen im Quiz
    current_index: int            # Aktuelle Position
    mode: str                     # "sequential" oder "random"
    shuffle_options: bool         # Antworten mischen?
    answered_questions: Dict      # {question_id: user_answers}
    
class QuizState:
    current_question: Question
    is_answered: bool
    user_answers: List[str]
    is_correct: bool
```

### 4.4 STATISTICS MODEL

```python
class Session:
    session_id: str              # UUID
    start_time: datetime
    end_time: datetime
    duration_seconds: int
    questions_answered: int
    correct_answers: int
    accuracy: float              # 0.0 - 1.0

class QuestionStats:
    question_id: int
    times_answered: int
    times_correct: int
    times_wrong: int
    accuracy: float
    last_attempt: datetime
    is_weakness: bool            # Mehrfach falsch?
```

### 4.5 HIGHLIGHT MODEL

```python
class Highlight:
    question_id: int
    ranges: List[Tuple[str, str]]  # [("1.0", "1.5"), ...]
    # Tkinter Text-Widget Indizes
```

---

## 5. UI/UX DESIGN

### 5.1 THEME SYSTEM

**Cyber Theme (Standard):**
```python
colors = {
    'bg_primary': '#0a0e27',      # Dunkelblau (Haupthintergrund)
    'bg_secondary': '#161B22',    # Dunkelgrau (Cards)
    'bg_tertiary': '#1a1f3a',     # Mittelblau (Hover)
    'text_primary': '#00FF41',    # Neon-Grün (Haupttext)
    'text_secondary': '#39FF14',  # Hell-Grün (Sekundärtext)
    'accent_primary': '#00FF41',  # Grün (Buttons)
    'accent_warning': '#FFD700',  # Gold (Merksatz)
    'accent_error': '#FF0000',    # Rot (Fehler)
}
```

**Layout-Prinzipien:**
- Dunkler Hintergrund für Augen-Schonung
- Hoher Kontrast für Lesbarkeit
- Neon-Akzente für Cyber-Look
- Konsistente Abstände (10px, 20px)

### 5.2 HAUPTFENSTER

**Struktur:**
```
┌─────────────────────────────────────────┐
│ CYBERQUIZ [Version]          [Theme] [X]│ ← Titlebar
├─────────────────────────────────────────┤
│ [Training] [Lernkarten] [Statistiken]   │ ← Tabs
│ [Verwalten] [Einstellungen]             │
├─────────────────────────────────────────┤
│                                         │
│         CONTENT AREA                    │ ← Wechselt je nach Tab
│                                         │
│                                         │
├─────────────────────────────────────────┤
│ Status: Ready | Fragen: 709             │ ← Statusbar (entfernt in V4)
└─────────────────────────────────────────┘
```

**Fenster-Eigenschaften:**
- Größe: 1200x800 (resizable)
- Dunkle Titelleiste (Windows 10/11)
- Icon: `app_icon.ico`
- Zentriert beim Start

### 5.3 TRAINING VIEW LAYOUT

```
┌─────────────────────────────────────────────────┐
│ Frage                  Filter & Modi: [Dropdown]│ ← Header
├─────────────────────────────────────────────────┤
│ ┌─────────────────────────────────────────────┐ │
│ │ Which of the following threat actors...    │ │ ← Fragetext
│ │ [Editierbar via Rechtsklick]               │ │
│ └─────────────────────────────────────────────┘ │
│ ┌─────────────────────────────────────────────┐ │
│ │ [Screenshot 1] [Screenshot 2]              │ │ ← Screenshots
│ └─────────────────────────────────────────────┘ │
│ ┌─────────────────────────────────────────────┐ │
│ │ 💡 MERKSATZ                                 │ │ ← Merksatz
│ │ [Merksatz-Text hier...]                    │ │
│ └─────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────┤
│ Antworten                                       │
│ ☐ A) Hacktivist                                │ ← Optionen
│ ☐ B) Whistleblower                             │
│ ☐ C) Organized crime                           │
│ ☐ D) Unskilled attacker                        │
├─────────────────────────────────────────────────┤
│ Explanation                              ☑     │ ← Explanation
│ ┌─────────────────────────────────────────────┐ │   (nach Prüfung)
│ │ Organized crime is a type of threat...     │ │
│ └─────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────┤
│ [◀ Zurück] [Antwort prüfen] [Weiter ▶]        │ ← Navigation
│ [☆ Favorit] Gehe zu: [__] [→]                 │
│                    ✓ Richtig! | Score: 85%     │ ← Result
├─────────────────────────────────────────────────┤
│ Fortschritt & Statistik                        │ ← Progress
│ Frage: 1/709 | Score: 10/12 (83.3%)           │
│ Session: 00:15:32 | Unbeantwortet: 699        │
└─────────────────────────────────────────────────┘
```

---

## 6. FEATURE-DETAILS

### 6.1 FILTER-SYSTEM

**Implementierung:**
```python
# src/core/question_filter.py
class QuestionFilter:
    @staticmethod
    def apply_filter(questions, filter_mode, favorites, stats):
        if filter_mode == 'all':
            return questions
        elif filter_mode == 'favorites':
            return [q for q in questions if q.id in favorites]
        elif filter_mode == 'wrong':
            return [q for q in questions 
                   if stats.get(q.id, {}).get('times_wrong', 0) > 0]
        elif filter_mode == 'weak':
            return [q for q in questions 
                   if stats.get(q.id, {}).get('is_weakness', False)]
        elif filter_mode == 'unanswered':
            return [q for q in questions 
                   if stats.get(q.id, {}).get('times_answered', 0) == 0]
```

**Dropdown-Mapping:**
```python
'Alle Fragen' → filter='all', random=False, shuffle=False
'⭐ Favoriten' → filter='favorites', random=False, shuffle=False
'❌ Falsch beantwortet' → filter='wrong', random=False, shuffle=False
'⚠️ Schwachstellen' → filter='weak', random=False, shuffle=False
'❓ Unbeantwortet' → filter='unanswered', random=False, shuffle=False
'🎲 Zufällige Reihenfolge' → filter='all', random=True, shuffle=False
'🔀 Antworten mischen' → filter='all', random=False, shuffle=True
'🎲 Zufällig + 🔀 Mischen' → filter='all', random=True, shuffle=True
```

### 6.2 SCREENSHOT-SYSTEM

**Upload-Flow:**
1. User öffnet Question Editor
2. Aktiviert "Hat Screenshot" Checkbox
3. Klickt "📁 Datei auswählen" oder "📋 Aus Clipboard"
4. Bilder werden als Thumbnails angezeigt
5. Beim Speichern: Bilder werden nach `screenshots/question_{id}_{index}.png` kopiert

**Anzeige-Flow:**
1. Quiz lädt Frage mit `has_screenshot=True`
2. Sucht nach `screenshots/question_{id}_*.png`
3. Erstellt Thumbnails (150x100px)
4. Zeigt Thumbnails nebeneinander
5. Klick auf Thumbnail → Öffnet Vollbild-Fenster

**Thumbnail-Erstellung:**
```python
from PIL import Image, ImageTk

img = Image.open(screenshot_path)
thumb = img.copy()
thumb.thumbnail((150, 100), Image.Resampling.LANCZOS)
photo = ImageTk.PhotoImage(thumb)
```

### 6.3 TEXT-HIGHLIGHTING

**Implementierung:**
```python
# src/controllers/highlight_controller.py
class TextHighlighter:
    def __init__(self, text_widget, on_change_callback):
        self.text_widget = text_widget
        self.on_change = on_change_callback
        
        # Rechtsklick-Menü
        self.text_widget.bind("<Button-3>", self._show_context_menu)
        
    def _show_context_menu(self, event):
        menu = tk.Menu(tearoff=0)
        menu.add_command(label="Markieren", command=self._highlight_selection)
        menu.add_command(label="Markierung entfernen", command=self._remove_highlight)
        menu.add_command(label="Frage bearbeiten", command=self._edit_question)
        menu.post(event.x_root, event.y_root)
    
    def _highlight_selection(self):
        if self.text_widget.tag_ranges("sel"):
            start = self.text_widget.index("sel.first")
            end = self.text_widget.index("sel.last")
            self.text_widget.tag_add("highlight", start, end)
            self.text_widget.tag_config("highlight", background="yellow", foreground="black")
            self.on_change()  # Speichern
```

**Speicherung:**
```json
{
  "question_id": 1,
  "ranges": [["1.0", "1.15"], ["2.5", "2.20"]]
}
```

### 6.4 EXPLANATION-TOGGLE

**Verhalten:**
- Initial: Versteckt
- Nach "Antwort prüfen": Erscheint mit Checkbox im Header
- Checkbox aktiviert (Standard): Text sichtbar
- Checkbox deaktiviert: Nur Header sichtbar
- Bei nächster Frage: Wieder versteckt

**Implementierung:**
```python
# In quiz_view.py
def show_result(self, is_correct, correct_answers):
    # ... Feedback anzeigen ...
    
    # Zeige Explanation (falls vorhanden)
    if self.current_question and self.current_question.explanation:
        self.explanation_answered = True
        self.explanation_container.pack(fill=tk.X, pady=5, after=self.options_frame)
        if self.explanation_toggle_var.get():
            self.explanation_frame.pack(fill=tk.BOTH, expand=True)

def clear_result(self):
    # Verstecke Explanation
    self.explanation_container.pack_forget()
    self.explanation_answered = False
```

### 6.5 STATISTIK-BERECHNUNG

**Schwachstellen-Logik:**
```python
def is_weakness(question_stats):
    # Schwachstelle wenn:
    # - Mindestens 3x beantwortet UND
    # - Genauigkeit < 50%
    return (question_stats['times_answered'] >= 3 and 
            question_stats['accuracy'] < 0.5)
```

**Session-Tracking:**
```python
class Session:
    def start(self):
        self.start_time = datetime.now()
        self.timer_running = True
    
    def pause(self):
        self.timer_running = False
    
    def resume(self):
        self.timer_running = True
    
    def end(self):
        self.end_time = datetime.now()
        self.duration = (self.end_time - self.start_time).total_seconds()
```

---

## 7. IMPLEMENTIERUNGS-REIHENFOLGE

### PHASE 1: GRUNDGERÜST (Tag 1-2)

1. **Projekt-Setup**
   - Ordnerstruktur erstellen
   - `requirements.txt` mit Pillow, PyPDF2
   - Git initialisieren

2. **Datenmodelle**
   - `Question`, `Option` Klassen
   - `Quiz`, `QuizState` Klassen
   - JSON Serialisierung/Deserialisierung

3. **Basis-GUI**
   - Hauptfenster mit Tkinter
   - Tab-System (ttk.Notebook)
   - Theme-System (Cyber-Farben)

4. **Fragen laden**
   - JSON-Datei einlesen
   - Fragen-Liste erstellen
   - Basis-Anzeige im Training-Tab

### PHASE 2: TRAINING-MODUS (Tag 3-5)

5. **Quiz-Controller**
   - Fragen-Navigation (vor/zurück)
   - Antwort-Prüfung
   - Score-Berechnung

6. **Training-View**
   - Fragetext-Anzeige
   - Antwort-Checkboxen
   - Navigation-Buttons
   - Feedback-Anzeige (grün/rot)

7. **Filter-System**
   - Dropdown mit allen Modi
   - Filter-Logik implementieren
   - Random-Modus
   - Shuffle-Modus

8. **Fortschritts-Anzeige**
   - Frage X/Y
   - Score-Anzeige
   - Session-Timer

### PHASE 3: ERWEITERTE FEATURES (Tag 6-8)

9. **Screenshot-System**
   - Upload-Dialog
   - Thumbnail-Generierung
   - Vollbild-Anzeige
   - Speicherung in `screenshots/`

10. **Merksatz & Explanation**
    - Merksatz-Box (gelb)
    - Explanation-Container
    - Toggle-Logik

11. **Text-Highlighting**
    - Rechtsklick-Menü
    - Markierungs-Logik
    - Persistenz in JSON

12. **Favoriten-System**
    - Favorit-Button
    - Speicherung
    - Filter-Integration

### PHASE 4: STATISTIKEN (Tag 9-10)

13. **Statistik-Controller**
    - Session-Tracking
    - Fragen-Statistiken
    - Schwachstellen-Erkennung

14. **Statistik-View**
    - Session-Tabelle
    - Fragen-Statistik-Tabelle
    - Gesamt-Übersicht

### PHASE 5: VERWALTUNG (Tag 11-12)

15. **Fragen-Editor**
    - Edit-Dialog
    - Fragetext bearbeiten
    - Optionen bearbeiten
    - Screenshot-Upload

16. **PDF-Import**
    - PDF-Parser
    - Regex-Extraktion
    - Import-Dialog

17. **Fragen-Manager**
    - Fragen-Liste
    - Suche
    - Löschen

### PHASE 6: LERNKARTEN (Tag 13)

18. **Flashcard-View**
    - Nur Fragetext
    - "Antwort zeigen" Button
    - Gewusst/Nicht gewusst

19. **Flashcard-Controller**
    - Navigation
    - Statistik-Integration

### PHASE 7: POLISH (Tag 14-15)

20. **Einstellungen**
    - Theme-Wechsel
    - Konfiguration

21. **Bug-Fixes**
    - Testen aller Features
    - Edge-Cases beheben

22. **Build**
    - PyInstaller-Config
    - EXE erstellen
    - Testen

---

## 8. KRITISCHE IMPLEMENTIERUNGS-DETAILS

### 8.1 TKINTER TEXT WIDGET INDIZES

**Format:** `"line.column"`
- `"1.0"` = Zeile 1, Spalte 0 (Anfang)
- `"1.5"` = Zeile 1, Spalte 5
- `"end"` = Ende des Texts

**Wichtig für Highlighting:**
```python
start = text_widget.index("sel.first")  # Start der Selektion
end = text_widget.index("sel.last")     # Ende der Selektion
```

### 8.2 PACK GEOMETRY MANAGER

**Reihenfolge wichtig:**
```python
# FALSCH - Explanation wird in question_frame gepackt
self.explanation_container = ttk.Frame(question_frame)

# RICHTIG - Explanation wird in main_frame gepackt (nach options)
self.explanation_container = ttk.Frame(self.main_frame)
self.explanation_container.pack(after=self.options_frame)
```

### 8.3 STRINGVAR REFERENZ

**Problem:**
```python
# FALSCH - Temporäres Objekt wird garbage collected
combo = ttk.Combobox(textvariable=tk.StringVar(value='Test'))
var = combo['textvariable']  # Gibt String zurück, nicht StringVar!
```

**Lösung:**
```python
# RICHTIG - Referenz speichern
self.var = tk.StringVar(value='Test')
combo = ttk.Combobox(textvariable=self.var)
```

### 8.4 QUESTION EDITOR BUG

**KRITISCH:** Beim Speichern im Question Editor muss `explanation` erhalten bleiben!

```python
# FALSCH - explanation geht verloren
result = Question(
    id=question_id,
    question_text=new_text,
    options=new_options,
    correct_answers=new_correct,
    # explanation fehlt! ❌
)

# RICHTIG - explanation aus Original übernehmen
explanation = self.question.explanation if self.question else ""
result = Question(
    id=question_id,
    question_text=new_text,
    options=new_options,
    correct_answers=new_correct,
    explanation=explanation,  # ✅
)
```

### 8.5 RANDOM MODE BUG

**Problem:** Random-Modus verwendet alle Fragen statt gefilterte

```python
# FALSCH
def _on_random_changed(self, enabled):
    self.quiz_controller.start_quiz(
        self.questions,  # ❌ Alle Fragen
        mode='random' if enabled else 'sequential'
    )

# RICHTIG
def _on_random_changed(self, enabled):
    current_questions = self.quiz_controller.current_quiz.questions
    self.quiz_controller.start_quiz(
        current_questions,  # ✅ Gefilterte Fragen
        mode='random' if enabled else 'sequential'
    )
```

### 8.6 PYINSTALLER EXCLUDES

**Wichtig für kleine EXE:**
```python
excludes = [
    'torch', 'numpy', 'pandas', 'scipy',
    'matplotlib', 'cv2', 'PyQt5', 'pygame',
    # Alle nicht benötigten Packages
]
```

---

## 9. DATEI-STRUKTUR

```
SimpleQuiz_V4/
├── app_mvc.py                 # Hauptdatei (Start hier)
├── VERSION.txt                # Version (z.B. "4.1.6")
├── config.json                # Konfiguration
├── app_icon.ico               # Icon
├── requirements.txt           # Dependencies
├── SimpleQuiz_V4_Optimized.spec  # PyInstaller Config
│
├── data/
│   ├── questions.json         # Alle Fragen
│   ├── statistics.json        # Statistiken
│   ├── highlights.json        # Text-Markierungen
│   └── questions_backup.json  # Backup
│
├── screenshots/
│   ├── question_1_1.png       # Screenshot für Frage 1
│   ├── question_1_2.png
│   └── ...
│
└── src/
    ├── __init__.py
    │
    ├── models/
    │   ├── __init__.py
    │   ├── question.py        # Question, Option
    │   ├── quiz.py            # Quiz, QuizState
    │   └── session.py         # Session
    │
    ├── views/
    │   ├── __init__.py
    │   ├── quiz_view.py       # Training UI
    │   ├── flashcard_view.py  # Lernkarten UI
    │   ├── statistics_view.py # Statistik UI
    │   ├── question_manager_view.py
    │   ├── question_editor.py
    │   └── question_edit_dialog.py
    │
    ├── controllers/
    │   ├── __init__.py
    │   ├── quiz_controller.py
    │   ├── flashcard_controller.py
    │   ├── statistics_controller.py
    │   └── highlight_controller.py
    │
    ├── core/
    │   ├── __init__.py
    │   ├── question_filter.py
    │   └── pdf_importer.py
    │
    ├── ui/
    │   ├── __init__.py
    │   ├── modern_theme.py    # Theme-System
    │   └── timer_dialog.py
    │
    └── events/
        ├── __init__.py
        ├── event_bus.py
        └── events.py
```

---

## 10. TESTING-CHECKLISTE

### Funktionale Tests:
- [ ] Fragen werden korrekt angezeigt
- [ ] Antwort-Prüfung funktioniert (Single + Multiple Choice)
- [ ] Navigation (Vor/Zurück/Sprung) funktioniert
- [ ] Filter zeigen korrekte Fragen
- [ ] Random-Modus mischt Fragen
- [ ] Shuffle-Modus mischt Antworten
- [ ] Screenshots werden angezeigt und vergrößert
- [ ] Merksatz wird angezeigt
- [ ] Explanation erscheint nach Prüfung
- [ ] Explanation-Toggle funktioniert
- [ ] Text-Highlighting funktioniert
- [ ] Favoriten können gesetzt/entfernt werden
- [ ] Statistiken werden korrekt berechnet
- [ ] Sessions werden gespeichert
- [ ] Schwachstellen werden erkannt
- [ ] Fragen können bearbeitet werden
- [ ] Screenshots können hochgeladen werden
- [ ] PDF-Import funktioniert
- [ ] Lernkarten-Modus funktioniert
- [ ] Theme-Wechsel funktioniert

### Edge Cases:
- [ ] Frage ohne Explanation
- [ ] Frage ohne Screenshot
- [ ] Frage ohne Merksatz
- [ ] Leere Filter (keine Fragen)
- [ ] Einzelne Frage im Quiz
- [ ] Sehr lange Fragetexte
- [ ] Sehr viele Screenshots (10+)
- [ ] Session ohne beantwortete Fragen

---

## 11. ZUSÄTZLICHE HINWEISE

### Performance:
- JSON-Dateien werden beim Start komplett geladen (kein Lazy Loading)
- Bei >1000 Fragen kann Start langsam werden
- Screenshots werden als Thumbnails gecacht

### Bekannte Limitierungen:
- Nur Windows (wegen Titelleisten-Styling)
- Keine Cloud-Sync
- Keine Multi-User-Unterstützung
- Keine Fragen-Kategorien (deprecated)

### Zukünftige Features (nicht implementiert):
- Export zu Anki
- Spaced Repetition Algorithm
- Fragen-Kategorien
- Cloud-Backup
- Mobile App

---

## 12. KONTAKT & SUPPORT

**Version:** 4.1.6  
**Letztes Update:** 06.02.2026  
**Lizenz:** Privat

---

**ENDE DER DOKUMENTATION**

Diese Dokumentation sollte ausreichen, um die komplette Anwendung von Grund auf neu zu implementieren. Viel Erfolg beim Rebuild! 🚀
