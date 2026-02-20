import re
import os
import json
import logging
from typing import List, Dict, Any, Tuple
from PyPDF2 import PdfReader
from logger import get_logger

# Logger-Instanz holen
logger = get_logger()

# Import für den PyMuPDF Converter (EMPFOHLEN - Beste Qualität!)
try:
    from pymupdf_pdf_converter import PyMuPDFConverter
    PYMUPDF_CONVERTER_AVAILABLE = True
    logger.info("PyMuPDF Converter verfügbar.")
except ImportError as e:
    logger.error(f"PyMuPDF Converter nicht verfügbar: {str(e)}")
    PYMUPDF_CONVERTER_AVAILABLE = False
    logging.warning("PyMuPDFConverter nicht verfügbar. Verwende Standard-Parser (PyPDF2).")

class PDFImporter:
    """Importiert Fragen aus PDF-Dateien und konvertiert sie zu JSON"""
    
    def __init__(self, data_manager):
        """Initialisiert den PDF-Importer mit einem DataManager"""
        self.data_manager = data_manager
        # Muster für URLs und andere zu entfernende Texte
        self.url_patterns = [
            r'https?://www\.pass4success\.com\S*',  # pass4success URLs
            r'Questions\s+&\s+Answers\s+PDF',      # "Questions & Answers PDF"
            r'P-\d+',                             # Seitennummern wie "P-55"
            r'--SEITE\s+\d+\s+--',                # Seitenmarker wie "--SEITE 5 --"
        ]
    
    def _clean_text(self, text) -> str:
        """Entfernt URLs und andere unerwünschte Texte (robust gegen None oder Nicht-Strings)"""
        if text is None:
            return ""
        if not isinstance(text, str):
            # Konvertiere zu String, ohne Fehler zu werfen (z.B. int, float)
            try:
                text = str(text)
            except Exception as e:
                logger.error(f"Fehler bei der String-Konvertierung: {str(e)}")
                return ""
                
        # Alle URL-Muster entfernen
        for pattern in self.url_patterns:
            try:
                text = re.sub(pattern, '', text)
            except TypeError as e:
                logger.error(f"TypeError beim Entfernen von URLs: {str(e)} - text: {text} pattern: {pattern}")
                # Fallback bei Fehlern
                return str(text)
                
        # Mehrfache Leerzeichen und Zeilenumbrüche reduzieren
        try:
            text = re.sub(r'\s+', ' ', text)
        except TypeError as e:
            logger.error(f"TypeError beim Reduzieren von Leerzeichen: {str(e)} - text: {text}")
            # Fallback bei Fehlern
            return str(text)
            
        return text.strip()
    
    def _clean_question(self, question: Dict[str, Any]) -> Dict[str, Any]:
        """Bereinigt eine Frage von URLs und anderen unerwünschten Texten"""
        # Sicherstellen, dass question ein Dictionary ist
        if not isinstance(question, dict):
            logger.warning(f"Ungültiger Fragentyp: {type(question)}")
            if isinstance(question, str):
                # Versuchen, String als JSON zu parsen
                try:
                    question = json.loads(question)
                except:
                    # Fallback: Leeres Dict
                    return {}
            else:
                # Fallback: Leeres Dict
                return {}
                
        # Frage bereinigen
        if 'question' in question:
            question['question'] = self._clean_text(question['question'])
        
        # Optionen bereinigen
        if 'options' in question:
            if isinstance(question['options'], list):
                question['options'] = [self._clean_text(opt) for opt in question['options']]
            elif question['options'] is None:
                question['options'] = []
            elif isinstance(question['options'], dict):
                # Dict-Optionen (z.B. {"A": "Option A", "B": "Option B"})
                cleaned_options = {}
                for key, value in question['options'].items():
                    cleaned_options[str(key)] = self._clean_text(value)
                question['options'] = cleaned_options
            else:
                # Versuche, in eine Liste zu konvertieren
                try:
                    question['options'] = [self._clean_text(str(question['options']))]
                except:
                    question['options'] = []
        
        # Erklärung bereinigen
        if 'explanation' in question:
            question['explanation'] = self._clean_text(question['explanation'])
        
        # Stelle sicher, dass correct_answers eine Liste von Strings ist
        if 'correct_answers' in question:
            if question['correct_answers'] is None:
                question['correct_answers'] = []
            elif not isinstance(question['correct_answers'], list):
                try:
                    # Versuchen, in eine Liste zu konvertieren
                    question['correct_answers'] = [str(question['correct_answers'])]
                except:
                    question['correct_answers'] = []
            else:
                # Sicherstellen, dass alle Elemente Strings sind
                question['correct_answers'] = [str(ans) if ans is not None else "" for ans in question['correct_answers']]
        
        return question
    
    def import_pdf(self, pdf_file: str, exclude_questions: List[int] = None, use_optimized=True, start_page=2, progress_callback=None, output_file=None) -> Tuple[int, List[int]]:
        """
        Importiert Fragen aus einer PDF-Datei
        
        Args:
            pdf_file: Pfad zur PDF-Datei
            exclude_questions: Liste mit Fragenummern, die ausgeschlossen werden sollen
            use_optimized: Wenn True, wird der PyMuPDF Converter verwendet
            start_page: Die Seitennummer, ab der die Extraktion beginnt (wird ignoriert bei PyMuPDF)
            progress_callback: Callback-Funktion für Fortschrittsanzeige mit den Parametern
                              (status, detail, current_page, total_pages, progress)
            output_file: Pfad für die JSON-Ausgabedatei (optional)
            
        Returns:
            Tuple (Anzahl importierte Fragen, Liste ausgeschlossener Fragen)
        """
        if exclude_questions is None:
            exclude_questions = []
        
        if not os.path.exists(pdf_file):
            raise FileNotFoundError(f"PDF-Datei nicht gefunden: {pdf_file}")
            
        # Dummy-Callback, wenn keiner angegeben wurde
        if progress_callback is None:
            progress_callback = lambda status, detail=None, current_page=None, total_pages=None, progress=None: None
        
        # Verwende den besten verfügbaren Extraktor
        # PRIORITÄT: PyMuPDF (beste Qualität) > Standard (PyPDF2)
        if use_optimized and PYMUPDF_CONVERTER_AVAILABLE:
            logger.info("Verwende PyMuPDF Converter")
            return self._import_pdf_pymupdf(pdf_file, exclude_questions, progress_callback, output_file)
        
        logger.info("Verwende Standard PDF Import (PyPDF2)")
        return self._import_pdf_standard(pdf_file, exclude_questions, progress_callback, output_file)
    
    def _import_pdf_standard(self, pdf_file: str, exclude_questions: List[int] = None, progress_callback=None, output_file=None) -> Tuple[int, List[int]]:
        """Standard PDF-Import mit PyPDF2"""
        if exclude_questions is None:
            exclude_questions = []
            
        try:
            # PDF öffnen und Informationen ermitteln
            pdf = PdfReader(pdf_file)
            total_pages = len(pdf.pages)
            
            progress_callback("PDF geladen", f"{total_pages} Seiten gefunden", 0, total_pages, 0)
            
            text = ""
            # Extrahiere Text aus allen Seiten mit Fortschrittsanzeige
            for i, page in enumerate(pdf.pages):
                page_num = i + 1  # Seitennummer (1-basiert)
                progress_callback(
                    "Extrahiere Text", 
                    f"Extrahiere Text von Seite {page_num}", 
                    page_num, total_pages, 
                    (page_num / total_pages) * 50  # Erste 50% des Fortschritts für die Textextraktion
                )
                text += page.extract_text() + "\n"
            
            # Fragen extrahieren
            progress_callback("Textextraktion abgeschlossen", "Extrahiere Fragen...", None, None, 50)
            questions = self._extract_questions(text)
            
            # Fragen bereinigen
            progress_callback("Fragen extrahiert", f"{len(questions)} Fragen gefunden", None, None, 60)
            questions = [self._clean_question(q) for q in questions]
            
            # Optional: Export als JSON
            progress_callback("Speichere JSON", "Speichere extrahierte Fragen als JSON...", None, None, 70)
            json_path = output_file if output_file else pdf_file.replace('.pdf', '.json')
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(questions, f, indent=2, ensure_ascii=False)
            
            # Ausgeschlossene Fragen filtern
            progress_callback("Filtere Fragen", "Filtere ausgeschlossene Fragen...", None, None, 80)
            excluded = []
            filtered_questions = []
            
            for q in questions:
                question_number = q.get("question_number")
                if question_number in exclude_questions:
                    excluded.append(question_number)
                else:
                    filtered_questions.append(q)
            
            # Fragen zum DataManager hinzufügen
            progress_callback("Füge Fragen hinzu", "Füge Fragen zum DataManager hinzu...", None, None, 90)
            for q in filtered_questions:
                self.data_manager.add_question(q)
            
            progress_callback("Import abgeschlossen", f"{len(filtered_questions)} Fragen importiert", None, None, 100)
            return len(filtered_questions), excluded
            
        except Exception as e:
            progress_callback("Fehler", f"Fehler beim Importieren der PDF: {str(e)}", None, None, 0)
            raise Exception(f"Fehler beim Importieren der PDF: {str(e)}")
    
    def _import_pdf_pymupdf(self, pdf_file: str, exclude_questions: List[int] = None, progress_callback=None, output_file=None) -> Tuple[int, List[int]]:
        """PyMuPDF PDF-Import - EMPFOHLEN (beste Qualität, schnellste Methode)"""
        if exclude_questions is None:
            exclude_questions = []
            
        try:
            # Fortschritt anzeigen: Start
            progress_callback("Initialisiere PyMuPDF Import", "Lade PyMuPDF Converter...", None, None, 5)
            
            # Temporäre JSON-Datei für den Converter
            temp_json_path = pdf_file.replace('.pdf', '_temp_pymupdf.json')
            
            # Erstelle Converter-Instanz
            progress_callback("Starte Konvertierung", "Extrahiere Text mit PyMuPDF...", None, None, 10)
            converter = PyMuPDFConverter()
            
            # Konvertiere die PDF
            success = converter.convert_pdf_to_json(pdf_file, temp_json_path)
            
            if not success:
                raise Exception("PyMuPDF Konvertierung fehlgeschlagen")
            
            # Lade die JSON-Datei
            progress_callback("Lade extrahierte Daten", "Lese PyMuPDF JSON-Ergebnisse...", None, None, 70)
            with open(temp_json_path, 'r', encoding='utf-8') as f:
                questions = json.load(f)
            
            # Fragen bereinigen
            progress_callback("Bereinige Fragen", "Bereinige extrahierte Fragen...", None, None, 80)
            questions = [self._clean_question(q) for q in questions]
            
            # Ausgeschlossene Fragen filtern
            progress_callback("Filtere Fragen", "Filtere ausgeschlossene Fragen...", None, None, 85)
            excluded = []
            filtered_questions = []
            
            for q in questions:
                question_number = q.get("question_number")
                try:
                    q_num = int(question_number) if question_number else None
                except (ValueError, TypeError):
                    q_num = None
                    
                if q_num in exclude_questions:
                    excluded.append(q_num)
                else:
                    filtered_questions.append(q)
            
            # Fragen zum DataManager hinzufügen
            progress_callback("Füge Fragen hinzu", f"Füge {len(filtered_questions)} Fragen zum DataManager hinzu...", None, None, 90)
            for q in filtered_questions:
                self.data_manager.add_question(q)
            
            # Speichere bereinigte JSON
            progress_callback("Speichere Ergebnisse", "Speichere finale JSON-Datei...", None, None, 95)
            json_path = output_file if output_file else pdf_file.replace('.pdf', '_pymupdf.json')
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(filtered_questions, f, indent=2, ensure_ascii=False)
            
            # Lösche temporäre Datei
            if os.path.exists(temp_json_path):
                os.remove(temp_json_path)
            
            progress_callback("PyMuPDF Import abgeschlossen", f"{len(filtered_questions)} Fragen erfolgreich importiert", None, None, 100)
            logger.info(f"PyMuPDF Import: {len(filtered_questions)} Fragen importiert, {len(excluded)} ausgeschlossen")
            return len(filtered_questions), excluded
            
        except Exception as e:
            progress_callback("Fehler", f"Fehler beim PyMuPDF Import der PDF: {str(e)}", None, None, 0)
            logger.error(f"PyMuPDF Import Fehler: {str(e)}")
            raise Exception(f"Fehler beim PyMuPDF Import der PDF: {str(e)}")

    # ------------------------------------------------------------------
    # JSON-Import
    # ------------------------------------------------------------------
    
    def import_json(self, json_file: str, exclude_questions: List[int] = None) -> Tuple[int, List[int]]:
        """
        Importiert Fragen aus einer JSON-Datei
        
        Args:
            json_file: Pfad zur JSON-Datei
            exclude_questions: Liste mit Fragenummern, die ausgeschlossen werden sollen
            
        Returns:
            Tuple (Anzahl importierte Fragen, Liste ausgeschlossener Fragen)
        """
        if exclude_questions is None:
            exclude_questions = []
        else:
            # Stelle sicher, dass exclude_questions eine Liste von Integers ist
            try:
                exclude_questions = [int(num) for num in exclude_questions if num is not None]
            except (ValueError, TypeError) as e:
                logger.error(f"Fehler bei der Konvertierung von exclude_questions: {str(e)}")
                exclude_questions = []
        
        if not os.path.exists(json_file):
            logger.error(f"JSON-Datei nicht gefunden: {json_file}")
            raise FileNotFoundError(f"JSON-Datei nicht gefunden: {json_file}")
        
        try:
            # JSON-Datei laden
            with open(json_file, 'r', encoding='utf-8') as f:
                questions = json.load(f)
            
            if not isinstance(questions, list):
                logger.error(f"JSON-Datei {json_file} enthält kein Fragen-Array.")
                raise ValueError(f"JSON-Datei {json_file} enthält kein Fragen-Array.")
                
            logger.info(f"JSON-Import: {len(questions)} Fragen geladen aus {json_file}")
            
            # Fragen bereinigen
            questions = [self._clean_question(q) for q in questions]
            
            # Ausgeschlossene Fragen filtern
            excluded = []
            filtered_questions = []
            
            for q in questions:
                # Frage-Nummer ermitteln (id oder question_number)
                q_num = q.get("question_number")
                if q_num is not None:
                    try:
                        q_num = int(q_num)
                    except (ValueError, TypeError):
                        q_num = None
                
                if q_num in exclude_questions:
                    excluded.append(q_num)
                    logger.info(f"JSON-Import: Frage {q_num} wird übersprungen (explizit ausgeschlossen)")
                else:
                    filtered_questions.append(q)
            
            # Fragen zum DataManager hinzufügen
            imported = 0
            for q in filtered_questions:
                try:
                    self.data_manager.add_question(q)
                    imported += 1
                except Exception as e:
                    logger.error(f"Fehler beim Hinzufügen einer Frage: {str(e)}")
            
            logger.info(f"JSON-Import: {imported} Fragen importiert, {len(excluded)} ausgeschlossen")
            return imported, excluded
            
        except json.JSONDecodeError as e:
            logger.error(f"Ungültiges JSON-Format in {json_file}: {str(e)}")
            raise ValueError(f"Ungültiges JSON-Format in {json_file}: {str(e)}")
            
        except Exception as e:
            logger.error(f"Fehler beim Importieren der JSON {json_file}: {str(e)}")
            raise Exception(f"Fehler beim Importieren der JSON: {str(e)}")
    
    def _extract_questions(self, text: str) -> List[Dict[str, Any]]:
        """
        Extrahiert Fragen aus einem PDF-Text (Fallback für PyPDF2)
        
        Angepasst für das Format wie in den Beispiel-JSON-Dateien
        """
        questions = []
        
        # Verbessertes Muster für die Erkennung von Fragen
        # Sucht nach Mustern wie "81. Eine Frage..." gefolgt von Optionen A, B, C, D
        pattern = r"(?P<number>\d+)\.\s+(?P<question>.*?)(?=\s*[A-D]\.\s+|\n\s*[A-D]\.\s+)"
        matches = re.finditer(pattern, text, re.DOTALL)
        
        for match in matches:
            try:
                question_number = int(match.group("number").strip())
                question_text = match.group("question").strip()
                
                # Position des Matches im Text
                end_pos = match.end()
                
                # Suche nach Optionen ab dieser Position
                options_text = text[end_pos:end_pos + 1000]  # Wir suchen in den nächsten 1000 Zeichen
                
                # Optionen extrahieren (A, B, C, D, ...)
                options = []
                option_pattern = r"([A-D])\.\s+(.*?)(?=\s*[A-D]\.\s+|Answer:|Explanation:|\n\n|$)"
                option_matches = re.finditer(option_pattern, options_text, re.DOTALL)
                
                # Sammle alle Optionen
                option_letters = []
                for om in option_matches:
                    letter = om.group(1).strip()  # A, B, C, D, ...
                    option_text = om.group(2).strip()
                    options.append(option_text)
                    option_letters.append(letter)
                
                # Suche nach der Antwort
                correct_answers = []
                answer_pattern = r"Answer:\s*(?P<answer>[A-D])\s*"
                answer_match = re.search(answer_pattern, options_text, re.DOTALL)
                
                # Wenn Antwort gefunden, verwende sie, sonst Standardantwort
                if answer_match:
                    correct_answers = [answer_match.group("answer")]
                elif options:  # Fallback: Nehmen wir die erste Option, falls vorhanden
                    correct_answers = [option_letters[0]] if option_letters else []
                
                # Suche nach der Erklärung
                explanation = ""
                explanation_pattern = r"Explanation:\s*(?P<explanation>.*?)(?=\d+\.|$)"
                explanation_match = re.search(explanation_pattern, options_text, re.DOTALL)
                
                if explanation_match:
                    explanation = explanation_match.group("explanation").strip()
                
                # Füge die Frage nur hinzu, wenn sie Optionen hat
                if options:
                    questions.append({
                        "question_number": question_number,
                        "question": question_text,
                        "options": options,
                        "correct_answers": correct_answers,
                        "explanation": explanation
                    })
            except Exception as e:
                print(f"Fehler beim Extrahieren der Frage {match.group('number')}: {str(e)}")
        
        return questions
