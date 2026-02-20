"""
PDF Import Dialog - Dialog für PDF-Import mit Einstellungen
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from typing import Optional, Callable


class PDFImportDialog(tk.Toplevel):
    """Dialog für PDF-Import mit Einstellungen"""
    
    def __init__(self, parent, pdf_importer, data_manager, on_complete: Optional[Callable] = None, theme=None):
        super().__init__(parent)
        
        self.pdf_importer = pdf_importer
        self.data_manager = data_manager
        self.on_complete = on_complete
        
        self.title("PDF-Import")
        self.geometry("800x600")
        self.transient(parent)
        self.grab_set()
        
        # Theme-Farben (verwende übergebenes Theme oder hole es vom Parent)
        if theme:
            self.bg_color = theme.colors['bg_primary']
            self.fg_color = theme.colors['text_primary']
            self.secondary_bg = theme.colors['bg_secondary']
            self.accent_color = theme.colors['accent_primary']
        elif hasattr(parent, 'theme'):
            self.bg_color = parent.theme.colors['bg_primary']
            self.fg_color = parent.theme.colors['text_primary']
            self.secondary_bg = parent.theme.colors['bg_secondary']
            self.accent_color = parent.theme.colors['accent_primary']
        else:
            # Fallback auf Cyber-Theme
            self.bg_color = '#0a0e27'
            self.fg_color = '#00FF41'
            self.secondary_bg = '#161B22'
            self.accent_color = '#00FF41'
        
        # Hintergrund
        self.configure(bg=self.bg_color)
        
        # Dunkle Titelleiste für Windows
        self.after(10, self._apply_dark_titlebar)
        
        self._setup_ui()
    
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
    
    def _setup_ui(self):
        """Erstellt die UI"""
        # Haupt-Container
        main_frame = tk.Frame(self, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # PDF-Datei auswählen
        file_frame = tk.LabelFrame(main_frame, text="PDF-Datei", 
                                   bg=self.secondary_bg, fg=self.fg_color,
                                   font=("Consolas", 10, "bold"))
        file_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.file_path_var = tk.StringVar()
        file_entry = tk.Entry(file_frame, textvariable=self.file_path_var, 
                             state='readonly', bg='#0d1117', fg=self.fg_color,
                             insertbackground=self.fg_color, relief=tk.FLAT, borderwidth=1)
        file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 5), pady=10)
        
        browse_btn = tk.Button(file_frame, text="Durchsuchen...", command=self._choose_pdf,
                              bg=self.secondary_bg, fg=self.fg_color,
                              activebackground='#1a1f3a', activeforeground=self.fg_color,
                              relief=tk.FLAT, borderwidth=1, padx=10, pady=5)
        browse_btn.pack(side=tk.RIGHT, padx=10, pady=10)
        
        # Einstellungen
        settings_frame = tk.LabelFrame(main_frame, text="Import-Einstellungen",
                                      bg=self.secondary_bg, fg=self.fg_color,
                                      font=("Consolas", 10, "bold"))
        settings_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        settings_frame.configure(bg=self.secondary_bg)
        
        # Startseite
        tk.Label(settings_frame, text="Startseite:", bg=self.secondary_bg, fg=self.fg_color).grid(row=0, column=0, sticky=tk.W, pady=5, padx=(10, 5))
        self.start_page_var = tk.IntVar(value=2)
        start_spin = tk.Spinbox(settings_frame, from_=1, to=999, textvariable=self.start_page_var, width=10,
                               bg='#0d1117', fg=self.fg_color, insertbackground=self.fg_color,
                               buttonbackground=self.secondary_bg, relief=tk.FLAT)
        start_spin.grid(row=0, column=1, sticky=tk.W, pady=5)
        
        # Überlappung
        tk.Label(settings_frame, text="Überlappung (Zeilen):", bg=self.secondary_bg, fg=self.fg_color).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.overlap_var = tk.IntVar(value=2)
        overlap_spin = tk.Spinbox(settings_frame, from_=0, to=20, textvariable=self.overlap_var, width=10,
                                 bg='#0d1117', fg=self.fg_color, insertbackground=self.fg_color,
                                 buttonbackground=self.secondary_bg, relief=tk.FLAT)
        overlap_spin.grid(row=1, column=1, sticky=tk.W, pady=5)
        
        tk.Label(settings_frame, text="Mehr Überlappung kann bei Problemen mit Fragenübergängen helfen.",
                bg=self.secondary_bg, fg='#6B7280', font=("Consolas", 8, "italic")).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        # JSON-Ausgabepfad
        tk.Label(settings_frame, text="JSON-Ausgabepfad:", bg=self.secondary_bg, fg=self.fg_color).grid(row=3, column=0, sticky=tk.W, pady=5)
        
        output_frame = tk.Frame(settings_frame, bg=self.secondary_bg)
        output_frame.grid(row=3, column=1, sticky=tk.W+tk.E, pady=5)
        settings_frame.columnconfigure(1, weight=1)
        
        self.output_path_var = tk.StringVar()
        output_entry = tk.Entry(output_frame, textvariable=self.output_path_var, width=30,
                               bg='#0d1117', fg=self.fg_color, insertbackground=self.fg_color,
                               relief=tk.FLAT, borderwidth=1)
        output_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        output_btn = tk.Button(output_frame, text="Durchsuchen", command=self._choose_output,
                              bg=self.secondary_bg, fg=self.fg_color,
                              activebackground='#1a1f3a', activeforeground=self.fg_color,
                              relief=tk.FLAT, borderwidth=1, padx=10, pady=3)
        output_btn.pack(side=tk.RIGHT, padx=(5, 0))
        
        # Extraktor-Info
        tk.Label(settings_frame, text="Extraktor:", bg=self.secondary_bg, fg=self.fg_color).grid(row=4, column=0, sticky=tk.W, pady=10)
        tk.Label(settings_frame, text="PDF Extraktor (A-Z Optionen)",
                bg=self.secondary_bg, fg='#00FF41').grid(row=4, column=1, sticky=tk.W, pady=2)
        
        # Fortschrittsanzeige
        progress_frame = tk.LabelFrame(main_frame, text="Fortschritt",
                                      bg=self.secondary_bg, fg=self.fg_color,
                                      font=("Consolas", 10, "bold"))
        progress_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(progress_frame, orient=tk.HORIZONTAL, mode='determinate', variable=self.progress_var)
        self.progress_bar.pack(fill=tk.X, expand=True, padx=10, pady=(10, 5))
        
        self.status_var = tk.StringVar(value="Bereit zum Import")
        tk.Label(progress_frame, textvariable=self.status_var, bg=self.secondary_bg, fg=self.fg_color).pack(pady=(5, 10), padx=10)
        
        # Buttons
        button_frame = tk.Frame(main_frame, bg=self.bg_color)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        start_btn = tk.Button(button_frame, text="Import starten", command=self._start_import,
                             bg='#00FF41', fg='#000000', activebackground='#39FF14',
                             activeforeground='#000000', relief=tk.FLAT, borderwidth=0,
                             padx=20, pady=8, font=("Consolas", 10, "bold"))
        start_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = tk.Button(button_frame, text="Abbrechen", command=self.destroy,
                              bg=self.secondary_bg, fg=self.fg_color,
                              activebackground='#1a1f3a', activeforeground=self.fg_color,
                              relief=tk.FLAT, borderwidth=1, padx=20, pady=8)
        cancel_btn.pack(side=tk.RIGHT, padx=5)
    
    def _choose_pdf(self):
        """PDF-Datei auswählen"""
        file_path = filedialog.askopenfilename(
            title="PDF-Datei auswählen",
            filetypes=[("PDF-Dateien", "*.pdf"), ("Alle Dateien", "*.*")]
        )
        
        if file_path:
            self.file_path_var.set(file_path)
            
            # Auto-generiere Output-Pfad
            if not self.output_path_var.get():
                pdf_name = os.path.splitext(os.path.basename(file_path))[0]
                default_name = f"{pdf_name}_questions.json"
                default_path = os.path.join(os.path.dirname(file_path), default_name)
                self.output_path_var.set(default_path)
    
    def _choose_output(self):
        """JSON-Ausgabepfad auswählen"""
        file_path = self.file_path_var.get()
        if file_path:
            pdf_name = os.path.splitext(os.path.basename(file_path))[0]
            default_name = f"{pdf_name}_questions.json"
        else:
            default_name = "questions.json"
        
        chosen_path = filedialog.asksaveasfilename(
            title="JSON-Datei speichern unter",
            defaultextension=".json",
            initialfile=default_name,
            filetypes=[("JSON-Dateien", "*.json"), ("Alle Dateien", "*.*")]
        )
        
        if chosen_path:
            self.output_path_var.set(chosen_path)
    
    def _start_import(self):
        """Startet den Import-Prozess"""
        file_path = self.file_path_var.get()
        output_path = self.output_path_var.get()
        
        if not file_path:
            messagebox.showerror("Fehler", "Bitte wählen Sie eine PDF-Datei aus.")
            return
        
        if not output_path:
            messagebox.showerror("Fehler", "Bitte wählen Sie einen Speicherort für die JSON-Datei.")
            return
        
        # Dialog für auszuschließende Fragen
        self._show_exclude_dialog()
    
    def _show_exclude_dialog(self):
        """Zeigt Dialog für auszuschließende Fragen"""
        exclude_dialog = tk.Toplevel(self)
        exclude_dialog.title("Fragen ausschließen")
        exclude_dialog.geometry("600x400")
        exclude_dialog.transient(self)
        exclude_dialog.grab_set()
        
        ttk.Label(exclude_dialog, 
                 text="Geben Sie die Nummern der auszuschließenden Fragen an\n"
                      "(durch Komma getrennt, z.B.: 79, 332):").pack(pady=10)
        
        exclude_entry = ttk.Entry(exclude_dialog, width=40)
        exclude_entry.pack(pady=10, padx=20, fill=tk.X)
        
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
            self._execute_import(exclude_list)
        
        ttk.Button(exclude_dialog, text="Importieren", command=do_import).pack(pady=10)
        ttk.Button(exclude_dialog, text="Abbrechen", command=exclude_dialog.destroy).pack(pady=5)
    
    def _execute_import(self, exclude_list):
        """Führt den Import aus"""
        file_path = self.file_path_var.get()
        output_path = self.output_path_var.get()
        
        def progress_callback(status, detail=None, current_page=None, total_pages=None, progress=None):
            if progress is not None:
                self.progress_var.set(progress)
            
            status_text = status
            if detail:
                status_text += f": {detail}"
            if current_page is not None and total_pages is not None:
                status_text += f" (Seite {current_page}/{total_pages})"
            
            self.status_var.set(status_text)
            self.update()
        
        try:
            # Setze Überlappung falls unterstützt
            if hasattr(self.pdf_importer, 'set_overlap_lines'):
                self.pdf_importer.set_overlap_lines(self.overlap_var.get())
            
            # Importiere PDF
            imported_count, excluded = self.pdf_importer.import_pdf(
                pdf_file=file_path,
                exclude_questions=exclude_list,
                use_optimized=True,
                start_page=self.start_page_var.get(),
                progress_callback=progress_callback,
                output_file=output_path
            )
            
            messagebox.showinfo("Import abgeschlossen",
                              f"{imported_count} Fragen wurden importiert.\n"
                              f"{len(excluded)} Fragen wurden ausgeschlossen.\n"
                              f"JSON-Datei gespeichert unter: {output_path}")
            
            # Callback aufrufen
            if self.on_complete:
                self.on_complete()
            
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("Fehler beim Import", str(e))
            self.status_var.set(f"Fehler: {str(e)}")
