#!/usr/bin/env python3
"""
Glossar-Integration für interaktive Abkürzungen in Quiz-Texten
Erkennt automatisch Abkürzungen und macht sie klickbar mit Tooltips
"""

import tkinter as tk
from tkinter import messagebox, ttk
import re
import os
from resource_path import get_resource_path, get_readable_data_path, get_writable_data_path
import json
from typing import Dict, List, Tuple, Optional

class GlossaryIntegration:
    """Integriert Glossar-Funktionalität in Text-Widgets"""
    
    def __init__(self, parent_app):
        self.parent_app = parent_app
        self.glossary_data = {}
        self.abbreviation_patterns = {}
        self.tooltip_window = None
        self.tooltips_enabled = True  # Standardmäßig aktiviert
        
        # Lade Glossar-Daten
        self._load_glossary_data()
        self._add_missing_terms()
        self._build_abbreviation_patterns()
        
    def _load_glossary_data(self):
        """Lädt Glossar-Daten aus verschiedenen Quellen"""
        # 1. Markdown-Glossar laden (immer aus Ressourcen)
        md_file = get_resource_path("data/Glossar.md")
        if os.path.exists(md_file):
            self._load_markdown_glossary(md_file)
            
        # 2. JSON-Glossar laden (beschreibbar/lesbar)
        json_file = get_readable_data_path("glossary.json")
        if os.path.exists(json_file):
            self._load_json_glossary(json_file)
            
        print(f"Glossar geladen: {len(self.glossary_data)} Begriffe")
        if len(self.glossary_data) > 0:
            # Zeige erste 5 Begriffe zur Kontrolle
            sample_terms = list(self.glossary_data.keys())[:5]
            print(f"Beispiel-Begriffe: {sample_terms}")
        else:
            print("WARNUNG: Keine Glossar-Begriffe geladen!")
        
    def _add_missing_terms(self):
        """Fügt häufig verwendete Begriffe hinzu, die im Glossar fehlen"""
        missing_terms = {
            'tracert': {
                'term': 'tracert',
                'definition': 'Windows command-line utility that traces the route packets take to reach a destination, showing each hop along the path.',
                'source': 'manual'
            },
            'ssl': {
                'term': 'SSL',
                'definition': 'Secure Sockets Layer - A cryptographic protocol designed to provide communications security over a computer network. Superseded by TLS.',
                'source': 'manual'
            },
            'arp': {
                'term': 'ARP',
                'definition': 'Address Resolution Protocol - Protocol used to map IP addresses to MAC addresses on a local network segment.',
                'source': 'manual'
            }
        }
        
        for key, data in missing_terms.items():
            if key not in self.glossary_data:
                self.glossary_data[key] = data
        
    def _load_markdown_glossary(self, file_path: str):
        """Lädt Glossar aus Markdown-Datei"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                
            # Markdown-Tabellen parsen
            lines = content.split('\n')
            for line in lines:
                if '|' in line and line.count('|') >= 2:
                    parts = [part.strip() for part in line.split('|')]
                    if len(parts) >= 3 and parts[1] and parts[2]:
                        term = parts[1].strip()
                        definition = parts[2].strip()
                        if term and definition and term != '---':
                            self.glossary_data[term.lower()] = {
                                'term': term,
                                'definition': definition,
                                'source': 'markdown'
                            }
        except Exception as e:
            print(f"Fehler beim Laden des Markdown-Glossars: {e}")
            
    def _load_json_glossary(self, file_path: str):
        """Lädt Glossar aus JSON-Datei"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            for term, definition in data.items():
                self.glossary_data[term.lower()] = {
                    'term': term,
                    'definition': definition,
                    'source': 'json'
                }
        except Exception as e:
            print(f"Fehler beim Laden des JSON-Glossars: {e}")
            
    def _build_abbreviation_patterns(self):
        """Erstellt Regex-Patterns für Abkürzungserkennung"""
        # Häufige Netzwerk-Abkürzungen und Patterns
        common_abbreviations = [
            # IEEE Standards
            r'\b802\.1[1-9a-z]+\b',
            r'\b802\.3[a-z]*\b',
            r'\bIEEE\s+802\.[0-9]+[a-z]*\b',
            
            # Protokolle
            r'\b(TCP|UDP|HTTP|HTTPS|FTP|SFTP|SSH|DNS|DHCP|SNMP|SMTP|POP3|IMAP)\b',
            r'\b(BGP|OSPF|RIP|EIGRP|IS-IS)\b',
            r'\b(ARP|ICMP|IGMP|PPP|L2TP|GRE)\b',
            
            # Sicherheit
            r'\b(SSL|TLS|IPSec|VPN|PKI|CA|CRL|OCSP)\b',
            r'\b(WPA|WPA2|WPA3|WEP|EAP|RADIUS|TACACS)\b',
            r'\b(ACL|NAT|PAT|DMZ|IDS|IPS|SIEM)\b',
            
            # Hardware/Geräte
            r'\b(AP|WAP|NIC|HBA|SFP|GBIC|MDI|MDIX)\b',
            r'\b(UTP|STP|MMF|SMF|LC|SC|ST|MT-RJ)\b',
            
            # Topologien/Architekturen
            r'\b(LAN|WAN|MAN|PAN|SAN|VLAN|VPN|MPLS)\b',
            r'\b(QoS|CoS|DSCP|ToS|CIR|PIR)\b',
            
            # IP/Subnetting
            r'\b(IP|IPv4|IPv6|CIDR|VLSM|NAT|PAT)\b',
            r'\b/[0-9]{1,2}\b',  # CIDR-Notation
            
            # Netzwerk-Tools und Befehle
            r'\b(ping|tracert|traceroute|nslookup|dig|nmap|netstat|ipconfig|ifconfig)\b',
            r'\b(arp|route|telnet|ssh|ftp|tftp|wireshark|tcpdump)\b',
            
            # Allgemeine IT-Begriffe
            r'\b(CPU|RAM|ROM|BIOS|UEFI|OS|VM|API)\b',
            r'\b(SLA|RTO|RPO|MTTR|MTBF|HA|DR)\b'
        ]
        
        # Kombiniere alle Patterns
        self.abbreviation_pattern = '|'.join(common_abbreviations)
        
        # Zusätzlich: Alle Begriffe aus dem Glossar
        glossary_terms = []
        for term_data in self.glossary_data.values():
            term = term_data['term']
            # Escape special regex characters
            escaped_term = re.escape(term)
            glossary_terms.append(f'\\b{escaped_term}\\b')
            
            # Auch einzelne Wörter aus zusammengesetzten Begriffen extrahieren
            # z.B. "dig command" -> auch "dig" erkennen
            words = term.split()
            for word in words:
                if len(word) > 2 and word.lower() not in ['command', 'protocol', 'standard', 'the', 'and', 'or', 'of', 'in', 'to', 'for', 'with']:
                    escaped_word = re.escape(word)
                    glossary_terms.append(f'\\b{escaped_word}\\b')
            
        if glossary_terms:
            self.abbreviation_pattern += '|' + '|'.join(glossary_terms)
            
    def enhance_text_widget(self, text_widget: tk.Text, text_content: str):
        """Erweitert ein Text-Widget um interaktive Glossar-Funktionen"""
        # Text einfügen
        text_widget.delete(1.0, tk.END)
        text_widget.insert(1.0, text_content)
        
        # Tags für Styling definieren
        text_widget.tag_configure("abbreviation", 
                                 underline=True, 
                                 foreground="blue")
        text_widget.tag_configure("abbreviation_hover", 
                                 underline=True, 
                                 foreground="darkblue",
                                 background="lightblue")
        
        # Abkürzungen finden und markieren
        self._mark_abbreviations(text_widget, text_content)
        
        # Event-Handler binden
        text_widget.tag_bind("abbreviation", "<Button-1>", 
                           lambda e: self._on_abbreviation_click(e, text_widget))
        text_widget.tag_bind("abbreviation", "<Enter>", 
                           lambda e: self._on_abbreviation_hover(e, text_widget))
        text_widget.tag_bind("abbreviation", "<Leave>", 
                           lambda e: self._on_abbreviation_leave(e, text_widget))
        
        # Cursor ändern für klickbare Bereiche
        text_widget.bind("<Motion>", lambda e: self._on_mouse_motion(e, text_widget))
        
    def _mark_abbreviations(self, text_widget: tk.Text, text_content: str):
        """Markiert erkannte Abkürzungen im Text"""
        if not self.abbreviation_pattern:
            return
            
        # Finde alle Matches
        matches = re.finditer(self.abbreviation_pattern, text_content, re.IGNORECASE)
        
        for match in matches:
            start_pos = match.start()
            end_pos = match.end()
            matched_text = match.group()
            
            # Prüfe, ob Begriff im Glossar existiert
            if self._has_definition(matched_text):
                # Konvertiere zu Tkinter-Positionen
                start_line = text_content[:start_pos].count('\n') + 1
                start_col = start_pos - text_content.rfind('\n', 0, start_pos) - 1
                end_line = text_content[:end_pos].count('\n') + 1
                end_col = end_pos - text_content.rfind('\n', 0, end_pos) - 1
                
                start_index = f"{start_line}.{start_col}"
                end_index = f"{end_line}.{end_col}"
                
                # Tag hinzufügen
                text_widget.tag_add("abbreviation", start_index, end_index)
                
    def _has_definition(self, term: str) -> bool:
        """Prüft, ob für einen Begriff eine Definition existiert"""
        term_lower = term.lower()
        
        # Direkte Suche
        if term_lower in self.glossary_data:
            return True
            
        # Suche nach Begriffen, die das Wort enthalten
        for glossary_term in self.glossary_data.keys():
            if term_lower in glossary_term.lower().split():
                return True
                
        return False
        
    def _get_definition(self, term: str) -> Optional[Dict]:
        """Holt die Definition für einen Begriff"""
        term_lower = term.lower()
        
        # Direkte Suche
        if term_lower in self.glossary_data:
            return self.glossary_data[term_lower]
            
        # Suche nach Begriffen, die das Wort enthalten
        for glossary_term, data in self.glossary_data.items():
            if term_lower in glossary_term.lower().split():
                return data
                
        return None
        
    def _on_abbreviation_click(self, event, text_widget: tk.Text):
        """Behandelt Klicks auf Abkürzungen"""
        # Ermittle geklickten Begriff
        index = text_widget.index(f"@{event.x},{event.y}")
        term = self._get_term_at_index(text_widget, index)
        
        if term:
            definition_data = self._get_definition(term)
            if definition_data:
                self._show_definition_popup(event, term, definition_data)
                
    def _on_abbreviation_hover(self, event, text_widget: tk.Text):
        """Behandelt Hover über Abkürzungen"""
        # Ermittle Begriff unter Maus
        index = text_widget.index(f"@{event.x},{event.y}")
        term = self._get_term_at_index(text_widget, index)
        
        if term:
            definition_data = self._get_definition(term)
            if definition_data:
                self._show_tooltip(event, term, definition_data['definition'])
                
    def _on_abbreviation_leave(self, event, text_widget: tk.Text):
        """Behandelt Verlassen der Abkürzung"""
        self._hide_tooltip()
        
    def _get_term_at_index(self, text_widget: tk.Text, index: str) -> Optional[str]:
        """Ermittelt den Begriff an einer bestimmten Position"""
        try:
            # Finde Wortgrenzen
            start = text_widget.index(f"{index} wordstart")
            end = text_widget.index(f"{index} wordend")
            
            # Erweitere für Sonderzeichen (z.B. 802.11)
            line, col = start.split('.')
            line_text = text_widget.get(f"{line}.0", f"{line}.end")
            
            # Finde erweiterte Wortgrenzen
            col = int(col)
            start_col = col
            end_col = col
            
            # Rückwärts suchen
            while start_col > 0 and (line_text[start_col-1].isalnum() or line_text[start_col-1] in '.-'):
                start_col -= 1
                
            # Vorwärts suchen
            while end_col < len(line_text) and (line_text[end_col].isalnum() or line_text[end_col] in '.-'):
                end_col += 1
                
            term = line_text[start_col:end_col]
            return term.strip() if term else None
            
        except Exception as e:
            print(f"Fehler beim Ermitteln des Begriffs: {e}")
            return None
            
    def _show_tooltip(self, event, term: str, definition: str):
        """Zeigt Tooltip mit Definition"""
        # Prüfe ob Tooltips aktiviert sind
        if not self.tooltips_enabled:
            return
            
        self._hide_tooltip()
        
        self.tooltip_window = tk.Toplevel()
        self.tooltip_window.wm_overrideredirect(True)
        self.tooltip_window.wm_attributes("-topmost", True)
        
        # Position berechnen
        x = event.x_root + 10
        y = event.y_root + 10
        self.tooltip_window.wm_geometry(f"+{x}+{y}")
        
        # Tooltip-Inhalt
        frame = ttk.Frame(self.tooltip_window, relief="solid", borderwidth=1)
        frame.pack()
        
        # Titel
        title_label = ttk.Label(frame, text=term, font=("Arial", 10, "bold"))
        title_label.pack(padx=5, pady=(5, 2))
        
        # Definition (gekürzt für Tooltip)
        short_def = definition[:200] + "..." if len(definition) > 200 else definition
        def_label = ttk.Label(frame, text=short_def, wraplength=300, justify="left")
        def_label.pack(padx=5, pady=(0, 5))
        
        # Klick-Hinweis
        hint_label = ttk.Label(frame, text="Klicken für Details", 
                              font=("Arial", 8), foreground="gray")
        hint_label.pack(padx=5, pady=(0, 5))
        
    def _hide_tooltip(self):
        """Versteckt Tooltip"""
        if self.tooltip_window:
            self.tooltip_window.destroy()
            self.tooltip_window = None
            
    def _show_definition_popup(self, event, term: str, definition_data: Dict):
        """Zeigt detailliertes Popup mit Definition"""
        popup = tk.Toplevel()
        popup.title(f"Definition: {term}")
        popup.transient(self.parent_app.root if hasattr(self.parent_app, 'root') else None)
        # grab_set() entfernt - ermöglicht parallele Nutzung
        
        # Größe und Position
        popup.geometry("500x300")
        popup.resizable(True, True)
        
        # Hauptframe
        main_frame = ttk.Frame(popup)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Titel
        title_label = ttk.Label(main_frame, text=term, 
                               font=("Arial", 14, "bold"))
        title_label.pack(pady=(0, 10))
        
        # Definition
        def_frame = ttk.LabelFrame(main_frame, text="Definition")
        def_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        def_text = tk.Text(def_frame, wrap=tk.WORD, height=8)
        def_scrollbar = ttk.Scrollbar(def_frame, orient=tk.VERTICAL, command=def_text.yview)
        def_text.configure(yscrollcommand=def_scrollbar.set)
        
        def_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        def_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        def_text.insert(1.0, definition_data['definition'])
        def_text.configure(state=tk.DISABLED)
        
        # Quelle
        source_label = ttk.Label(main_frame, 
                                text=f"Quelle: {definition_data['source']}", 
                                font=("Arial", 8), foreground="gray")
        source_label.pack()
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(button_frame, text="Glossar öffnen", 
                  command=lambda: self._open_full_glossary(term)).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="Schließen", 
                  command=popup.destroy).pack(side=tk.RIGHT)
                  
    def _open_full_glossary(self, search_term: str = ""):
        """Öffnet das vollständige Glossar-Fenster"""
        try:
            from glossary_window import GlossaryWindow
            glossary_window = GlossaryWindow(self.parent_app.root if hasattr(self.parent_app, 'root') else None)
            
            # Suchterm setzen, falls vorhanden
            if search_term and hasattr(glossary_window, 'search_var'):
                glossary_window.search_var.set(search_term)
                glossary_window._filter_glossary()
                
        except Exception as e:
            print(f"Fehler beim Öffnen des Glossars: {e}")
            
    def _on_mouse_motion(self, event, text_widget: tk.Text):
        """Ändert den Cursor bei Hover über klickbare Begriffe"""
        try:
            index = text_widget.index(f"@{event.x},{event.y}")
            tags = text_widget.tag_names(index)
            
            if "abbreviation" in tags:
                text_widget.config(cursor="hand2")
            else:
                text_widget.config(cursor="")
        except Exception:
            pass
            
    def add_tooltip_to_widget(self, widget, text_content: str):
        """Fügt Tooltip-Funktionalität zu einem beliebigen Widget hinzu"""
        # Finde Abkürzungen im Text
        if not self.abbreviation_pattern:
            return
            
        matches = re.finditer(self.abbreviation_pattern, text_content, re.IGNORECASE)
        found_terms = []
        
        for match in matches:
            matched_text = match.group()
            if self._has_definition(matched_text):
                definition_data = self._get_definition(matched_text)
                if definition_data:
                    found_terms.append((matched_text, definition_data))
        
        if found_terms:
            # Nur Tooltip-Events binden (kein Klick-Popup für Antwortoptionen)
            widget.bind("<Enter>", lambda e: self._show_widget_tooltip(e, widget, found_terms))
            widget.bind("<Leave>", lambda e: self._hide_tooltip())
            
            # Optional: Rechtsklick, Strg+Klick oder Doppelklick für Details
            widget.bind("<Button-3>", lambda e: self._show_widget_definitions(e, found_terms))  # Rechtsklick
            widget.bind("<Control-Button-1>", lambda e: self._show_widget_definitions(e, found_terms))  # Strg+Klick
            widget.bind("<Double-Button-1>", lambda e: self._show_widget_definitions(e, found_terms))  # Doppelklick
            
    def _show_widget_tooltip(self, event, widget, found_terms):
        """Zeigt Tooltip für Widget mit gefundenen Begriffen"""
        # Prüfe ob Tooltips aktiviert sind
        if not self.tooltips_enabled:
            return
            
        if not found_terms:
            return
            
        self._hide_tooltip()
        
        self.tooltip_window = tk.Toplevel()
        self.tooltip_window.wm_overrideredirect(True)
        self.tooltip_window.wm_attributes("-topmost", True)
        
        # Position berechnen
        x = event.x_root + 10
        y = event.y_root + 10
        self.tooltip_window.wm_geometry(f"+{x}+{y}")
        
        # Tooltip-Inhalt
        frame = ttk.Frame(self.tooltip_window, relief="solid", borderwidth=1)
        frame.pack()
        
        # Titel
        title_label = ttk.Label(frame, text="📖 Glossar-Begriffe gefunden:", font=("Arial", 9, "bold"))
        title_label.pack(padx=5, pady=(5, 2))
        
        # Begriffe auflisten
        for term, definition_data in found_terms[:3]:  # Max 3 Begriffe im Tooltip
            term_frame = ttk.Frame(frame)
            term_frame.pack(fill=tk.X, padx=5, pady=2)
            
            term_label = ttk.Label(term_frame, text=f"• {term}:", font=("Arial", 8, "bold"))
            term_label.pack(anchor=tk.W)
            
            # Kurze Definition (robuste Behandlung verschiedener Datenformate)
            try:
                if isinstance(definition_data, dict):
                    definition_text = definition_data.get('definition', str(definition_data))
                else:
                    definition_text = str(definition_data)
                
                short_def = definition_text[:100] + "..." if len(definition_text) > 100 else definition_text
                def_label = ttk.Label(term_frame, text=short_def, wraplength=250, justify="left", font=("Arial", 8))
                def_label.pack(anchor=tk.W, padx=10)
            except Exception as e:
                print(f"Fehler bei Tooltip für '{term}': {e}")
                error_label = ttk.Label(term_frame, text="Definition nicht verfügbar", 
                                      wraplength=250, justify="left", font=("Arial", 8), foreground="red")
                error_label.pack(anchor=tk.W, padx=10)
        
        # Klick-Hinweis
        if len(found_terms) > 0:
            hint_label = ttk.Label(frame, text="💡 Doppelklick, Rechtsklick oder Strg+Klick für Details", 
                                  font=("Arial", 7), foreground="blue")
            hint_label.pack(pady=(5, 5))
            
    def _show_widget_definitions(self, event, found_terms):
        """Zeigt detaillierte Definitionen für Widget-Begriffe"""
        if not found_terms:
            return
            
        popup = tk.Toplevel()
        popup.title("Glossar-Begriffe")
        popup.transient(self.parent_app.root if hasattr(self.parent_app, 'root') else None)
        # grab_set() entfernt - ermöglicht parallele Nutzung
        
        # Größe und Position
        popup.geometry("600x400")
        popup.resizable(True, True)
        
        # Hauptframe mit Scrollbar
        main_frame = ttk.Frame(popup)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Scrollbarer Bereich
        canvas = tk.Canvas(main_frame)
        scrollbar = ttk.Scrollbar(main_frame, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Begriffe anzeigen
        for i, (term, definition_data) in enumerate(found_terms):
            if i > 0:
                ttk.Separator(scrollable_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)
                
            # Begriff-Titel
            title_label = ttk.Label(scrollable_frame, text=term, 
                                   font=("Arial", 12, "bold"))
            title_label.pack(anchor=tk.W, pady=(0, 5))
            
            # Definition
            def_text = tk.Text(scrollable_frame, wrap=tk.WORD, height=4, font=("Arial", 10))
            def_text.pack(fill=tk.X, pady=(0, 5))
            def_text.insert(1.0, definition_data['definition'])
            def_text.configure(state=tk.DISABLED)
            
            # Quelle
            source_label = ttk.Label(scrollable_frame, 
                                    text=f"Quelle: {definition_data['source']}", 
                                    font=("Arial", 8), foreground="gray")
            source_label.pack(anchor=tk.W)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Schließen-Button
        button_frame = ttk.Frame(popup)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        ttk.Button(button_frame, text="Schließen", command=popup.destroy).pack(side=tk.RIGHT)
    
    def enable_tooltips(self):
        """Aktiviert Glossar-Tooltips"""
        self.tooltips_enabled = True
        print("Glossar-Tooltips aktiviert")
    
    def disable_tooltips(self):
        """Deaktiviert Glossar-Tooltips"""
        self.tooltips_enabled = False
        # Verstecke aktuellen Tooltip falls vorhanden
        self._hide_tooltip()
        print("Glossar-Tooltips deaktiviert")
