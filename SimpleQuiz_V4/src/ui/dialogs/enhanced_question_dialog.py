import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import uuid
import os
import shutil
from PIL import Image, ImageTk
import io
from settings_manager import SettingsManager

class EnhancedQuestionDialog(tk.Toplevel):
    """Erweiteter Dialog zum Erstellen und Bearbeiten von Fragen mit Notizen und Bildern"""
    
    def __init__(self, parent, question=None, on_save=None, data_manager=None):
        """
        Initialisiert den Dialog
        
        Args:
            parent: Übergeordnetes Fenster
            question: Zu bearbeitende Frage oder None für neue Frage
            on_save: Callback-Funktion, die nach dem Speichern aufgerufen wird
            data_manager: DataManager für Notizen und Bilder
        """
        super().__init__(parent)
        self.title("Frage bearbeiten" if question else "Neue Frage")
        
        # Settings Manager für Fenster-Einstellungen
        self.settings_manager = SettingsManager()
        
        # Standard-Geometrie setzen (etwas schmaler)
        self.geometry("750x1000")
        
        # Gespeicherte Fenstereinstellungen anwenden (falls vorhanden)
        try:
            self.settings_manager.apply_window_settings(self, "question_edit_dialog")
        except:
            pass  # Falls keine gespeicherten Einstellungen vorhanden, Standard beibehalten
        
        self.transient(parent)
        self.grab_set()
        
        # Automatisches Speichern beim Schließen einrichten
        def on_closing():
            self.settings_manager.save_window_geometry(self, "question_edit_dialog")
            self.on_cancel()
        
        self.protocol("WM_DELETE_WINDOW", on_closing)
        
        self.question = question or {}
        self.on_save = on_save
        self.data_manager = data_manager
        self.question_images = []
        self.image_widgets = []
        
        # Dialog-Inhalte erstellen
        self._create_widgets()
        
        # Bestehende Werte laden, falls vorhanden
        if question:
            self._load_question_values()
    
    def _create_widgets(self):
        """Erstellt die UI-Elemente"""
        # Scrollbares Hauptfenster
        canvas = tk.Canvas(self)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        main_frame = ttk.Frame(scrollable_frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frage-ID und Nummer
        id_frame = ttk.Frame(main_frame)
        id_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Fragenummer
        ttk.Label(id_frame, text="Fragenummer:").pack(side=tk.LEFT, padx=(0, 5))
        self.question_number_entry = ttk.Entry(id_frame, width=10)
        self.question_number_entry.pack(side=tk.LEFT, padx=(0, 20))
        
        # Modul / Kategorie Dropdown
        ttk.Label(id_frame, text="Modul/Kategorie:").pack(side=tk.LEFT, padx=(0, 5))
        self.module_var = tk.StringVar()
        self.module_combo = ttk.Combobox(id_frame, textvariable=self.module_var, width=30)
        
        # Verfügbare Module laden
        modules = [
            "Allgemein", "Sonstiges"
        ]
        self.module_combo['values'] = modules
        self.module_combo.pack(side=tk.LEFT)
        
        # Fragetext
        question_frame = ttk.LabelFrame(main_frame, text="Frage", padding="10")
        question_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.question_text = tk.Text(question_frame, height=4, wrap=tk.WORD)
        question_scrollbar = ttk.Scrollbar(question_frame, orient="vertical", command=self.question_text.yview)
        self.question_text.configure(yscrollcommand=question_scrollbar.set)
        
        self.question_text.pack(side="left", fill="both", expand=True)
        question_scrollbar.pack(side="right", fill="y")
        
        # Bilder-Bereich (NEU!)
        images_frame = ttk.LabelFrame(main_frame, text="📷 Bilder zur Frage", padding="10")
        images_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Bild-Upload-Bereich
        upload_frame = ttk.Frame(images_frame)
        upload_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Button(upload_frame, text="📁 Bild aus Datei", 
                  command=self._add_image_from_file).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(upload_frame, text="📋 Aus Zwischenablage (Strg+V)", 
                  command=self._paste_image_from_clipboard).pack(side=tk.LEFT, padx=(0, 10))
        
        # Info-Label
        ttk.Label(upload_frame, text="💡 Tipp: Verwenden Sie Snipping Tool und fügen Sie mit Strg+V ein", 
                 foreground="gray").pack(side=tk.LEFT)
        
        # Bilder-Anzeige-Bereich
        self.images_display_frame = ttk.Frame(images_frame)
        self.images_display_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Drag & Drop Bereich
        drop_frame = tk.Frame(images_frame, relief="solid", borderwidth=2, bg="#f0f0f0")
        drop_frame.pack(fill=tk.X, pady=(10, 0))
        
        drop_label = tk.Label(drop_frame, text="📂 Bilder hier hineinziehen (Drag & Drop)\n(Oder verwenden Sie die Buttons oben)", 
                             font=("Segoe UI", 10), foreground="gray", bg="#f0f0f0")
        drop_label.pack(pady=20)
        
        # Vereinfachte Drag & Drop Info (echtes D&D ist komplex in Tkinter)
        info_label = tk.Label(drop_frame, text="💡 Tipp: Verwenden Sie 'Bild aus Datei' oder Strg+V für beste Ergebnisse", 
                             font=("Segoe UI", 8), foreground="blue", bg="#f0f0f0")
        info_label.pack(pady=(0, 10))
        
        # Antwortoptionen
        answers_frame = ttk.LabelFrame(main_frame, text="Antwortoptionen", padding="10")
        answers_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.answer_entries = []
        self.answer_vars = []
        
        for i in range(11):  # Bis zu 8 Antwortoptionen (A-H)
            row_frame = ttk.Frame(answers_frame)
            row_frame.pack(fill=tk.X, pady=2)
            
            # Checkbox für richtige Antwort
            var = tk.BooleanVar()
            self.answer_vars.append(var)
            
            chk = ttk.Checkbutton(row_frame, variable=var)
            chk.pack(side=tk.LEFT, anchor=tk.N, padx=(0, 5))
            
            # Buchstabe (A, B, C, ...)
            ttk.Label(row_frame, text=f"{chr(65+i)}:", width=3).pack(side=tk.LEFT, anchor=tk.N)
            
            # Mehrzeiliges Textfeld statt Entry (für Code/Befehle mit Zeilenumbrüchen)
            text_widget = tk.Text(row_frame, height=3, width=60, wrap=tk.WORD)
            text_widget.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))
            self.answer_entries.append(text_widget)
        
        # Erklärung
        explanation_frame = ttk.LabelFrame(main_frame, text="Erklärung", padding="10")
        explanation_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.explanation_text = tk.Text(explanation_frame, height=4, wrap=tk.WORD)
        explanation_scrollbar = ttk.Scrollbar(explanation_frame, orient="vertical", command=self.explanation_text.yview)
        self.explanation_text.configure(yscrollcommand=explanation_scrollbar.set)
        
        self.explanation_text.pack(side="left", fill="both", expand=True)
        explanation_scrollbar.pack(side="right", fill="y")
        
        # Merksatz
        merksatz_frame = ttk.LabelFrame(main_frame, text="Merksatz", padding="10")
        merksatz_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.merksatz_text = tk.Text(merksatz_frame, height=3, wrap=tk.WORD)
        merksatz_scrollbar = ttk.Scrollbar(merksatz_frame, orient="vertical", command=self.merksatz_text.yview)
        self.merksatz_text.configure(yscrollcommand=merksatz_scrollbar.set)
        
        self.merksatz_text.pack(side="left", fill="both", expand=True)
        merksatz_scrollbar.pack(side="right", fill="y")
        
        # Persönliche Notizen (NEU!)
        notes_frame = ttk.LabelFrame(main_frame, text="📝 Persönliche Notizen", padding="10")
        notes_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        ttk.Label(notes_frame, text="💡 Hier können Sie persönliche Notizen zu dieser Frage hinzufügen:", 
                 foreground="gray").pack(anchor=tk.W, pady=(0, 5))
        
        self.notes_text = tk.Text(notes_frame, height=4, wrap=tk.WORD, background="#f8f9fa")
        notes_scrollbar = ttk.Scrollbar(notes_frame, orient="vertical", command=self.notes_text.yview)
        self.notes_text.configure(yscrollcommand=notes_scrollbar.set)
        
        self.notes_text.pack(side="left", fill="both", expand=True)
        notes_scrollbar.pack(side="right", fill="y")
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="Abbrechen", command=self.on_cancel).pack(side=tk.RIGHT, padx=(10, 0))
        ttk.Button(button_frame, text="Speichern", command=self.on_save_question).pack(side=tk.RIGHT)
        
        # Keyboard Shortcuts
        self.bind('<Control-v>', lambda e: self._paste_image_from_clipboard())
        self.bind('<Control-s>', lambda e: self.on_save_question())
        self.bind('<Escape>', lambda e: self.on_cancel())
    
    def _add_image_from_file(self):
        """Fügt ein Bild aus einer Datei hinzu"""
        file_path = filedialog.askopenfilename(
            title="Bild auswählen",
            filetypes=[
                ("Bild-Dateien", "*.png *.jpg *.jpeg *.gif *.bmp *.tiff"),
                ("Alle Dateien", "*.*")
            ]
        )
        
        if file_path:
            self._add_image(file_path)
    
    def _paste_image_from_clipboard(self):
        """Fügt ein Bild aus der Zwischenablage hinzu"""
        try:
            if ImageGrab is None:
                messagebox.showwarning("Nicht verfügbar", 
                                     "Zwischenablage-Funktion nicht verfügbar.\n"
                                     "Verwenden Sie stattdessen 'Bild aus Datei'.")
                return
                
            # Versuche Bild aus Zwischenablage zu holen
            img = ImageGrab.grabclipboard()
            if img:
                # Temporäre Datei erstellen
                import sys
                if getattr(sys, 'frozen', False):
                    temp_dir = os.path.join(os.path.dirname(sys.executable), "data", "temp_images")
                else:
                    temp_dir = os.path.join(os.path.dirname(__file__), "data", "temp_images")
                os.makedirs(temp_dir, exist_ok=True)
                temp_path = os.path.join(temp_dir, f"clipboard_{uuid.uuid4().hex}.png")
                img.save(temp_path)
                self._add_image(temp_path)
                messagebox.showinfo("Erfolg", "Bild aus Zwischenablage eingefügt!")
            else:
                messagebox.showwarning("Warnung", "Kein Bild in der Zwischenablage gefunden.")
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Einfügen aus Zwischenablage: {e}")
    
    def _add_image(self, image_path):
        """Fügt ein Bild zur Frage hinzu"""
        try:
            # Bild laden und Thumbnail erstellen
            img = Image.open(image_path)
            
            # Thumbnail erstellen (max 200x150)
            img.thumbnail((200, 150), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            
            # Bild-Widget erstellen
            image_frame = ttk.Frame(self.images_display_frame, relief="solid", borderwidth=1)
            image_frame.pack(side=tk.LEFT, padx=5, pady=5)
            
            # Bild anzeigen
            image_label = ttk.Label(image_frame, image=photo)
            image_label.image = photo  # Referenz behalten
            image_label.pack(pady=5)
            
            # Dateiname anzeigen
            filename = os.path.basename(image_path)
            ttk.Label(image_frame, text=filename, font=("Segoe UI", 8)).pack()
            
            # Löschen-Button
            ttk.Button(image_frame, text="❌", 
                      command=lambda: self._remove_image(image_path, image_frame)).pack(pady=2)
            
            # Zur Liste hinzufügen
            self.question_images.append(image_path)
            self.image_widgets.append(image_frame)
            
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Laden des Bildes: {e}")
    
    def _remove_image(self, image_path, image_frame):
        """Entfernt ein Bild"""
        if image_path in self.question_images:
            self.question_images.remove(image_path)
        if image_frame in self.image_widgets:
            self.image_widgets.remove(image_frame)
        image_frame.destroy()
    
    def _on_drop(self, event):
        """Placeholder für zukünftige Drag & Drop Implementierung"""
        # Echtes Drag & Drop ist komplex in Tkinter und erfordert zusätzliche Bibliotheken
        # Für jetzt verwenden wir die Datei-Auswahl und Zwischenablage-Funktionen
        pass
    
    def _load_question_values(self):
        """Lädt die Werte einer bestehenden Frage"""
        # Fragenummer
        if "question_number" in self.question:
            self.question_number_entry.insert(0, str(self.question["question_number"]))
        
        # Modul
        if "module" in self.question:
            self.module_var.set(self.question["module"])
        
        # Fragetext
        if "question_text" in self.question:
            self.question_text.insert("1.0", self.question["question_text"])
        elif "question" in self.question:  # Fallback für älteres Format
            self.question_text.insert("1.0", self.question["question"])
        
        # Antwortoptionen
        options = self.question.get("options", [])
        for i, option in enumerate(options):
            if i < len(self.answer_entries):
                if isinstance(option, dict):
                    self.answer_entries[i].insert("1.0", option.get("text", ""))
                else:
                    self.answer_entries[i].insert("1.0", str(option))
        
        # Richtige Antworten
        correct_answers = self.question.get("correct_answers", [])
        for answer in correct_answers:
            if isinstance(answer, str) and answer.isalpha():
                # Buchstaben-Format (A, B, C, ...)
                index = ord(answer.upper()) - 65
                if 0 <= index < len(self.answer_vars):
                    self.answer_vars[index].set(True)
            elif isinstance(answer, int):
                # Index-Format (0, 1, 2, ...)
                if 0 <= answer < len(self.answer_vars):
                    self.answer_vars[answer].set(True)
        
        # Erklärung
        if "explanation" in self.question:
            self.explanation_text.insert("1.0", self.question["explanation"])
        
        # Merksatz
        if "Merksatz" in self.question:
            self.merksatz_text.insert("1.0", self.question["Merksatz"])
        
        # Persönliche Notizen laden (NEU!)
        if self.data_manager and "id" in self.question:
            note = self.data_manager.get_note(self.question["id"])
            if note:
                self.notes_text.insert("1.0", note)
        
        # Bilder laden (NEU!)
        if "images" in self.question:
            for image_path in self.question["images"]:
                if os.path.exists(image_path):
                    self._add_image(image_path)
    
    def on_save_question(self):
        """Speichert die Frage"""
        question_data = {}
        
        # ID beibehalten oder neue generieren
        if "id" in self.question:
            question_data["id"] = self.question["id"]
        else:
            question_data["id"] = str(uuid.uuid4())
        
        # Fragenummer
        try:
            question_number = int(self.question_number_entry.get().strip())
            question_data["question_number"] = question_number
        except ValueError:
            messagebox.showerror("Fehler", "Bitte geben Sie eine gültige Fragenummer ein.")
            return
        
        # Modul
        module = self.module_var.get().strip()
        if module:
            question_data["module"] = module
        
        # Fragetext
        question_text = self.question_text.get("1.0", "end-1c").strip()
        if not question_text:
            messagebox.showerror("Fehler", "Bitte geben Sie eine Frage ein.")
            return
        question_data["question_text"] = question_text
        
        # Antwortoptionen
        options = []
        for i, entry in enumerate(self.answer_entries):
            text = entry.get("1.0", tk.END).strip()
            if text:
                option_id = chr(65 + i)  # A, B, C, ...
                options.append({"id": option_id, "text": text})
        
        if len(options) < 2:
            messagebox.showerror("Fehler", "Bitte geben Sie mindestens zwei Antwortoptionen ein.")
            return
        question_data["options"] = options
        
        # Richtige Antworten
        correct_answers = []
        for i, var in enumerate(self.answer_vars):
            if var.get() and i < len(options):
                answer_letter = chr(65 + i)
                correct_answers.append(answer_letter)
        
        if not correct_answers:
            messagebox.showerror("Fehler", "Bitte wählen Sie mindestens eine richtige Antwort aus.")
            return
        question_data["correct_answers"] = correct_answers
        
        # Erklärung
        explanation = self.explanation_text.get("1.0", "end-1c").strip()
        if explanation:
            question_data["explanation"] = explanation
        
        # Merksatz
        merksatz = self.merksatz_text.get("1.0", "end-1c").strip()
        if merksatz:
            question_data["Merksatz"] = merksatz
        
        # Bilder hinzufügen (NEU!)
        if self.question_images:
            question_data["images"] = self.question_images.copy()
        
        # Typ der Frage
        question_data["type"] = "multiple-choice"
        
        # Persönliche Notizen speichern (NEU!)
        if self.data_manager:
            note = self.notes_text.get("1.0", "end-1c").strip()
            self.data_manager.set_note(question_data["id"], note)
        
        # Callback aufrufen
        if self.on_save:
            self.on_save(question_data)
        
        self.destroy()
    
    def on_cancel(self):
        """Bricht den Dialog ab"""
        self.destroy()

# Import für Zwischenablage (falls verfügbar)
try:
    from PIL import ImageGrab
except ImportError:
    ImageGrab = None
