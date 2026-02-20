"""
SimpleQuiz MVC Application - Neuer Entry Point
Version 4.4.4 - MVC Architecture
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import sys
from typing import List, Optional


def get_resource_path(relative_path=""):
    """Pfad zu statischen Ressourcen (im Bundle oder Projektordner).
    Für read-only Dateien: VERSION.txt, icon.ico, questions.json, screenshots, CHANGELOG.md"""
    if getattr(sys, 'frozen', False):
        base = sys._MEIPASS
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, relative_path) if relative_path else base


def get_data_path(relative_path=""):
    """Pfad zu veränderlichen Daten (neben der EXE oder im Projektordner).
    Für read/write Dateien: statistics.json, config.json, questions.json"""
    if getattr(sys, 'frozen', False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, relative_path) if relative_path else base


def init_data_dir():
    """Stellt sicher, dass der data/-Ordner neben der EXE existiert
    und kopiert questions.json aus dem Bundle, falls noch nicht vorhanden."""
    import shutil
    data_dir = get_data_path("data")
    os.makedirs(data_dir, exist_ok=True)
    
    # Kopiere questions.json aus Bundle falls nicht vorhanden
    questions_dst = os.path.join(data_dir, "questions.json")
    if not os.path.exists(questions_dst):
        questions_src = os.path.join(get_resource_path(), "data", "questions.json")
        if os.path.exists(questions_src):
            shutil.copy2(questions_src, questions_dst)
            print(f"questions.json kopiert nach {questions_dst}")
    
    # Kopiere Glossar aus Bundle falls nicht vorhanden
    glossar_dst = os.path.join(data_dir, "Glossar.md")
    if not os.path.exists(glossar_dst):
        glossar_src = os.path.join(get_resource_path(), "data", "Glossar.md")
        if os.path.exists(glossar_src):
            shutil.copy2(glossar_src, glossar_dst)
            print(f"Glossar kopiert nach {glossar_dst}")
    
    # Kopiere screenshots-Ordner falls nicht vorhanden
    screenshots_dst = get_data_path("screenshots")
    if not os.path.exists(screenshots_dst):
        screenshots_src = os.path.join(get_resource_path(), "screenshots")
        if os.path.exists(screenshots_src):
            shutil.copytree(screenshots_src, screenshots_dst)
            print(f"screenshots kopiert nach {screenshots_dst}")

from src.events.event_bus import EventBus
from src.events.events import (
    QuizStartedEvent, QuizCompletedEvent, QuestionAnsweredEvent
)
from src.models import Question, Option, Quiz, Session
from src.controllers import QuizController, StatisticsController
from src.controllers.memory_controller import MemoryController
from src.views import QuizView
from src.views.memory_view import MemoryView
from src.views.statistics_view_v32 import StatisticsViewV32
from src.views.exam_dialog import ExamOptionsDialog
from src.ui.modern_theme import ModernTheme


class SimpleQuizMVC(tk.Tk):
    """
    Hauptanwendung mit MVC-Architektur
    """
    
    def __init__(self):
        super().__init__()
        
        # Lade Version aus VERSION.txt
        version = "4.4.4"
        version_file = get_resource_path("VERSION.txt")
        if os.path.exists(version_file):
            try:
                with open(version_file, 'r', encoding='utf-8') as f:
                    version = f.read().strip()
            except:
                pass
        
        self.title(f"🔒 CyberQuiz v{version} - Security Training System")
        self.geometry("1000x700")
        
        # Initialisiere data/-Ordner neben EXE
        if getattr(sys, 'frozen', False):
            init_data_dir()
        
        icon_path = get_resource_path("icon.ico")
        if os.path.exists(icon_path):
            try:
                self.iconbitmap(icon_path)
            except:
                pass
        
        self.event_bus = EventBus()
        
        self.quiz_controller: Optional[QuizController] = None
        self.memory_controller: Optional[MemoryController] = None
        self.memory_view: Optional[MemoryView] = None
        self.statistics_controller = StatisticsController(self.event_bus)
        self.statistics_view = None  # Wird bei Bedarf erstellt
        
        self.questions: List[Question] = []
        self.current_mode = None
        self._session_start_time_backup = None  # Für Timer-Persistenz bei Tab-Wechsel
        
        # PDF-Importer (wird bei Bedarf erstellt)
        self.pdf_importer = None
        
        # Lade gespeicherte Settings
        self._load_settings()
        
        # Lade Keybindings
        self.keybindings = self._load_keybindings()
        self.theme.apply_to_root(self)
        
        # Highlight-Controller NACH _load_settings() initialisieren
        from src.controllers.highlight_controller import HighlightController
        self.highlight_controller = HighlightController()
        # Lade Markierungen aus config.json
        if hasattr(self, '_loaded_highlights'):
            self.highlight_controller.highlights = self._loaded_highlights
        # Setze Callback für Speicherung
        self.highlight_controller.on_save_callback = lambda: self._save_settings(self.theme.mode, self.font_size)
        
        self.setup_ui()
        self.load_questions()
        self._load_statistics()  # Lade gespeicherte Statistiken
        
        # Dunkle Titelleiste für Windows 10/11 (nach UI-Setup)
        self.after(10, self._apply_dark_titlebar)
        
        # Starte Quiz-Modus automatisch nach dem Laden (IMMER, auch ohne Fragen)
        self.after(100, lambda: self.switch_mode('quiz'))
        
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def _apply_dark_titlebar(self, window=None):
        """Aktiviert dunkle Titelleiste für Windows 10/11"""
        try:
            import ctypes
            target = window if window else self
            target.update()  # Stelle sicher, dass Fenster vollständig initialisiert ist
            DWMWA_USE_IMMERSIVE_DARK_MODE = 20
            hwnd = ctypes.windll.user32.GetParent(target.winfo_id())
            if hwnd == 0:
                hwnd = target.winfo_id()
            value = ctypes.c_int(2)  # 2 = Force Dark Mode
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 
                DWMWA_USE_IMMERSIVE_DARK_MODE, 
                ctypes.byref(value), 
                ctypes.sizeof(value)
            )
            # Fenster neu zeichnen
            target.update_idletasks()
        except Exception as e:
            print(f"Dark titlebar nicht verfügbar: {e}")
    
    def setup_ui(self):
        """Erstellt die Haupt-UI"""
        main_container = ttk.Frame(self)
        main_container.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        self._create_menu()
        self._create_mode_selector(main_container)
        self._create_content_area(main_container)
        self._create_status_bar()
    
    def _create_menu(self):
        """Erstellt eine custom dunkle Menüleiste"""
        # Custom Menüleiste als Frame (immer dunkel, passend zur Windows-Titelleiste)
        self.menubar_frame = tk.Frame(self, bg='#1F1F1F', height=25)
        self.menubar_frame.pack(side=tk.TOP, fill=tk.X)
        self.menubar_frame.pack_propagate(False)
        
        # Menü-Button Styling (immer dunkel)
        menu_btn_style = {
            'bg': '#1F1F1F',
            'fg': '#E0E0E0',
            'activebackground': '#2F2F2F',
            'activeforeground': '#FFFFFF',
            'relief': tk.FLAT,
            'borderwidth': 0,
            'padx': 15,
            'pady': 2,
            'font': ('Segoe UI', 9)
        }
        
        # Dropdown-Menü Styling (immer dunkel)
        dropdown_style = {
            'bg': '#2A2A2A',
            'fg': '#E0E0E0',
            'activebackground': '#3A3A3A',
            'activeforeground': '#FFFFFF',
            'borderwidth': 1,
            'relief': tk.FLAT
        }
        
        # Datei-Menü
        self.file_btn = tk.Menubutton(self.menubar_frame, text="Datei", **menu_btn_style)
        self.file_btn.pack(side=tk.LEFT)
        self.file_menu = tk.Menu(self.file_btn, tearoff=0, **dropdown_style)
        self.file_btn.config(menu=self.file_menu)
        self.file_menu.add_command(label="Fragen laden (aus Datei)", command=self._load_questions_from_file)
        self.file_menu.add_separator()
        self.file_menu.add_command(label="Neue Frage erstellen", command=self.create_new_question)
        self.file_menu.add_command(label="PDF importieren", command=self._show_pdf_import)
        self.file_menu.add_command(label="JSON importieren", command=self._show_json_import)
        self.file_menu.add_separator()
        self.file_menu.add_command(label="Beenden", command=self.quit)
        
        # Settings-Menü
        self.settings_btn = tk.Menubutton(self.menubar_frame, text="Settings", **menu_btn_style)
        self.settings_btn.pack(side=tk.LEFT)
        self.settings_menu = tk.Menu(self.settings_btn, tearoff=0, **dropdown_style)
        self.settings_btn.config(menu=self.settings_menu)
        self.settings_menu.add_command(label="⚙️ Einstellungen", command=self._show_settings_dialog)
        self.settings_menu.add_command(label="⏱️ Timer einstellen", command=self._show_timer_dialog)
        
        # Hilfe-Menü
        self.help_btn = tk.Menubutton(self.menubar_frame, text="Hilfe", **menu_btn_style)
        self.help_btn.pack(side=tk.LEFT)
        self.help_menu = tk.Menu(self.help_btn, tearoff=0, **dropdown_style)
        self.help_btn.config(menu=self.help_menu)
        self.help_menu.add_command(label="📚 Glossar öffnen", command=self._show_glossary)
        self.help_menu.add_command(label="📋 Changelog / Updates", command=self._show_changelog)
        self.help_menu.add_separator()
        self.help_menu.add_command(label="Über", command=self.show_about)
    
    def _create_mode_selector(self, parent):
        """Erstellt die Modus-Auswahl"""
        # Moderner Header mit Modus-Auswahl
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill=tk.X, padx=20, pady=(15, 10))
        
        # App-Titel (Cyber-Security Style)
        title_label = ttk.Label(
            header_frame,
            text="🛡️ CYBERQUIZ",
            style='Title.TLabel'
        )
        title_label.pack(side=tk.LEFT)
        
        # Modus-Auswahl rechts
        mode_frame = ttk.Frame(header_frame)
        mode_frame.pack(side=tk.RIGHT)
        
        ttk.Label(mode_frame, text="MODE:", font=("Consolas", 10, "bold")).pack(side=tk.LEFT, padx=(0, 10))
        
        self.mode_var = tk.StringVar(value='quiz')
        
        ttk.Radiobutton(
            mode_frame,
            text="🎯 TRAINING",
            value="quiz",
            variable=self.mode_var,
            command=lambda: self.switch_mode('quiz')
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Radiobutton(
            mode_frame,
            text="🧠 MEMORY",
            value="memory",
            variable=self.mode_var,
            command=lambda: self.switch_mode('memory')
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Radiobutton(
            mode_frame,
            text="📋 MANAGE",
            value="manage",
            variable=self.mode_var,
            command=lambda: self.switch_mode('manage')
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Radiobutton(
            mode_frame,
            text="📊 ANALYTICS",
            value="statistics",
            variable=self.mode_var,
            command=lambda: self.switch_mode('statistics')
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Radiobutton(
            mode_frame,
            text="📝 EXAMEN",
            value="exam",
            variable=self.mode_var,
            command=lambda: self.switch_mode('exam')
        ).pack(side=tk.LEFT, padx=5)
        
        # Separator
        ttk.Separator(parent, orient='horizontal').pack(fill=tk.X, padx=20, pady=(0, 10))
    
    def _create_content_area(self, parent):
        """Erstellt den Content-Bereich"""
        # Content-Frame mit Padding
        self.content_frame = ttk.Frame(parent)
        self.content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
    
    def _create_status_bar(self):
        """Erstellt die Status-Leiste"""
        # Status-Bar entfernt - nicht mehr benötigt
        pass
    
    def _load_questions_from_file(self):
        """Öffnet Dateiauswahl und lädt/überschreibt questions.json"""
        from tkinter import filedialog
        import shutil
        
        file_path = filedialog.askopenfilename(
            title="JSON-Datei mit Fragen auswählen",
            filetypes=[("JSON-Dateien", "*.json"), ("Alle Dateien", "*.*")]
        )
        
        if not file_path:
            return
        
        # Kopiere die ausgewählte Datei nach data/questions.json (überschreibt)
        target_path = get_data_path(os.path.join("data", "questions.json"))
        os.makedirs(os.path.dirname(target_path), exist_ok=True)
        
        try:
            shutil.copy2(file_path, target_path)
        except Exception as e:
            messagebox.showerror("Fehler", f"Datei konnte nicht kopiert werden:\n{e}")
            return
        
        # Lade die neuen Fragen
        self.load_questions()
    
    def load_questions(self, json_path=None):
        """Lädt Fragen aus JSON-Datei. Wenn json_path=None, wird data/questions.json geladen."""
        if json_path is None:
            json_path = get_data_path(os.path.join("data", "questions.json"))
        
        if not os.path.exists(json_path):
            messagebox.showerror(
                "Fehler",
                f"Fragen-Datei nicht gefunden:\n{json_path}"
            )
            return
        
        try:
            with open(json_path, 'r', encoding='utf-8-sig') as f:
                data = json.load(f)
            
            self.questions.clear()
            
            for q_data in data:
                # Erstelle Optionen - robustes Parsing
                options = []
                for opt in q_data.get('options', []):
                    if isinstance(opt, dict):
                        # Normales Dict-Format
                        options.append(Option(opt.get('id', chr(65 + len(options))), opt.get('text', '')))
                    elif isinstance(opt, str):
                        # String-Format - könnte ein String-Dict sein
                        if "'id':" in opt or '"id":' in opt:
                            try:
                                import re
                                id_match = re.search(r"'id':\s*'([A-Z])'|\"id\":\s*\"([A-Z])\"", opt)
                                text_match = re.search(r"'text':\s*'([^']*)'|\"text\":\s*\"([^\"]*?)\"", opt)
                                
                                if id_match and text_match:
                                    opt_id = id_match.group(1) or id_match.group(2)
                                    opt_text = text_match.group(1) or text_match.group(2)
                                    options.append(Option(opt_id, opt_text))
                                else:
                                    options.append(Option(chr(65 + len(options)), str(opt)))
                            except:
                                options.append(Option(chr(65 + len(options)), str(opt)))
                        else:
                            options.append(Option(chr(65 + len(options)), str(opt)))
                    else:
                        options.append(Option(chr(65 + len(options)), str(opt)))
                
                question = Question(
                    id=q_data.get('id', 0),
                    question_number=q_data.get('question_number', 0),
                    question_text=q_data.get('question_text', ''),
                    options=options,
                    correct_answers=q_data.get('correct_answers', []),
                    explanation=q_data.get('explanation', ''),
                    module=q_data.get('module', 'Allgemein'),
                    has_screenshot=q_data.get('has_screenshot', False),
                    merksatz=q_data.get('merksatz', ''),
                    screenshot_count=q_data.get('screenshot_count', 0),
                    manually_corrected=q_data.get('manually_corrected', False)
                )
                
                self.questions.append(question)
            
            # Starte Quiz neu wenn im Quiz-Modus
            if self.current_mode == 'quiz' and self.quiz_controller:
                self.quiz_controller.start_quiz(
                    self.questions,
                    mode='sequential',
                    shuffle_options=False
                )
                if hasattr(self, 'quiz_view'):
                    self._update_quiz_view()
            
            # Aktualisiere Manage-View wenn im Manage-Modus
            if self.current_mode == 'manage' and hasattr(self, 'question_manager_view'):
                self.question_manager_view.load_questions(self.questions)
            
            # Status-Bar entfernt
            messagebox.showinfo("Erfolg", f"{len(self.questions)} Fragen erfolgreich geladen!")
            
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Laden der Fragen:\n{str(e)}")
    
    def switch_mode(self, mode: str):
        """Wechselt zwischen Modi"""
        if mode == self.current_mode:
            return
        
        # Exam-Countdown stoppen bei Moduswechsel
        if hasattr(self, '_exam_timer_id') and self._exam_timer_id:
            try:
                self.after_cancel(self._exam_timer_id)
            except:
                pass
            self._exam_timer_id = None
        
        # Session-Timer stoppen und Startzeit merken (Session läuft weiter!)
        if hasattr(self, 'quiz_view') and self.quiz_view:
            if hasattr(self.quiz_view, 'session_start_time') and self.quiz_view.session_start_time:
                self._session_start_time_backup = self.quiz_view.session_start_time
            self.quiz_view.stop_session_timer()
        
        # Cleanup alter Modus
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        self.current_mode = mode
        
        if mode == 'quiz':
            self._setup_quiz_mode()
        elif mode == 'memory':
            self._setup_memory_mode()
        elif mode == 'manage':
            self._setup_manage_mode()
        elif mode == 'statistics':
            self._setup_statistics_mode()
        elif mode == 'exam':
            self._setup_exam_mode()
    
    def _setup_quiz_mode(self):
        """Richtet Quiz-Modus ein"""
        self.quiz_view = QuizView(
            self.content_frame,
            self.event_bus,
            theme_mode=self.theme.mode,
            font_size=getattr(self, 'font_size', 10),
            single_choice_mode=getattr(self, 'single_choice_mode', True),
            keybindings=getattr(self, 'keybindings', None)
        )
        
        # Wenn Controller bereits existiert, behalte ihn (Position bleibt erhalten)
        if not self.quiz_controller:
            self.quiz_controller = QuizController(self.event_bus)
        
        # Lade gespeicherte Favoriten in den Controller (falls beim Start geladen)
        if hasattr(self, '_loaded_favorites') and self._loaded_favorites:
            self.quiz_controller.favorites = self._loaded_favorites
        
        self.quiz_view.on_answer_submit = self._on_quiz_answer_submit
        self.quiz_view.on_next_question = self._on_quiz_next
        self.quiz_view.on_prev_question = self._on_quiz_previous
        self.quiz_view.on_jump_to_question = self._on_quiz_jump
        self.quiz_view.on_filter_changed = self._on_filter_changed
        self.quiz_view.on_random_changed = self._on_random_changed
        self.quiz_view.on_shuffle_changed = self._on_shuffle_changed
        self.quiz_view.on_favorite_clicked = self._on_favorite_clicked
        self.quiz_view.on_save_highlights = self._on_save_highlights
        self.quiz_view.on_edit_question = self._on_edit_question_from_quiz
        
        # Starte Quiz nur wenn noch nicht gestartet
        if self.questions and not self.quiz_controller.current_quiz:
            self.quiz_controller.start_quiz(
                self.questions,
                mode='sequential',
                shuffle_options=False
            )
        
        # Aktualisiere View (zeigt aktuelle Position)
        if self.quiz_controller.current_quiz:
            self._update_quiz_view()
            # Aktualisiere Unbeantwortet-Zähler
            self._update_unanswered_count()
            
            # Stelle Session-Score wieder her
            if self.quiz_controller.current_session:
                score = self.quiz_controller.get_score()
                self.quiz_view.update_score(score['correct'], score['total'], score['accuracy'])
            
            # Stelle Session-Timer wieder her (oder starte neuen)
            if hasattr(self, '_session_start_time_backup') and self._session_start_time_backup:
                self.quiz_view.session_start_time = self._session_start_time_backup
                self.quiz_view._update_session_time()
            elif not self.quiz_view.session_timer_id:
                self.quiz_view.start_session_timer()
        
        # Status-Bar entfernt
    
    def _setup_memory_mode(self):
        """Richtet Memory-Spiel-Modus ein"""
        self.memory_view = MemoryView(self.content_frame, theme_mode=self.theme.mode)
        self.memory_controller = MemoryController()
        self.memory_controller.load_questions(self.questions)
        
        # Callbacks
        self.memory_view.on_new_round = self._on_memory_new_round
        self.memory_view.on_grid_changed = self._on_memory_grid_changed
        self.memory_view.on_game_complete = self._on_memory_game_complete
        
        # Starte erste Runde
        self._start_memory_round()
    
    def _setup_manage_mode(self):
        """Richtet Fragen-Verwaltungs-Modus ein"""
        from src.views.question_manager_view import QuestionManagerView
        
        self.manager_view = QuestionManagerView(self.content_frame, theme_mode=self.theme.mode)
        self.manager_view.load_questions(self.questions)
        
        # Callbacks
        self.manager_view.on_create_question = self.create_new_question
        self.manager_view.on_edit_question = self._on_edit_question
        self.manager_view.on_delete_question = self._on_delete_question
        self.manager_view.on_delete_all_questions = self._on_delete_all_questions
        
        # Status-Bar entfernt
    
    def _on_edit_question_from_quiz(self, question):
        """Bearbeitet eine Frage aus dem Quiz-Modus (verwendet einfachen Edit-Dialog)"""
        from src.views.question_edit_dialog import QuestionEditDialog
        
        def on_save(updated_question):
            """Callback wenn Frage gespeichert wird"""
            # Markiere als händisch korrigiert
            updated_question.manually_corrected = True
            
            # Finde und ersetze Frage in der Liste
            for i, q in enumerate(self.questions):
                if q.id == updated_question.id:
                    self.questions[i] = updated_question
                    break
            
            # Speichere questions.json
            self._save_questions()
            
            # Aktualisiere Quiz-View
            if self.quiz_controller and self.quiz_controller.current_quiz:
                # Aktualisiere die Frage im laufenden Quiz
                current_index = self.quiz_controller.current_quiz.current_index
                self.quiz_controller.current_quiz.questions[current_index] = updated_question
                
                # Aktualisiere Anzeige
                self._update_quiz_view()
        
        # Öffne Edit-Dialog
        dialog = QuestionEditDialog(
            self,
            question=question,
            on_save_callback=on_save,
            theme_mode=self.theme.mode,
            font_size=self.font_size
        )
        self.wait_window(dialog)
    
    def _on_edit_question(self, question):
        """Bearbeitet eine Frage"""
        from src.views.question_editor import QuestionEditorDialog
        import shutil
        
        modules = list(set(q.module for q in self.questions if q.module))
        dialog = QuestionEditorDialog(self, question=question, all_modules=modules, theme=self.theme)
        self.wait_window(dialog)
        
        if dialog.result:
            # Screenshots speichern falls vorhanden
            if hasattr(dialog.result, 'screenshot_sources') and dialog.result.screenshot_sources:
                screenshots_dir = get_data_path("screenshots")
                os.makedirs(screenshots_dir, exist_ok=True)
                
                # Lösche alte Screenshots dieser Frage
                import glob
                old_screenshots = glob.glob(os.path.join(screenshots_dir, f"question_{dialog.result.id}_*.png"))
                for old_file in old_screenshots:
                    try:
                        os.remove(old_file)
                    except:
                        pass
                
                # Speichere neue Screenshots
                for idx, source_path in enumerate(dialog.result.screenshot_sources):
                    dest_path = os.path.join(screenshots_dir, f"question_{dialog.result.id}_{idx+1}.png")
                    try:
                        shutil.copy2(source_path, dest_path)
                        print(f"Screenshot {idx+1} gespeichert: {dest_path}")
                    except Exception as e:
                        print(f"Fehler beim Speichern von Screenshot {idx+1}: {e}")
            
            # Markiere als händisch korrigiert
            dialog.result.manually_corrected = True
            
            # Finde und ersetze Frage
            for i, q in enumerate(self.questions):
                if q.id == question.id:
                    self.questions[i] = dialog.result
                    break
            
            # Speichern
            self._save_questions()
            
            # View aktualisieren
            if hasattr(self, 'manager_view'):
                self.manager_view.load_questions(self.questions)
            
            # WICHTIG: Aktualisiere auch das laufende Quiz falls vorhanden
            if self.quiz_controller and self.quiz_controller.current_quiz:
                # Aktualisiere die Frage in-place im laufenden Quiz (ohne Neustart)
                for i, q in enumerate(self.quiz_controller.current_quiz.questions):
                    if q.id == dialog.result.id:
                        self.quiz_controller.current_quiz.questions[i] = dialog.result
                        break
                
                # Aktualisiere Quiz-View falls sichtbar
                if hasattr(self, 'quiz_view') and self.current_mode == 'quiz':
                    self._update_quiz_view()
            
            messagebox.showinfo("Erfolg", "Frage wurde aktualisiert!")
    
    def _on_delete_all_questions(self):
        """Löscht ALLE Fragen aus der Datenbank"""
        if not self.questions:
            return
        
        count = len(self.questions)
        
        # Hier eine Bestätigung, da es ALLE Fragen betrifft
        if not messagebox.askyesno("Alle Fragen löschen",
                                    f"Alle {count} Fragen unwiderruflich löschen?"):
            return
        
        self.questions.clear()
        self._save_questions()
        
        # View aktualisieren
        if hasattr(self, 'manager_view'):
            self.manager_view.load_questions(self.questions)
        
        # Quiz zurücksetzen falls aktiv
        if self.quiz_controller:
            self.quiz_controller.reset_quiz()
    
    def _on_delete_question(self, question):
        """Löscht eine Frage (ohne Bestätigungsdialog)"""
        # Entferne aus Liste
        self.questions = [q for q in self.questions if q.id != question.id]
        
        # Speichern
        self._save_questions()
        
        # View aktualisieren
        if hasattr(self, 'manager_view'):
            self.manager_view.load_questions(self.questions)
    
    def _setup_statistics_mode(self):
        """Richtet Statistik-Modus ein"""
        # Erstelle View immer neu (da content_frame bei switch_mode geleert wird)
        self.statistics_view = StatisticsViewV32(self.content_frame, self.event_bus, self.statistics_controller, self.questions)
        
        # Verbinde Callbacks
        self.statistics_view.on_filter_applied = self._on_statistics_filter_applied
        self.statistics_view.on_jump_to_question = self._on_quiz_jump
        self.statistics_view.on_session_reset = self._on_session_reset
        self.statistics_view.on_all_reset = self._on_all_reset
        
        # Initiale Aktualisierung
        self.statistics_view._update_all_statistics()
        
        stats = self.statistics_controller.get_overall_statistics()
        module_stats = self.statistics_controller.get_module_statistics()
        
        # Erweiterte Statistiken (aus Original)
        answer_options = self.statistics_controller.get_answer_option_stats(self.questions)
        weak_questions = self.statistics_controller.get_weak_questions()
        weak_details = self.statistics_controller.get_weak_question_details(self.questions)
        
        self.statistics_view.update_view({
            'overall': stats,
            'modules': module_stats,
            'accuracy_trend': [],
            'improvement': 0.0,
            'answer_options': answer_options,
            'weak_questions': len(weak_questions),
            'weak_details': weak_details
        })
        
        # Aktualisiere auch Live-Stats falls Quiz läuft
        if self.quiz_controller and self.quiz_controller.current_session:
            self._update_live_statistics()
        
        # Status-Bar entfernt
    
    def _setup_exam_mode(self):
        """Richtet Exam-Modus ein - zeigt Exam Options Dialog"""
        if not self.questions:
            messagebox.showwarning("Keine Fragen", "Bitte laden Sie zuerst Fragen.")
            self.mode_var.set('quiz')
            self.current_mode = 'quiz'
            self._setup_quiz_mode()
            return
        
        # Zeige Info-Screen im Content-Bereich
        from src.ui.modern_theme import ModernTheme
        theme = ModernTheme(self.theme.mode)
        colors = theme.colors
        
        info_frame = tk.Frame(self.content_frame, bg=colors['bg_primary'])
        info_frame.pack(fill=tk.BOTH, expand=True)
        
        # Exam-Info anzeigen
        tk.Label(info_frame, text="📝 EXAMEN-MODUS",
                 font=("Consolas", 20, "bold"),
                 bg=colors['bg_primary'], fg=colors['accent_primary']).pack(pady=(40, 10))
        
        tk.Label(info_frame, text="Konfiguriere deine Prüfung und starte ein Exam.",
                 font=("Consolas", 12),
                 bg=colors['bg_primary'], fg=colors['text_secondary']).pack(pady=(0, 5))
        
        # Aktives Exam anzeigen falls vorhanden
        if hasattr(self, '_active_exam') and self._active_exam:
            exam = self._active_exam
            exam_idx = exam.get('selected_exam_index', 0) + 1
            total_exams = exam.get('total_exams', 1)
            q_count = len(exam.get('selected_exam_indices', []))
            time_min = exam.get('time_minutes', 0)
            pass_score = exam.get('pass_score', 750)
            
            active_frame = tk.Frame(info_frame, bg=colors['bg_secondary'], relief=tk.RIDGE, borderwidth=2)
            active_frame.pack(pady=20, padx=40, fill=tk.X)
            
            tk.Label(active_frame, text=f"Aktives Exam: Exam {exam_idx} von {total_exams}",
                     font=("Consolas", 14, "bold"),
                     bg=colors['bg_secondary'], fg=colors['accent_info']).pack(pady=(15, 5))
            tk.Label(active_frame, text=f"{q_count} Fragen  |  {time_min} Min  |  Pass Score: {pass_score}/1000",
                     font=("Consolas", 11),
                     bg=colors['bg_secondary'], fg=colors['text_primary']).pack(pady=(0, 5))
            
            # Fortsetzen-Button
            tk.Button(active_frame, text="▶ Exam fortsetzen",
                      font=("Consolas", 12, "bold"),
                      bg=colors['accent_success'], fg='white',
                      relief=tk.FLAT, cursor='hand2',
                      padx=20, pady=8,
                      command=self._resume_exam).pack(pady=(5, 15))
        
        # Neues Exam starten Button
        tk.Button(info_frame, text="🆕 Neues Exam konfigurieren",
                  font=("Consolas", 14, "bold"),
                  bg=colors['accent_info'], fg='white',
                  relief=tk.FLAT, cursor='hand2',
                  padx=30, pady=12,
                  command=self._show_exam_dialog).pack(pady=20)
        
        # Statistik-Info
        total_q = len(self.questions)
        tk.Label(info_frame, text=f"Verfügbare Fragen: {total_q}",
                 font=("Consolas", 10),
                 bg=colors['bg_primary'], fg=colors['text_tertiary']).pack(pady=(20, 0))
    
    def _show_exam_dialog(self):
        """Zeigt den Exam Options Dialog"""
        def on_exam_start(config):
            self._start_exam(config)
        
        ExamOptionsDialog(
            self,
            total_questions=len(self.questions),
            theme_mode=self.theme.mode,
            font_size=getattr(self, 'font_size', 10),
            on_start=on_exam_start
        )
    
    def _start_exam(self, config):
        """Startet ein Exam mit der gegebenen Konfiguration"""
        import random
        
        # Speichere aktive Exam-Konfiguration
        self._active_exam = config
        
        # Hole die Fragen für das ausgewählte Exam
        indices = config['selected_exam_indices']
        exam_questions = [self.questions[i] for i in indices if i < len(self.questions)]
        
        # Mische die Fragen
        random.shuffle(exam_questions)
        
        # Wechsle zum Quiz-Modus mit den Exam-Fragen
        self.current_mode = 'quiz'
        self.mode_var.set('quiz')
        
        # Cleanup
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Erstelle Quiz-View mit Exam-Modus
        self.quiz_view = QuizView(
            self.content_frame,
            self.event_bus,
            theme_mode=self.theme.mode,
            font_size=getattr(self, 'font_size', 10),
            single_choice_mode=getattr(self, 'single_choice_mode', True),
            keybindings=getattr(self, 'keybindings', None)
        )
        
        # Verbinde Callbacks
        self.quiz_view.on_answer_submit = self._on_quiz_answer_submit
        self.quiz_view.on_next_question = self._on_quiz_next
        self.quiz_view.on_prev_question = self._on_quiz_previous
        self.quiz_view.on_jump_to_question = self._on_quiz_jump
        self.quiz_view.on_filter_changed = self._on_filter_changed
        self.quiz_view.on_random_changed = self._on_random_changed
        self.quiz_view.on_shuffle_changed = self._on_shuffle_changed
        self.quiz_view.on_favorite_clicked = self._on_favorite_clicked
        self.quiz_view.on_save_highlights = self._on_save_highlights
        self.quiz_view.on_edit_question = self._on_edit_question_from_quiz
        
        # Erstelle neuen QuizController für Exam
        self.quiz_controller = QuizController(self.event_bus)
        self.quiz_controller.start_quiz(
            exam_questions,
            mode='sequential',
            shuffle_options=False
        )
        
        # Aktualisiere View
        self._update_quiz_view()
        self._update_unanswered_count()
        
        # Starte Exam-Countdown-Timer
        time_seconds = config['time_minutes'] * 60
        self._exam_time_remaining = time_seconds
        self._exam_allow_answers = config.get('allow_viewing_answers', True)
        self._exam_pass_score = config.get('pass_score', 750)
        
        # Setze Exam-Info in Progress-Bereich
        exam_idx = config['selected_exam_index'] + 1
        total_exams = config['total_exams']
        self.quiz_view.progress_label.config(
            text=f"Exam {exam_idx}/{total_exams} — Frage 1/{len(exam_questions)}"
        )
        
        # Füge "Exam beenden" Button zum Progress-Bereich hinzu
        exam_btn_frame = ttk.Frame(self.quiz_view.main_frame)
        exam_btn_frame.pack(fill=tk.X, pady=(5, 0))
        
        finish_btn = tk.Button(
            exam_btn_frame, text="🏁 Exam beenden",
            font=("Consolas", 10, "bold"),
            bg=self.theme.colors['accent_error'], fg='white',
            relief=tk.FLAT, cursor='hand2',
            padx=15, pady=4,
            command=lambda: self._finish_exam(time_expired=False)
        )
        finish_btn.pack(side=tk.RIGHT, padx=5)
        
        # Exam-Info Label
        tk.Label(exam_btn_frame,
                 text=f"📝 Exam {exam_idx}/{total_exams}  |  Pass Score: {config['pass_score']}/1000  |  Zeit: {config['time_minutes']} Min",
                 font=("Consolas", 9),
                 bg=self.theme.colors['bg_primary'],
                 fg=self.theme.colors['accent_info']).pack(side=tk.LEFT, padx=5)
        
        # Starte Countdown-Timer (ersetzt den normalen Session-Timer)
        self._start_exam_countdown()
    
    def _start_exam_countdown(self):
        """Startet den Exam-Countdown-Timer"""
        self._update_exam_countdown()
    
    def _update_exam_countdown(self):
        """Aktualisiert den Countdown-Timer"""
        if not hasattr(self, '_exam_time_remaining') or self._exam_time_remaining is None:
            return
        
        # Prüfe ob View noch existiert
        try:
            if not hasattr(self, 'quiz_view') or not self.quiz_view:
                return
            if not self.quiz_view.session_time_label.winfo_exists():
                return
        except:
            return
        
        remaining = self._exam_time_remaining
        
        if remaining <= 0:
            # Zeit abgelaufen!
            self.quiz_view.session_time_label.config(
                text="⏰ ZEIT ABGELAUFEN!", foreground="#FF0000"
            )
            self._finish_exam(time_expired=True)
            return
        
        # Formatiere Zeit
        hours = remaining // 3600
        minutes = (remaining % 3600) // 60
        seconds = remaining % 60
        
        if hours > 0:
            time_str = f"⏱ {hours}:{minutes:02d}:{seconds:02d}"
        else:
            time_str = f"⏱ {minutes:02d}:{seconds:02d}"
        
        # Farbe basierend auf verbleibender Zeit
        if remaining <= 60:
            color = "#FF0000"  # Rot - letzte Minute
        elif remaining <= 300:
            color = "#FFA500"  # Orange - letzte 5 Minuten
        else:
            color = "#00D9FF"  # Cyan - normal
        
        self.quiz_view.session_time_label.config(text=time_str, foreground=color)
        
        self._exam_time_remaining -= 1
        self._exam_timer_id = self.after(1000, self._update_exam_countdown)
    
    def _finish_exam(self, time_expired=False):
        """Beendet das Exam und zeigt Ergebnis"""
        # Stoppe Timer
        if hasattr(self, '_exam_timer_id') and self._exam_timer_id:
            try:
                self.after_cancel(self._exam_timer_id)
            except:
                pass
            self._exam_timer_id = None
        
        if not self.quiz_controller or not self.quiz_controller.current_session:
            return
        
        session = self.quiz_controller.current_session
        total = session.questions_answered
        correct = session.correct_answers
        wrong = session.wrong_answers
        
        # Berechne Score (0-1000 Skala)
        if total > 0:
            score_1000 = int((correct / total) * 1000)
        else:
            score_1000 = 0
        
        pass_score = getattr(self, '_exam_pass_score', 750)
        passed = score_1000 >= pass_score
        
        # Speichere Exam-Ergebnis in Historie
        self._save_exam_result(total, correct, wrong, score_1000, pass_score, passed, time_expired)
        
        # Zeige Ergebnis-Dialog
        self._show_exam_result(total, correct, wrong, score_1000, pass_score, passed, time_expired)
    
    def _show_exam_result(self, total, correct, wrong, score, pass_score, passed, time_expired):
        """Zeigt das Exam-Ergebnis in einem Dialog"""
        from src.ui.modern_theme import ModernTheme
        theme = ModernTheme(self.theme.mode)
        colors = theme.colors
        
        dialog = tk.Toplevel(self)
        dialog.title("Exam Ergebnis")
        dialog.geometry("500x400")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(bg=colors['bg_primary'])
        
        # Dunkle Titelleiste
        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetParent(dialog.winfo_id())
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 20, ctypes.byref(ctypes.c_int(1)), ctypes.sizeof(ctypes.c_int)
            )
        except:
            pass
        
        # Ergebnis
        if passed:
            result_text = "✅ BESTANDEN"
            result_color = colors['accent_success']
        else:
            result_text = "❌ NICHT BESTANDEN"
            result_color = colors['accent_error']
        
        tk.Label(dialog, text=result_text,
                 font=("Consolas", 24, "bold"),
                 bg=colors['bg_primary'], fg=result_color).pack(pady=(30, 10))
        
        if time_expired:
            tk.Label(dialog, text="(Zeit abgelaufen)",
                     font=("Consolas", 11),
                     bg=colors['bg_primary'], fg=colors['accent_warning']).pack()
        
        # Score
        tk.Label(dialog, text=f"Score: {score} / 1000",
                 font=("Consolas", 18, "bold"),
                 bg=colors['bg_primary'], fg=colors['text_primary']).pack(pady=(20, 5))
        
        tk.Label(dialog, text=f"Pass Score: {pass_score} / 1000",
                 font=("Consolas", 12),
                 bg=colors['bg_primary'], fg=colors['text_tertiary']).pack()
        
        # Details
        details_frame = tk.Frame(dialog, bg=colors['bg_secondary'], relief=tk.RIDGE, borderwidth=1)
        details_frame.pack(pady=20, padx=30, fill=tk.X)
        
        accuracy = (correct / total * 100) if total > 0 else 0
        
        for label, value, color in [
            ("Richtig:", str(correct), colors['accent_success']),
            ("Falsch:", str(wrong), colors['accent_error']),
            ("Gesamt:", str(total), colors['text_primary']),
            ("Genauigkeit:", f"{accuracy:.1f}%", colors['accent_info']),
        ]:
            row = tk.Frame(details_frame, bg=colors['bg_secondary'])
            row.pack(fill=tk.X, padx=15, pady=3)
            tk.Label(row, text=label, font=("Consolas", 11, "bold"),
                     bg=colors['bg_secondary'], fg=colors['text_primary']).pack(side=tk.LEFT)
            tk.Label(row, text=value, font=("Consolas", 11),
                     bg=colors['bg_secondary'], fg=color).pack(side=tk.RIGHT)
        
        # Schließen-Button
        tk.Button(dialog, text="Schließen",
                  font=("Consolas", 12),
                  bg=colors['accent_info'], fg='white',
                  relief=tk.FLAT, cursor='hand2',
                  padx=25, pady=8,
                  command=dialog.destroy).pack(pady=(10, 0))
        
        # Zentriere Dialog
        dialog.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 500) // 2
        y = self.winfo_y() + (self.winfo_height() - 400) // 2
        dialog.geometry(f"+{x}+{y}")
        
        # Lösche aktives Exam
        self._active_exam = None
        self._exam_time_remaining = None
    
    def _save_exam_result(self, total, correct, wrong, score, pass_score, passed, time_expired):
        """Speichert ein Exam-Ergebnis in data/exam_history.json"""
        from datetime import datetime
        
        exam_path = get_data_path(os.path.join('data', 'exam_history.json'))
        os.makedirs(os.path.dirname(exam_path), exist_ok=True)
        
        # Lade existierende Historie
        history = []
        if os.path.exists(exam_path):
            try:
                with open(exam_path, 'r', encoding='utf-8') as f:
                    history = json.load(f)
            except:
                history = []
        
        # Exam-Config Infos
        exam_config = getattr(self, '_active_exam', {}) or {}
        exam_idx = exam_config.get('selected_exam_index', 0) + 1
        total_exams = exam_config.get('total_exams', 1)
        questions_per_exam = exam_config.get('questions_per_exam', total)
        time_minutes = exam_config.get('time_minutes', 0)
        
        # Neues Ergebnis
        result = {
            'timestamp': datetime.now().isoformat(),
            'exam_number': exam_idx,
            'total_exams': total_exams,
            'questions_total': total,
            'questions_correct': correct,
            'questions_wrong': wrong,
            'score': score,
            'pass_score': pass_score,
            'passed': passed,
            'time_expired': time_expired,
            'time_allowed_minutes': time_minutes,
            'accuracy': round((correct / total * 100) if total > 0 else 0, 1)
        }
        
        history.append(result)
        
        # Speichere (behalte letzte 100 Ergebnisse)
        if len(history) > 100:
            history = history[-100:]
        
        try:
            with open(exam_path, 'w', encoding='utf-8') as f:
                json.dump(history, f, indent=2, ensure_ascii=False)
            print(f"Exam-Ergebnis gespeichert: {'BESTANDEN' if passed else 'NICHT BESTANDEN'} ({score}/1000)")
        except Exception as e:
            print(f"Fehler beim Speichern des Exam-Ergebnisses: {e}")
    
    def _load_exam_history(self):
        """Lädt die Exam-Historie aus data/exam_history.json"""
        exam_path = get_data_path(os.path.join('data', 'exam_history.json'))
        if os.path.exists(exam_path):
            try:
                with open(exam_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def _resume_exam(self):
        """Setzt ein aktives Exam fort (wechselt zum Quiz-Modus)"""
        if hasattr(self, '_active_exam') and self._active_exam:
            self.mode_var.set('quiz')
            self.current_mode = 'quiz'
            # Cleanup
            for widget in self.content_frame.winfo_children():
                widget.destroy()
            self._setup_quiz_mode()
    
    def _update_quiz_view(self):
        """Aktualisiert Quiz-View"""
        if not self.quiz_controller:
            return
        
        question = self.quiz_controller.get_current_question()
        
        if question:
            self.quiz_view.display_question(question)
            
            # Lade Markierungen für diese Frage
            highlights = self.highlight_controller.get_highlights(str(question.id))
            self.quiz_view.load_highlights(highlights)
            
            # Navigation aktivieren/deaktivieren
            self.quiz_view.enable_navigation(
                prev=self.quiz_controller.can_go_previous(),
                next=self.quiz_controller.can_go_next()
            )
            
            # Favoriten-Button aktualisieren
            is_favorite = self.quiz_controller.is_favorite(str(question.id))
            self.quiz_view.update_favorite_button(is_favorite)
        
        progress = self.quiz_controller.get_progress()
        current = progress['current_index'] + 1  # 1-basiert für Anzeige
        total = progress['total_questions']
        self.quiz_view.update_progress(current, total)
        
        score = self.quiz_controller.get_score()
        self.quiz_view.update_score(score['correct'], score['total'], score['accuracy'])
        
        # Aktualisiere Unbeantwortet-Zähler
        self._update_unanswered_count()
    
    def _update_unanswered_count(self):
        """Aktualisiert den Unbeantwortet-Zähler"""
        if not self.questions or not hasattr(self, 'quiz_view'):
            return
        
        # Zähle unbeantwortete Fragen über alle Sessions
        all_question_ids = [str(q.id) for q in self.questions]
        unanswered_ids = self.statistics_controller.get_unanswered_questions(all_question_ids)
        unanswered_count = len(unanswered_ids)
        
        self.quiz_view.update_unanswered_count(unanswered_count)
        
        self.quiz_view.enable_navigation(
            prev=self.quiz_controller.can_go_previous(),
            next=self.quiz_controller.can_go_next()
        )
    
    def _start_memory_round(self):
        """Startet eine neue Memory-Runde"""
        if not self.memory_controller or not self.memory_view:
            return
        
        card_data = self.memory_controller.start_new_round()
        self.memory_view.setup_game(card_data)
        self.memory_view.update_round(self.memory_controller.current_round)
    
    def _on_memory_new_round(self):
        """Callback für neue Memory-Runde"""
        self._start_memory_round()
    
    def _on_memory_grid_changed(self, grid_key: str):
        """Callback wenn Grid-Größe geändert wird"""
        if self.memory_controller:
            self.memory_controller.set_grid_size(grid_key)
            self._start_memory_round()
    
    def _on_memory_game_complete(self, matches: int, attempts: int):
        """Callback wenn alle Paare gefunden wurden"""
        if self.memory_controller:
            self.memory_controller.on_round_complete(matches, attempts)
    
    def _on_quiz_answer_submit(self, answers: List[str]):
        """Callback für Quiz-Antwort"""
        if not self.quiz_controller:
            return
        
        # Hole Frage VOR dem Submit (da current_question sich ändern könnte)
        question = self.quiz_controller.get_current_question()
        if not question:
            return
        
        # Submit Antwort
        is_correct = self.quiz_controller.submit_answer(answers)
        
        # Erfasse Antwort in Statistiken (für Schwachstellen-Analyse)
        self.statistics_controller.record_answer(str(question.id), is_correct)
        
        # Zeige Ergebnis mit korrekten Antworten
        # Im Exam-Modus: Nur anzeigen wenn "Allow Viewing Answers" aktiv
        exam_active = hasattr(self, '_active_exam') and self._active_exam
        allow_answers = getattr(self, '_exam_allow_answers', True)
        
        if not exam_active or allow_answers:
            self.quiz_view.show_result(is_correct, question.correct_answers)
        else:
            # Nur Richtig/Falsch anzeigen, keine Details
            self.quiz_view.show_result_minimal(is_correct)
        
        # Aktualisiere nur Score, NICHT die Frage (würde Checkboxen zurücksetzen)
        score = self.quiz_controller.get_score()
        self.quiz_view.update_score(score['correct'], score['total'], score['accuracy'])
        
        # LIVE-TRACKING: Aktualisiere Statistiken sofort (falls Statistik-View aktiv)
        if hasattr(self, 'statistics_view') and self.statistics_view:
            self._update_live_statistics()
    
    def _on_quiz_next(self):
        """Callback für Quiz-Weiter"""
        if not self.quiz_controller:
            return
        
        # Markierungen werden automatisch durch Callback gespeichert
        self._save_settings(self.theme.mode, self.font_size)
        self.update_idletasks()
        
        if self.quiz_controller.next_question():
            self._update_quiz_view()
            # Update Exam-Progress wenn im Exam-Modus
            if hasattr(self, '_active_exam') and self._active_exam:
                quiz = self.quiz_controller.current_quiz
                if quiz:
                    exam_idx = self._active_exam['selected_exam_index'] + 1
                    total_exams = self._active_exam['total_exams']
                    current = quiz.current_index + 1
                    total = len(quiz.questions)
                    self.quiz_view.progress_label.config(
                        text=f"Exam {exam_idx}/{total_exams} — Frage {current}/{total}"
                    )
        else:
            # Exam-Modus: Zeige Exam-Ergebnis
            if hasattr(self, '_active_exam') and self._active_exam:
                self._finish_exam(time_expired=False)
            else:
                self._show_quiz_results()
    
    def _on_quiz_previous(self):
        """Callback für Quiz-Zurück"""
        if not self.quiz_controller:
            return
        
        # Markierungen werden automatisch durch Callback gespeichert
        self._save_settings(self.theme.mode, self.font_size)
        self.update_idletasks()
        
        if self.quiz_controller.previous_question():
            self.quiz_view.clear_result()
            self._update_quiz_view()
    
    def _on_quiz_jump(self, question_number: int):
        """Callback für Sprung zu Frage"""
        if self.quiz_controller and self.quiz_controller.current_quiz:
            # Finde Index der Frage innerhalb der AKTUELLEN Quiz-Fragenliste
            for i, q in enumerate(self.quiz_controller.current_quiz.questions):
                if q.question_number == question_number:
                    self.quiz_controller.go_to_question(i)
                    self._update_quiz_view()
                    return
            
            # Frage nicht im aktuellen Quiz gefunden
            messagebox.showwarning("Nicht gefunden",
                                    f"Frage #{question_number} ist nicht im aktuellen Quiz enthalten.")
    
    def _on_filter_changed(self, filter_mode: str):
        """Callback für Filter-Änderung"""
        if not self.quiz_controller:
            return
        
        from src.core.question_filter import QuestionFilter
        
        # Verwende self.questions direkt (bereits geladen)
        all_questions = self.questions.copy()
        
        if not all_questions:
            print("Keine Fragen geladen!")
            return
        
        # Wende Filter an
        filtered_questions = QuestionFilter.apply_filter(
            all_questions,
            filter_mode,
            self.quiz_controller.favorites,
            self.statistics_controller.question_stats
        )
        
        if not filtered_questions:
            from tkinter import messagebox
            messagebox.showinfo("Keine Fragen", f"Keine Fragen für Filter '{filter_mode}' gefunden.")
            return
        
        # Wechsle Fragen OHNE Session zurückzusetzen
        self.quiz_controller.change_questions(
            filtered_questions,
            mode='random' if self.quiz_controller.random_mode else 'sequential',
            shuffle_options=self.quiz_controller.shuffle_answers
        )
        self._update_quiz_view()
    
    def _on_random_changed(self, enabled: bool):
        """Callback für Random-Modus"""
        if self.quiz_controller:
            self.quiz_controller.set_random_mode(enabled)
            # Quiz neu starten mit neuem Modus - verwende aktuelle gefilterte Fragen, Session bleibt
            current_questions = self.quiz_controller.current_quiz.questions if self.quiz_controller.current_quiz else self.questions
            self.quiz_controller.change_questions(
                current_questions,
                mode='random' if enabled else 'sequential',
                shuffle_options=self.quiz_controller.shuffle_answers
            )
            self._update_quiz_view()
            print(f"Random-Modus: {'aktiviert' if enabled else 'deaktiviert'}")
    
    def _on_shuffle_changed(self, enabled: bool):
        """Callback für Shuffle-Modus"""
        if self.quiz_controller:
            self.quiz_controller.set_shuffle_answers(enabled)
            print(f"Shuffle-Modus: {'aktiviert' if enabled else 'deaktiviert'}")
    
    def _on_favorite_clicked(self):
        """Callback für Favoriten-Button"""
        if not self.quiz_controller:
            return
        
        question = self.quiz_controller.get_current_question()
        if question:
            is_favorite = self.quiz_controller.toggle_favorite(str(question.id))
            self.quiz_view.update_favorite_button(is_favorite)
            self._save_favorites()
            print(f"Frage {question.question_number} {'zu Favoriten hinzugefügt' if is_favorite else 'aus Favoriten entfernt'}")
    
    def _update_live_statistics(self):
        """Aktualisiert Live-Statistiken während des Quiz"""
        if not self.quiz_controller:
            return
        
        # Hole aktuelle Session (noch nicht beendet)
        session = self.quiz_controller.current_session
        if session and session.questions_answered > 0:
            # Debug: Zeige Session-Info
            print(f"Live-Stats: {session.correct_answers} richtig, {session.wrong_answers} falsch, {session.questions_answered} gesamt")
            
            # Aktualisiere View nur wenn sie existiert
            if hasattr(self, 'statistics_view') and self.statistics_view:
                # Erstelle Live-Statistik-Daten direkt
                total = session.questions_answered
                correct = session.correct_answers
                accuracy = (correct / total * 100) if total > 0 else 0.0
                
                live_stats = {
                    'total_questions': total,
                    'correct_answers': correct,
                    'accuracy': accuracy
                }
                
                module_stats = session.module_performance
                
                # Aktualisiere View mit Live-Daten
                if hasattr(self.statistics_view, 'update_live_stats'):
                    self.statistics_view.update_live_stats(live_stats, module_stats)
                    print("Live-Stats aktualisiert!")
    
    def _on_session_reset(self):
        """Callback wenn Session im Analytics-Tab zurückgesetzt wird"""
        if self.quiz_controller:
            from src.models.session import Session
            self.quiz_controller.current_session = Session()
            self._session_start_time_backup = None
            print("Quiz-Session zurückgesetzt (über Analytics)")
    
    def _on_all_reset(self):
        """Callback wenn alle Statistiken gelöscht werden"""
        self._on_session_reset()
        self._save_statistics()
        print("Alle Statistiken gelöscht (über Analytics)")
    
    def _save_current_session(self):
        """Speichert die aktuelle Session in die Gesamtstatistik (beim Beenden)"""
        if not self.quiz_controller:
            return
        
        session = self.quiz_controller.current_session
        if session and session.is_active() and session.questions_answered > 0:
            session.end_session()
            self.statistics_controller.add_session(session)
            self._save_statistics()
            print(f"✅ Session gespeichert: {session.questions_answered} Fragen, {session.correct_answers} richtig")
    
    def _show_quiz_results(self):
        """Zeigt Quiz-Ergebnisse"""
        if not self.quiz_controller:
            return
        
        # Speichere Session (falls noch nicht gespeichert)
        self._save_current_session()
        
        score = self.quiz_controller.get_score()
        stats = self.quiz_controller.get_session_statistics()
        
        result_text = f"""
Quiz abgeschlossen!

Ergebnis: {score['correct']}/{score['total']} ({score['accuracy']:.1f}%)
Ø Zeit pro Frage: {stats['avg_time_per_question']:.1f}s

Möchtest du das Quiz wiederholen?
"""
        
        if messagebox.askyesno("Quiz beendet", result_text):
            self._session_start_time_backup = None
            self.quiz_controller.start_quiz(self.questions.copy(), mode='sequential')
            self._update_quiz_view()
    
    def _on_statistics_filter_applied(self, filter_type: str):
        """Callback für Statistics-Tab Filter"""
        if not self.questions:
            return
        
        # Hole alle Fragen-IDs
        all_question_ids = [str(q.id) for q in self.questions]
        
        # Wende Filter an basierend auf Typ
        filtered_questions = []
        
        if filter_type == "all":
            filtered_questions = self.questions.copy()
        elif filter_type == "unanswered":
            unanswered_ids = self.statistics_controller.get_unanswered_questions(all_question_ids)
            filtered_questions = [q for q in self.questions if str(q.id) in unanswered_ids]
        elif filter_type == "rarely_answered":
            rarely_ids = self.statistics_controller.get_rarely_answered_questions(all_question_ids, max_attempts=1)
            filtered_questions = [q for q in self.questions if str(q.id) in rarely_ids]
        elif filter_type == "weak":
            weak_ids = self.statistics_controller.get_weak_questions(min_attempts=2, max_accuracy=50.0)
            filtered_questions = [q for q in self.questions if str(q.id) in weak_ids]
        elif filter_type == "correct":
            correct_ids = self.statistics_controller.get_correctly_answered_questions(all_question_ids)
            filtered_questions = [q for q in self.questions if str(q.id) in correct_ids]
        elif filter_type == "incorrect":
            incorrect_ids = self.statistics_controller.get_incorrectly_answered_questions(all_question_ids)
            filtered_questions = [q for q in self.questions if str(q.id) in incorrect_ids]
        
        if not filtered_questions:
            messagebox.showinfo("Keine Fragen", f"Keine Fragen für Filter '{filter_type}' gefunden.")
            return
        
        # Wechsle zum Quiz-Tab und starte mit gefilterten Fragen
        # Setze current_mode auf None damit switch_mode nicht abbricht
        self.current_mode = None
        self.mode_var.set('quiz')
        self.switch_mode('quiz')
        
        if self.quiz_controller:
            self.quiz_controller.start_quiz(
                filtered_questions,
                mode='sequential',
                shuffle_options=False
            )
            self._update_quiz_view()
        
        messagebox.showinfo("Filter angewendet", f"{len(filtered_questions)} Fragen gefunden.")
    
    def _show_timer_dialog(self):
        """Zeigt Timer-Dialog"""
        from src.ui.timer_dialog import TimerDialog
        
        dialog = TimerDialog(self, on_timer_complete=self._on_timer_complete)
        
        # Speichere Dialog-Referenz für Timer-Check
        self.timer_dialog = dialog
    
    def _on_timer_complete(self):
        """Callback wenn Timer abläuft"""
        from src.ui.timer_dialog import TimerReportDialog
        
        # Hole aktuelle Statistiken
        if self.quiz_controller and self.quiz_controller.current_session:
            session = self.quiz_controller.current_session
            score = self.quiz_controller.get_score()
            
            # Berechne Trainingszeit
            if hasattr(self.quiz_view, 'session_start_time') and self.quiz_view.session_start_time:
                import time
                elapsed = int(time.time() - self.quiz_view.session_start_time)
                minutes = elapsed // 60
                seconds = elapsed % 60
                duration = f"{minutes}:{seconds:02d}"
                
                avg_time = elapsed / max(score['total'], 1)
            else:
                duration = "0:00"
                avg_time = 0
            
            stats = {
                'total_answered': score['total'],
                'correct': score['correct'],
                'incorrect': score['total'] - score['correct'],
                'accuracy': score['accuracy'],
                'duration': duration,
                'avg_time_per_question': avg_time
            }
            
            # Zeige Bericht
            TimerReportDialog(self, stats)
        else:
            messagebox.showinfo("Timer abgelaufen", 
                              "Die Zeit ist um! Du hast noch keine Fragen beantwortet.")
    
    def _on_save_highlights(self, question_id: str, highlights_data):
        """Callback zum Speichern von Markierungen"""
        self.highlight_controller.set_highlights(question_id, highlights_data)
    
    def toggle_dark_mode(self):
        """Wechselt zwischen Light und Dark Mode"""
        self.theme.toggle_mode(self)
        
        # Aktualisiere aktuellen Modus
        if self.current_mode:
            self.switch_mode(self.current_mode)
    
    def show_about(self):
        """Zeigt Über-Dialog"""
        about_text = """
🛡️ CYBERQUIZ v3.2.0
Security Training System

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
FEATURES:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
⚡ Event-Driven Architecture
🎨 Cyber-Security Theme
📊 Real-Time Analytics
🔒 Secure Question Management
💾 Persistent Statistics
📷 Screenshot Support

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
© 2026 Alexander Deske
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        messagebox.showinfo("🛡️ About CyberQuiz", about_text)
    
    def _save_statistics(self):
        """Speichert Statistiken in Datei"""
        try:
            import json
            stats_file = get_data_path(os.path.join('data', 'statistics.json'))
            
            # Hole alle Sessions
            sessions_data = []
            for session in self.statistics_controller.sessions:
                sessions_data.append(session.to_dict())
            
            # Erstelle vollständige Statistik-Struktur
            full_stats = {
                'sessions': sessions_data,
                'question_stats': self.statistics_controller.question_stats,
                'daily_stats': self.statistics_controller.daily_stats,
                'favorites': list(self.quiz_controller.favorites) if self.quiz_controller else []
            }
            
            # Speichere in Datei
            with open(stats_file, 'w', encoding='utf-8') as f:
                json.dump(full_stats, f, indent=2, ensure_ascii=False)
            
            print(f"Statistiken gespeichert: {len(sessions_data)} Sessions, {len(self.statistics_controller.question_stats)} Fragen")
        except Exception as e:
            print(f"Fehler beim Speichern der Statistiken: {e}")
    
    def _load_statistics(self):
        """Lädt Statistiken aus Datei"""
        try:
            import json
            stats_file = get_data_path(os.path.join('data', 'statistics.json'))
            
            if not os.path.exists(stats_file):
                print("Keine gespeicherten Statistiken gefunden")
                return
            
            # Lade Statistiken
            with open(stats_file, 'r', encoding='utf-8-sig') as f:
                data = json.load(f)
            
            # Prüfe ob neues Format (mit question_stats) oder altes Format (nur Sessions)
            if isinstance(data, dict) and 'sessions' in data:
                # Neues Format
                sessions_data = data.get('sessions', [])
                self.statistics_controller.question_stats = data.get('question_stats', {})
                self.statistics_controller.daily_stats = data.get('daily_stats', {})
                
                # Lade Favoriten (zwischenspeichern falls quiz_controller noch nicht existiert)
                favorites_data = data.get('favorites', [])
                self._loaded_favorites = set(favorites_data)
                if self.quiz_controller:
                    self.quiz_controller.favorites = self._loaded_favorites
                
                # Erstelle Session-Objekte (ohne record_answer zu triggern)
                for session_dict in sessions_data:
                    session = Session.from_dict(session_dict)
                    self.statistics_controller.sessions.append(session)
                
                print(f"Statistiken geladen: {len(sessions_data)} Sessions, {len(self.statistics_controller.question_stats)} Fragen, {len(favorites_data)} Favoriten")
            else:
                # Altes Format (nur Sessions)
                sessions_data = data if isinstance(data, list) else []
                for session_dict in sessions_data:
                    session = Session.from_dict(session_dict)
                    self.statistics_controller.add_session(session)
                
                print(f"Statistiken geladen (altes Format): {len(sessions_data)} Sessions")
        except Exception as e:
            print(f"Fehler beim Laden der Statistiken: {e}")
    
    def _save_favorites(self):
        """Speichert Favoriten sofort"""
        try:
            import json
            stats_file = get_data_path(os.path.join('data', 'statistics.json'))
            
            # Lade existierende Daten
            data = {}
            if os.path.exists(stats_file):
                with open(stats_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
            
            # Aktualisiere Favoriten
            if self.quiz_controller:
                data['favorites'] = list(self.quiz_controller.favorites)
            
            # Speichere zurück
            with open(stats_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Fehler beim Speichern der Favoriten: {e}")
    
    def create_new_question(self):
        """Erstellt eine neue Frage"""
        from src.views.question_editor import QuestionEditorDialog
        
        # Sammle alle Module
        modules = list(set(q.module for q in self.questions if q.module))
        
        dialog = QuestionEditorDialog(self, all_modules=modules, theme=self.theme)
        self.wait_window(dialog)
        
        if dialog.result:
            # Neue ID vergeben
            max_id = max((q.id for q in self.questions), default=0)
            dialog.result.id = max_id + 1
            dialog.result.question_number = len(self.questions) + 1
            
            # Zur Liste hinzufügen
            self.questions.append(dialog.result)
            
            # Screenshot kopieren falls vorhanden
            if hasattr(dialog.result, 'screenshot_source') and dialog.result.screenshot_source:
                self._copy_screenshot(dialog.result)
            
            # Speichern
            self._save_questions()
            
            messagebox.showinfo("Erfolg", "Frage wurde erstellt!")
    
    def _show_pdf_import(self):
        """Zeigt PDF-Import Dialog"""
        from src.views.pdf_import_dialog import PDFImportDialog
        from src.core.pdf_importer import PDFImporter
        
        # Erstelle Mock DataManager für PDF-Importer
        class MockDataManager:
            def __init__(self, app):
                self.app = app
                self.questions = []
            
            def add_question(self, q_dict):
                """Fügt Frage hinzu (wird vom PDF-Importer aufgerufen)"""
                # Konvertiere Dict zu Question-Objekt
                options = []
                if isinstance(q_dict.get('options'), list):
                    for i, opt_text in enumerate(q_dict['options']):
                        options.append(Option(chr(65 + i), opt_text))
                
                question = Question(
                    id=q_dict.get('id', len(self.app.questions) + 1),
                    question_number=q_dict.get('question_number', len(self.app.questions) + 1),
                    question_text=q_dict.get('question', ''),
                    options=options,
                    correct_answers=q_dict.get('correct_answers', []),
                    explanation=q_dict.get('explanation', ''),
                    module=q_dict.get('module', 'Imported'),
                    question_type=q_dict.get('question_type', 'multiple_choice'),
                    has_screenshot=q_dict.get('has_screenshot', False),
                    merksatz=q_dict.get('merksatz', '')
                )
                self.app.questions.append(question)
            
            def save_questions(self):
                """Speichert Fragen"""
                self.app._save_questions()
        
        # Erstelle PDF-Importer falls noch nicht vorhanden
        if not self.pdf_importer:
            mock_dm = MockDataManager(self)
            self.pdf_importer = PDFImporter(mock_dm)
        
        def on_complete():
            # Lade Fragen neu aus JSON
            self.load_questions()
            
            # Aktualisiere Quiz falls aktiv
            if self.quiz_controller and self.quiz_controller.is_quiz_active():
                self.quiz_controller.start_quiz(self.questions)
            
            print(f"PDF-Import abgeschlossen: {len(self.questions)} Fragen geladen")
        
        dialog = PDFImportDialog(self, self.pdf_importer, MockDataManager(self), on_complete, theme=self.theme)
        self.wait_window(dialog)
    
    def _show_settings_dialog(self):
        """Zeigt Settings-Dialog für Farb- und Schrifteinstellungen"""
        print("[DEBUG] _show_settings_dialog aufgerufen!")
        try:
            dialog = tk.Toplevel(self)
            dialog.title("⚙️ Einstellungen")
            dialog.geometry("620x650")
            dialog.minsize(500, 400)
            dialog.transient(self)
            dialog.grab_set()
            dialog.configure(bg=self.theme.colors['bg_primary'])
            
            # Dunkle Titelleiste
            dialog.after(10, lambda: self._apply_dark_titlebar(dialog))
            
            # Header (fest oben)
            header = tk.Label(dialog, text="⚙️ EINSTELLUNGEN", 
                             bg=self.theme.colors['bg_primary'], fg=self.theme.colors['accent_primary'],
                             font=("Consolas", 16, "bold"))
            header.pack(pady=(15, 5))
            
            # Info-Label (fest oben)
            info = tk.Label(dialog, text="Änderungen werden sofort angewendet (Live-Vorschau)", 
                           bg=self.theme.colors['bg_primary'], fg=self.theme.colors['accent_info'],
                           font=("Consolas", getattr(self, 'font_size', 9)))
            info.pack(pady=(0, 10))
            
            # === Scrollbarer Bereich ===
            canvas_container = tk.Frame(dialog, bg=self.theme.colors['bg_primary'])
            canvas_container.pack(fill=tk.BOTH, expand=True, padx=5)
            
            canvas = tk.Canvas(canvas_container, bg=self.theme.colors['bg_primary'], highlightthickness=0)
            scrollbar = ttk.Scrollbar(canvas_container, orient="vertical", command=canvas.yview)
            scroll_frame = tk.Frame(canvas, bg=self.theme.colors['bg_primary'])
            
            scroll_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas_window = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            # Canvas-Breite an Dialog anpassen
            def on_canvas_configure(event):
                canvas.itemconfig(canvas_window, width=event.width)
            canvas.bind("<Configure>", on_canvas_configure)
            
            # Mausrad-Scrolling
            def on_mousewheel(event):
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
            canvas.bind_all("<MouseWheel>", on_mousewheel)
            
            def on_dialog_destroy(event):
                if event.widget == dialog:
                    try:
                        canvas.unbind_all("<MouseWheel>")
                    except:
                        pass
            dialog.bind("<Destroy>", on_dialog_destroy)
            
            canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # === Inhalt im scrollbaren Bereich ===
            
            # Farbschema
            color_frame = tk.LabelFrame(scroll_frame, text="Farbschema", 
                                       bg=self.theme.colors['bg_secondary'], fg=self.theme.colors['accent_primary'],
                                       font=("Consolas", 12, "bold"))
            color_frame.pack(fill=tk.X, padx=15, pady=10)
            
            color_var = tk.StringVar(value=self.theme.mode)
            
            colors = [
                ("🌙 Cyber (Grün)", "cyber"),
                ("🔵 Blau", "blue"),
                ("🟣 Lila", "purple"),
                ("🔴 Rot", "red"),
                ("⚪ Hell", "light")
            ]
            
            def on_color_change():
                """Live-Vorschau: Ändere Theme sofort"""
                new_theme = color_var.get()
                self.theme = ModernTheme(mode=new_theme)
                self.theme.apply_to_root(self)
                # Aktualisiere Dialog-Farben
                dialog.configure(bg=self.theme.colors['bg_primary'])
                header.configure(bg=self.theme.colors['bg_primary'], fg=self.theme.colors['accent_primary'])
                info.configure(bg=self.theme.colors['bg_primary'], fg=self.theme.colors['accent_info'])
                canvas_container.configure(bg=self.theme.colors['bg_primary'])
                canvas.configure(bg=self.theme.colors['bg_primary'])
                scroll_frame.configure(bg=self.theme.colors['bg_primary'])
                color_frame.configure(bg=self.theme.colors['bg_secondary'], fg=self.theme.colors['accent_primary'])
                font_frame.configure(bg=self.theme.colors['bg_secondary'], fg=self.theme.colors['accent_primary'])
                behavior_frame.configure(bg=self.theme.colors['bg_secondary'], fg=self.theme.colors['accent_primary'])
                keybinding_frame.configure(bg=self.theme.colors['bg_secondary'], fg=self.theme.colors['accent_primary'])
                button_frame.configure(bg=self.theme.colors['bg_primary'])
                # Aktualisiere alle Views
                self._refresh_all_views()
            
            for text, value in colors:
                rb = tk.Radiobutton(color_frame, text=text, variable=color_var, value=value,
                                   bg=self.theme.colors['bg_secondary'], fg=self.theme.colors['text_primary'], 
                                   selectcolor=self.theme.colors['bg_primary'],
                                   activebackground=self.theme.colors['bg_hover'], activeforeground=self.theme.colors['accent_primary'],
                                   font=("Consolas", getattr(self, 'font_size', 10)), command=on_color_change)
                rb.pack(anchor=tk.W, padx=20, pady=5)
            
            # Schriftgröße
            font_frame = tk.LabelFrame(scroll_frame, text="Schriftgröße", 
                                      bg=self.theme.colors['bg_secondary'], fg=self.theme.colors['accent_primary'],
                                      font=("Consolas", 12, "bold"))
            font_frame.pack(fill=tk.X, padx=15, pady=10)
            
            font_size_var = tk.IntVar(value=getattr(self, 'font_size', 10))
            
            font_sizes = [
                ("Klein (8pt)", 8),
                ("Normal (10pt)", 10),
                ("Mittel (12pt)", 12),
                ("Groß (14pt)", 14),
                ("Sehr groß (16pt)", 16)
            ]
            
            def on_font_change():
                """Live-Vorschau: Ändere Schriftgröße sofort"""
                self.font_size = font_size_var.get()
                # Aktualisiere alle Views mit neuer Schriftgröße
                self._refresh_all_views()
            
            for text, value in font_sizes:
                rb = tk.Radiobutton(font_frame, text=text, variable=font_size_var, value=value,
                                   bg=self.theme.colors['bg_secondary'], fg=self.theme.colors['text_primary'], 
                                   selectcolor=self.theme.colors['bg_primary'],
                                   activebackground=self.theme.colors['bg_hover'], activeforeground=self.theme.colors['accent_primary'],
                                   font=("Consolas", getattr(self, 'font_size', 10)), command=on_font_change)
                rb.pack(anchor=tk.W, padx=20, pady=5)
            
            # Quiz-Verhalten
            behavior_frame = tk.LabelFrame(scroll_frame, text="Quiz-Verhalten", 
                                          bg=self.theme.colors['bg_secondary'], fg=self.theme.colors['accent_primary'],
                                          font=("Consolas", 12, "bold"))
            behavior_frame.pack(fill=tk.X, padx=15, pady=10)
            
            single_choice_var = tk.BooleanVar(value=getattr(self, 'single_choice_mode', True))
            
            single_choice_cb = tk.Checkbutton(
                behavior_frame,
                text="Single-Choice-Modus\n(bei Fragen mit nur 1 richtiger Antwort\nnur 1 Option wählbar)",
                variable=single_choice_var,
                bg=self.theme.colors['bg_secondary'],
                fg=self.theme.colors['text_primary'],
                selectcolor=self.theme.colors['bg_primary'],
                activebackground=self.theme.colors['bg_hover'],
                activeforeground=self.theme.colors['accent_primary'],
                font=("Consolas", getattr(self, 'font_size', 10)),
                justify=tk.LEFT
            )
            single_choice_cb.pack(anchor=tk.W, padx=20, pady=10)
            
            # Tastenbelegung
            keybinding_frame = tk.LabelFrame(scroll_frame, text="Tastenbelegung",
                                            bg=self.theme.colors['bg_secondary'], fg=self.theme.colors['accent_primary'],
                                            font=("Consolas", 12, "bold"))
            keybinding_frame.pack(fill=tk.X, padx=15, pady=10)
            
            def open_keybinding_settings():
                """Öffnet Keybinding-Settings-Dialog"""
                from src.views.keybinding_settings_dialog import KeybindingSettingsDialog
                
                def on_keybindings_saved(new_keybindings):
                    self.keybindings = new_keybindings
                    self._save_keybindings(new_keybindings)
                    messagebox.showinfo("Gespeichert", "Tastenbelegung wurde gespeichert!")
                
                KeybindingSettingsDialog(
                    dialog,
                    self.keybindings,
                    on_keybindings_saved,
                    theme_mode=self.theme.mode,
                    font_size=self.font_size
                )
            
            tk.Button(
                keybinding_frame,
                text="⌨️ Tastenbelegung anpassen",
                command=open_keybinding_settings,
                bg=self.theme.colors['bg_primary'],
                fg=self.theme.colors['text_primary'],
                font=("Consolas", getattr(self, 'font_size', 10)),
                padx=20,
                pady=10
            ).pack(anchor=tk.W, padx=20, pady=10)
            
            # === Buttons (fest unten) ===
            button_frame = tk.Frame(dialog, bg=self.theme.colors['bg_primary'])
            button_frame.pack(pady=15)
            
            def save_and_close():
                """Speichere Settings und schließe Dialog"""
                self.single_choice_mode = single_choice_var.get()
                self._save_settings(color_var.get(), font_size_var.get(), single_choice_var.get())
                
                # Aktualisiere Quiz-View wenn im Quiz-Modus
                if self.current_mode == 'quiz' and hasattr(self, 'quiz_view'):
                    self.quiz_view.single_choice_mode = single_choice_var.get()
                    self.quiz_view.keybindings = self.keybindings
                
                messagebox.showinfo("Gespeichert", "Einstellungen wurden gespeichert!")
                dialog.destroy()
            
            tk.Button(button_frame, text="💾 Speichern", command=save_and_close,
                     bg='#00FF41', fg='#000000', font=("Consolas", 10, "bold"),
                     padx=20, pady=8).pack(side=tk.LEFT, padx=5)
            
            tk.Button(button_frame, text="✗ Schließen", command=dialog.destroy,
                     bg='#FF6B6B', fg='#FFFFFF', font=("Consolas", 10, "bold"),
                     padx=20, pady=8).pack(side=tk.LEFT, padx=5)
        
        except Exception as e:
            print(f"[ERROR] Fehler beim Öffnen des Settings-Dialogs: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Fehler", f"Settings-Dialog konnte nicht geöffnet werden:\n{e}")
    
    def _refresh_all_views(self):
        """Aktualisiert alle Views nach Theme-Änderung"""
        try:
            # Aktualisiere ttk.Style global für alle ttk-Widgets
            font_size = getattr(self, 'font_size', 10)
            style = ttk.Style()
            style.configure('TCheckbutton',
                background=self.theme.colors['bg_primary'],
                foreground=self.theme.colors['text_primary'],
                font=('Consolas', font_size)
            )
            style.configure('TRadiobutton',
                background=self.theme.colors['bg_primary'],
                foreground=self.theme.colors['text_primary'],
                font=('Consolas', font_size)
            )
            style.configure('TLabel',
                background=self.theme.colors['bg_primary'],
                foreground=self.theme.colors['text_primary'],
                font=('Consolas', font_size)
            )
            
            # Konfiguriere Title.TLabel für Header
            style.configure('Title.TLabel',
                background=self.theme.colors['bg_primary'],
                foreground=self.theme.colors['accent_primary'],
                font=('Consolas', 16, 'bold')
            )
            
            # Konfiguriere TFrame
            style.configure('TFrame',
                background=self.theme.colors['bg_primary']
            )
            
            # Aktualisiere Quiz-View - erstelle komplett neu für Theme-Wechsel
            if hasattr(self, 'quiz_view') and self.quiz_view and self.current_mode == 'quiz':
                # Speichere aktuelle Frage
                current_question = self.quiz_view.current_question if hasattr(self.quiz_view, 'current_question') else None
                # Erstelle View neu
                self.switch_mode('quiz')
                # Stelle aktuelle Frage wieder her
                if current_question and self.quiz_controller:
                    self._update_quiz_view()
            
            # Aktualisiere Manage-View
            if hasattr(self, 'manager_view') and self.manager_view:
                self._apply_theme_to_manage_view()
                self.manager_view.load_questions(self.questions)
            
            # Aktualisiere Memory-View (bei Theme-Wechsel neu aufbauen)
            if hasattr(self, 'memory_view') and self.memory_view and self.current_mode == 'memory':
                for widget in self.content_frame.winfo_children():
                    widget.destroy()
                self._setup_memory_mode()
            
            # Aktualisiere Statistics-View
            if hasattr(self, 'statistics_view') and self.statistics_view:
                pass  # Statistics-View aktualisiert sich selbst
            
            # Aktualisiere Menüleiste
            self._apply_theme_to_menubar()
            
        except Exception as e:
            print(f"[DEBUG] Fehler beim Aktualisieren der Views: {e}")
    
    def _apply_theme_to_menubar(self):
        """Wendet Theme auf Menüleiste an (bleibt immer dunkel)"""
        try:
            if not hasattr(self, 'menubar_frame'):
                return
            
            # Menüleiste bleibt immer dunkel (passend zur Windows-Titelleiste)
            self.menubar_frame.configure(bg='#1F1F1F')
            
            # Aktualisiere alle Menü-Buttons (immer dunkel)
            menu_btn_config = {
                'bg': '#1F1F1F',
                'fg': '#E0E0E0',
                'activebackground': '#2F2F2F',
                'activeforeground': '#FFFFFF'
            }
            
            dropdown_config = {
                'bg': '#2A2A2A',
                'fg': '#E0E0E0',
                'activebackground': '#3A3A3A',
                'activeforeground': '#FFFFFF'
            }
            
            if hasattr(self, 'file_btn'):
                self.file_btn.configure(**menu_btn_config)
                self.file_menu.configure(**dropdown_config)
            
            if hasattr(self, 'settings_btn'):
                self.settings_btn.configure(**menu_btn_config)
                self.settings_menu.configure(**dropdown_config)
            
            if hasattr(self, 'help_btn'):
                self.help_btn.configure(**menu_btn_config)
                self.help_menu.configure(**dropdown_config)
                
        except Exception as e:
            print(f"[DEBUG] Fehler beim Aktualisieren der Menüleiste: {e}")
    
    def _apply_theme_to_quiz_view(self):
        """Wendet Theme auf Quiz-View an"""
        try:
            if not hasattr(self, 'quiz_view') or not self.quiz_view:
                return
            
            # Aktualisiere theme_mode in quiz_view
            if hasattr(self.quiz_view, 'theme_mode'):
                self.quiz_view.theme_mode = self.theme.mode
            
            # Finde und aktualisiere spezifische Widgets
            if hasattr(self.quiz_view, 'question_text'):
                self.quiz_view.question_text.configure(
                    bg=self.theme.colors['bg_primary'],
                    fg=self.theme.colors['text_primary'],
                    insertbackground=self.theme.colors['text_primary'],
                    font=('Consolas', getattr(self, 'font_size', 10))
                )
            
            if hasattr(self.quiz_view, 'options_frame'):
                self.quiz_view.options_frame.configure(
                    bg=self.theme.colors['bg_primary']
                )
            
            if hasattr(self.quiz_view, 'explanation_text'):
                self.quiz_view.explanation_text.configure(
                    bg=self.theme.colors['bg_primary'],
                    fg=self.theme.colors['text_primary'],
                    insertbackground=self.theme.colors['text_primary'],
                    font=('Consolas', getattr(self, 'font_size', 10))
                )
            
            if hasattr(self.quiz_view, 'merksatz_text'):
                self.quiz_view.merksatz_text.configure(
                    bg=self.theme.colors['bg_primary'],
                    fg=self.theme.colors['accent_warning']
                )
            
            if hasattr(self.quiz_view, 'result_label'):
                self.quiz_view.result_label.configure(
                    bg=self.theme.colors['bg_primary'],
                    fg=self.theme.colors['text_primary'],
                    font=("Consolas", getattr(self, 'font_size', 10), "bold")
                )
            
            # Wende Theme rekursiv auf main_frame an
            if hasattr(self.quiz_view, 'main_frame'):
                self._apply_theme_to_widget(self.quiz_view.main_frame)
        except Exception as e:
            print(f"[DEBUG] Fehler beim Aktualisieren der Quiz-View: {e}")
    
    def _apply_theme_to_manage_view(self):
        """Wendet Theme auf Manage-View an"""
        try:
            if not hasattr(self, 'manager_view') or not self.manager_view:
                return
            
            # Prüfe ob main_frame noch existiert
            if not hasattr(self.manager_view, 'main_frame'):
                return
            
            try:
                # Test ob Widget noch existiert
                self.manager_view.main_frame.winfo_exists()
            except:
                return
            
            # Aktualisiere theme_mode in manager_view
            if hasattr(self.manager_view, 'theme_mode'):
                self.manager_view.theme_mode = self.theme.mode
                self.manager_view._set_theme_colors()
            
            # Aktualisiere main_frame
            try:
                self.manager_view.main_frame.configure(bg=self.theme.colors['bg_primary'])
            except:
                pass
            
            # Aktualisiere Buttons
            if hasattr(self.manager_view, 'create_btn'):
                try:
                    self.manager_view.create_btn.configure(
                        bg=self.theme.colors['accent_success'],
                        activebackground=self.theme.colors['accent_success']
                    )
                except:
                    pass
            
            if hasattr(self.manager_view, 'edit_btn'):
                try:
                    self.manager_view.edit_btn.configure(
                        bg=self.theme.colors['bg_secondary'],
                        fg=self.theme.colors['accent_primary'],
                        activebackground=self.theme.colors['bg_tertiary']
                    )
                except:
                    pass
            
            if hasattr(self.manager_view, 'delete_btn'):
                try:
                    self.manager_view.delete_btn.configure(
                        bg=self.theme.colors['bg_secondary'],
                        fg=self.theme.colors['accent_error'],
                        activebackground=self.theme.colors['bg_tertiary']
                    )
                except:
                    pass
            
            # Aktualisiere Search Entry
            if hasattr(self.manager_view, 'search_entry'):
                try:
                    self.manager_view.search_entry.configure(
                        bg=self.theme.colors['bg_tertiary'],
                        fg=self.theme.colors['text_primary'],
                        insertbackground=self.theme.colors['text_primary']
                    )
                except:
                    pass
            
            # Finde Treeview und aktualisiere es
            if hasattr(self.manager_view, 'tree'):
                try:
                    style = ttk.Style()
                    style.configure("Treeview",
                        background=self.theme.colors['bg_secondary'],
                        foreground=self.theme.colors['text_primary'],
                        fieldbackground=self.theme.colors['bg_secondary'],
                        font=('Consolas', getattr(self, 'font_size', 10))
                    )
                    style.configure("Treeview.Heading",
                        background=self.theme.colors['bg_tertiary'],
                        foreground=self.theme.colors['accent_primary'],
                        font=('Consolas', getattr(self, 'font_size', 10), 'bold')
                    )
                    style.map("Treeview",
                        background=[('selected', self.theme.colors['bg_hover'])],
                        foreground=[('selected', self.theme.colors['text_primary'])]
                    )
                except:
                    pass
            
            # Wende Theme rekursiv auf alle Kinder an
            try:
                self._apply_theme_to_widget(self.manager_view.main_frame)
            except:
                pass
        except Exception as e:
            pass  # Ignoriere Fehler wenn View nicht aktiv ist
    
    def _apply_theme_to_widget(self, widget, depth=0):
        """Wendet Theme rekursiv auf ein Widget und alle Kinder an"""
        if depth > 10:  # Verhindere unendliche Rekursion
            return
        
        try:
            widget_class = widget.winfo_class()
            font_size = getattr(self, 'font_size', 10)
            
            # Frame
            if widget_class == 'Frame':
                widget.configure(bg=self.theme.colors['bg_primary'])
            
            # Label
            elif widget_class == 'Label':
                try:
                    current_font = widget.cget('font')
                    if isinstance(current_font, str):
                        font_parts = current_font.split()
                        font_family = font_parts[0] if font_parts else 'Consolas'
                        font_weight = font_parts[2] if len(font_parts) > 2 else 'normal'
                    elif isinstance(current_font, tuple):
                        font_family = current_font[0]
                        font_weight = current_font[2] if len(current_font) > 2 else 'normal'
                    else:
                        font_family = 'Consolas'
                        font_weight = 'normal'
                    
                    widget.configure(
                        bg=self.theme.colors['bg_primary'],
                        fg=self.theme.colors['text_primary'],
                        font=(font_family, font_size, font_weight)
                    )
                except:
                    widget.configure(
                        bg=self.theme.colors['bg_primary'],
                        fg=self.theme.colors['text_primary']
                    )
            
            # Text (für Fragen-Anzeige)
            elif widget_class == 'Text':
                try:
                    current_font = widget.cget('font')
                    if isinstance(current_font, str):
                        font_parts = current_font.split()
                        font_family = font_parts[0] if font_parts else 'Consolas'
                        font_weight = font_parts[2] if len(font_parts) > 2 else 'normal'
                    elif isinstance(current_font, tuple):
                        font_family = current_font[0]
                        font_weight = current_font[2] if len(current_font) > 2 else 'normal'
                    else:
                        font_family = 'Consolas'
                        font_weight = 'normal'
                    
                    widget.configure(
                        bg=self.theme.colors['bg_secondary'],
                        fg=self.theme.colors['text_primary'],
                        insertbackground=self.theme.colors['text_primary'],
                        font=(font_family, font_size, font_weight)
                    )
                except:
                    widget.configure(
                        bg=self.theme.colors['bg_secondary'],
                        fg=self.theme.colors['text_primary'],
                        insertbackground=self.theme.colors['text_primary']
                    )
            
            # Listbox
            elif widget_class == 'Listbox':
                widget.configure(
                    bg=self.theme.colors['bg_secondary'],
                    fg=self.theme.colors['text_primary'],
                    selectbackground=self.theme.colors['bg_hover'],
                    font=('Consolas', font_size)
                )
            
            # Entry
            elif widget_class == 'Entry':
                widget.configure(
                    bg=self.theme.colors['bg_secondary'],
                    fg=self.theme.colors['text_primary'],
                    insertbackground=self.theme.colors['text_primary'],
                    font=('Consolas', font_size)
                )
            
            # Button
            elif widget_class == 'Button':
                try:
                    btn_text = widget.cget('text')
                    if any(word in btn_text for word in ['Speichern', 'Übernehmen', 'Import', 'starten']):
                        widget.configure(
                            bg=self.theme.colors['accent_success'],
                            fg='#000000',
                            font=('Consolas', font_size, 'bold')
                        )
                    elif any(word in btn_text for word in ['Löschen', 'Abbrechen', 'Schließen']):
                        widget.configure(
                            bg=self.theme.colors['accent_error'],
                            fg='#FFFFFF',
                            font=('Consolas', font_size, 'bold')
                        )
                    else:
                        widget.configure(
                            bg=self.theme.colors['bg_tertiary'],
                            fg=self.theme.colors['text_primary'],
                            font=('Consolas', font_size)
                        )
                except:
                    widget.configure(
                        bg=self.theme.colors['bg_tertiary'],
                        fg=self.theme.colors['text_primary']
                    )
            
            # Checkbutton (tk.Checkbutton)
            elif widget_class == 'Checkbutton':
                widget.configure(
                    bg=self.theme.colors['bg_primary'],
                    fg=self.theme.colors['text_primary'],
                    selectcolor=self.theme.colors['bg_secondary'],
                    activebackground=self.theme.colors['bg_hover'],
                    font=('Consolas', font_size)
                )
            
            # TCheckbutton (ttk.Checkbutton - für Antwortoptionen)
            elif widget_class == 'TCheckbutton':
                try:
                    style = ttk.Style()
                    style.configure('TCheckbutton',
                        background=self.theme.colors['bg_primary'],
                        foreground=self.theme.colors['text_primary'],
                        font=('Consolas', font_size)
                    )
                except:
                    pass
            
            # Radiobutton
            elif widget_class == 'Radiobutton':
                widget.configure(
                    bg=self.theme.colors['bg_primary'],
                    fg=self.theme.colors['text_primary'],
                    selectcolor=self.theme.colors['bg_secondary'],
                    activebackground=self.theme.colors['bg_hover'],
                    font=('Consolas', font_size)
                )
            
            # LabelFrame
            elif widget_class == 'Labelframe':
                widget.configure(
                    bg=self.theme.colors['bg_secondary'],
                    fg=self.theme.colors['accent_primary']
                )
            
            # Canvas (für Screenshots)
            elif widget_class == 'Canvas':
                widget.configure(
                    bg=self.theme.colors['bg_tertiary'],
                    highlightbackground=self.theme.colors['border']
                )
            
            # Treeview (für Manage-Tab)
            elif widget_class == 'Treeview':
                style = ttk.Style()
                style.configure("Treeview",
                    background=self.theme.colors['bg_secondary'],
                    foreground=self.theme.colors['text_primary'],
                    fieldbackground=self.theme.colors['bg_secondary'],
                    font=('Consolas', font_size)
                )
                style.configure("Treeview.Heading",
                    background=self.theme.colors['bg_tertiary'],
                    foreground=self.theme.colors['accent_primary'],
                    font=('Consolas', font_size, 'bold')
                )
                style.map("Treeview",
                    background=[('selected', self.theme.colors['bg_hover'])],
                    foreground=[('selected', self.theme.colors['text_primary'])]
                )
            
            # Rekursiv auf Kinder anwenden
            for child in widget.winfo_children():
                self._apply_theme_to_widget(child, depth + 1)
                
        except Exception as e:
            # Ignoriere Fehler bei einzelnen Widgets
            pass
    
    def _save_settings(self, theme_mode: str, font_size: int, single_choice_mode: bool = True):
        """Speichert Settings in config.json (inkl. Markierungen)"""
        import json
        config_path = get_data_path(os.path.join('data', 'config.json'))
        
        # Stelle sicher, dass data/-Ordner existiert
        os.makedirs(os.path.dirname(config_path), exist_ok=True)
        
        # Lade existierende Config (um keybindings nicht zu verlieren)
        existing_config = {}
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    existing_config = json.load(f)
            except:
                pass
        
        # Aktualisiere nur die Settings-Felder
        existing_config.update({
            'theme_mode': theme_mode,
            'font_size': font_size,
            'single_choice_mode': single_choice_mode,
            'highlights': self.highlight_controller.highlights if hasattr(self, 'highlight_controller') else {}
        })
        
        try:
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(existing_config, f, indent=2)
            print(f"Settings gespeichert: {config_path}")
        except Exception as e:
            print(f"Fehler beim Speichern der Settings: {e}")
    
    def _load_settings(self):
        """Lädt Settings aus config.json (inkl. Markierungen)"""
        import json
        config_path = get_data_path(os.path.join('data', 'config.json'))
        
        # Migration: Alte config.json direkt neben EXE -> neuer Pfad in data/
        old_config_path = get_data_path("config.json")
        if not os.path.exists(config_path) and os.path.exists(old_config_path):
            try:
                import shutil
                os.makedirs(os.path.dirname(config_path), exist_ok=True)
                shutil.move(old_config_path, config_path)
                print(f"Config migriert: {old_config_path} -> {config_path}")
            except Exception as e:
                print(f"Config-Migration fehlgeschlagen: {e}")
        
        print(f"Lade Settings von: {config_path} (existiert: {os.path.exists(config_path)})")
        
        if os.path.exists(config_path):
            try:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.theme = ModernTheme(mode=config.get('theme_mode', 'cyber'))
                    self.font_size = config.get('font_size', 10)
                    self.single_choice_mode = config.get('single_choice_mode', True)
                    # Lade Markierungen (wird später vom HighlightController übernommen)
                    self._loaded_highlights = config.get('highlights', {})
            except Exception as e:
                print(f"Fehler beim Laden der Settings: {e}")
                self.theme = ModernTheme(mode='cyber')
                self.font_size = 10
                self.single_choice_mode = True
                self._loaded_highlights = {}
        else:
            self.theme = ModernTheme(mode='cyber')
            self.font_size = 10
            self.single_choice_mode = True
            self._loaded_highlights = {}
    
    def _show_json_import(self):
        """Zeigt JSON-Import Dialog - v3.2 kompatibel"""
        from tkinter import filedialog, messagebox
        import json
        
        file_path = filedialog.askopenfilename(
            title="JSON-Datei auswählen",
            filetypes=[("JSON-Dateien", "*.json"), ("Alle Dateien", "*.*")]
        )
        
        if not file_path:
            return
        
        # Dialog für auszuschließende Fragen mit Theme-Farben
        exclude_dialog = tk.Toplevel(self)
        exclude_dialog.title("Fragen ausschließen")
        exclude_dialog.geometry("600x300")
        exclude_dialog.transient(self)
        exclude_dialog.grab_set()
        exclude_dialog.configure(bg=self.theme.colors['bg_primary'])
        
        # Dunkle Titelleiste für Windows
        exclude_dialog.after(10, lambda: self._apply_dark_titlebar(exclude_dialog))
        
        tk.Label(exclude_dialog,
                 text="Geben Sie die Nummern der auszuschließenden Fragen an\n"
                      "(durch Komma getrennt, z.B.: 79, 332):",
                 bg=self.theme.colors['bg_primary'],
                 fg=self.theme.colors['accent_error'],
                 font=("Consolas", 10, "bold")).pack(pady=10)
        
        exclude_entry = tk.Entry(exclude_dialog, width=40,
                                bg=self.theme.colors['bg_secondary'],
                                fg=self.theme.colors['text_primary'],
                                insertbackground=self.theme.colors['text_primary'],
                                font=("Consolas", 10))
        exclude_entry.pack(pady=10, padx=20, fill=tk.X)
        
        # Import-Modus
        tk.Label(exclude_dialog, text="Import-Modus:",
                bg=self.theme.colors['bg_primary'],
                fg=self.theme.colors['text_primary'],
                font=("Consolas", 10, "bold")).pack(pady=5)
        import_mode = tk.StringVar(value="append")
        tk.Radiobutton(exclude_dialog, text="Zu bestehenden Fragen hinzufügen", 
                       variable=import_mode, value="append",
                       bg=self.theme.colors['bg_primary'],
                       fg=self.theme.colors['text_primary'],
                       selectcolor=self.theme.colors['bg_secondary'],
                       activebackground=self.theme.colors['bg_hover'],
                       font=("Consolas", 9)).pack()
        tk.Radiobutton(exclude_dialog, text="Bestehende Fragen ersetzen", 
                       variable=import_mode, value="replace",
                       bg=self.theme.colors['bg_primary'],
                       fg=self.theme.colors['text_primary'],
                       selectcolor=self.theme.colors['bg_secondary'],
                       activebackground=self.theme.colors['bg_hover'],
                       font=("Consolas", 9)).pack()
        
        def do_import():
            exclude_text = exclude_entry.get().strip()
            exclude_list = []
            
            if exclude_text:
                try:
                    exclude_list = [int(x.strip()) for x in exclude_text.split(",")]
                except ValueError:
                    messagebox.showerror("Fehler", "Ungültige Eingabe. Bitte geben Sie nur Zahlen ein.")
                    return
            
            exclude_dialog.destroy()
            
            try:
                # Lade JSON direkt
                with open(file_path, 'r', encoding='utf-8-sig') as f:
                    json_questions = json.load(f)
                
                if not isinstance(json_questions, list):
                    messagebox.showerror("Fehler", "JSON-Datei enthält kein Fragen-Array.")
                    return
                
                # Ersetze Fragen falls gewünscht
                if import_mode.get() == "replace":
                    self.questions.clear()
                
                # Importiere Fragen
                imported_count = 0
                excluded_count = 0
                
                for q_dict in json_questions:
                    try:
                        # Prüfe ob Frage ausgeschlossen werden soll
                        q_num = q_dict.get('question_number')
                        if q_num:
                            q_num = int(q_num) if isinstance(q_num, str) else q_num
                            if q_num in exclude_list:
                                excluded_count += 1
                                continue
                        
                        # Erstelle Optionen
                        options = []
                        if isinstance(q_dict.get('options'), list):
                            for opt in q_dict['options']:
                                if isinstance(opt, dict):
                                    # Normales Dict-Format
                                    options.append(Option(opt.get('id', chr(65 + len(options))), opt.get('text', '')))
                                elif isinstance(opt, str):
                                    # String-Format - könnte ein String-Dict sein wie "{'id': 'A', 'text': '...'}"
                                    if "'id':" in opt or '"id":' in opt:
                                        try:
                                            # Extrahiere id und text mit regex
                                            import re
                                            id_match = re.search(r"'id':\s*'([A-Z])'|\"id\":\s*\"([A-Z])\"", opt)
                                            text_match = re.search(r"'text':\s*'([^']*)'|\"text\":\s*\"([^\"]*?)\"", opt)
                                            
                                            if id_match and text_match:
                                                opt_id = id_match.group(1) or id_match.group(2)
                                                opt_text = text_match.group(1) or text_match.group(2)
                                                options.append(Option(opt_id, opt_text))
                                            else:
                                                # Fallback
                                                options.append(Option(chr(65 + len(options)), str(opt)))
                                        except:
                                            # Fallback: verwende String direkt
                                            options.append(Option(chr(65 + len(options)), str(opt)))
                                    else:
                                        # Normaler String
                                        options.append(Option(chr(65 + len(options)), str(opt)))
                                else:
                                    options.append(Option(chr(65 + len(options)), str(opt)))
                        
                        # Erstelle Question Objekt
                        # Konvertiere question_number zu int
                        q_num = q_dict.get('question_number', len(self.questions) + 1)
                        if isinstance(q_num, str):
                            q_num = int(q_num)
                        
                        question = Question(
                            id=q_dict.get('id', len(self.questions) + 1),
                            question_number=q_num,
                            question_text=q_dict.get('question_text', ''),
                            options=options,
                            correct_answers=q_dict.get('correct_answers', []),
                            explanation=q_dict.get('explanation', ''),
                            module=q_dict.get('module', ''),
                            question_type=q_dict.get('question_type', q_dict.get('type', 'multiple_choice')),
                            has_screenshot=q_dict.get('has_screenshot', False),
                            merksatz=q_dict.get('merksatz', q_dict.get('Merksatz', '')),
                            screenshot_count=q_dict.get('screenshot_count', 0)
                        )
                        
                        self.questions.append(question)
                        imported_count += 1
                        
                    except Exception as e:
                        print(f"Fehler beim Importieren von Frage {q_dict.get('question_number', '?')}: {e}")
                        import traceback
                        traceback.print_exc()
                
                # Speichere Fragen
                self._save_questions()
                
                mode_text = "ersetzt" if import_mode.get() == "replace" else "hinzugefügt"
                messagebox.showinfo("Import abgeschlossen",
                                  f"{imported_count} Fragen wurden {mode_text}.\n"
                                  f"{excluded_count} Fragen wurden ausgeschlossen.")
                
                # Lade Fragen neu
                self.load_questions()
                
                # Aktualisiere MANAGE-View
                if self.current_mode == 'manage' and hasattr(self, 'question_manager_view'):
                    self.question_manager_view.load_questions(self.questions)
                
                # Aktualisiere Quiz falls im Quiz-Modus
                if self.current_mode == 'quiz' and self.quiz_controller:
                    self.quiz_controller.start_quiz(
                        self.questions,
                        mode='sequential',
                        shuffle_options=False
                    )
                    if hasattr(self, 'quiz_view'):
                        self._update_quiz_view()
                
                print(f"JSON-Import abgeschlossen: {len(self.questions)} Fragen geladen")
                
            except Exception as e:
                import traceback
                error_details = traceback.format_exc()
                print(f"Fehler beim JSON-Import:\n{error_details}")
                messagebox.showerror("Fehler beim Import", 
                                   f"Fehler beim Importieren der JSON-Datei:\n\n{str(e)}\n\nDetails in der Konsole.")
        
        tk.Button(exclude_dialog, text="Importieren", command=do_import,
                 bg=self.theme.colors['accent_success'], fg='#000000',
                 font=("Consolas", 10, "bold"), padx=20, pady=8).pack(pady=10)
        tk.Button(exclude_dialog, text="Abbrechen", command=exclude_dialog.destroy,
                 bg=self.theme.colors['accent_error'], fg='#FFFFFF',
                 font=("Consolas", 10, "bold"), padx=20, pady=8).pack(pady=5)
    
    def edit_current_question(self):
        """Bearbeitet die aktuelle Frage"""
        from src.views.question_editor import QuestionEditorDialog
        
        if not self.quiz_controller or not self.quiz_controller.get_current_question():
            messagebox.showwarning("Warnung", "Keine Frage zum Bearbeiten ausgewählt!")
            return
        
        current_question = self.quiz_controller.get_current_question()
        
        # Sammle alle Module
        modules = list(set(q.module for q in self.questions if q.module))
        
        dialog = QuestionEditorDialog(self, question=current_question, all_modules=modules)
        self.wait_window(dialog)
        
        if dialog.result:
            # Finde und ersetze Frage
            for i, q in enumerate(self.questions):
                if q.id == current_question.id:
                    self.questions[i] = dialog.result
                    break
            
            # Screenshot kopieren falls vorhanden
            if hasattr(dialog.result, 'screenshot_source') and dialog.result.screenshot_source:
                self._copy_screenshot(dialog.result)
            
            # Speichern
            self._save_questions()
            
            # View aktualisieren
            if self.current_mode == 'quiz':
                self._update_quiz_view()
            
            messagebox.showinfo("Erfolg", "Frage wurde aktualisiert!")
    
    def _copy_screenshot(self, question: Question):
        """Kopiert Screenshot in screenshots-Ordner"""
        import shutil
        
        if not hasattr(question, 'screenshot_source'):
            return
        
        screenshots_dir = get_data_path("screenshots")
        os.makedirs(screenshots_dir, exist_ok=True)
        
        target_path = os.path.join(screenshots_dir, f"question_{question.id}.png")
        
        try:
            shutil.copy2(question.screenshot_source, target_path)
            print(f"Screenshot kopiert: {target_path}")
        except Exception as e:
            print(f"Fehler beim Kopieren des Screenshots: {e}")
    
    def _save_questions(self):
        """Speichert Fragen in JSON"""
        import json
        
        json_path = get_data_path(os.path.join("data", "questions.json"))
        
        questions_data = []
        for q in self.questions:
            q_dict = {
                'id': q.id,
                'question_number': q.question_number,
                'question_text': q.question_text,
                'options': [{'id': opt.id, 'text': opt.text} for opt in q.options],
                'correct_answers': q.correct_answers,
                'explanation': q.explanation,
                'module': q.module,
                'type': q.question_type,
                'has_screenshot': q.has_screenshot,
                'merksatz': q.merksatz,
                'screenshot_count': getattr(q, 'screenshot_count', 0),
                'manually_corrected': getattr(q, 'manually_corrected', False)
            }
            questions_data.append(q_dict)
        
        try:
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(questions_data, f, indent=2, ensure_ascii=False)
            
            print(f"Fragen gespeichert: {len(self.questions)} Fragen")
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Speichern:\n{e}")
    
    def _load_keybindings(self):
        """Lädt Keybindings aus config.json"""
        import json
        
        config_path = get_data_path(os.path.join('data', 'config.json'))
        
        # Standard-Keybindings
        default_keybindings = {
            'option_1': '1',
            'option_2': '2',
            'option_3': '3',
            'option_4': '4',
            'option_5': '5',
            'option_6': '6',
            'option_7': '7',
            'option_8': '8',
            'submit_answer': 'Return',
            'next_question': 'Right',
            'prev_question': 'Left',
            'jump_to_question': 'j',
            'show_explanation': 'e'
        }
        
        try:
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    return config.get('keybindings', default_keybindings)
        except Exception as e:
            print(f"Fehler beim Laden der Keybindings: {e}")
        
        return default_keybindings
    
    def _save_keybindings(self, keybindings):
        """Speichert Keybindings in config.json"""
        import json
        
        config_path = get_data_path(os.path.join('data', 'config.json'))
        
        try:
            # Lade aktuelle Config
            config = {}
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            
            # Aktualisiere Keybindings
            config['keybindings'] = keybindings
            
            # Speichere
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            
            print("Keybindings gespeichert")
        except Exception as e:
            print(f"Fehler beim Speichern der Keybindings: {e}")
    
    def _show_glossary(self):
        """Öffnet das Glossar-Fenster"""
        try:
            from src.views.glossary_view import GlossaryView
            glossary_window = GlossaryView(self)
            self._apply_dark_titlebar(glossary_window)
        except Exception as e:
            messagebox.showerror("Fehler", f"Glossar konnte nicht geöffnet werden:\n{e}")
    
    def _show_changelog(self):
        """Zeigt Changelog-Dialog mit allen Änderungen und Bugfixes"""
        # Lade Version
        version_file = get_resource_path("VERSION.txt")
        version = "4.4.4"
        if os.path.exists(version_file):
            try:
                with open(version_file, 'r', encoding='utf-8') as f:
                    version = f.read().strip()
            except:
                pass
        
        dialog = tk.Toplevel(self)
        dialog.title(f"📋 Changelog - CyberQuiz v{version}")
        dialog.geometry("700x600")
        dialog.transient(self)
        dialog.grab_set()
        dialog.configure(bg=self.theme.colors['bg_primary'])
        dialog.after(10, lambda: self._apply_dark_titlebar(dialog))
        
        # Header
        header = tk.Label(
            dialog, text=f"📋 CHANGELOG - v{version}",
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['accent_primary'],
            font=("Consolas", 16, "bold")
        )
        header.pack(pady=(20, 5))
        
        subtitle = tk.Label(
            dialog, text="Alle Änderungen, Bugfixes und Updates",
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['text_secondary'],
            font=("Consolas", 9)
        )
        subtitle.pack(pady=(0, 15))
        
        # Scrollbarer Textbereich
        text_frame = tk.Frame(dialog, bg=self.theme.colors['bg_primary'])
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
        
        scrollbar = tk.Scrollbar(text_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        changelog_text = tk.Text(
            text_frame,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg=self.theme.colors['bg_secondary'],
            fg=self.theme.colors['text_primary'],
            insertbackground=self.theme.colors['text_primary'],
            relief=tk.FLAT,
            borderwidth=0,
            padx=15,
            pady=15,
            yscrollcommand=scrollbar.set
        )
        changelog_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=changelog_text.yview)
        
        # Changelog-Einträge laden
        changelog_path = get_resource_path("CHANGELOG.md")
        if os.path.exists(changelog_path):
            try:
                with open(changelog_path, 'r', encoding='utf-8') as f:
                    changelog_content = f.read()
            except:
                changelog_content = "Fehler beim Laden des Changelogs."
        else:
            changelog_content = "Keine CHANGELOG.md gefunden."
        
        # Tags für Formatierung
        changelog_text.tag_configure("h1", font=("Consolas", 14, "bold"), foreground=self.theme.colors['accent_primary'], spacing3=10)
        changelog_text.tag_configure("h2", font=("Consolas", 12, "bold"), foreground=self.theme.colors['accent_info'], spacing1=15, spacing3=5)
        changelog_text.tag_configure("h3", font=("Consolas", 11, "bold"), foreground=self.theme.colors.get('accent_warning', '#FFD700'), spacing1=10, spacing3=3)
        changelog_text.tag_configure("bugfix", foreground="#FF6B6B")
        changelog_text.tag_configure("feature", foreground="#00FF41")
        changelog_text.tag_configure("improvement", foreground="#61AFEF")
        changelog_text.tag_configure("normal", font=("Consolas", 10), foreground=self.theme.colors['text_primary'])
        
        # Markdown-ähnliches Parsing
        for line in changelog_content.split('\n'):
            if line.startswith('# '):
                changelog_text.insert(tk.END, line[2:] + '\n', "h1")
            elif line.startswith('## '):
                changelog_text.insert(tk.END, line[3:] + '\n', "h2")
            elif line.startswith('### '):
                changelog_text.insert(tk.END, line[4:] + '\n', "h3")
            elif line.strip().startswith('- 🐛') or line.strip().startswith('- [FIX]'):
                changelog_text.insert(tk.END, line + '\n', "bugfix")
            elif line.strip().startswith('- ✨') or line.strip().startswith('- [NEW]'):
                changelog_text.insert(tk.END, line + '\n', "feature")
            elif line.strip().startswith('- ⚡') or line.strip().startswith('- [IMPROVED]'):
                changelog_text.insert(tk.END, line + '\n', "improvement")
            else:
                changelog_text.insert(tk.END, line + '\n', "normal")
        
        changelog_text.config(state=tk.DISABLED)
        
        # Schließen-Button
        tk.Button(
            dialog, text="Schließen", command=dialog.destroy,
            bg=self.theme.colors['accent_primary'],
            fg='#000000',
            font=("Consolas", 10, "bold"),
            relief=tk.FLAT, padx=20, pady=8
        ).pack(pady=(0, 15))
    
    def show_about(self):
        """Zeigt About-Dialog"""
        version_file = get_resource_path("VERSION.txt")
        version = "4.4.4"
        if os.path.exists(version_file):
            try:
                with open(version_file, 'r', encoding='utf-8') as f:
                    version = f.read().strip()
            except:
                pass
        
        messagebox.showinfo(
            "Über CyberQuiz",
            f"🔒 CyberQuiz v{version}\n\n"
            "Allgemeines Lern- und Übungstool\n"
            "MVC Architecture\n\n"
            "© 2024"
        )
    
    def on_closing(self):
        """Cleanup beim Schließen"""
        # Speichere aktuelle Session vor dem Schließen
        self._save_current_session()
        self._save_statistics()  # Speichere Statistiken vor dem Schließen
        # Speichere Settings (Theme, Font, etc.) vor dem Schließen
        self._save_settings(self.theme.mode, self.font_size, getattr(self, 'single_choice_mode', True))
        self.destroy()


def main():
    """Hauptfunktion"""
    app = SimpleQuizMVC()
    app.mainloop()


if __name__ == "__main__":
    main()
