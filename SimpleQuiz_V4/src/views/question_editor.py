"""
Question Editor View - UI für Fragen erstellen/bearbeiten
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from typing import Optional, Callable, List
import os
from PIL import Image, ImageTk

from src.models import Question, Option


class QuestionEditorDialog(tk.Toplevel):
    """Dialog zum Erstellen/Bearbeiten von Fragen"""
    
    def __init__(self, parent, question: Optional[Question] = None, all_modules: List[str] = None, theme=None):
        super().__init__(parent)
        
        self.question = question
        self.all_modules = all_modules or []
        self.result = None
        self.screenshot_paths = []  # Liste von Screenshot-Pfaden
        
        # Theme-Farben (verwende übergebenes Theme oder hole es vom Parent)
        if theme:
            self.bg_color = theme.colors['bg_primary']
            self.fg_color = theme.colors['text_primary']
            self.secondary_bg = theme.colors['bg_secondary']
        elif hasattr(parent, 'theme'):
            self.bg_color = parent.theme.colors['bg_primary']
            self.fg_color = parent.theme.colors['text_primary']
            self.secondary_bg = parent.theme.colors['bg_secondary']
        else:
            # Fallback auf Cyber-Theme
            self.bg_color = '#0a0e27'
            self.fg_color = '#00FF41'
            self.secondary_bg = '#161B22'
        
        self.title("Frage bearbeiten" if question else "Neue Frage erstellen")
        self.geometry("800x700")
        self.minsize(600, 500)
        self.resizable(True, True)
        
        # Dunkler Hintergrund
        self.configure(bg=self.bg_color)
        
        # Dunkle Titelleiste für Windows
        self.after(10, self._apply_dark_titlebar)
        
        self.setup_ui()
        
        if question:
            self.load_question(question)
        
        # Modal
        self.transient(parent)
        self.grab_set()
        
        # Zentriere Dialog
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (self.winfo_width() // 2)
        y = (self.winfo_screenheight() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
    
    def _apply_dark_titlebar(self):
        """Aktiviert dunkle Titelleiste für Windows 10/11"""
        try:
            import ctypes
            self.update()
            DWMWA_USE_IMMERSIVE_DARK_MODE = 20
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            if hwnd == 0:
                hwnd = self.winfo_id()
            value = ctypes.c_int(2)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 
                DWMWA_USE_IMMERSIVE_DARK_MODE, 
                ctypes.byref(value), 
                ctypes.sizeof(value)
            )
            self.update_idletasks()
        except:
            pass
    
    def setup_ui(self):
        """Erstellt die UI"""
        # Canvas mit Scrollbar für scrollbaren Inhalt
        canvas = tk.Canvas(self, bg=self.bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        
        main_frame = tk.Frame(canvas, bg=self.bg_color)
        
        # Frame in Canvas einbetten
        canvas_frame = canvas.create_window((0, 0), window=main_frame, anchor="nw")
        
        # Scrollbar konfigurieren
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Pack canvas und scrollbar
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(20, 0), pady=20)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 20), pady=20)
        
        # Update scroll region wenn Frame sich ändert
        def on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))
        main_frame.bind("<Configure>", on_frame_configure)
        
        # Mausrad-Scrolling
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", on_mousewheel)
        
        # Frage-Text
        tk.Label(main_frame, text="Frage:", font=("Consolas", 10, "bold"),
                bg=self.bg_color, fg=self.fg_color).pack(anchor=tk.W, pady=(0, 5))
        self.question_text = tk.Text(main_frame, wrap=tk.WORD, height=4, font=("Consolas", 10),
                                    bg='#0d1117', fg=self.fg_color, insertbackground=self.fg_color,
                                    relief=tk.FLAT, borderwidth=1)
        self.question_text.pack(fill=tk.X, pady=(0, 10))
        
        # Antwort-Optionen
        tk.Label(main_frame, text="Antwort-Optionen:", font=("Consolas", 10, "bold"),
                bg=self.bg_color, fg=self.fg_color).pack(anchor=tk.W, pady=(0, 5))
        
        self.options_frame = tk.Frame(main_frame, bg=self.bg_color)
        self.options_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.option_entries = []
        self.option_correct_vars = []
        self.option_frames = []
        
        # Starte mit A-G
        self.current_options = ['A', 'B', 'C', 'D', 'E', 'F', 'G']
        
        for i, letter in enumerate(self.current_options):
            opt_frame = tk.Frame(self.options_frame, bg=self.bg_color)
            opt_frame.pack(fill=tk.X, pady=2)
            self.option_frames.append(opt_frame)
            
            tk.Label(opt_frame, text=f"{letter})", width=3, bg=self.bg_color, fg=self.fg_color).pack(side=tk.LEFT)
            
            entry = tk.Entry(opt_frame, font=("Consolas", 10), bg='#0d1117', fg=self.fg_color,
                           insertbackground=self.fg_color, relief=tk.FLAT, borderwidth=1)
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
            self.option_entries.append(entry)
            
            var = tk.BooleanVar()
            cb = tk.Checkbutton(opt_frame, text="Richtig", variable=var, bg=self.bg_color,
                              fg=self.fg_color, selectcolor=self.secondary_bg,
                              activebackground=self.bg_color, activeforeground=self.fg_color)
            cb.pack(side=tk.LEFT, padx=5)
            self.option_correct_vars.append(var)
        
        # Buttons zum Hinzufügen/Entfernen von Optionen
        option_btn_frame = tk.Frame(main_frame, bg=self.bg_color)
        option_btn_frame.pack(fill=tk.X, pady=(5, 10))
        
        tk.Button(option_btn_frame, text="➕ Option hinzufügen", command=self._add_option,
                 bg='#161B22', fg='#00FF41',
                 activebackground='#1a1f3a', activeforeground='#00FF41',
                 relief=tk.FLAT, borderwidth=1, padx=10, pady=5).pack(side=tk.LEFT, padx=5)
        
        tk.Button(option_btn_frame, text="➖ Letzte Option entfernen", command=self._remove_option,
                 bg='#161B22', fg='#FF0000',
                 activebackground='#1a1f3a', activeforeground='#FF0000',
                 relief=tk.FLAT, borderwidth=1, padx=10, pady=5).pack(side=tk.LEFT, padx=5)
        
        # Explanation
        tk.Label(main_frame, text="📝 Erklärung (Explanation):", font=("Consolas", 10, "bold"),
                bg=self.bg_color, fg=self.fg_color).pack(anchor=tk.W, pady=(0, 5))
        self.explanation_text = tk.Text(main_frame, wrap=tk.WORD, height=4, font=("Consolas", 10),
                                       bg='#0d1117', fg=self.fg_color, insertbackground=self.fg_color,
                                       relief=tk.FLAT, borderwidth=1)
        self.explanation_text.pack(fill=tk.X, pady=(0, 10))
        
        # Merksatz
        tk.Label(main_frame, text="💡 Merksatz (optional):", font=("Consolas", 10, "bold"),
                bg=self.bg_color, fg=self.fg_color).pack(anchor=tk.W, pady=(0, 5))
        self.merksatz_text = tk.Text(main_frame, wrap=tk.WORD, height=2, font=("Consolas", 9),
                                    bg='#0d1117', fg=self.fg_color, insertbackground=self.fg_color,
                                    relief=tk.FLAT, borderwidth=1)
        self.merksatz_text.pack(fill=tk.X, pady=(0, 10))
        
        # Screenshot
        screenshot_frame = tk.LabelFrame(main_frame, text="📷 Screenshot",
                                        bg=self.secondary_bg, fg=self.fg_color,
                                        font=("Consolas", 10, "bold"))
        screenshot_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.has_screenshot_var = tk.BooleanVar()
        tk.Checkbutton(
            screenshot_frame,
            text="Frage hat Screenshot",
            variable=self.has_screenshot_var,
            command=self._on_screenshot_toggle,
            bg=self.secondary_bg, fg=self.fg_color,
            selectcolor=self.bg_color,
            activebackground=self.secondary_bg,
            activeforeground=self.fg_color
        ).pack(anchor=tk.W, padx=10, pady=5)
        
        self.screenshot_button_frame = tk.Frame(screenshot_frame, bg=self.secondary_bg)
        
        tk.Button(
            self.screenshot_button_frame,
            text="📁 Datei hinzufügen",
            command=self._select_screenshot,
            bg=self.bg_color, fg=self.fg_color,
            activebackground='#1a1f3a', activeforeground=self.fg_color,
            relief=tk.FLAT, borderwidth=1, padx=10, pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            self.screenshot_button_frame,
            text="📋 Aus Clipboard",
            command=self._paste_from_clipboard,
            bg=self.bg_color, fg=self.fg_color,
            activebackground='#1a1f3a', activeforeground=self.fg_color,
            relief=tk.FLAT, borderwidth=1, padx=10, pady=5
        ).pack(side=tk.LEFT, padx=5)
        
        self.screenshot_label = tk.Label(self.screenshot_button_frame, text="0 Screenshots",
                                        bg=self.secondary_bg, fg='#6B7280')
        self.screenshot_label.pack(side=tk.LEFT, padx=5)
        
        # Screenshot-Vorschau
        self.screenshot_preview_frame = tk.Frame(screenshot_frame, bg=self.secondary_bg)
        self.screenshot_preview_label = tk.Label(self.screenshot_preview_frame, bg=self.secondary_bg)
        
        # Buttons
        button_frame = tk.Frame(main_frame, bg=self.bg_color)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Button(
            button_frame,
            text="Abbrechen",
            command=self.cancel,
            bg=self.secondary_bg, fg=self.fg_color,
            activebackground='#1a1f3a', activeforeground=self.fg_color,
            relief=tk.FLAT, borderwidth=1, padx=20, pady=8
        ).pack(side=tk.RIGHT, padx=5)
        
        tk.Button(
            button_frame,
            text="Speichern",
            command=self.save,
            bg='#00FF41', fg='#000000',
            activebackground='#39FF14', activeforeground='#000000',
            relief=tk.FLAT, borderwidth=0, padx=20, pady=8,
            font=("Consolas", 10, "bold")
        ).pack(side=tk.RIGHT, padx=5)
    
    def _on_screenshot_toggle(self):
        """Toggle Screenshot-Auswahl"""
        if self.has_screenshot_var.get():
            self.screenshot_button_frame.pack(fill=tk.X, pady=5)
        else:
            self.screenshot_button_frame.pack_forget()
            self.screenshot_path = None
            self.screenshot_label.config(text="Kein Screenshot ausgewählt")
    
    def _select_screenshot(self):
        """Screenshot-Datei auswählen"""
        filename = filedialog.askopenfilename(
            title="Screenshot auswählen",
            filetypes=[
                ("Bilder", "*.png *.jpg *.jpeg *.gif *.bmp"),
                ("Alle Dateien", "*.*")
            ]
        )
        
        if filename:
            self.screenshot_paths.append(filename)
            self.screenshot_label.config(text=f"{len(self.screenshot_paths)} Screenshot(s)")
            self._show_screenshot_previews()
    
    def _paste_from_clipboard(self):
        """Screenshot aus Clipboard einfügen"""
        try:
            from PIL import ImageGrab
            import tempfile
            
            # Bild aus Clipboard holen
            img = ImageGrab.grabclipboard()
            
            if img is None:
                messagebox.showwarning("Kein Bild", "Kein Bild im Clipboard gefunden!")
                return
            
            # Temporäre Datei erstellen
            temp_dir = tempfile.gettempdir()
            temp_path = os.path.join(temp_dir, f"clipboard_screenshot_{id(self)}.png")
            
            # Bild speichern
            img.save(temp_path, "PNG")
            
            self.screenshot_paths.append(temp_path)
            self.screenshot_label.config(text=f"{len(self.screenshot_paths)} Screenshot(s)")
            self._show_screenshot_previews()
            
            messagebox.showinfo("Erfolg", "Screenshot aus Clipboard hinzugefügt!")
            
        except ImportError:
            messagebox.showerror("Fehler", "PIL/Pillow ist nicht installiert!\n\nBitte installieren mit:\npip install Pillow")
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Einfügen aus Clipboard:\n{e}")
    
    def _add_option(self):
        """Fügt eine neue Antwortoption hinzu"""
        if len(self.current_options) >= 26:  # Max A-Z
            messagebox.showwarning("Maximum erreicht", "Maximal 26 Antwortoptionen möglich (A-Z)")
            return
        
        # Nächster Buchstabe
        next_letter = chr(65 + len(self.current_options))
        self.current_options.append(next_letter)
        
        # Neues Frame erstellen
        opt_frame = tk.Frame(self.options_frame, bg=self.bg_color)
        opt_frame.pack(fill=tk.X, pady=2)
        self.option_frames.append(opt_frame)
        
        tk.Label(opt_frame, text=f"{next_letter})", width=3, bg=self.bg_color, fg=self.fg_color).pack(side=tk.LEFT)
        
        entry = tk.Entry(opt_frame, font=("Consolas", 10), bg='#0d1117', fg=self.fg_color,
                       insertbackground=self.fg_color, relief=tk.FLAT, borderwidth=1)
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.option_entries.append(entry)
        
        var = tk.BooleanVar()
        cb = tk.Checkbutton(opt_frame, text="Richtig", variable=var, bg=self.bg_color,
                          fg=self.fg_color, selectcolor=self.secondary_bg,
                          activebackground=self.bg_color, activeforeground=self.fg_color)
        cb.pack(side=tk.LEFT, padx=5)
        self.option_correct_vars.append(var)
    
    def _remove_option(self):
        """Entfernt die letzte Antwortoption"""
        if len(self.current_options) <= 2:  # Mindestens 2 Optionen
            messagebox.showwarning("Minimum erreicht", "Mindestens 2 Antwortoptionen erforderlich")
            return
        
        # Entferne letzte Option
        self.current_options.pop()
        self.option_frames[-1].destroy()
        self.option_frames.pop()
        self.option_entries.pop()
        self.option_correct_vars.pop()
    
    def _show_screenshot_previews(self):
        """Zeigt Vorschau aller Screenshots"""
        try:
            from PIL import Image, ImageTk
            
            # Lösche alte Vorschauen
            try:
                for widget in self.screenshot_preview_frame.winfo_children():
                    widget.destroy()
            except:
                pass
            
            if not self.screenshot_paths:
                try:
                    self.screenshot_preview_frame.pack_forget()
                except:
                    pass
                return
            
            self.screenshot_preview_frame.pack(fill=tk.X, pady=5)
            
            # Zeige alle Screenshots
            for idx, image_path in enumerate(self.screenshot_paths):
                try:
                    if not os.path.exists(image_path):
                        continue
                        
                    # Container für Screenshot
                    preview_container = tk.Frame(self.screenshot_preview_frame, bg=self.secondary_bg)
                    preview_container.pack(fill=tk.X, pady=5)
                    
                    # Lade Bild
                    img = Image.open(image_path)
                    img.thumbnail((200, 150), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(img)
                    
                    # Label mit Bild
                    img_label = tk.Label(preview_container, image=photo, bg=self.secondary_bg)
                    img_label.image = photo  # Referenz behalten
                    img_label.pack(side=tk.LEFT, padx=5)
                    
                    # Info und Löschen-Button
                    info_frame = tk.Frame(preview_container, bg=self.secondary_bg)
                    info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
                    
                    tk.Label(info_frame, text=f"Screenshot {idx+1}", 
                            bg=self.secondary_bg, fg=self.fg_color,
                            font=("Consolas", 10, "bold")).pack(anchor=tk.W)
                    
                    tk.Label(info_frame, text=os.path.basename(image_path),
                            bg=self.secondary_bg, fg='#6B7280',
                            font=("Consolas", 8)).pack(anchor=tk.W)
                    
                    # Löschen-Button
                    tk.Button(info_frame, text="🗑️ Entfernen",
                             command=lambda i=idx: self._remove_screenshot(i),
                             bg='#161B22', fg='#FF0000',
                             activebackground='#1a1f3a', activeforeground='#FF0000',
                             relief=tk.FLAT, borderwidth=1, padx=10, pady=3).pack(anchor=tk.W, pady=5)
                    
                except Exception as e:
                    print(f"Fehler beim Laden von Screenshot {idx+1}: {e}")
                    import traceback
                    traceback.print_exc()
                    
        except Exception as e:
            print(f"Fehler beim Anzeigen der Vorschauen: {e}")
            import traceback
            traceback.print_exc()
    
    def _remove_screenshot(self, index):
        """Entfernt einen Screenshot aus der Liste"""
        if 0 <= index < len(self.screenshot_paths):
            self.screenshot_paths.pop(index)
            self.screenshot_label.config(text=f"{len(self.screenshot_paths)} Screenshot(s)")
            self._show_screenshot_previews()
    
    def load_question(self, question: Question):
        """Lädt eine Frage in den Editor"""
        try:
            self.question_text.delete(1.0, tk.END)
            self.question_text.insert(1.0, question.question_text)
            
            # Lösche alle bestehenden Optionen
            for entry in self.option_entries:
                entry.delete(0, tk.END)
            for var in self.option_correct_vars:
                var.set(False)
            
            # Lade Optionen
            for i, option in enumerate(question.options):
                if i < len(self.option_entries):
                    self.option_entries[i].delete(0, tk.END)
                    self.option_entries[i].insert(0, option.text)
                    
                    is_correct = option.id in question.correct_answers
                    self.option_correct_vars[i].set(is_correct)
            
            if question.explanation:
                self.explanation_text.delete(1.0, tk.END)
                self.explanation_text.insert(1.0, question.explanation)
            
            if question.merksatz:
                self.merksatz_text.delete(1.0, tk.END)
                self.merksatz_text.insert(1.0, question.merksatz)
            
            self.has_screenshot_var.set(question.has_screenshot)
            self._on_screenshot_toggle()
            
            # Lade Screenshots falls vorhanden
            if question.has_screenshot:
                import sys
                if getattr(sys, 'frozen', False):
                    screenshots_dir = os.path.join(os.path.dirname(sys.executable), "screenshots")
                else:
                    screenshots_dir = os.path.join(os.path.dirname(__file__), "..", "..", "screenshots")
                screenshot_count = getattr(question, 'screenshot_count', 1)
                
                for i in range(screenshot_count):
                    screenshot_path = os.path.join(screenshots_dir, f"question_{question.id}_{i+1}.png")
                    if os.path.exists(screenshot_path):
                        self.screenshot_paths.append(screenshot_path)
                
                if self.screenshot_paths:
                    self.screenshot_label.config(text=f"{len(self.screenshot_paths)} Screenshot(s)")
                    self._show_screenshot_previews()
        except Exception as e:
            print(f"Fehler beim Laden der Frage: {e}")
            import traceback
            traceback.print_exc()
            messagebox.showerror("Fehler", f"Fehler beim Laden der Frage:\n{str(e)}")
    
    def save(self):
        """Speichert die Frage"""
        # Validierung
        question_text = self.question_text.get(1.0, tk.END).strip()
        if not question_text:
            messagebox.showerror("Fehler", "Bitte gib einen Frage-Text ein!")
            return
        
        # Sammle Optionen
        options = []
        correct_answers = []
        
        for i, (entry, var) in enumerate(zip(self.option_entries, self.option_correct_vars)):
            text = entry.get().strip()
            if text:
                letter = chr(65 + i)  # A, B, C, ...
                options.append(Option(letter, text))
                if var.get():
                    correct_answers.append(letter)
        
        if len(options) < 2:
            messagebox.showerror("Fehler", "Bitte gib mindestens 2 Antwort-Optionen ein!")
            return
        
        if not correct_answers:
            messagebox.showerror("Fehler", "Bitte markiere mindestens eine richtige Antwort!")
            return
        
        merksatz = self.merksatz_text.get(1.0, tk.END).strip()
        explanation = self.explanation_text.get(1.0, tk.END).strip()
        
        # Erstelle Question-Objekt
        question_id = self.question.id if self.question else 0  # Wird später gesetzt
        question_number = self.question.question_number if self.question else 0
        
        self.result = Question(
            id=question_id,
            question_number=question_number,
            question_text=question_text,
            options=options,
            correct_answers=correct_answers,
            explanation=explanation,
            module="",  # Modul wird nicht mehr verwendet
            has_screenshot=self.has_screenshot_var.get() and len(self.screenshot_paths) > 0,
            merksatz=merksatz,
            screenshot_count=len(self.screenshot_paths)
        )
        
        # Screenshot-Pfade merken
        if self.screenshot_paths:
            self.result.screenshot_sources = self.screenshot_paths
        
        self.destroy()
    
    def cancel(self):
        """Bricht ab"""
        self.result = None
        self.destroy()
