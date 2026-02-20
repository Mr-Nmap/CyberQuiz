"""
Base View - Basis-Klasse für alle Views
"""

import tkinter as tk
from tkinter import ttk
from abc import ABC, abstractmethod
from typing import Optional


class BaseView(ttk.Frame, ABC):
    """
    Abstrakte Basis-Klasse für alle Views
    Bietet Lifecycle-Methoden und Event-Binding
    """
    
    def __init__(self, parent, controller=None, **kwargs):
        """
        Initialisiert die View
        
        Args:
            parent: Parent Widget
            controller: Zugehöriger Controller (optional)
            **kwargs: Zusätzliche ttk.Frame Argumente
        """
        super().__init__(parent, **kwargs)
        self.controller = controller
        self._is_setup = False
        self._event_bindings = []
        
    @abstractmethod
    def setup_ui(self):
        """
        Erstellt die UI-Komponenten
        Muss in Subklassen implementiert werden
        """
        pass
    
    def bind_events(self):
        """
        Bindet Events an Controller
        Kann in Subklassen überschrieben werden
        """
        pass
    
    def update_view(self, data=None):
        """
        Aktualisiert die View mit neuen Daten
        Kann in Subklassen überschrieben werden
        
        Args:
            data: Daten zum Aktualisieren der View
        """
        pass
    
    def cleanup(self):
        """
        Räumt Ressourcen auf (z.B. Event-Bindings)
        Wird beim Zerstören der View aufgerufen
        """
        for binding_id in self._event_bindings:
            try:
                self.unbind(binding_id)
            except:
                pass
        self._event_bindings.clear()
    
    def show(self):
        """Zeigt die View an"""
        if not self._is_setup:
            self.setup_ui()
            self.bind_events()
            self._is_setup = True
        self.pack(fill=tk.BOTH, expand=True)
    
    def hide(self):
        """Versteckt die View"""
        self.pack_forget()
    
    def enable(self):
        """Aktiviert alle Widgets in der View"""
        self._set_state_recursive(self, 'normal')
    
    def disable(self):
        """Deaktiviert alle Widgets in der View"""
        self._set_state_recursive(self, 'disabled')
    
    def _set_state_recursive(self, widget, state):
        """Setzt den State rekursiv für alle Child-Widgets"""
        try:
            widget.configure(state=state)
        except:
            pass
        
        for child in widget.winfo_children():
            self._set_state_recursive(child, state)
    
    def show_error(self, title: str, message: str):
        """
        Zeigt eine Error-Message
        
        Args:
            title: Titel der Message
            message: Nachricht
        """
        from tkinter import messagebox
        messagebox.showerror(title, message)
    
    def show_info(self, title: str, message: str):
        """
        Zeigt eine Info-Message
        
        Args:
            title: Titel der Message
            message: Nachricht
        """
        from tkinter import messagebox
        messagebox.showinfo(title, message)
    
    def show_warning(self, title: str, message: str):
        """
        Zeigt eine Warning-Message
        
        Args:
            title: Titel der Message
            message: Nachricht
        """
        from tkinter import messagebox
        messagebox.showwarning(title, message)
    
    def ask_yes_no(self, title: str, message: str) -> bool:
        """
        Zeigt einen Yes/No Dialog
        
        Args:
            title: Titel des Dialogs
            message: Nachricht
            
        Returns:
            True wenn Yes, False wenn No
        """
        from tkinter import messagebox
        return messagebox.askyesno(title, message)
