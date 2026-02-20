"""
Keybinding Settings Dialog - Dialog zum Konfigurieren von Tastenkombinationen
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Callable, Dict


class KeybindingSettingsDialog(tk.Toplevel):
    """Dialog zum Bearbeiten von Keybindings"""
    
    def __init__(self, parent, current_keybindings: Dict[str, str], on_save_callback: Optional[Callable] = None, theme_mode: str = 'purple', font_size: int = 10):
        super().__init__(parent)
        
        self.current_keybindings = current_keybindings.copy()
        self.on_save_callback = on_save_callback
        self.theme_mode = theme_mode
        self.font_size = font_size
        self.result = None
        
        # Lade Theme-Farben
        from src.ui.modern_theme import ModernTheme
        self.theme = ModernTheme(theme_mode)
        
        self.title("⌨️ Tastenbelegung anpassen")
        self.geometry("700x600")
        self.transient(parent)
        self.grab_set()
        
        # Setze Dialog-Hintergrundfarbe
        self.configure(bg=self.theme.colors['bg_primary'])
        
        # Key-Capture-Modus
        self.capturing_key = None
        self.capture_button = None
        
        self._setup_ui()
        self._load_keybindings()
        
        # Zentriere Dialog
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (self.winfo_width() // 2)
        y = (self.winfo_screenheight() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
    
    def _setup_ui(self):
        """Erstellt die UI"""
        main_frame = tk.Frame(self, bg=self.theme.colors['bg_primary'])
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Info-Text
        info_label = tk.Label(
            main_frame,
            text="Klicken Sie auf einen Button und drücken Sie die gewünschte Taste",
            font=("Arial", self.font_size),
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['text_secondary'],
            wraplength=650
        )
        info_label.pack(pady=(0, 10))
        
        # Scrollbarer Bereich
        canvas_frame = tk.Frame(main_frame, bg=self.theme.colors['bg_primary'])
        canvas_frame.pack(fill=tk.BOTH, expand=True)
        
        canvas = tk.Canvas(
            canvas_frame,
            bg=self.theme.colors['bg_primary'],
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        self.bindings_frame = tk.Frame(canvas, bg=self.theme.colors['bg_primary'])
        
        self.bindings_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.bindings_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Keybinding-Einträge
        self.key_entries = {}
        
        # Buttons
        button_frame = tk.Frame(main_frame, bg=self.theme.colors['bg_primary'])
        button_frame.pack(fill=tk.X, pady=(20, 0))
        
        ttk.Button(
            button_frame,
            text="✅ Speichern",
            command=self._on_save,
            style="Accent.TButton"
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="🔄 Zurücksetzen",
            command=self._on_reset
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame,
            text="❌ Abbrechen",
            command=self._on_cancel
        ).pack(side=tk.LEFT, padx=5)
    
    def _load_keybindings(self):
        """Lädt die Keybindings in die UI"""
        # Beschreibungen für Aktionen
        descriptions = {
            'option_1': 'Option 1 auswählen',
            'option_2': 'Option 2 auswählen',
            'option_3': 'Option 3 auswählen',
            'option_4': 'Option 4 auswählen',
            'option_5': 'Option 5 auswählen',
            'option_6': 'Option 6 auswählen',
            'option_7': 'Option 7 auswählen',
            'option_8': 'Option 8 auswählen',
            'submit_answer': 'Antwort einloggen',
            'next_question': 'Nächste Frage',
            'prev_question': 'Vorherige Frage',
            'jump_to_question': 'Zu Frage springen',
            'show_explanation': 'Erklärung anzeigen'
        }
        
        for action, key in self.current_keybindings.items():
            description = descriptions.get(action, action)
            self._add_keybinding_row(action, description, key)
    
    def _add_keybinding_row(self, action: str, description: str, current_key: str):
        """Fügt eine Keybinding-Zeile hinzu"""
        row_frame = tk.Frame(self.bindings_frame, bg=self.theme.colors['bg_primary'])
        row_frame.pack(fill=tk.X, pady=5, padx=5)
        
        # Beschreibung
        label = tk.Label(
            row_frame,
            text=description,
            width=25,
            anchor='w',
            font=("Arial", self.font_size),
            bg=self.theme.colors['bg_primary'],
            fg=self.theme.colors['text_primary']
        )
        label.pack(side=tk.LEFT, padx=(0, 10))
        
        # Key-Button
        key_display = self._format_key_display(current_key)
        button = tk.Button(
            row_frame,
            text=key_display,
            width=15,
            font=("Consolas", self.font_size),
            bg=self.theme.colors['bg_secondary'],
            fg=self.theme.colors['text_primary'],
            command=lambda: self._start_key_capture(action, button)
        )
        button.pack(side=tk.LEFT)
        
        self.key_entries[action] = button
    
    def _format_key_display(self, key: str) -> str:
        """Formatiert Key für Anzeige"""
        key_names = {
            'Return': '↵ Enter',
            'Left': '← Links',
            'Right': '→ Rechts',
            'Up': '↑ Oben',
            'Down': '↓ Unten',
            'space': '␣ Leertaste'
        }
        return key_names.get(key, key.upper())
    
    def _start_key_capture(self, action: str, button: tk.Button):
        """Startet Key-Capture für eine Aktion"""
        self.capturing_key = action
        self.capture_button = button
        
        # Ändere Button-Text
        button.config(text="⌨️ Taste drücken...")
        
        # Binde Key-Event
        self.bind('<Key>', self._on_key_captured)
    
    def _on_key_captured(self, event):
        """Handler wenn Taste gedrückt wurde"""
        if not self.capturing_key:
            return
        
        key = event.keysym
        
        # Ignoriere Modifier-Tasten
        if key in ['Shift_L', 'Shift_R', 'Control_L', 'Control_R', 'Alt_L', 'Alt_R']:
            return
        
        # Prüfe auf Duplikate
        if self._is_key_duplicate(key, self.capturing_key):
            messagebox.showwarning(
                "Duplikat",
                f"Die Taste '{self._format_key_display(key)}' ist bereits einer anderen Aktion zugewiesen!"
            )
            # Reset
            self.capture_button.config(text=self._format_key_display(self.current_keybindings[self.capturing_key]))
            self.capturing_key = None
            self.capture_button = None
            self.unbind('<Key>')
            return
        
        # Speichere neue Taste
        self.current_keybindings[self.capturing_key] = key
        self.capture_button.config(text=self._format_key_display(key))
        
        # Reset Capture-Modus
        self.capturing_key = None
        self.capture_button = None
        self.unbind('<Key>')
    
    def _is_key_duplicate(self, key: str, current_action: str) -> bool:
        """Prüft ob Taste bereits verwendet wird"""
        for action, assigned_key in self.current_keybindings.items():
            if action != current_action and assigned_key == key:
                return True
        return False
    
    def _on_save(self):
        """Speichert die Keybindings"""
        self.result = 'save'
        
        if self.on_save_callback:
            self.on_save_callback(self.current_keybindings)
        
        self.destroy()
    
    def _on_reset(self):
        """Setzt Keybindings auf Standard zurück"""
        if messagebox.askyesno("Zurücksetzen?", "Möchten Sie alle Tastenbelegungen auf die Standardwerte zurücksetzen?"):
            # Standard-Keybindings
            default_bindings = {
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
            
            self.current_keybindings = default_bindings
            
            # Aktualisiere UI
            for action, button in self.key_entries.items():
                key = default_bindings.get(action, '')
                button.config(text=self._format_key_display(key))
    
    def _on_cancel(self):
        """Bricht ab ohne zu speichern"""
        self.result = 'cancel'
        self.destroy()
