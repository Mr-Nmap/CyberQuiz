import os
import sys
import traceback
import datetime
import tkinter as tk
from tkinter import messagebox

class Logger:
    """
    Logger-Klasse für die Protokollierung von Meldungen und Fehlern in eine Datei
    """
    def __init__(self, log_file="debug.log"):
        """
        Initialisiert den Logger
        
        Args:
            log_file: Pfad zur Log-Datei (relativ zum Programmverzeichnis)
        """
        self.log_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), log_file)
        
        # Beim Start eine Trennlinie hinzufügen
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write("\n" + "="*80 + "\n")
            f.write(f"Programmstart: {datetime.datetime.now()}\n")
            f.write("="*80 + "\n")
        
        # Standardfehlerausgabe umleiten
        self._redirect_stderr()
    
    def _redirect_stderr(self):
        """
        Leitet stderr um, damit Fehler ins Log geschrieben werden
        """
        class StdErrRedirector:
            def __init__(self, logger):
                self.logger = logger
                self.original_stderr = sys.stderr
            
            def write(self, message):
                self.original_stderr.write(message)  # Ausgabe weiterhin auf Original-stderr
                if message and not message.isspace():  # Keine Leerzeichen protokollieren
                    self.logger.error(message.rstrip())
            
            def flush(self):
                self.original_stderr.flush()
        
        sys.stderr = StdErrRedirector(self)
    
    def log(self, message, level="INFO"):
        """
        Schreibt eine Meldung ins Log
        
        Args:
            message: Die zu protokollierende Nachricht
            level: Log-Level (INFO, WARNING, ERROR, DEBUG)
        """
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_message = f"[{timestamp}] [{level}] {message}"
        
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_message + "\n")
        except Exception as e:
            print(f"Fehler beim Schreiben ins Log: {str(e)}")
    
    def info(self, message):
        """Protokolliert eine Info-Meldung"""
        self.log(message, "INFO")
    
    def warning(self, message):
        """Protokolliert eine Warnmeldung"""
        self.log(message, "WARNING")
    
    def error(self, message):
        """Protokolliert eine Fehlermeldung"""
        self.log(message, "ERROR")
    
    def debug(self, message):
        """Protokolliert eine Debug-Meldung"""
        self.log(message, "DEBUG")
    
    def exception(self, message=""):
        """
        Protokolliert eine Exception mit Stacktrace
        
        Args:
            message: Optionale zusätzliche Nachricht
        """
        exc_type, exc_value, exc_traceback = sys.exc_info()
        stack_trace = ''.join(traceback.format_exception(exc_type, exc_value, exc_traceback))
        
        if message:
            self.error(f"{message}\n{stack_trace}")
        else:
            self.error(f"Exception:\n{stack_trace}")
    
    def show_logs_dialog(self, parent=None):
        """
        Zeigt die letzten Log-Einträge in einem Dialog an
        
        Args:
            parent: Übergeordnetes Tkinter-Fenster
        """
        try:
            # Lese die letzten 50 Zeilen aus der Log-Datei
            lines = []
            try:
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
            except FileNotFoundError:
                lines = ["Keine Log-Datei gefunden."]
            
            # Begrenze auf die letzten 50 Zeilen
            if len(lines) > 50:
                lines = lines[-50:]
            
            # Erstelle den Dialog
            dialog = tk.Toplevel(parent)
            dialog.title("Debug-Log")
            dialog.geometry("800x600")
            
            # Text-Widget für die Anzeige der Logs
            text = tk.Text(dialog, wrap=tk.WORD, font=("Consolas", 10))
            text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Scrollbar
            scrollbar = tk.Scrollbar(text)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            text.config(yscrollcommand=scrollbar.set)
            scrollbar.config(command=text.yview)
            
            # Füge die Logs zum Text-Widget hinzu
            for line in lines:
                if "[ERROR]" in line:
                    text.insert(tk.END, line, "error")
                elif "[WARNING]" in line:
                    text.insert(tk.END, line, "warning")
                else:
                    text.insert(tk.END, line)
            
            # Konfiguriere Tags für Farben
            text.tag_config("error", foreground="red")
            text.tag_config("warning", foreground="orange")
            
            # Schaltfläche zum Schließen
            btn_frame = tk.Frame(dialog)
            btn_frame.pack(fill=tk.X, pady=10)
            
            btn_close = tk.Button(btn_frame, text="Schließen", command=dialog.destroy)
            btn_close.pack(side=tk.RIGHT, padx=10)
            
            # Öffne die Log-Datei im Editor
            def open_log_file():
                try:
                    os.startfile(self.log_file)
                except Exception as e:
                    messagebox.showerror("Fehler", f"Konnte Log-Datei nicht öffnen: {str(e)}")
            
            btn_open = tk.Button(btn_frame, text="Log-Datei öffnen", command=open_log_file)
            btn_open.pack(side=tk.RIGHT, padx=10)
            
            # Mache den Dialog modal
            dialog.transient(parent)
            dialog.grab_set()
            parent.wait_window(dialog)
            
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Anzeigen der Logs: {str(e)}")
    
    def __del__(self):
        """
        Wird aufgerufen, wenn der Logger zerstört wird
        """
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(f"Programmende: {datetime.datetime.now()}\n")
                f.write("="*80 + "\n\n")
        except:
            pass  # Ignoriere Fehler beim Schreiben ins Log beim Beenden

# Singleton-Instanz für den Logger erstellen
logger = Logger()

def get_logger():
    """
    Gibt die Singleton-Instanz des Loggers zurück
    
    Returns:
        Logger: Die Logger-Instanz
    """
    return logger
