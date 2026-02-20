# CyberQuiz v4.0 - Security Training System

## 🎯 Über diese Version

Dies ist die **saubere V4.0-Version** von CyberQuiz mit allen aktuellen Features:
- ✅ Live Theme-Updates (Cyber, Dark, Light, Blue, Purple, Red)
- ✅ Dynamische Schriftgrößen-Anpassung
- ✅ Moderne UI mit dunkler Titelleiste
- ✅ PDF-Import für Fragen
- ✅ JSON-Import/Export
- ✅ Screenshot-Verwaltung
- ✅ Statistiken & Analytics
- ✅ Flashcard-Modus
- ✅ Fragen-Manager

## 🚀 Installation

1. **Python-Abhängigkeiten installieren:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Anwendung starten:**
   ```bash
   python app_mvc.py
   ```

## 📦 EXE erstellen

Um eine eigenständige .exe-Datei zu erstellen:

```bash
pyinstaller --onefile --windowed --icon=app_icon.ico --name=CyberQuiz app_mvc.py
```

## 📁 Ordnerstruktur

```
SimpleQuiz_V4/
├── app_mvc.py          # Haupt-Anwendung
├── app_icon.ico        # Anwendungs-Icon
├── requirements.txt    # Python-Abhängigkeiten
├── VERSION.txt         # Versionsnummer
├── src/                # Quellcode-Module
│   ├── controllers/    # Controller (MVC)
│   ├── models/         # Datenmodelle
│   ├── views/          # UI-Views
│   ├── ui/             # UI-Komponenten & Themes
│   ├── core/           # Kern-Funktionalität
│   ├── features/       # Zusatz-Features
│   └── utils/          # Hilfsfunktionen
├── data/               # Gespeicherte Daten
└── screenshots/        # Fragen-Screenshots
```

## 🎨 Themes

Verfügbare Farbschemata:
- **Cyber** (Standard) - Grün auf Dunkel
- **Dark** - Klassisch Dunkel
- **Light** - Hell-Modus
- **Blue** - Blau auf Dunkel
- **Purple** - Lila auf Dunkel
- **Red** - Rot auf Dunkel

Themes können über **Settings → Farbe** geändert werden.

## 📝 Version

**v4.0** - Live Theme Updates & Moderne UI
