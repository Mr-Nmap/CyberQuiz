import tkinter as tk
from tkinter import ttk, messagebox
import uuid

class QuestionDialog(tk.Toplevel):
    """Dialog zum Erstellen und Bearbeiten von Fragen"""
    
    def __init__(self, parent, question=None, on_save=None):
        """
        Initialisiert den Dialog
        
        Args:
            parent: Übergeordnetes Fenster
            question: Zu bearbeitende Frage oder None für neue Frage
            on_save: Callback-Funktion, die nach dem Speichern aufgerufen wird
        """
        super().__init__(parent)
        self.title("Frage bearbeiten" if question else "Neue Frage")
        # Etwas schmaleres Fenster, Höhe beibehalten
        self.geometry("600x800")
        self.transient(parent)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self.on_cancel)
        
        self.question = question or {}  # Leere Frage bei None
        self.on_save = on_save
        
        # Dialog-Inhalte erstellen
        self._create_widgets()
        
        # Bestehende Werte laden, falls vorhanden
        if question:
            self._load_question_values()
    
    def _create_widgets(self):
        """Erstellt die UI-Elemente"""
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Frage-ID und Nummer
        id_frame = ttk.Frame(main_frame)
        id_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Fragenummer
        ttk.Label(id_frame, text="Fragenummer:").pack(side=tk.LEFT, padx=(0, 5))
        self.question_number_entry = ttk.Entry(id_frame, width=10)
        self.question_number_entry.pack(side=tk.LEFT, padx=(0, 20))
        
        # Modul / Kategorie
        ttk.Label(id_frame, text="Modul/Kategorie:").pack(side=tk.LEFT, padx=(0, 5))
        # Hier Dropdown statt Textfeld verwenden
        self.module_var = tk.StringVar()
        self.module_combo = ttk.Combobox(id_frame, textvariable=self.module_var, width=30)
        
        # Module aus dem DataManager laden
        try:
            modules = parent.data_manager.get_modules()
            self.module_combo['values'] = modules
        except Exception as e:
            print(f"Fehler beim Laden der Module: {e}")
            self.module_combo['values'] = [""]
            
        self.module_combo.pack(side=tk.LEFT)
        
        # Frage
        question_frame = ttk.LabelFrame(main_frame, text="Frage")
        question_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.question_text = tk.Text(question_frame, wrap=tk.WORD, height=8)
        self.question_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Antwortoptionen
        answers_frame = ttk.LabelFrame(main_frame, text="Antwortoptionen")
        answers_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Container für die Antworten
        self.answers_container = ttk.Frame(answers_frame)
        self.answers_container.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Standard-Antwortfelder (A-K) – bis zu 11 Optionen
        self.answer_entries = []
        self.answer_vars = []
        
        for i in range(11):
            ans_frame = ttk.Frame(self.answers_container)
            ans_frame.pack(fill=tk.X, pady=2)
            
            # Checkbox für korrekte Antwort
            var = tk.BooleanVar(value=False)
            self.answer_vars.append(var)
            cb = ttk.Checkbutton(ans_frame, text="", variable=var)
            cb.pack(side=tk.LEFT)
            
            # Label mit Buchstabe
            letter = chr(65 + i)  # A, B, C, ...
            ttk.Label(ans_frame, text=f"{letter}:").pack(side=tk.LEFT, padx=(0, 5))
            
            # Eingabefeld
            entry = ttk.Entry(ans_frame, width=70)
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
            self.answer_entries.append(entry)
        
        # Erklärung
        explanation_frame = ttk.LabelFrame(main_frame, text="Erklärung")
        explanation_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.explanation_text = tk.Text(explanation_frame, wrap=tk.WORD, height=6)
        self.explanation_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Merksatz
        merksatz_frame = ttk.LabelFrame(main_frame, text="💡 Merksatz")
        merksatz_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.merksatz_text = tk.Text(merksatz_frame, wrap=tk.WORD, height=4)
        self.merksatz_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(btn_frame, text="Speichern", command=self.on_save_question).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Abbrechen", command=self.on_cancel).pack(side=tk.RIGHT, padx=5)
    
    def _load_question_values(self):
        """Lädt die Werte der zu bearbeitenden Frage in die UI"""
        # Grunddaten
        if "question_number" in self.question:
            self.question_number_entry.insert(0, str(self.question["question_number"]))
        
        # Modul / Kategorie
        module_value = self.question.get("module", "")
        self.module_var.set(module_value)
        
        # Wenn das Modul nicht in der Liste ist, fügen wir es hinzu
        if module_value and module_value not in self.module_combo['values']:
            values = list(self.module_combo['values'])
            values.append(module_value)
            self.module_combo['values'] = values
        
        # Fragetext
        # Verwende question_text statt question für die Konsistenz mit dem JSON-Format
        if "question_text" in self.question:
            self.question_text.insert("1.0", self.question["question_text"])
        elif "question" in self.question:  # Fallback für alte Einträge
            self.question_text.insert("1.0", self.question["question"])
        
        # Antwortoptionen
        if "options" in self.question and isinstance(self.question["options"], list):
            for i, option in enumerate(self.question["options"]):
                if i < len(self.answer_entries):
                    # Unterstütze sowohl Dictionary-Format als auch String-Format
                    if isinstance(option, dict) and "text" in option:
                        self.answer_entries[i].insert(0, option["text"])
                    else:
                        self.answer_entries[i].insert(0, str(option))
        
        # Richtige Antworten
        if "correct_answers" in self.question and isinstance(self.question["correct_answers"], list):
            # Korrekte Antworten können als Indizes oder Buchstaben vorliegen
            for ans in self.question["correct_answers"]:
                idx = -1
                if isinstance(ans, int):
                    idx = ans
                elif isinstance(ans, str) and len(ans) == 1:
                    # Buchstaben in Index umwandeln (A=0, B=1, ...)
                    idx = ord(ans.upper()) - 65
                
                if 0 <= idx < len(self.answer_vars):
                    self.answer_vars[idx].set(True)
        
        # Erklärung
        if "explanation" in self.question:
            self.explanation_text.insert("1.0", self.question["explanation"])
        
        # Merksatz
        if "Merksatz" in self.question:
            self.merksatz_text.insert("1.0", self.question["Merksatz"])
    
    def on_save_question(self):
        """Speichert die Frage und schließt den Dialog"""
        # Daten sammeln
        question_data = {}
        
        # ID beibehalten oder neue generieren
        if "id" in self.question:
            question_data["id"] = self.question["id"]
        else:
            question_data["id"] = str(uuid.uuid4())
        
        # Fragenummer
        question_number = self.question_number_entry.get().strip()
        if question_number:
            try:
                question_data["question_number"] = int(question_number)
            except ValueError:
                question_data["question_number"] = question_number
        
        # Modul / Kategorie
        question_data["module"] = self.module_var.get().strip()
        
        # Fragetext
        question_text = self.question_text.get("1.0", "end-1c").strip()
        if not question_text:
            messagebox.showerror("Fehler", "Bitte geben Sie eine Frage ein.")
            return
        # Verwende question_text als Feldname für die Konsistenz mit dem JSON-Format
        question_data["question_text"] = question_text
        
        # Antwortoptionen
        options = []
        for i, entry in enumerate(self.answer_entries):
            text = entry.get().strip()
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
            if var.get() and i < len(options) and options[i]:  # Nur auswählen, wenn Option nicht leer
                # Buchstaben (A, B, C, ...) statt Indizes (0, 1, 2, ...) speichern
                answer_letter = chr(65 + i)  # 65 = ASCII 'A'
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
        
        # Typ der Frage (immer multiple-choice)
        question_data["type"] = "multiple-choice"
        
        # Callback aufrufen
        if self.on_save:
            self.on_save(question_data)
        
        self.destroy()
    
    def on_cancel(self):
        """Bricht den Dialog ab"""
        self.destroy()

# Test-Code, wenn das Modul direkt ausgeführt wird
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Test")
    
    def on_save(data):
        import json
        print(json.dumps(data, indent=2))
    
    btn = ttk.Button(root, text="Neue Frage", 
                    command=lambda: QuestionDialog(root, on_save=on_save))
    btn.pack(padx=20, pady=20)
    
    # Test mit vorhandener Frage
    test_q = {
        "id": "123",
        "question_number": 42,
        "module": "Star Trek",
        "question": "Wer ist der Captain der USS Enterprise NCC-1701-D?",
        "options": [
            "James T. Kirk",
            "Jean-Luc Picard",
            "Benjamin Sisko",
            "Kathryn Janeway"
        ],
        "correct_answers": [1],
        "explanation": "Jean-Luc Picard ist der Captain der Enterprise-D in Star Trek: The Next Generation."
    }
    
    btn2 = ttk.Button(root, text="Frage bearbeiten", 
                     command=lambda: QuestionDialog(root, question=test_q, on_save=on_save))
    btn2.pack(padx=20, pady=20)
    
    root.mainloop()
