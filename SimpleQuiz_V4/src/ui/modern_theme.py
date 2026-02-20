"""
Modernes UI-Theme für SimpleQuiz
Inspiriert von modernen Apps wie Notion, Discord, etc.
"""

import tkinter as tk
from tkinter import ttk

class ModernTheme:
    """Modernes UI-Theme mit Dark/Light Mode"""
    
    # Light Mode Farben (Hell-Grau/Anthrazit)
    LIGHT = {
        'bg_primary': '#E8E8E8',        # Hell-Grau
        'bg_secondary': '#D3D3D3',      # Mittel-Grau
        'bg_tertiary': '#C0C0C0',       # Silber-Grau
        'bg_hover': '#B8B8B8',          # Hover-Grau
        'bg_active': '#A8A8A8',         # Active-Grau
        
        'text_primary': '#2C2C2C',      # Dunkelgrau (fast schwarz)
        'text_secondary': '#4A4A4A',    # Mittelgrau
        'text_tertiary': '#6B6B6B',     # Hellgrau
        
        'accent_primary': '#5A5A5A',    # Anthrazit
        'accent_secondary': '#707070',  # Grau
        'accent_success': '#4CAF50',    # Gedämpftes Grün
        'accent_warning': '#FF9800',    # Gedämpftes Orange
        'accent_error': '#D32F2F',      # Gedämpftes Rot
        'accent_info': '#2196F3',       # Gedämpftes Blau
        
        'border': '#B0B0B0',
        'shadow': 'rgba(0, 0, 0, 0.15)',
    }
    
    # Dark Mode Farben (Cyber-Security Theme)
    DARK = {
        'bg_primary': '#0D1117',        # Sehr dunkel (GitHub Dark)
        'bg_secondary': '#161B22',      # Terminal-Schwarz
        'bg_tertiary': '#1F2937',       # Dunkelgrau
        'bg_hover': '#30363D',          # Hover-Grau
        'bg_active': '#21262D',         # Active-Grau
        
        'text_primary': '#00FF41',      # Matrix-Grün
        'text_secondary': '#58A6FF',    # Cyber-Blau
        'text_tertiary': '#8B949E',     # Grau
        
        'accent_primary': '#00FF41',    # Matrix-Grün
        'accent_secondary': '#39FF14',  # Neon-Grün
        'accent_success': '#00FF41',    # Grün
        'accent_warning': '#FFA500',    # Orange (Warnung)
        'accent_error': '#FF0000',      # Rot (Gefahr)
        'accent_info': '#00D9FF',       # Cyan
        
        'border': '#30363D',
        'shadow': 'rgba(0, 255, 65, 0.2)',  # Grüner Glow
    }
    
    # Cyber-Security Theme (Alternative zu Dark)
    CYBER = {
        'bg_primary': '#000000',        # Schwarz
        'bg_secondary': '#0A0E27',      # Dunkelblau-Schwarz
        'bg_tertiary': '#1A1F3A',       # Dunkelblau
        'bg_hover': '#2A2F4A',          # Hover-Blau
        'bg_active': '#1F2437',         # Active-Blau
        
        'text_primary': '#00FF41',      # Matrix-Grün
        'text_secondary': '#00D9FF',    # Cyan
        'text_tertiary': '#6B7280',     # Grau
        
        'accent_primary': '#00FF41',    # Grün
        'accent_secondary': '#FF00FF',  # Magenta
        'accent_success': '#00FF41',    # Grün
        'accent_warning': '#FFFF00',    # Gelb
        'accent_error': '#FF0000',      # Rot
        'accent_info': '#00D9FF',       # Cyan
        
        'border': '#00FF41',            # Grüner Border
        'shadow': 'rgba(0, 255, 65, 0.3)',
    }
    
    # Blau Theme
    BLUE = {
        'bg_primary': '#0A0E1A',        # Dunkelblau
        'bg_secondary': '#1A1F3A',      # Mittelblau
        'bg_tertiary': '#2A2F4A',       # Hellblau
        'bg_hover': '#3A3F5A',          # Hover-Blau
        'bg_active': '#2F3447',         # Active-Blau
        
        'text_primary': '#00D9FF',      # Cyan
        'text_secondary': '#58A6FF',    # Hellblau
        'text_tertiary': '#8B949E',     # Grau
        
        'accent_primary': '#00D9FF',    # Cyan
        'accent_secondary': '#58A6FF',  # Hellblau
        'accent_success': '#00FF41',    # Grün
        'accent_warning': '#FFA500',    # Orange
        'accent_error': '#FF0000',      # Rot
        'accent_info': '#00D9FF',       # Cyan
        
        'border': '#00D9FF',
        'shadow': 'rgba(0, 217, 255, 0.3)',
    }
    
    # Lila Theme
    PURPLE = {
        'bg_primary': '#1A0A27',        # Dunkellila
        'bg_secondary': '#2A1A3A',      # Mittellila
        'bg_tertiary': '#3A2A4A',       # Helllila
        'bg_hover': '#4A3A5A',          # Hover-Lila
        'bg_active': '#3F2F47',         # Active-Lila
        
        'text_primary': '#FF00FF',      # Magenta
        'text_secondary': '#DA70D6',    # Orchidee
        'text_tertiary': '#8B7B9E',     # Grau-Lila
        
        'accent_primary': '#FF00FF',    # Magenta
        'accent_secondary': '#DA70D6',  # Orchidee
        'accent_success': '#00FF41',    # Grün
        'accent_warning': '#FFA500',    # Orange
        'accent_error': '#FF0000',      # Rot
        'accent_info': '#00D9FF',       # Cyan
        
        'border': '#FF00FF',
        'shadow': 'rgba(255, 0, 255, 0.3)',
    }
    
    # Rot Theme
    RED = {
        'bg_primary': '#1A0A0A',        # Dunkelrot
        'bg_secondary': '#2A1A1A',      # Mittelrot
        'bg_tertiary': '#3A2A2A',       # Hellrot
        'bg_hover': '#4A3A3A',          # Hover-Rot
        'bg_active': '#3F2F2F',         # Active-Rot
        
        'text_primary': '#FF0000',      # Rot
        'text_secondary': '#FF6B6B',    # Hellrot
        'text_tertiary': '#9E7B7B',     # Grau-Rot
        
        'accent_primary': '#FF0000',    # Rot
        'accent_secondary': '#FF6B6B',  # Hellrot
        'accent_success': '#00FF41',    # Grün
        'accent_warning': '#FFA500',    # Orange
        'accent_error': '#FF0000',      # Rot
        'accent_info': '#00D9FF',       # Cyan
        
        'border': '#FF0000',
        'shadow': 'rgba(255, 0, 0, 0.3)',
    }
    
    def __init__(self, mode='cyber'):
        """
        Initialisiert das Theme
        
        Args:
            mode: 'light', 'dark', 'cyber', 'blue', 'purple', 'red'
        """
        self.mode = mode
        if mode == 'light':
            self.colors = self.LIGHT
        elif mode == 'dark':
            self.colors = self.DARK
        elif mode == 'blue':
            self.colors = self.BLUE
        elif mode == 'purple':
            self.colors = self.PURPLE
        elif mode == 'red':
            self.colors = self.RED
        else:  # cyber (default)
            self.colors = self.CYBER
    
    def apply_to_root(self, root: tk.Tk):
        """
        Wendet Theme auf Root-Window an
        
        Args:
            root: Tkinter Root-Window
        """
        style = ttk.Style(root)
        
        # Verwende 'clam' als Basis
        style.theme_use('clam')
        
        # Root-Hintergrund
        root.configure(bg=self.colors['bg_primary'])
        
        # Frame Styles
        style.configure('TFrame', background=self.colors['bg_primary'])
        style.configure('Card.TFrame', 
            background=self.colors['bg_secondary'],
            relief='flat',
            borderwidth=1
        )
        
        # Label Styles (Cyber-Security: Monospace Font)
        base_font = 'Consolas' if self.mode == 'cyber' else 'Segoe UI'
        
        style.configure('TLabel',
            background=self.colors['bg_primary'],
            foreground=self.colors['text_primary'],
            font=(base_font, 10)
        )
        
        style.configure('Title.TLabel',
            background=self.colors['bg_primary'],
            foreground=self.colors['accent_primary'],
            font=(base_font, 16, 'bold')
        )
        
        style.configure('Subtitle.TLabel',
            background=self.colors['bg_primary'],
            foreground=self.colors['text_secondary'],
            font=('Segoe UI', 12)
        )
        
        style.configure('Caption.TLabel',
            background=self.colors['bg_primary'],
            foreground=self.colors['text_tertiary'],
            font=('Segoe UI', 9)
        )
        
        # Button Styles
        style.configure('TButton',
            background=self.colors['bg_tertiary'],
            foreground=self.colors['text_primary'],
            borderwidth=0,
            focuscolor='none',
            font=('Segoe UI', 10),
            padding=(16, 8)
        )
        
        style.map('TButton',
            background=[
                ('active', self.colors['bg_hover']),
                ('pressed', self.colors['bg_active'])
            ]
        )
        
        # Primary Button
        style.configure('Primary.TButton',
            background=self.colors['accent_primary'],
            foreground='white',
            borderwidth=0,
            font=('Segoe UI', 10, 'bold'),
            padding=(20, 10)
        )
        
        style.map('Primary.TButton',
            background=[
                ('active', self.colors['accent_secondary']),
                ('pressed', self.colors['accent_primary'])
            ]
        )
        
        # Success Button
        style.configure('Success.TButton',
            background=self.colors['accent_success'],
            foreground='white',
            borderwidth=0,
            font=('Segoe UI', 10, 'bold'),
            padding=(16, 8)
        )
        
        # Danger Button
        style.configure('Danger.TButton',
            background=self.colors['accent_error'],
            foreground='white',
            borderwidth=0,
            font=('Segoe UI', 10, 'bold'),
            padding=(16, 8)
        )
        
        # Entry Styles
        style.configure('TEntry',
            fieldbackground=self.colors['bg_secondary'],
            foreground=self.colors['text_primary'],
            borderwidth=1,
            relief='flat',
            padding=8
        )
        
        # Checkbutton Styles
        style.configure('TCheckbutton',
            background=self.colors['bg_primary'],
            foreground=self.colors['text_primary'],
            font=('Segoe UI', 10),
            borderwidth=0,
            focuscolor='none'
        )
        
        style.configure('Card.TCheckbutton',
            background=self.colors['bg_secondary'],
            foreground=self.colors['text_primary'],
            font=('Segoe UI', 10),
            borderwidth=0
        )
        
        # Radiobutton Styles
        style.configure('TRadiobutton',
            background=self.colors['bg_primary'],
            foreground=self.colors['text_primary'],
            font=('Segoe UI', 10),
            borderwidth=0,
            focuscolor='none'
        )
        
        # LabelFrame Styles
        style.configure('TLabelframe',
            background=self.colors['bg_secondary'],
            foreground=self.colors['text_primary'],
            borderwidth=0,
            relief='flat'
        )
        
        style.configure('TLabelframe.Label',
            background=self.colors['bg_secondary'],
            foreground=self.colors['text_primary'],
            font=('Segoe UI', 11, 'bold')
        )
        
        # Notebook (Tabs) Styles
        style.configure('TNotebook',
            background=self.colors['bg_primary'],
            borderwidth=0
        )
        
        style.configure('TNotebook.Tab',
            background=self.colors['bg_tertiary'],
            foreground=self.colors['text_secondary'],
            padding=(20, 10),
            borderwidth=0,
            font=('Segoe UI', 10)
        )
        
        style.map('TNotebook.Tab',
            background=[
                ('selected', self.colors['bg_primary']),
                ('active', self.colors['bg_hover'])
            ],
            foreground=[
                ('selected', self.colors['accent_primary']),
                ('active', self.colors['text_primary'])
            ]
        )
        
        # Progressbar Style
        style.configure('TProgressbar',
            background=self.colors['accent_primary'],
            troughcolor=self.colors['bg_tertiary'],
            borderwidth=0,
            thickness=8
        )
        
        # Separator Style
        style.configure('TSeparator',
            background=self.colors['border']
        )
        
        # Treeview Style (für Module Performance)
        style.configure('Treeview',
            background=self.colors['bg_secondary'],
            foreground=self.colors['text_primary'],
            fieldbackground=self.colors['bg_secondary'],
            borderwidth=0,
            font=(base_font, 10)
        )
        
        style.configure('Treeview.Heading',
            background=self.colors['bg_tertiary'],
            foreground=self.colors['accent_primary'],
            borderwidth=0,
            font=(base_font, 10, 'bold')
        )
        
        style.map('Treeview',
            background=[('selected', self.colors['bg_hover'])],
            foreground=[('selected', self.colors['text_primary'])]
        )
    
    def toggle_mode(self, root: tk.Tk):
        """
        Wechselt zwischen Light und Dark Mode
        
        Args:
            root: Tkinter Root-Window
        """
        self.mode = 'dark' if self.mode == 'light' else 'light'
        self.colors = self.LIGHT if self.mode == 'light' else self.DARK
        self.apply_to_root(root)
    
    def create_card_frame(self, parent, **kwargs):
        """
        Erstellt einen modernen Card-Frame
        
        Args:
            parent: Parent-Widget
            **kwargs: Zusätzliche Frame-Parameter
            
        Returns:
            ttk.Frame mit Card-Style
        """
        frame = ttk.Frame(parent, style='Card.TFrame', **kwargs)
        return frame
    
    def create_gradient_label(self, parent, text, **kwargs):
        """
        Erstellt ein Label mit Gradient-Effekt (simuliert)
        
        Args:
            parent: Parent-Widget
            text: Label-Text
            **kwargs: Zusätzliche Label-Parameter
            
        Returns:
            tk.Label
        """
        label = tk.Label(
            parent,
            text=text,
            bg=self.colors['bg_primary'],
            fg=self.colors['accent_primary'],
            font=('Segoe UI', 14, 'bold'),
            **kwargs
        )
        return label
