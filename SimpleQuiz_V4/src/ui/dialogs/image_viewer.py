import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import os

class ImageViewerWindow:
    """Separates Fenster zur Anzeige von Bildern mit Zoom-Funktionalität"""
    
    def __init__(self, parent, image_path, title="Bild anzeigen"):
        self.parent = parent
        self.image_path = image_path
        self.zoom_factor = 1.0
        self.original_image = None
        self.current_image = None
        self.photo = None
        
        # Fenster erstellen
        self.window = tk.Toplevel(parent)
        self.window.title(title)
        self.window.geometry("1000x700")
        self.window.transient(parent)
        
        # Bild laden
        if not self._load_image():
            self.window.destroy()
            return
            
        self._create_widgets()
        self._update_image()
        
        # Keyboard shortcuts
        self.window.bind('<Control-plus>', lambda e: self._zoom_in())
        self.window.bind('<Control-minus>', lambda e: self._zoom_out())
        self.window.bind('<Control-0>', lambda e: self._reset_zoom())
        self.window.bind('<Escape>', lambda e: self.window.destroy())
        
        # Fenster zentrieren
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (self.window.winfo_width() // 2)
        y = (self.window.winfo_screenheight() // 2) - (self.window.winfo_height() // 2)
        self.window.geometry(f"+{x}+{y}")
        
        # Focus setzen
        self.window.focus_set()
        self.window.grab_set()
    
    def _load_image(self):
        """Lädt das Bild"""
        try:
            if not os.path.exists(self.image_path):
                tk.messagebox.showerror("Fehler", f"Bild nicht gefunden:\n{self.image_path}")
                return False
                
            self.original_image = Image.open(self.image_path)
            return True
        except Exception as e:
            tk.messagebox.showerror("Fehler", f"Fehler beim Laden des Bildes:\n{e}")
            return False
    
    def _create_widgets(self):
        """Erstellt die UI-Elemente"""
        # Toolbar
        toolbar = ttk.Frame(self.window)
        toolbar.pack(fill=tk.X, padx=5, pady=5)
        
        # Zoom-Buttons
        ttk.Button(toolbar, text="🔍+", command=self._zoom_in, width=5).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="🔍-", command=self._zoom_out, width=5).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="1:1", command=self._reset_zoom, width=5).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar, text="📐", command=self._fit_to_window, width=5).pack(side=tk.LEFT, padx=2)
        
        # Zoom-Anzeige
        self.zoom_label = ttk.Label(toolbar, text="100%")
        self.zoom_label.pack(side=tk.LEFT, padx=10)
        
        # Bild-Info
        filename = os.path.basename(self.image_path)
        size_info = f"{self.original_image.width}x{self.original_image.height}"
        info_text = f"{filename} ({size_info})"
        ttk.Label(toolbar, text=info_text, foreground="gray").pack(side=tk.RIGHT, padx=10)
        
        # Schließen-Button
        ttk.Button(toolbar, text="❌ Schließen", command=self.window.destroy).pack(side=tk.RIGHT, padx=2)
        
        # Container für Canvas und Scrollbars
        canvas_frame = ttk.Frame(self.window)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Scrollbarer Bereich für das Bild
        self.canvas = tk.Canvas(canvas_frame, bg="white")
        h_scrollbar = ttk.Scrollbar(canvas_frame, orient="horizontal", command=self.canvas.xview)
        v_scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=self.canvas.yview)
        
        self.canvas.configure(xscrollcommand=h_scrollbar.set, yscrollcommand=v_scrollbar.set)
        
        # Grid layout nur innerhalb des canvas_frame
        self.canvas.grid(row=0, column=0, sticky="nsew")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        
        # Grid konfigurieren
        canvas_frame.grid_rowconfigure(0, weight=1)
        canvas_frame.grid_columnconfigure(0, weight=1)
        
        # Maus-Events für Zoom
        self.canvas.bind("<Button-4>", self._mouse_wheel_zoom)  # Linux
        self.canvas.bind("<Button-5>", self._mouse_wheel_zoom)  # Linux
        self.canvas.bind("<MouseWheel>", self._mouse_wheel_zoom)  # Windows
        
        # Keyboard shortcuts info
        info_frame = ttk.Frame(self.window)
        info_frame.pack(fill=tk.X, padx=5, pady=2)
        
        ttk.Label(info_frame, text="💡 Shortcuts: Strg++ (Zoom+), Strg+- (Zoom-), Strg+0 (Reset), Esc (Schließen)", 
                 font=("Segoe UI", 8), foreground="gray").pack()
    
    def _zoom_in(self):
        """Vergrößert das Bild"""
        self.zoom_factor *= 1.2
        self._update_image()
    
    def _zoom_out(self):
        """Verkleinert das Bild"""
        self.zoom_factor /= 1.2
        if self.zoom_factor < 0.1:
            self.zoom_factor = 0.1
        self._update_image()
    
    def _reset_zoom(self):
        """Setzt den Zoom zurück"""
        self.zoom_factor = 1.0
        self._update_image()
    
    def _fit_to_window(self):
        """Passt das Bild an die Fenstergröße an"""
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        if canvas_width <= 1 or canvas_height <= 1:
            # Canvas noch nicht initialisiert
            self.window.after(100, self._fit_to_window)
            return
        
        # Skalierungsfaktor berechnen
        scale_x = canvas_width / self.original_image.width
        scale_y = canvas_height / self.original_image.height
        self.zoom_factor = min(scale_x, scale_y) * 0.9  # 90% für etwas Rand
        
        self._update_image()
    
    def _mouse_wheel_zoom(self, event):
        """Zoom mit Mausrad"""
        if event.delta > 0 or event.num == 4:
            self._zoom_in()
        else:
            self._zoom_out()
    
    def _update_image(self):
        """Aktualisiert die Bildanzeige"""
        try:
            # Neue Größe berechnen
            new_width = int(self.original_image.width * self.zoom_factor)
            new_height = int(self.original_image.height * self.zoom_factor)
            
            # Bild skalieren
            if new_width > 0 and new_height > 0:
                self.current_image = self.original_image.resize((new_width, new_height), Image.Resampling.LANCZOS)
                self.photo = ImageTk.PhotoImage(self.current_image)
                
                # Canvas leeren und Bild hinzufügen
                self.canvas.delete("all")
                self.canvas.create_image(0, 0, anchor="nw", image=self.photo)
                
                # Scroll-Region aktualisieren
                self.canvas.configure(scrollregion=self.canvas.bbox("all"))
                
                # Zoom-Anzeige aktualisieren
                zoom_percent = int(self.zoom_factor * 100)
                self.zoom_label.config(text=f"{zoom_percent}%")
                
        except Exception as e:
            print(f"Fehler beim Aktualisieren des Bildes: {e}")

def show_image(parent, image_path, title="Bild anzeigen"):
    """Convenience-Funktion zum Anzeigen eines Bildes"""
    try:
        ImageViewerWindow(parent, image_path, title)
    except Exception as e:
        tk.messagebox.showerror("Fehler", f"Fehler beim Öffnen des Bildes:\n{e}")
