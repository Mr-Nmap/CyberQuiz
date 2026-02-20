import json
import os
import ast
from typing import List, Dict, Any
from resource_path import get_resource_path, get_readable_data_path, get_writable_data_path, copy_resource_to_writable, get_app_dir

class DataManager:
    """Verwaltet die Fragen-Daten (Laden, Speichern, Bearbeiten)"""
    
    def __init__(self, data_file="questions.json"):
        """Initialisiert den DataManager mit dem angegebenen Datenpfad"""
        if os.path.isabs(data_file):
            # Absoluter Pfad wird direkt verwendet
            self.data_file = data_file
        else:
            # Relativer Pfad: Intelligente Pfad-Behandlung für EXE
            filename = os.path.basename(data_file)
            
            # Beim ersten Start: Eingebettete Datei in beschreibbaren Bereich kopieren
            copy_resource_to_writable(filename)
            
            # Beschreibbaren Pfad für Lesen/Schreiben verwenden
            self.data_file = get_writable_data_path(filename)
            
        self.questions = []
        self.notes = {}  # Persönliche Notizen zu Fragen (question_id -> note)
        self._ensure_data_dir()
        self.load_questions()
        self.load_notes()
    
    def _ensure_data_dir(self):
        """Stellt sicher, dass das Datenverzeichnis existiert"""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
    
    def load_questions(self):
        """Lädt Fragen aus der JSON-Datei"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.questions = json.load(f)
                # Normalisiere das Datenformat
                self._normalize_question_format()
                # Konvertiere Bildpfade zu relativen Pfaden
                self._normalize_image_paths()
                # Fragen nach question_number sortieren
                self.sort_questions_by_number()
            else:
                self.questions = []
        except Exception as e:
            print(f"Fehler beim Laden der Fragen: {e}")
            self.questions = []
    
    def _normalize_question_format(self):
        """Normalisiert das Fragenformat für verschiedene JSON-Strukturen"""
        for question in self.questions:
            # 1. Normalisiere options: Konvertiere String-Dictionaries zu echten Dictionaries
            if "options" in question and isinstance(question["options"], list):
                normalized_options = []
                for option in question["options"]:
                    if isinstance(option, str):
                        try:
                            # Versuche String als Dictionary zu parsen
                            if option.startswith("{'") and option.endswith("'}"):
                                # Python Dictionary String zu echtem Dictionary
                                option_dict = ast.literal_eval(option)
                                normalized_options.append(option_dict)
                            else:
                                # Fallback: Behandle als einfachen Text
                                # Versuche Format "A. Text" zu erkennen
                                if len(option) > 2 and option[1] == '.':
                                    option_id = option[0]
                                    option_text = option[2:].strip()
                                    normalized_options.append({"id": option_id, "text": option_text})
                                else:
                                    # Wenn kein erkennbares Format, verwende Index als ID
                                    option_id = chr(65 + len(normalized_options))  # A, B, C, ...
                                    normalized_options.append({"id": option_id, "text": option})
                        except (ValueError, SyntaxError):
                            # Fallback für unparseable strings
                            option_id = chr(65 + len(normalized_options))  # A, B, C, ...
                            normalized_options.append({"id": option_id, "text": str(option)})
                    elif isinstance(option, dict):
                        # Bereits korrekt formatiert
                        normalized_options.append(option)
                    else:
                        # Andere Typen als String behandeln
                        option_id = chr(65 + len(normalized_options))  # A, B, C, ...
                        normalized_options.append({"id": option_id, "text": str(option)})
                
                question["options"] = normalized_options
            
            # 2. Normalisiere Feldnamen: "question" -> "question_text"
            if "question" in question and "question_text" not in question:
                question["question_text"] = question["question"]
                del question["question"]
            
            # 3. Stelle sicher, dass alle wichtigen Felder vorhanden sind
            if "id" not in question:
                # Generiere eine temporäre ID basierend auf question_number
                question["id"] = question.get("question_number", len(self.questions) + 1)
            
            if "module" not in question:
                question["module"] = ""
            
            if "type" not in question:
                question["type"] = "multiple-choice"
            
            # 4. Merksatz-Feld ist optional, aber wir stellen sicher, dass es existiert
            if "Merksatz" not in question:
                question["Merksatz"] = ""
    
    def _normalize_image_paths(self):
        """Konvertiert absolute Bildpfade zu relativen Pfaden für Portabilität"""
        # Basis-Verzeichnis der Anwendung (Projektordner bzw. EXE-Ordner)
        base_dir = get_app_dir()
        
        for question in self.questions:
            if "images" in question and isinstance(question["images"], list):
                normalized_images = []
                for image_path in question["images"]:
                    if isinstance(image_path, str):
                        # Konvertiere absoluten Pfad zu relativem Pfad
                        if os.path.isabs(image_path):
                            try:
                                # Versuche relativen Pfad zu erstellen
                                rel_path = os.path.relpath(image_path, base_dir)
                                normalized_images.append(rel_path)
                            except (ValueError, TypeError):
                                # Falls Konvertierung fehlschlägt, behalte Original
                                normalized_images.append(image_path)
                        else:
                            # Bereits relativer Pfad
                            normalized_images.append(image_path)
                    else:
                        normalized_images.append(image_path)
                
                question["images"] = normalized_images
    
    def get_absolute_image_path(self, relative_path):
        """Konvertiert einen relativen Bildpfad zu einem absoluten Pfad"""
        if os.path.isabs(relative_path):
            # Bereits absoluter Pfad
            return relative_path
        
        # Basis-Verzeichnis der Anwendung (Projektordner bzw. EXE-Ordner)
        base_dir = get_app_dir()
        absolute_path = os.path.normpath(os.path.join(base_dir, relative_path))
        
        return absolute_path
            
    def sort_questions_by_number(self):
        """Sortiert die Fragen nach ihrer question_number"""
        try:
            # Hilfsfunktion, um eine Fragennummer aus verschiedenen Formaten zu extrahieren
            def extract_question_number(question):
                # Versuche, question_number zu extrahieren
                question_num = question.get("question_number")
                
                # Wenn keine question_number vorhanden, versuche aus dem Fragentext zu extrahieren
                if not question_num and "question" in question:
                    question_text = question.get("question", "")
                    # Prüfe auf "Frage X:" Format am Anfang des Textes
                    import re
                    match = re.match(r'Frage\s+(\d+)', question_text)
                    if match:
                        return int(match.group(1))
                
                # Wenn question_num ein String ist, versuche Zahlen zu extrahieren
                if isinstance(question_num, str):
                    # Entferne alles außer Zahlen
                    import re
                    nums = re.findall(r'\d+', question_num)
                    if nums:
                        return int(nums[0])
                
                # Wenn question_num eine Zahl ist, verwende sie direkt
                if isinstance(question_num, (int, float)):
                    return int(question_num)
                
                # Fallback: sehr hohe Zahl, damit Einträge ohne Nummer am Ende stehen
                return 9999
            
            # Sortiere die Fragen nach der extrahierten Nummer
            self.questions = sorted(self.questions, key=extract_question_number)
            return True
        except Exception as e:
            print(f"Fehler beim Sortieren der Fragen: {e}")
            return False
            
    def normalize_question_numbers(self):
        """Normalisiert die question_number-Felder, sodass sie fortlaufend von 1 bis n sind ohne Lücken"""
        try:
            # Zuerst alle vorhandenen question_number entfernen, um sicherzustellen, dass die Sortierung neu stattfindet
            for question in self.questions:
                if "question_number" in question:
                    del question["question_number"]
            
            # Dann neue fortlaufende Nummern zuweisen (1 bis n)
            for i, question in enumerate(self.questions):
                # Neue Nummer als Integer zuweisen (1-basiert)
                question["question_number"] = i + 1
                
                # Falls vorhanden, auch den Fragentext anpassen
                if "question" in question:
                    question_text = question.get("question", "")
                    import re
                    
                    # Prüfe, ob der Fragentext bereits mit "Frage X:" beginnt
                    if re.match(r'^Frage\s+\d+[:\s]', question_text):
                        # Ersetze die alte Nummer durch die neue
                        question["question"] = re.sub(r'^Frage\s+\d+([:\s])', f'Frage {i+1}\\1', question_text)
                    else:
                        # Wenn der Fragentext nicht mit "Frage X:" beginnt, füge es hinzu
                        question["question"] = f"Frage {i+1}: {question_text}"
            
            # Nochmal sortieren, damit die neue Nummerierung sich korrekt auswirkt
            self.sort_questions_by_number()
            
            return True
        except Exception as e:
            print(f"Fehler bei der Normalisierung der Fragennummern: {e}")
            return False
    
    def save_questions(self):
        """Speichert Fragen in der JSON-Datei"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.questions, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Fehler beim Speichern der Fragen: {e}")
            return False
    
    def add_question(self, question: Dict[str, Any]):
        """Fügt eine neue Frage hinzu"""
        # Eindeutige ID generieren
        question_id = max([q.get("id", 0) for q in self.questions], default=0) + 1
        question["id"] = question_id
        self.questions.append(question)
        
        # Nach Fragenummer sortieren
        self.sort_questions_by_number()
        
        return self.save_questions()
    
    def update_question(self, question_id: int, updated_question: Dict[str, Any]):
        """Aktualisiert eine bestehende Frage"""
        for i, q in enumerate(self.questions):
            if q.get("id") == question_id:
                updated_question["id"] = question_id  # ID beibehalten
                self.questions[i] = updated_question
                
                # Nach Fragenummer sortieren
                self.sort_questions_by_number()
                
                return self.save_questions()
        return False
    
    def delete_question(self, question_id: int):
        """Löscht eine Frage anhand ihrer ID"""
        self.questions = [q for q in self.questions if q.get("id") != question_id]
        return self.save_questions()
    
    def get_all_questions(self):
        """Gibt alle Fragen zurück"""
        return self.questions
    
    def get_modules(self):
        """Gibt alle verfügbaren Module mit Mindest-Prozentwerten zurück"""
        # Vordefinierte Module (generisch)
        predefined_modules = []
        
        # Alle tatsächlich vorhandenen Module aus den Fragen extrahieren
        existing_modules = set()
        for question in self.questions:
            module = question.get("module")
            if module:
                existing_modules.add(module)
        
        # Beide Listen kombinieren und Duplikate entfernen
        all_modules = predefined_modules.copy()
        
        # Vorhandene Module hinzufügen, sofern sie nicht schon durch die vordefinierten abgedeckt sind
        for module in sorted(existing_modules):
            # Prüfen, ob das Modul bereits in den vordefinierten enthalten ist (ohne Prozentangabe)
            is_covered = False
            for predefined in predefined_modules:
                base_module = predefined.split(" (mind")[0] if " (mind" in predefined else predefined
                if module.lower() in base_module.lower() or base_module.lower() in module.lower():
                    is_covered = True
                    break
            
            # Wenn nicht abgedeckt, zur Liste hinzufügen
            if not is_covered:
                all_modules.append(module)
        
        return all_modules
    
    def get_filtered_questions(self, module=None, filter_type=None):
        """Filtert Fragen nach Modul und Antwortfilter
        
        Args:
            module (str, optional): Modulname für die Filterung
            filter_type (str, optional): Art des Antwortfilters ('all', 'correct', 'incorrect', 'unanswered')
            
        Returns:
            list: Gefilterte Fragenliste
        """
        filtered = self.questions
        
        # Nach Modul filtern
        if module:
            # Basis-Modulname ohne Prozentangabe extrahieren
            base_module = module.split(" (mind.")[0] if " (mind." in module else module
            
            # Mit verschiedenen Varianten des Modulnamens abgleichen
            filtered = [q for q in filtered if self._check_module_match(q.get("module", ""), base_module)]
        
        # Nach Antworttyp filtern (wird für zukünftige Erweiterung vorbereitet)
        if filter_type and filter_type != "all":
            # Antwortfilter-Logik hier implementieren
            pass
        
        return filtered
    
    def _check_module_match(self, question_module, selected_module):
        """Überprüft, ob ein Fragenmodul dem ausgewählten Modul entspricht
        
        Berücksichtigt verschiedene Schreibweisen und Teil-Matches
        
        Args:
            question_module (str): Modul der Frage
            selected_module (str): Ausgewähltes Modul aus dem Dropdown
            
        Returns:
            bool: True, wenn das Modul übereinstimmt
        """
        if not question_module or not selected_module:
            return False
            
        # Varianten prüfen:
        # 1. Exakter Match
        if question_module.lower() == selected_module.lower():
            return True
            
        # 2. Teilstring-Match (in beide Richtungen)
        if selected_module.lower() in question_module.lower() or question_module.lower() in selected_module.lower():
            return True
            
        return False
    
    def load_notes(self):
        """Lädt persönliche Notizen aus der JSON-Datei"""
        try:
            notes_file = self.data_file.replace('.json', '_notes.json')
            if os.path.exists(notes_file):
                with open(notes_file, 'r', encoding='utf-8') as f:
                    self.notes = json.load(f)
            else:
                self.notes = {}
        except Exception as e:
            print(f"Fehler beim Laden der Notizen: {e}")
            self.notes = {}
    
    def save_notes(self):
        """Speichert persönliche Notizen in JSON-Datei"""
        try:
            notes_file = self.data_file.replace('.json', '_notes.json')
            with open(notes_file, 'w', encoding='utf-8') as f:
                json.dump(self.notes, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Fehler beim Speichern der Notizen: {e}")
    
    def get_note(self, question_id):
        """Gibt die Notiz für eine Frage zurück"""
        return self.notes.get(str(question_id), "")
    
    def set_note(self, question_id, note):
        """Setzt eine Notiz für eine Frage"""
        print(f"DEBUG DataManager: set_note aufgerufen für ID '{question_id}', Notiz: '{note}'")
        
        if note.strip():
            self.notes[str(question_id)] = note.strip()
            print(f"DEBUG DataManager: Notiz gesetzt für ID '{question_id}'")
        else:
            # Leere Notiz löschen
            self.notes.pop(str(question_id), None)
            print(f"DEBUG DataManager: Leere Notiz für ID '{question_id}' entfernt")
            
        print(f"DEBUG DataManager: Aktuelle Notizen: {self.notes}")
        self.save_notes()
        print("DEBUG DataManager: save_notes() aufgerufen")
    
    def get_question_images(self, question_id):
        """Gibt die Bilder für eine Frage zurück"""
        question = self.get_question_by_id(question_id)
        if question:
            return question.get('images', [])
        return []
    
    def add_question_image(self, question_id, image_path):
        """Fügt ein Bild zu einer Frage hinzu"""
        question = self.get_question_by_id(question_id)
        if question:
            if 'images' not in question:
                question['images'] = []
            if image_path not in question['images']:
                question['images'].append(image_path)
                self.save_questions()
                return True
        return False
    
    def remove_question_image(self, question_id, image_path):
        """Entfernt ein Bild von einer Frage"""
        question = self.get_question_by_id(question_id)
        if question and 'images' in question:
            if image_path in question['images']:
                question['images'].remove(image_path)
                self.save_questions()
                return True
        return False
