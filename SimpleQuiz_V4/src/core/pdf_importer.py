import re
import os
import json
import logging
from typing import List, Dict, Any, Tuple
from PyPDF2 import PdfReader

# Logger-Setup
logger = logging.getLogger(__name__)

# PyMuPDF für bessere Text-Extraktion
try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
    logger.info("PyMuPDF verfügbar - verwende für bessere Text-Extraktion")
except ImportError:
    PYMUPDF_AVAILABLE = False
    logger.warning("PyMuPDF nicht verfügbar - verwende PyPDF2 (schlechtere Qualität)")

# PDF Extraktor mit verbessertem Regex für A-Z Optionen

class PDFImporter:
    """Importiert Fragen aus PDF-Dateien und konvertiert sie zu JSON"""
    
    def __init__(self, data_manager):
        """Initialisiert den PDF-Importer mit einem DataManager"""
        self.data_manager = data_manager
        # Muster für URLs und andere zu entfernende Texte
        self.url_patterns = [
            r'https?://www\.pass\s*4\s*success\.com\S*',  # pass4success URLs (mit/ohne Leerzeichen)
            r'https?://www\.pass4success\.com\S*',        # pass4success URLs (normal)
            r'Questions\s+&\s+Answers\s+PDF\s+P-\d+',     # "Questions & Answers PDF P-202"
            r'Questions\s+&\s+Answers\s+PDF',             # "Questions & Answers PDF"
            r'P-\d+\s+https?://www\.pass',                # "P-202 https://www.pass..."
            r'P-\d+',                                     # Seitennummern wie "P-55"
            r'--SEITE\s+\d+\s+--',                        # Seitenmarker wie "--SEITE 5 --"
            r'www\.pass\s*4\s*success\.com',              # Nur Domain (mit/ohne Leerzeichen)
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
            use_optimized: (ignoriert, nur für Kompatibilität)
            start_page: Die Seitennummer, ab der die Extraktion beginnt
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
        
        logger.info("Verwende PDF Extraktor (PyPDF2 mit verbessertem Regex)")
        return self._import_pdf_standard(pdf_file, exclude_questions, progress_callback, output_file)
    
    def _import_pdf_standard(self, pdf_file: str, exclude_questions: List[int] = None, progress_callback=None, output_file=None) -> Tuple[int, List[int]]:
        """PDF-Import mit PyMuPDF (beste Qualität) oder PyPDF2 Fallback"""
        if exclude_questions is None:
            exclude_questions = []
            
        try:
            # Verwende PyMuPDF wenn verfügbar (bessere Text-Extraktion)
            if PYMUPDF_AVAILABLE:
                logger.info("Verwende PyMuPDF für Text-Extraktion")
                doc = fitz.open(pdf_file)
                total_pages = len(doc)
                
                progress_callback("PDF geladen", f"{total_pages} Seiten gefunden (PyMuPDF)", 0, total_pages, 0)
                
                text = ""
                for i, page in enumerate(doc):
                    page_num = i + 1
                    progress_callback(
                        "Extrahiere Text", 
                        f"Extrahiere Text von Seite {page_num} (PyMuPDF)", 
                        page_num, total_pages, 
                        (page_num / total_pages) * 50
                    )
                    text += page.get_text() + "\n"
                doc.close()
            else:
                # Fallback zu PyPDF2
                logger.info("Verwende PyPDF2 für Text-Extraktion (schlechtere Qualität)")
                pdf = PdfReader(pdf_file)
                total_pages = len(pdf.pages)
                
                progress_callback("PDF geladen", f"{total_pages} Seiten gefunden (PyPDF2)", 0, total_pages, 0)
                
                text = ""
                for i, page in enumerate(pdf.pages):
                    page_num = i + 1
                    progress_callback(
                        "Extrahiere Text", 
                        f"Extrahiere Text von Seite {page_num} (PyPDF2)", 
                        page_num, total_pages, 
                        (page_num / total_pages) * 50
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
    
    def _fix_whitespace(self, text: str) -> str:
        """
        Minimale Whitespace-Normalisierung
        PyMuPDF liefert bereits guten Text, daher nur grundlegende Bereinigung
        """
        if not text:
            return text
        
        # Nur grundlegende Bereinigung:
        # 1. Füge Leerzeichen zwischen Kleinbuchstabe und Großbuchstabe ein
        text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
        
        # 2. Füge Leerzeichen zwischen Buchstabe und Zahl ein
        text = re.sub(r'([a-zA-Z])(\d)', r'\1 \2', text)
        text = re.sub(r'(\d)([a-zA-Z])', r'\1 \2', text)
        
        # 3. Normalisiere mehrfache Leerzeichen
        text = re.sub(r'\s+', ' ', text)
        
        return text.strip()
    
    def _extract_questions(self, text: str) -> List[Dict[str, Any]]:
        """
        Extrahiert Fragen aus einem PDF-Text
        Format: "Question: X\n<Fragetext>\nA.<option>\nB.<option>\n...\nAnswer: X\nExplanation: ..."
        """
        questions = []
        
        # Liste von Fragen mit Screenshots
        screenshot_questions = [40, 69, 77, 78, 79, 80, 184, 275, 430, 431, 458, 554, 618]
        
        # Suche nach "Question: X" Pattern
        question_pattern = r"Question:\s*(\d+)\s*(.*?)(?=Question:\s*\d+|$)"
        question_matches = re.finditer(question_pattern, text, re.DOTALL | re.IGNORECASE)
        
        for match in question_matches:
            try:
                question_number = int(match.group(1).strip())
                question_block = match.group(2).strip()
                
                # Prüfe auf Screenshot-Fragen
                if question_number in screenshot_questions:
                    questions.append({
                        "question_number": str(question_number),
                        "question_text": f"Question {question_number} - Please check PDF (contains screenshot)",
                        "options": [],
                        "correct_answers": [],
                        "explanation": "This question contains a screenshot and cannot be automatically extracted.",
                        "has_screenshot": True,
                        "id": question_number,
                        "module": "",
                        "type": "multiple-choice",
                        "Merksatz": ""
                    })
                    continue
                
                # Extrahiere Fragetext (alles vor der ersten Option A.)
                question_text_match = re.search(r'^(.*?)(?=[A-Z]\.)', question_block, re.DOTALL)
                if not question_text_match:
                    continue
                    
                question_text = question_text_match.group(1).strip()
                question_text = self._fix_whitespace(question_text)
                
                # Extrahiere Optionen (A. bis Answer:)
                options_section = re.search(r'([A-Z]\..*?)(?=Answer:)', question_block, re.DOTALL)
                if not options_section:
                    continue
                    
                options_text = options_section.group(1)
                
                # Parse einzelne Optionen
                options = []
                option_pattern = r'([A-Z])\.(.*?)(?=[A-Z]\.|$)'
                option_matches = re.finditer(option_pattern, options_text, re.DOTALL)
                
                for opt_match in option_matches:
                    letter = opt_match.group(1).strip()
                    text_content = opt_match.group(2).strip()
                    text_content = self._fix_whitespace(text_content)
                    
                    if text_content:  # Nur wenn Text vorhanden
                        options.append({
                            "id": letter,
                            "text": text_content
                        })
                
                if not options:
                    continue
                
                # Extrahiere Antwort (nur bis Explanation oder Zeilenumbruch)
                answer_match = re.search(r'Answer:\s*([A-Z,\s]+?)(?=\s*Explanation:|\n\n)', question_block, re.DOTALL)
                correct_answers = []
                if answer_match:
                    answer_str = answer_match.group(1).strip()
                    # Parse mehrere Antworten: "A", "A,B", "A, B, C"
                    # Nur einzelne Großbuchstaben
                    correct_answers = [a for a in re.findall(r'[A-Z]', answer_str)]
                
                # Überspringe Fragen ohne korrekte Antworten
                if not correct_answers:
                    logger.warning(f"Frage {question_number} hat keine korrekten Antworten - wird übersprungen")
                    continue
                
                # Extrahiere Erklärung
                explanation = ""
                explanation_match = re.search(r'Explanation:\s*(.*?)(?=Question:\s*\d+|$)', question_block, re.DOTALL)
                if explanation_match:
                    explanation = explanation_match.group(1).strip()
                    explanation = self._fix_whitespace(explanation)
                    # Entferne "Reference =" und alles danach
                    explanation = re.split(r'Reference\s*=', explanation)[0].strip()
                
                # Bereinige Fragetext von Kopf-/Fußzeilen
                question_text = self._clean_text(question_text)
                
                # Überspringe Fragen mit leerem Text nach Bereinigung
                if not question_text or len(question_text.strip()) < 10:
                    logger.warning(f"Frage {question_number} hat keinen gültigen Text - wird übersprungen")
                    continue
                
                # Erstelle Frage im questions.json Format
                questions.append({
                    "question_number": str(question_number),
                    "question_text": question_text,
                    "options": options,
                    "correct_answers": correct_answers,
                    "explanation": explanation,
                    "has_screenshot": False,
                    "id": question_number,
                    "module": "",
                    "type": "multiple-choice",
                    "Merksatz": ""
                })
                
            except Exception as e:
                logger.error(f"Fehler beim Extrahieren der Frage {match.group(1)}: {str(e)}")
                continue
        
        logger.info(f"Extrahiert: {len(questions)} Fragen")
        return questions
