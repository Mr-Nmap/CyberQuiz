import tkinter as tk
from tkinter import ttk, messagebox

class BatchModuleAssignmentDialog(tk.Toplevel):
    """Dialog zur Massenzuweisung von Modulen für mehrere Fragen"""
    
    def __init__(self, parent, data_manager, on_complete=None):
        """
        Initialisiert den Dialog zur Massenzuweisung von Modulen
        
        Args:
            parent: Übergeordnetes Fenster
            data_manager: DataManager-Instanz
            on_complete: Callback-Funktion, die nach der Zuweisung aufgerufen wird
        """
        super().__init__(parent)
        self.title("Modul-Massenzuweisung")
        self.geometry("500x350")
        self.transient(parent)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self.on_cancel)
        
        self.data_manager = data_manager
        self.on_complete = on_complete
        
        self.create_widgets()
        
    def create_widgets(self):
        """Erstellt die UI-Elemente"""
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Informationstext
        info_text = (
            "Hier können Sie ein Modul für mehrere oder alle Fragen zuweisen. "
            "Dies ist besonders nützlich, um große Mengen von Fragen zu kategorisieren."
        )
        ttk.Label(main_frame, text=info_text, wraplength=480).pack(pady=(0, 20))
        
        # Modulauswahl
        module_frame = ttk.Frame(main_frame)
        module_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(module_frame, text="Modul auswählen:").pack(side=tk.LEFT, padx=(0, 10))
        
        self.module_var = tk.StringVar()
        self.module_combo = ttk.Combobox(module_frame, textvariable=self.module_var, width=40)
        
        # Module laden
        try:
            modules = self.data_manager.get_modules()
            self.module_combo['values'] = modules
        except Exception as e:
            print(f"Fehler beim Laden der Module: {e}")
            self.module_combo['values'] = [""]
            
        self.module_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Filter-Optionen
        filter_frame = ttk.LabelFrame(main_frame, text="Filter")
        filter_frame.pack(fill=tk.X, pady=15)
        
        # Option für alle Fragen
        self.all_questions_var = tk.BooleanVar(value=True)
        ttk.Radiobutton(filter_frame, text="Alle Fragen", variable=self.all_questions_var, 
                       value=True, command=self.update_ui).pack(anchor=tk.W, pady=5, padx=10)
        
        # Option für Fragen ohne Modul
        self.questions_without_module_var = tk.BooleanVar(value=False)
        ttk.Radiobutton(filter_frame, text="Nur Fragen ohne Modul", variable=self.all_questions_var,
                       value=False, command=self.update_ui).pack(anchor=tk.W, pady=5, padx=10)
        
        # Option für Überschreiben bestehender Module
        self.overwrite_var = tk.BooleanVar(value=True)
        self.overwrite_check = ttk.Checkbutton(filter_frame, text="Bestehende Modulzuweisungen überschreiben",
                                            variable=self.overwrite_var)
        self.overwrite_check.pack(anchor=tk.W, pady=5, padx=10)
        
        # Statistic frame
        stat_frame = ttk.LabelFrame(main_frame, text="Statistik")
        stat_frame.pack(fill=tk.X, pady=15)
        
        self.stats_label = ttk.Label(stat_frame, text="")
        self.stats_label.pack(pady=5, padx=10, anchor=tk.W)
        self.update_stats()
        
        # Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(btn_frame, text="Anwenden", command=self.apply_module).pack(side=tk.RIGHT, padx=5)
        ttk.Button(btn_frame, text="Abbrechen", command=self.on_cancel).pack(side=tk.RIGHT, padx=5)
    
    def update_ui(self):
        """Aktualisiert die UI basierend auf den ausgewählten Optionen"""
        self.overwrite_check.config(state=tk.NORMAL if self.all_questions_var.get() else tk.DISABLED)
        self.update_stats()
    
    def update_stats(self):
        """Aktualisiert die Statistikanzeige"""
        all_questions = self.data_manager.get_all_questions()
        total_questions = len(all_questions)
        
        # Anzahl Fragen ohne Modul
        questions_without_module = [q for q in all_questions if not q.get("module")]
        without_module_count = len(questions_without_module)
        
        # Anzahl Fragen mit Modul
        with_module_count = total_questions - without_module_count
        
        stats_text = f"Gesamtfragen: {total_questions}\n"
        stats_text += f"Fragen mit Modul: {with_module_count}\n"
        stats_text += f"Fragen ohne Modul: {without_module_count}\n\n"
        
        if self.all_questions_var.get():
            if self.overwrite_var.get():
                affected_count = total_questions
                stats_text += f"Diese Aktion wird das Modul für ALLE {affected_count} Fragen setzen."
            else:
                affected_count = without_module_count
                stats_text += f"Diese Aktion wird das Modul für {affected_count} Fragen ohne Modul setzen."
        else:
            affected_count = without_module_count
            stats_text += f"Diese Aktion wird das Modul für {affected_count} Fragen ohne Modul setzen."
        
        self.stats_label.config(text=stats_text)
    
    def apply_module(self):
        """Wendet das ausgewählte Modul auf die gefilterten Fragen an"""
        module = self.module_var.get().strip()
        if not module:
            messagebox.showerror("Fehler", "Bitte wählen Sie ein Modul aus.")
            return
        
        all_questions = self.data_manager.get_all_questions()
        updated_count = 0
        
        for question in all_questions:
            # Prüfen, ob die Frage aktualisiert werden soll
            should_update = False
            
            if self.all_questions_var.get():
                # Alle Fragen aktualisieren, falls Überschreiben aktiviert ist oder die Frage kein Modul hat
                if self.overwrite_var.get() or not question.get("module"):
                    should_update = True
            else:
                # Nur Fragen ohne Modul aktualisieren
                if not question.get("module"):
                    should_update = True
            
            # Wenn die Frage aktualisiert werden soll, Modul setzen
            if should_update:
                question["module"] = module
                updated_count += 1
        
        # Änderungen speichern
        success = self.data_manager.save_questions()
        
        if success:
            messagebox.showinfo("Modul-Zuweisung abgeschlossen", 
                               f"Das Modul '{module}' wurde erfolgreich für {updated_count} Fragen zugewiesen.")
            
            # Callback aufrufen, wenn vorhanden (z.B. zum Neuladen der Fragen)
            if self.on_complete:
                self.on_complete()
                
            self.destroy()
        else:
            messagebox.showerror("Fehler", "Fehler beim Speichern der Änderungen.")
    
    def on_cancel(self):
        """Schließt den Dialog ohne Änderungen"""
        self.destroy()


if __name__ == "__main__":
    # Test-Code
    root = tk.Tk()
    root.title("Test")
    
    # Mock DataManager für Testzwecke
    class MockDataManager:
        def get_modules(self):
            return ["Modul A", "Modul B", "Modul C"]
        
        def get_all_questions(self):
            return [
                {"id": 1, "question": "Frage 1", "module": "Modul A"},
                {"id": 2, "question": "Frage 2"},
                {"id": 3, "question": "Frage 3"},
                {"id": 4, "question": "Frage 4", "module": "Modul B"}
            ]
        
        def save_questions(self):
            print("Fragen gespeichert")
            return True
    
    mock_dm = MockDataManager()
    
    def on_complete():
        print("Zuweisung abgeschlossen")
    
    btn = ttk.Button(root, text="Modul-Massenzuweisung", 
                    command=lambda: BatchModuleAssignmentDialog(root, mock_dm, on_complete))
    btn.pack(padx=20, pady=20)
    
    root.mainloop()
